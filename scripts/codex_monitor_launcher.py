"""One shared Codex launcher; importing it has no runtime or optional-package effects."""
import asyncio
from functools import lru_cache
import hashlib
import json
import os
from pathlib import Path
import runpy
import sys

MONITOR_RELAY_LIMIT = 64 * 1024 * 1024

@lru_cache(maxsize=1)
def support():
    return runpy.run_path(str(Path(__file__).resolve().parent.parent / '.local/bin/codex-session-stats'))

@lru_cache(maxsize=1)
def cold():
    return runpy.run_path(str(Path(__file__).with_name('codex_monitor_cold.py')))

def monitor_process(pid):
    return support()['monitor_process'](pid)

def monitor_private(path, **kwargs):
    return support()['monitor_private'](path, **kwargs)

def monitor_runtime_write(path, value):
    return support()['monitor_runtime_write'](path, value)

def monitor_id():
    return support()['monitor_id']()

MONITOR_BOOTSTRAP_OPTIONS = (
    ('features', 'code_mode_host'),
    ('plugins', 'codex-app-tools@openai-bundled', 'mcp_servers', 'codex_app', 'enabled'),
)


def monitor_prepare_bootstrap(authority):
    """Prepare only the approved static options while real cold-start exclusion is held."""
    import copy
    import math
    import stat
    import tempfile
    import tomllib

    if not isinstance(authority, cold()['MonitorColdStart']):
        raise RuntimeError('bootstrap preparation requires the shared cold-start authority')
    authority.verify()
    target = authority.home / 'config.toml'

    snapshot = lambda: cold()['monitor_config_snapshot'](authority)

    original_identity, original = snapshot()
    parsed = tomllib.loads(original.decode('utf-8'))
    expected = copy.deepcopy(parsed)
    changed = False
    for path in MONITOR_BOOTSTRAP_OPTIONS:
        table = expected
        for name in path[:-1]:
            if name not in table:
                table[name] = {}
            if not isinstance(table[name], dict):
                raise RuntimeError('bootstrap option parent is not a TOML table: ' + '.'.join(path))
            table = table[name]
        name = path[-1]
        if name in table and type(table[name]) is not bool:
            raise RuntimeError('bootstrap option is not a boolean: ' + '.'.join(path))
        changed = changed or table.get(name) is not True
        table[name] = True

    def revalidate():
        authority.verify()
        if snapshot() != (original_identity, original):
            raise RuntimeError('Codex config changed concurrently; preparation refused')

    if not changed:
        revalidate()
        return {'changed': False, 'backup': None}
    try:
        import tomlkit
    except ImportError as error:
        raise RuntimeError('Codex setup requires tomlkit. In ~/scripts, run '
                           'poetry install --with monitor-tools.') from error
    document = tomlkit.parse(original.decode('utf-8'))
    for path in MONITOR_BOOTSTRAP_OPTIONS:
        table = document
        for name in path[:-1]:
            if name not in table:
                table[name] = tomlkit.table()
            table = table[name]
        table[path[-1]] = True
    prepared = tomlkit.dumps(document).encode('utf-8')

    def same(left, right):
        if type(left) is not type(right):
            return False
        if isinstance(left, dict):
            return left.keys() == right.keys() and all(same(left[key], right[key]) for key in left)
        if isinstance(left, list):
            return len(left) == len(right) and all(same(a, b) for a, b in zip(left, right))
        if isinstance(left, float) and math.isnan(left):
            return math.isnan(right)
        return left == right

    if not same(tomllib.loads(prepared.decode('utf-8')), expected):
        raise RuntimeError('TOML preparation changed data beyond the approved options')

    result = cold()['monitor_publish_config'](authority, (original_identity, original), prepared)
    return {'changed': result['changed'], 'backup': result['backup']}


def monitor_app_tools_address(config):
    """Compute the stable address without requiring its runtime directory to exist."""
    import stat
    base = Path('/tmp').resolve(strict=True)
    meta = base.lstat()
    if (not stat.S_ISDIR(meta.st_mode) or meta.st_uid not in {0, os.getuid()}
            or (meta.st_mode & 0o022 and not meta.st_mode & stat.S_ISVTX)):
        raise RuntimeError('unsafe app-tool temporary directory')
    directory = base / ('codex-tools-' + str(os.getuid()) + '-' +
        hashlib.sha256(config['codex_home'].encode()).hexdigest()[:20])
    if len(os.fsencode(str(directory / 'host.sock'))) >= 108:
        raise RuntimeError('app-tool Unix address exceeds the supported length')
    return directory / 'host.sock'


def monitor_app_tools_directory(config, *, create=False):
    directory = monitor_app_tools_address(config).parent
    if create:
        directory.mkdir(mode=0o700, exist_ok=True)
    monitor_private(directory, directory=True)
    return directory


def monitor_app_tools_bind(directory, pipe, gui, proxy, generation):
    """Pin an authenticated GUI socket; never follow a reusable public pathname later."""
    import fcntl
    import socket
    import stat
    import struct
    directory, pipe = Path(directory), Path(pipe)
    monitor_private(directory, directory=True)
    descriptor = os.open(directory / 'bind.lock', os.O_CREAT | os.O_WRONLY | os.O_NOFOLLOW, 0o600)
    temporary = directory / ('pending-' + monitor_id())
    try:
        monitor_private(directory / 'bind.lock')
        fcntl.flock(descriptor, fcntl.LOCK_EX)
        published, record_path = directory / 'host.sock', directory / 'binding.json'
        if record_path.exists():
            monitor_private(record_path)
            old = json.loads(record_path.read_text())
            meta = published.lstat()
            if (not stat.S_ISSOCK(meta.st_mode) or meta.st_uid != os.getuid()
                    or [meta.st_dev, meta.st_ino] != old['socket_identity']):
                raise RuntimeError('previous app-tool binding identity changed')
            for role, identity in (('gui', gui), ('proxy', proxy)):
                if old[role] == identity:
                    continue
                try:
                    current = monitor_process(old[role]['pid'])
                except (FileNotFoundError, ProcessLookupError):
                    current = None
                except RuntimeError:
                    # monitor_process rejects a proven zombie; no live lease is claimed here.
                    fields = Path('/proc/' + str(old[role]['pid']) + '/stat').read_text().rsplit(')', 1)[1].split()
                    if fields[0] not in {'Z', 'X'}:
                        raise
                    current = None
                if current and current['birth'] == old[role]['birth']:
                    raise RuntimeError('previous app-tool ' + role + ' is still live')
        elif published.exists() or published.is_symlink():
            raise RuntimeError('app-tool socket exists without an authenticated binding')
        original = pipe.lstat()
        if (not stat.S_ISSOCK(original.st_mode) or original.st_uid != os.getuid()
                or original.st_dev != directory.stat().st_dev):
            raise RuntimeError('app-tool host must be an owned same-filesystem Unix socket')
        os.link(pipe, temporary, follow_symlinks=False)
        identity = [original.st_dev, original.st_ino]
        def verify():
            meta = temporary.lstat()
            if (not stat.S_ISSOCK(meta.st_mode) or meta.st_uid != os.getuid()
                    or [meta.st_dev, meta.st_ino] != identity
                    or monitor_process(gui['pid']) != gui or monitor_process(proxy['pid']) != proxy):
                raise RuntimeError('app-tool private socket or process identity changed')
        verify()
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as connection:
            connection.settimeout(5)
            connection.connect(str(temporary))
            pid, uid, _ = struct.unpack('3i', connection.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12))
            if pid != gui['pid'] or uid != os.getuid():
                raise RuntimeError('app-tool private socket peer is not the selected GUI')
            verify()
            receipt = {'gui': gui, 'proxy': proxy, 'generation': generation,
                       'socket_identity': identity}
            os.replace(temporary, published)
            monitor_runtime_write(record_path, receipt)
            return receipt
    finally:
        temporary.unlink(missing_ok=True)
        os.close(descriptor)


def monitor_app_tools_unbind(directory, receipt):
    import fcntl
    import stat
    directory = Path(directory)
    monitor_private(directory, directory=True)
    descriptor = os.open(directory / 'bind.lock', os.O_WRONLY | os.O_NOFOLLOW)
    try:
        fcntl.flock(descriptor, fcntl.LOCK_EX)
        monitor_private(directory / 'binding.json')
        if json.loads((directory / 'binding.json').read_text()) != receipt:
            return False
        meta = (directory / 'host.sock').lstat()
        if (not stat.S_ISSOCK(meta.st_mode) or meta.st_uid != os.getuid()
                or [meta.st_dev, meta.st_ino] != receipt['socket_identity']):
            raise RuntimeError('app-tool cleanup socket identity changed')
        (directory / 'host.sock').unlink()
        (directory / 'binding.json').unlink()
        return True
    finally:
        os.close(descriptor)


async def monitor_relay_protocol(connection, reader, writer, *, verify, on_ready, timeout):
    """Normalize the main GUI handshake; observe GUI traffic before publishing readiness."""
    import asyncio
    sentinel = object()
    initialize_id = sentinel
    native_initialized = False
    initialize_delivered = False
    gui_exchange = sentinel
    gui_requests, server_requests = {}, set()
    ready = asyncio.Event()
    write_lock = asyncio.Lock()
    active = True

    def identifier(value):
        return isinstance(value, (str, int)) and not isinstance(value, bool)

    def decode(raw, source):
        if not isinstance(raw, (bytes, str)):
            raise RuntimeError(source + ' relay frame is binary or invalid')
        if len(raw if isinstance(raw, bytes) else raw.encode()) > MONITOR_RELAY_LIMIT:
            raise RuntimeError(source + ' relay message exceeds 64 MiB')
        value = json.loads(raw)
        if not isinstance(value, dict):
            raise RuntimeError(source + ' relay message is not an object')
        return value

    async def send_native(raw):
        async with write_lock:
            await connection.send(raw)

    async def send_gui(raw):
        writer.write((raw + '\n').encode())
        await writer.drain()

    def publish_if_ready():
        if (active and not ready.is_set() and native_initialized and initialize_delivered
                and gui_exchange is not sentinel and not server_requests):
            verify()
            on_ready({'native_ack_owner': 'relay', 'gui_rpc_id': gui_exchange})
            ready.set()
            gui_requests.clear()

    async def to_native():
        nonlocal initialize_id, active
        try:
            while raw := await reader.readline():
                message = decode(raw, 'GUI')
                method = message.get('method')
                key = message.get('id')
                if method == 'initialize':
                    if initialize_id is not sentinel or not identifier(key):
                        raise RuntimeError('GUI initialization is repeated or invalid')
                    initialize_id = key
                elif method == 'initialized':
                    if (not native_initialized or 'id' in message
                            or message.get('params', {}) != {}):
                        raise RuntimeError('GUI initialized notification is premature or invalid')
                    # The relay already completed this native connection's handshake.
                    continue
                elif method is None and identifier(key) and key in server_requests:
                    if ('result' in message) == ('error' in message):
                        raise RuntimeError('invalid GUI reply to native initialization request')
                    await send_native(raw.decode().rstrip('\n'))
                    server_requests.remove(key)
                    publish_if_ready()
                    continue
                elif not native_initialized:
                    raise RuntimeError('GUI request preceded native handshake completion')
                elif not ready.is_set() and method is not None and 'id' in message:
                    if not identifier(key) or key in gui_requests or len(gui_requests) >= 256:
                        raise RuntimeError('invalid or excessive GUI startup requests')
                    gui_requests[key] = method
                await send_native(raw.decode().rstrip('\n'))
        finally:
            active = False

    async def to_gui():
        nonlocal native_initialized, initialize_delivered, gui_exchange, active
        try:
            async for raw in connection:
                if not isinstance(raw, str):
                    raise RuntimeError('native GUI relay frame is binary')
                message = decode(raw, 'native')
                method, key = message.get('method'), message.get('id')
                if (method is None and initialize_id is not sentinel
                        and key == initialize_id and not native_initialized):
                    if 'error' in message:
                        await send_gui(raw)
                        raise RuntimeError('native GUI initialization rejected')
                    if not isinstance(message.get('result'), dict):
                        raise RuntimeError('invalid native GUI initialization response')
                    verify()
                    await send_native(json.dumps({'method': 'initialized', 'params': {}}))
                    # Set before GUI bytes become readable: input can race output drain.
                    native_initialized = True
                    await send_gui(raw)
                    initialize_delivered = True
                    publish_if_ready()
                    continue
                if not ready.is_set() and method is not None and 'id' in message:
                    if not identifier(key) or key in server_requests or len(server_requests) >= 256:
                        raise RuntimeError('invalid or excessive native initialization requests')
                    server_requests.add(key)
                await send_gui(raw)
                if (native_initialized and not ready.is_set() and method is None
                        and identifier(key) and key in gui_requests):
                    gui_requests.pop(key)
                    if 'result' in message and 'error' not in message:
                        gui_exchange = key
                        publish_if_ready()
        finally:
            active = False

    async def startup_watchdog():
        await asyncio.wait_for(ready.wait(), timeout)
        await asyncio.get_running_loop().create_future()

    tasks = [asyncio.create_task(to_native()), asyncio.create_task(to_gui()),
             asyncio.create_task(startup_watchdog())]
    try:
        done, _ = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
        for task in done:
            task.result()
        if not ready.is_set():
            raise RuntimeError('GUI connection ended before readiness')
    finally:
        active = False
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)


def same_process(identity):
    current = monitor_process(identity['pid'])
    return all(current[key] == identity[key] for key in ('pid', 'birth', 'exe'))


def process_environment(pid):
    return dict(os.fsdecode(field).split('=', 1) for field in
                Path(f'/proc/{pid}/environ').read_bytes().split(b'\0') if b'=' in field)


def installed_native(config):
    """Use the existing native selection, without selecting or downloading a release."""
    target = (Path(config['codex_home']) / 'packages/app-server-daemon/current/codex').resolve(strict=True)
    # The ColdStart constructor verifies executable ownership, mode and type.
    cold()['MonitorColdStart'](config, [target])
    return target


def socket_identity(config):
    import stat
    alias = Path(config['_socket_alias'])
    ordinary = Path(config['codex_home']) / 'app-server-control/app-server-control.sock'
    if alias != ordinary:
        raise RuntimeError('The launcher requires the default native server address in this CODEX_HOME.')
    endpoint = alias.resolve(strict=True)
    directory = Path('/tmp') / ('codex-daemon-' + str(os.getuid()))
    import re
    if endpoint.parent != directory or not re.fullmatch('[a-f0-9]{64}', endpoint.name):
        raise RuntimeError('The native server address does not match the installed manager.')
    monitor_private(directory, directory=True)
    meta = endpoint.lstat()
    if not stat.S_ISSOCK(meta.st_mode) or meta.st_uid != os.getuid():
        raise RuntimeError('The native address is not a Unix socket owned by the current user.')
    return str(endpoint), [meta.st_dev, meta.st_ino]


def server_stop_instructions(config):
    import shlex
    return ('To stop the shared server, run:\n'
            f'CODEX_HOME={shlex.quote(config["codex_home"])} codex app-server daemon stop\n'
            'Then open Codex Monitor again.')


def native_owner(config, *, require_tools=True):
    """Authenticate an independent managed native process; no GUI ancestry is required."""
    import socket
    import struct
    endpoint, identity = socket_identity(config)
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as connection:
        connection.settimeout(config['native_timeout'])
        connection.connect(endpoint)
        pid, uid, _ = struct.unpack('3i', connection.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12))
    native = monitor_process(pid)
    executable = installed_native(config)
    executable_identity = list(cold()['MonitorColdStart'].file_identity(executable.stat()))
    if list(cold()['MonitorColdStart'].file_identity(Path(f'/proc/{pid}/exe').stat())) != executable_identity:
        raise RuntimeError('The server executable does not match the current installation.')
    environment = process_environment(pid)
    expected = {
        'CODEX_HOME': config['codex_home'],
        'CODEX_APP_TOOLS_PIPE_PATH': str(monitor_app_tools_address(config)),
        'CODEX_MONITOR_LAUNCHER_PROTOCOL': '1',
    }
    mismatched = [key for key, value in expected.items() if environment.get(key) != value]
    if (uid != os.getuid() or native['exe'] != str(executable)
            or mismatched
            or b'app-server' not in Path(f'/proc/{pid}/cmdline').read_bytes().split(b'\0')):
        raise RuntimeError('The running server uses the previous configuration or another installation. '
                           + ('Missing or incompatible launch settings: ' + ', '.join(mismatched) + '. '
                              if mismatched else 'The native process identity or command is incompatible. ')
                           + 'Run codex-monitor --check before stopping anything. '
                           'Finish your work and close Codex normally.\n' +
                           server_stop_instructions(config))
    if require_tools:
        monitor_app_tools_directory(config)
        import tomllib
        data = tomllib.loads((Path(config['codex_home']) / 'config.toml').read_text())
        for path in MONITOR_BOOTSTRAP_OPTIONS:
            value = data
            for key in path:
                value = value.get(key) if isinstance(value, dict) else None
            if value is not True:
                raise RuntimeError('The Codex configuration must enable ' + '.'.join(path) + '.')
    if socket_identity(config) != (endpoint, identity) or not same_process(native):
        raise RuntimeError('The server identity changed during verification; try again.')
    return {'version': 1, 'codex_home': config['codex_home'], 'socket': endpoint,
            'native': native, 'native_executable': executable_identity, 'socket_identity': identity}


def monitor_shared_owner(config):
    try:
        receipt = native_owner(config)
        recorded = support()['monitor_shared_runtime'](config) / 'ready.json'
        monitor_private(recorded)
        saved = json.loads(recorded.read_text())
        if saved != receipt:
            raise RuntimeError('The server registration changed; open codex-monitor to verify the connection.')
        support()['mq_health_signal'](config, 'native:shared',
            message='The connection to the shared server was validated again.')
        return receipt
    except (OSError, ValueError, KeyError, TypeError, RuntimeError) as error:
        failure = RuntimeError('Shared server unavailable: ' + str(error))
        support()['mq_health_signal'](config, 'native:shared', error=error,
            kind='Codex connection unavailable', message=str(failure))
        failure.health_reported = True
        raise failure from error


def monitor_shared_peer(config, connection):
    import socket
    import struct
    receipt = monitor_shared_owner(config)
    peer = connection.transport.get_extra_info('socket')
    if peer is None:
        raise RuntimeError('The native connection did not expose its Unix identity.')
    pid, uid, _ = struct.unpack('3i', peer.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12))
    if uid != os.getuid() or pid != receipt['native']['pid']:
        raise RuntimeError('The connection belongs to another native server.')
    return receipt


def websockets_connect():
    try:
        from websockets.client import unix_connect
        return unix_connect
    except ImportError as error:
        raise RuntimeError('The shared connection requires websockets; in ~/scripts, '
                           'run poetry install --with monitor-tools.') from error


async def native_rpc(config, methods, *, unpublished=None, require_tools=True):
    # One deadline includes handshake, sends and every requested response. Notifications
    # cannot extend verification indefinitely while the launch coordinator is held.
    return await asyncio.wait_for(_native_rpc(config, methods, unpublished=unpublished,
                                            require_tools=require_tools),
                                  config['native_timeout'])


async def _native_rpc(config, methods, *, unpublished=None, require_tools=True):
    connect = websockets_connect()
    owner = unpublished or monitor_shared_owner(config)
    def verify(connection):
        import socket
        import struct
        current = native_owner(config, require_tools=require_tools) if unpublished else monitor_shared_owner(config)
        if current != owner:
            raise RuntimeError('The server changed during communication.')
        peer = connection.transport.get_extra_info('socket')
        pid, uid, _ = struct.unpack('3i', peer.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12))
        if (pid, uid) != (owner['native']['pid'], os.getuid()):
            raise RuntimeError('The response came from another native server.')
    async with connect(owner['socket'], compression=None, open_timeout=config['native_timeout'],
                       close_timeout=3, max_size=MONITOR_RELAY_LIMIT, max_queue=4) as connection:
        verify(connection)
        async def request(key, method, params):
            verify(connection)
            await connection.send(json.dumps({'id': key, 'method': method, 'params': params}))
            while True:
                raw = await asyncio.wait_for(connection.recv(), config['native_timeout'])
                result = json.loads(raw)
                if result.get('id') == key and 'method' not in result:
                    if 'error' in result:
                        raise RuntimeError('The server rejected ' + method + ': ' + str(result['error'].get('message', 'native error')))
                    return result['result']
                if 'method' in result and 'id' in result:
                    # This read-only client cannot answer an interactive server request.
                    raise RuntimeError('The server requested an interactive response from the connection checker.')
        await request('init', 'initialize', {'clientInfo': {'name': 'codex-monitor-launcher',
            'version': '1'}, 'capabilities': {'experimentalApi': True}})
        await connection.send(json.dumps({'method': 'initialized', 'params': {}}))
        results = []
        for index, (method, params) in enumerate(methods):
            results.append(await request(index, method, params))
        verify(connection)
        return results


def verify_effective(config, owner):
    result, = asyncio.run(native_rpc(config, [('config/read', {'includeLayers': True})], unpublished=owner))
    for path in MONITOR_BOOTSTRAP_OPTIONS:
        value = result.get('config')
        for key in path:
            value = value.get(key) if isinstance(value, dict) else None
        if value is not True:
            raise RuntimeError('Another configuration layer disabled ' + '.'.join(path) +
                               '. The server was preserved; check the configuration before continuing.')


def ensure_native_file_limit(owner):
    """Raise the authenticated shared server's soft limit without lowering either limit."""
    import resource
    native = owner['native']
    if not same_process(native):
        raise RuntimeError('The server identity changed before adjusting its file limit; try again.')
    soft, hard = resource.prlimit(native['pid'], resource.RLIMIT_NOFILE)
    if soft != resource.RLIM_INFINITY and soft < 50000:
        if hard != resource.RLIM_INFINITY and hard < 50000:
            raise RuntimeError('The server hard file limit is below 50000; it was preserved.')
        if not same_process(native):
            raise RuntimeError('The server identity changed before adjusting its file limit; try again.')
        resource.prlimit(native['pid'], resource.RLIMIT_NOFILE, (50000, hard))


def register_existing_native(config, authority, *, require_record=False, revalidate=lambda: None):
    """Publish a validated generation under the caller's held per-home coordinator.

    This is used only at connection admission, never to retry an issued monitor RPC.
    """
    authority.verify_coordinator()
    path = authority.runtime / 'ready.json'

    def snapshot():
        value = authority.read_record(path, private=True)
        return (authority.file_identity(path.lstat()), value) if value is not None else (None, None)

    original, saved = snapshot()
    owner = native_owner(config)
    if saved is None:
        if require_record:
            raise RuntimeError('The GUI server registration is missing; open codex-monitor again.')
    elif saved != owner:
        identity = saved.get('native', {})
        if (set(saved) != set(owner) or saved.get('version') != 1
                or saved.get('codex_home') != config['codex_home']
                or not isinstance(saved.get('socket'), str) or not Path(saved['socket']).is_absolute()
                or not isinstance(identity, dict) or set(identity) != set(owner['native'])
                or type(identity.get('pid')) is not int or identity['pid'] <= 0
                or type(identity.get('parent')) is not int or identity['parent'] < 0
                or not isinstance(identity.get('birth'), str) or not identity['birth'].isdigit()
                or not isinstance(identity.get('exe'), str) or not Path(identity['exe']).is_absolute()
                or not isinstance(saved.get('native_executable'), list)
                or len(saved['native_executable']) != 8
                or not isinstance(saved.get('socket_identity'), list) or len(saved['socket_identity']) != 2
                or any(type(value) is not int for value in saved['native_executable'] + saved['socket_identity'])):
            raise RuntimeError('The previous server registration is invalid; it was preserved.')
        if identity['pid'] == owner['native']['pid']:
            raise RuntimeError('The server registration changed for the same process; it was preserved.')
        previous = authority.live_process(identity['pid'])
        if previous is not None and previous['birth'] == identity['birth']:
            raise RuntimeError('The previous registered server is still live; it was preserved.')
    verify_effective(config, owner)
    revalidate()
    authority.verify_coordinator()
    if snapshot() != (original, saved) or native_owner(config) != owner:
        raise RuntimeError('The server or its registration changed during verification; try again.')
    ensure_native_file_limit(owner)
    if saved != owner:
        monitor_runtime_write(path, owner)
    return owner


def register_gui_native(config, revalidate):
    """Admit a fresh main-GUI connection, without starting/stopping any server."""
    authority = cold()['MonitorColdStart'](config, [installed_native(config)])
    try:
        authority.runtime = support()['monitor_shared_runtime'](config)
        authority.coordinator = authority.lock_file(authority.runtime / 'launch.lock', private=True)
        return register_existing_native(config, authority, require_record=True, revalidate=revalidate)
    finally:
        authority.__exit__(None, None, None)


def ensure_server_once(config, codex):
    """Serialize attach/start using the same cold exclusion as the config writer."""
    import subprocess
    runtime = support()['monitor_shared_runtime'](config, create=True)
    # Classify attach/cold state and prepare under one uninterrupted coordinator lock.
    authority = cold()['MonitorColdStart'](config, [codex, installed_native(config)])
    try:
        authority.runtime = runtime
        authority.coordinator = authority.lock_file(runtime / 'launch.lock', private=True)
        alias = Path(config['_socket_alias'])
        if alias.exists():
            owner = register_existing_native(config, authority)
            return owner, False, None
        authority.acquire_native_exclusion()
        prepared = monitor_prepare_bootstrap(authority)
        tools = monitor_app_tools_directory(config, create=True)
        environment = clean_environment()
        environment.update({'CODEX_HOME': config['codex_home'],
            'CODEX_APP_TOOLS_PIPE_PATH': str(tools / 'host.sock'),
            'CODEX_MONITOR_LAUNCHER_PROTOCOL': '1',
            'CODEX_MCP_NODE_PATH': str(codex.parent / 'cua_node/bin/node'),
            'CODEX_ELECTRON_RESOURCES_PATH': str(codex.parent), 'CODEX_CLI_PATH': str(codex)})
        node = Path(environment['CODEX_MCP_NODE_PATH'])
        if not node.is_file() or not os.access(node, os.X_OK):
            raise RuntimeError('The application tools Node runtime was not found.')
        before = installed_native(config)
        authority.before_native_start()
        started = subprocess.run([str(codex), 'app-server', 'daemon', 'start'], env=environment,
            stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=config['native_timeout'])
        if started.returncode:
            raise RuntimeError('The native manager did not start the server: ' + started.stderr.strip()[-2000:])
        info = json.loads(started.stdout)
        owner = native_owner(config)
        if owner['native']['pid'] != info['pid'] or installed_native(config) != before:
            raise RuntimeError('The native selection changed during startup. The server was preserved; check the installation.')
        verify_effective(config, owner)
        # Native management now owns its control directories and may change their
        # modes. Our remaining authority is only the unchanged coordinator lock.
        monitor_private(authority.home, directory=True)
        for lock_path, descriptor, identity in authority.descriptors:
            if (authority.file_identity(os.fstat(descriptor)) != identity
                    or authority.file_identity(lock_path.lstat()) != identity):
                raise RuntimeError('The startup reservation changed while the server was starting.')
        for executable, identity in authority.native.items():
            if authority.file_identity(Path(executable).stat()) != identity:
                raise RuntimeError('The native executable changed during startup.')
        if native_owner(config) != owner:
            raise RuntimeError('The server identity changed during startup; try again.')
        ensure_native_file_limit(owner)
        monitor_runtime_write(runtime / 'ready.json', owner)
        return owner, True, prepared['backup']

    finally:
        authority.__exit__(None, None, None)


def ensure_server(config, codex):
    import time
    deadline = time.monotonic() + config['native_timeout']
    while True:
        try:
            return ensure_server_once(config, codex)
        except BlockingIOError as error:
            if time.monotonic() >= deadline:
                raise RuntimeError('Another server startup is still in progress. Try again shortly.') from error
            time.sleep(.1)


def recorded_process_live(identity):
    """Compare PID and birth from /proc directly: a replaced executable must not hide a live GUI."""
    try:
        root = Path(f'/proc/{identity["pid"]}')
        fields = (root / 'stat').read_text().rsplit(')', 1)[1].split()
        return fields[0] not in {'Z', 'X'} and root.stat().st_uid == os.getuid() and fields[19] == identity['birth']
    except (FileNotFoundError, ProcessLookupError):
        return False


def review_execution_active(config, owner, job, stage):
    """Observe only the registered execution; queue settlement remains the consumer's job."""
    if stage['reviewer'] not in {'claude', 'codex'}:
        raise RuntimeError('unknown reviewer')
    if stage['delivery'] == 'prepared':
        # Claude prepares its manifest before submission; an unissued command can
        # leave those files registered when the consumer yields its cycle.
        if (stage.get('turn_id') or stage.get('invocation') or stage['reviewer'] == 'codex'
                and any(stage.get(key) for key in ('unit', 'manifest_digest'))):
            raise RuntimeError('prepared review has issued execution evidence')
        return False
    if stage['delivery'] not in {'sending', 'accepted'}:
        raise RuntimeError('unknown review delivery state')
    if stage['reviewer'] == 'claude':
        observed = support()['mq_print_execution'](support()['mq_workspace_config'](config, job), stage)
        if observed.get('unknown'):
            raise RuntimeError('Claude execution termination is unproven')
        return not observed['terminal']
    if not all(isinstance(stage.get(key), str) and stage[key] for key in ('session', 'turn_id')):
        raise RuntimeError('Codex execution has no acknowledged session and turn')

    async def observe():
        cursor = None
        for _ in range(config['max_history_pages']):
            params = {'threadId': stage['session'], 'limit': 100,
                      'itemsView': 'notLoaded', 'sortDirection': 'desc'}
            if cursor is not None:
                params['cursor'] = cursor
            page, = await native_rpc(config, [('thread/turns/list', params)],
                                     unpublished=owner, require_tools=False)
            if (not isinstance(page, dict) or not isinstance(page.get('data'), list)
                    or 'nextCursor' not in page or any(not isinstance(row, dict) for row in page['data'])):
                raise RuntimeError('invalid Codex execution history')
            matches = [row for row in page['data'] if row.get('id') == stage['turn_id']]
            if len(matches) > 1:
                raise RuntimeError('ambiguous Codex turn identity')
            if matches:
                status = matches[0].get('status')
                if status not in {'inProgress', 'completed', 'failed', 'interrupted'}:
                    raise RuntimeError('unknown Codex turn status')
                return status == 'inProgress'
            cursor = page['nextCursor']
            if cursor is None:
                break
            if not isinstance(cursor, str) or not cursor:
                raise RuntimeError('invalid Codex execution history cursor')
        raise RuntimeError('registered Codex turn was not found within the history bound')

    return asyncio.run(asyncio.wait_for(observe(), config['native_timeout']))


def server_active_use(config, runtime, held, owner):
    """Hold the GUI and review-consumer locks; describe what a stop would interrupt, unknown counts as in use."""
    import fcntl
    active = []
    try:
        descriptor = os.open(runtime / 'gui.lock', os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
        held.append(descriptor)
        monitor_private(runtime / 'gui.lock')
        try:
            fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            active.append('Codex Monitor GUI startup in progress')
        launch_path = runtime / 'launch.json'
        if launch_path.exists():
            monitor_private(launch_path)
            gui = json.loads(launch_path.read_text())['gui']
            if recorded_process_live(gui):
                active.append(f'Codex Monitor GUI (PID {gui["pid"]})')
    except (OSError, ValueError, KeyError, TypeError, IndexError, RuntimeError) as error:
        active.append('Codex Monitor GUI state unknown: ' + type(error).__name__ + ': ' + str(error))
    try:
        # Without its directory there is no consumer lock or queue, and the stop must not create them.
        if Path(config['queue_file']).parent.exists():
            try:
                held.append(support()['mq_lock'](config, 'work'))
            except BlockingIOError:
                active.append('GitLab review consumer is working')
                return active
        if config.get('generation') or Path(config['queue_file']).exists():
            queue = support()['MonitorQueue'](config, readonly=True)
            try:
                running = queue.jobs('running')
            finally:
                queue.close()
            for job in running:
                label = f'(MR !{job["iid"]}, job {job["id"]})'
                try:
                    stages = job['stages']
                    if (not isinstance(stages, list) or any(not isinstance(stage, dict)
                            or stage.get('state') not in {'running', 'succeeded', 'failed'} for stage in stages)):
                        raise RuntimeError('invalid review stages')
                    executing = [stage for stage in stages if stage['state'] == 'running']
                    if len(executing) > 1 or executing and executing[0] != stages[-1]:
                        raise RuntimeError('invalid running review stage order')
                    if executing and review_execution_active(config, owner, job, executing[0]):
                        active.append('GitLab review in progress ' + label)
                except Exception as error:
                    active.append('GitLab review execution state unknown ' + label + ': '
                                  + type(error).__name__ + ': ' + str(error))
    except Exception as error:
        active.append('GitLab review queue state unknown: ' + type(error).__name__ + ': ' + str(error))
    return active


def monitor_stop_server(config, codex, *, force=False):
    """Stop only the authenticated managed server, serialized with startup by the coordinator lock."""
    import subprocess
    import time
    runtime = support()['monitor_shared_runtime'](config, create=True)
    authority = cold()['MonitorColdStart'](config, [codex])
    deadline = time.monotonic() + config['native_timeout']
    held = []
    try:
        while True:
            try:
                authority.lock_file(runtime / 'launch.lock', private=True)
                break
            except BlockingIOError as error:
                if time.monotonic() >= deadline:
                    raise RuntimeError('A server startup is still in progress. Try again shortly.') from error
                time.sleep(.1)
        if not Path(config['_socket_alias']).exists():
            return {'status': 'not_running', 'codex_home': config['codex_home']}
        def authenticated():
            # An unauthenticated or incompatible server is never stopped here, even with --force.
            try:
                # The manager can stop its own authenticated process even if its tools are broken.
                return native_owner(config, require_tools=False)
            except (OSError, ValueError, RuntimeError) as error:
                text = str(error)
                if server_stop_instructions(config) not in text:
                    text += ('\nThe server was not stopped. Run codex-monitor --check first. '
                             + server_stop_instructions(config))
                raise RuntimeError(text) from error
        owner = authenticated()
        active = server_active_use(config, runtime, held, owner)
        if active and not force:
            raise RuntimeError('The server is in use and was not stopped:\n- ' + '\n- '.join(active)
                               + '\nClose these clients or wait for the review to finish, '
                               'or run codex-monitor --stop --force to interrupt them.')
        if authenticated() != owner:
            raise RuntimeError('The server identity changed before stopping; nothing was stopped. Try again.')
        environment = clean_environment()
        environment['CODEX_HOME'] = config['codex_home']
        try:
            stopped = subprocess.run([str(codex), 'app-server', 'daemon', 'stop'], env=environment,
                stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=config['native_timeout'])
        except subprocess.TimeoutExpired as error:
            raise RuntimeError('The native manager did not confirm the stop in time. '
                               'Check the server with codex-monitor --status.') from error
        if stopped.returncode:
            raise RuntimeError('The native manager did not stop the server: ' + stopped.stderr.strip()[-2000:])
        # The manager's output format is not a contract; the authenticated exit decides the result.
        deadline = time.monotonic() + config['native_timeout']
        while True:
            try:
                live = same_process(owner['native'])
            except (OSError, RuntimeError):
                live = False
            if not live and not Path(config['_socket_alias']).exists():
                break
            if time.monotonic() >= deadline:
                raise RuntimeError('The native manager returned, but the server process or its socket is '
                                   'still present. Check the server with codex-monitor --status. '
                                   'Manager output: ' + stopped.stdout.strip()[-2000:])
            time.sleep(.1)
        return {'status': 'stopped', 'codex_home': config['codex_home'], 'process': owner['native'],
                'interrupted': active, 'note': 'Any Codex CLI sessions opened with codex-monitor were '
                'disconnected as well. Close any interrupted Codex Monitor window, then open '
                'codex-monitor again to start a new server.'}
    finally:
        for descriptor in held:
            os.close(descriptor)
        authority.__exit__(None, None, None)


def clean_environment():
    # Preserve ordinary desktop/session context, never a caller's tools pipe or verification identity.
    names = {'PATH', 'HOME', 'USER', 'LOGNAME', 'SHELL', 'LANG', 'LANGUAGE', 'TERM', 'COLORTERM',
        'SSH_AUTH_SOCK',
        'DISPLAY', 'WAYLAND_DISPLAY', 'XAUTHORITY', 'DBUS_SESSION_BUS_ADDRESS', 'XDG_RUNTIME_DIR',
        'XDG_CONFIG_HOME', 'XDG_DATA_HOME', 'XDG_CACHE_HOME', 'XDG_STATE_HOME', 'XDG_CURRENT_DESKTOP',
        'XDG_SESSION_TYPE', 'XDG_SESSION_ID', 'XDG_SESSION_DESKTOP', 'DESKTOP_SESSION', 'GDK_BACKEND', 'GTK_THEME',
        'HTTP_PROXY', 'HTTPS_PROXY', 'ALL_PROXY', 'NO_PROXY', 'http_proxy', 'https_proxy', 'all_proxy', 'no_proxy',
        'CODEX_ELECTRON_USER_DATA_PATH'}
    return {key: value for key, value in os.environ.items() if key in names or key.startswith('LC_')}


def message(text, *, gui=False, error=False):
    import shutil
    import subprocess
    print(('Codex Monitor: ' if not error else 'Codex Monitor — error: ') + text, file=sys.stderr, flush=True)
    if gui:
        program = shutil.which('zenity' if error else 'notify-send')
        if program:
            arguments = ([program, '--error', '--title=Codex Monitor', '--text=' + text]
                         if error else [program, '--app-name=Codex Monitor', 'Codex Monitor', text])
            result = subprocess.run(arguments, stdin=subprocess.DEVNULL,
                                    capture_output=True, text=True)
            if result.returncode:
                print('Could not show the desktop message: ' + result.stderr.strip(), file=sys.stderr)


def singleton_holder(profile):
    import socket
    try:
        host, _, pid = os.readlink(profile / 'SingletonLock').rpartition('-')
    except OSError:
        return None
    return int(pid) if host == socket.gethostname() and pid.isdigit() else None


def gui_profile(gui):
    """Return the profile whose Chromium single-instance lock the registered GUI holds."""
    import re
    profiles = set()
    for entry in gui_children(gui):
        try:
            arguments = (entry / 'cmdline').read_bytes().split(b'\0')
        except (FileNotFoundError, ProcessLookupError, PermissionError):
            continue
        for argument in arguments:
            if argument.startswith(b'--user-data-dir='):
                # A real argv element retains the entire value, including option-like text.
                candidates = [argument[len(b'--user-data-dir='):]]
            else:
                # Chromium's rewritten title has lost quoting. Consider every option boundary
                # and require a unique actual lock holder, never the first whitespace prefix.
                candidates = []
                for match in re.finditer(rb'(?:^| )--user-data-dir=', argument):
                    value = argument[match.end():]
                    candidates.extend(value[:end] for end in
                                      [m.start() for m in re.finditer(rb' --', value)] + [len(value)])
            for candidate in candidates:
                profile = Path(os.fsdecode(candidate))
                if profile.is_absolute() and singleton_holder(profile) == gui['pid']:
                    profiles.add(profile.resolve(strict=True))
    if len(profiles) == 1:
        return profiles.pop()
    raise RuntimeError('Codex is already open, but its instance could not be verified to reopen the window.')


def gui_children(gui):
    for entry in Path('/proc').iterdir():
        if not entry.name.isdigit():
            continue
        try:
            fields = (entry / 'stat').read_bytes().rsplit(b')', 1)[1].split()
            if int(fields[1]) == gui['pid'] and fields[0] not in {b'Z', b'X'}:
                yield entry
        except (FileNotFoundError, ProcessLookupError, PermissionError):
            continue


def gui_remaining(deadline):
    import time
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise TimeoutError('GUI deadline expired')
    return remaining


def reopen_gui_window(gui, app, timeout, *, deadline=None, verify=None):
    """Ask the registered GUI to show a window, as a second launch would, without starting one."""
    import socket
    import struct
    import time
    if deadline is None:
        deadline = time.monotonic() + timeout
    profile = gui_profile(gui)
    unconfirmed = 'Codex is already open, but its instance could not be verified to reopen the window.'
    try:
        # Chromium accepts the socket only when its directory carries the profile's cookie.
        target = Path(os.readlink(profile / 'SingletonSocket'))
        if os.readlink(target.parent / 'SingletonCookie') != os.readlink(profile / 'SingletonCookie'):
            raise RuntimeError(unconfirmed)
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as connection:
            connection.settimeout(gui_remaining(deadline))
            connection.connect(str(target))
            pid, uid, _ = struct.unpack('3i', connection.getsockopt(
                socket.SOL_SOCKET, socket.SO_PEERCRED, struct.calcsize('3i')))
            if pid != gui['pid'] or uid != os.getuid() or not same_process(gui):
                raise RuntimeError(unconfirmed)
            if verify:
                verify()
            if singleton_holder(profile) != gui['pid']:
                raise RuntimeError(unconfirmed)
            # A second launch of the app sends START, its working directory and its argv. Send
            # only the argv entries that concern a running instance, a subset of that launch's.
            connection.settimeout(gui_remaining(deadline))
            connection.sendall(b'\0'.join([b'START', os.fsencode(os.getcwd()), os.fsencode(app),
                                           b'--no-startup-window', b'--user-data-dir=' + os.fsencode(profile)]))
            connection.shutdown(socket.SHUT_WR)
            reply = b''
            while True:
                connection.settimeout(gui_remaining(deadline))
                chunk = connection.recv(16)
                if not chunk:
                    break
                reply += chunk
    except TimeoutError as error:
        raise RuntimeError('Codex did not respond to the request to reopen the window in time; it may still '
                           'appear. The application and your work were preserved.') from error
    except OSError as error:
        raise RuntimeError(unconfirmed) from error
    if reply != b'ACK':
        raise RuntimeError('Codex did not accept the request to reopen the window (response ' + repr(reply) +
                           '). The application and your work were preserved.')


def focus_gui(gui, app, timeout, *, verify=None):
    import shutil
    import subprocess
    import time
    deadline = time.monotonic() + timeout
    if not same_process(gui):
        raise RuntimeError('The registered interface has already exited.')
    wmctrl = shutil.which('wmctrl')
    if not wmctrl:
        raise RuntimeError('Codex is already open, but wmctrl is unavailable to bring its window to the front.')
    def windows():
        result = subprocess.run([wmctrl, '-lp'], capture_output=True, text=True, check=True,
                                timeout=gui_remaining(deadline))
        return [line.split()[0] for line in result.stdout.splitlines()
                if len(line.split()) >= 3 and line.split()[2] == str(gui['pid'])]
    try:
        if verify:
            verify()
        found = windows()
        if not found:
            # Closing the last window keeps the GUI and its work running.
            reopen_gui_window(gui, app, timeout, deadline=deadline, verify=verify)
            while time.monotonic() < deadline:
                found = windows()
                if found:
                    break
                time.sleep(min(.1, gui_remaining(deadline)))
        if not found or not same_process(gui):
            raise RuntimeError('Codex is already open, but its window is not yet available to receive focus.')
        if verify:
            verify()
        subprocess.run([wmctrl, '-ia', found[0]], check=True, timeout=gui_remaining(deadline))
    except (subprocess.TimeoutExpired, TimeoutError) as error:
        raise RuntimeError('Could not bring the Codex window to the front in time. '
                           'The application and your work were preserved.') from error


def gui_processes(app):
    for entry in Path('/proc').iterdir():
        if not entry.name.isdigit() or int(entry.name) == os.getpid():
            continue
        try:
            if entry.stat().st_uid != os.getuid():
                continue
            try:
                arguments = (entry / 'cmdline').read_bytes().split(b'\0')
            except PermissionError as error:
                if (entry / 'comm').read_text().strip() != app.name:
                    continue
                raise RuntimeError('Could not verify the already running Codex application.') from error
            if len([word for word in arguments if word]) == 1:
                # Chromium rewrites its argv into one space-joined title, such as
                # "/usr/lib/chatgpt/ChatGPT --disable-gpu"; split it only at option boundaries.
                program, *options = arguments[0].split(b' --')
                arguments = [program] + [b'--' + option for option in options]
            if (not arguments[0] or Path(os.fsdecode(arguments[0])).name != app.name
                    or any(word.startswith(b'--type=') for word in arguments)):
                continue
            try:
                process = monitor_process(int(entry.name))
            except RuntimeError:
                fields = (entry / 'stat').read_text().rsplit(')', 1)[1].split()
                if fields[0] in {'Z', 'X'}:
                    continue
                raise
            if process['exe'] != str(app):
                continue
            yield process
        except (FileNotFoundError, ProcessLookupError):
            continue


def gui_registration(gui):
    """Authenticate an existing launch through its live direct relay, even after GUI env erasure."""
    unconfirmed = ('Codex is already open, but its configuration and '
                   'helper process could not be verified. If it just opened, wait and try again. '
                   'The application and your work were preserved.')
    registrations = []
    for entry in gui_children(gui):
        try:
            proxy = monitor_process(int(entry.name))
            arguments = [os.fsdecode(word) for word in (entry / 'cmdline').read_bytes().split(b'\0') if word]
            if len(arguments) < 2 or not support()['monitor_main_bootstrap'](arguments[2:]):
                continue
            environment = process_environment(proxy['pid'])
            home = Path(environment['CODEX_HOME'])
            base = Path(environment.get('XDG_RUNTIME_DIR', f'/run/user/{os.getuid()}')).resolve(strict=True)
            runtime = base / 'codex-session-stats' / ('shared-' + hashlib.sha256(str(home).encode()).hexdigest()[:20])
            launch_path, wrapper = runtime / 'launch.json', runtime / 'codex-proxy'
            if (not home.is_absolute() or home.resolve(strict=True) != home
                    or environment.get('CODEX_STATS_APP_LAUNCH') != str(launch_path)
                    or environment.get('CODEX_INTERNAL_ORIGINATOR_OVERRIDE') != 'Codex Desktop'
                    or arguments[1] != str(wrapper)):
                continue
            for directory in (base, runtime.parent, runtime):
                monitor_private(directory, directory=True)
            monitor_private(launch_path)
            monitor_private(wrapper)
            launch = json.loads(launch_path.read_text())
            interpreter = wrapper.read_text().splitlines()[0]
            if (launch['codex_home'] != str(home) or launch['wrapper'] != str(wrapper)
                    or launch['app'] != gui['exe'] or launch['gui']['pid'] != gui['pid']
                    or launch['gui']['birth'] != gui['birth'] or proxy['parent'] != gui['pid']
                    or not interpreter.startswith('#!')
                    or str(Path(interpreter[2:]).resolve(strict=True)) != proxy['exe']):
                continue
            ready_path = runtime / 'gui-ready.json'
            if ready_path.exists():
                monitor_private(ready_path)
                ready = json.loads(ready_path.read_text())
                if (any(ready['gui'].get(key) != gui[key] for key in ('pid', 'birth', 'exe'))
                        or ready['proxy'] != proxy):
                    continue
            if not same_process(gui) or not same_process(proxy):
                continue
            registrations.append({'gui': gui, 'proxy': proxy, 'home': str(home),
                                  'launch': launch, 'profile': gui_profile(gui)})
        except (OSError, ValueError, KeyError, IndexError, RuntimeError):
            continue
    if len(registrations) != 1:
        raise RuntimeError(unconfirmed)
    return registrations[0]


def verify_existing_gui(config, runtime, app):
    registrations = [gui_registration(gui) for gui in gui_processes(app)]
    matching = [item for item in registrations if item['home'] == config['codex_home']]
    if not registrations:
        return None
    if len(matching) == 1 and len({item['profile'] for item in registrations}) == len(registrations):
        return matching[0]
    raise RuntimeError('A Codex interface is open with another configuration or a conflicting profile. '
                       'To open this configuration, finish your work and use Quit in the other interface. '
                       'The application and server were preserved.')


def _monitor_launch_app(config, path, app, codex, app_args):
    import fcntl
    app, codex = Path(app).resolve(strict=True), Path(codex).resolve(strict=True)
    runtime = support()['monitor_shared_runtime'](config, create=True)
    verify_existing_gui(config, runtime, app)
    owner, created, backup = ensure_server(config, codex)
    descriptor = os.open(runtime / 'gui.lock', os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    try:
        monitor_private(runtime / 'gui.lock')
        try:
            fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise RuntimeError('Another interface startup is still in progress. Try again shortly.') from error
        registered = verify_existing_gui(config, runtime, app)
        if registered:
            def verify():
                if gui_registration(registered['gui']) != registered:
                    raise RuntimeError('The interface configuration changed during startup. Try again.')
            focus_gui(registered['gui'], app, config['native_timeout'], verify=verify)
            message('Codex was already open. The window was brought to the front.', gui=True)
            return
        launch_path = runtime / 'launch.json'
        if launch_path.exists():
            monitor_private(launch_path)
            old = json.loads(launch_path.read_text())
            try:
                gui = monitor_process(old['gui']['pid'])
            except (FileNotFoundError, ProcessLookupError, RuntimeError):
                gui = None
            if gui and gui['birth'] == old['gui']['birth']:
                raise RuntimeError('Another Codex startup is still in progress. Wait and try again.')
        wrapper = runtime / 'codex-proxy'
        temporary = runtime / ('wrapper-' + monitor_id())
        try:
            with os.fdopen(os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o700), 'w') as stream:
                stream.write(f'#!{sys.executable}\nimport runpy\nraise SystemExit(runpy.run_path('
                             f'{str(Path(__file__).resolve())!r})["monitor_app_proxy_main"]())\n')
            os.replace(temporary, wrapper)
        finally:
            temporary.unlink(missing_ok=True)
        launch = {'gui': monitor_process(os.getpid()), 'app': str(app), 'codex': str(codex),
                  'config': str(path), 'codex_home': config['codex_home'], 'wrapper': str(wrapper)}
        monitor_runtime_write(launch_path, launch)
        environment = clean_environment()
        environment.update(CODEX_HOME=config['codex_home'], CODEX_CLI_PATH=str(wrapper),
                           CODEX_STATS_APP_LAUNCH=str(launch_path))
        if created:
            message('Shared server started. The interface is opening.' +
                    (' The configuration was prepared; a previous copy was saved at ' + str(backup) + '.' if backup else ''), gui=True)
        os.execve(app, [str(app), *app_args], environment)
    finally:
        os.close(descriptor)


def _monitor_launch_cli(config, codex, cli, arguments):
    codex, cli = Path(codex).resolve(strict=True), Path(cli).resolve(strict=True)
    # An alternate endpoint would defeat sharing. Native flags for prompts/cwd remain untouched.
    options = arguments[:arguments.index('--')] if '--' in arguments else arguments
    if any(word == '--remote' or word.startswith('--remote=') for word in options):
        raise RuntimeError('codex-monitor selects the shared server; remove the --remote option.')
    owner, created, backup = ensure_server(config, codex)
    if created:
        message('Shared server started. The CLI and interface can use it.')
    if backup:
        message('Configuration prepared. Previous copy: ' + str(backup))
    environment = dict(os.environ)
    environment['CODEX_HOME'] = config['codex_home']
    for key in ('CODEX_CLI_PATH', 'CODEX_STATS_APP_LAUNCH'):
        environment.pop(key, None)
    os.execve(cli, [str(cli), '--remote', 'unix://' + owner['socket'], *arguments], environment)


async def reload_tools(config):
    await native_rpc(config, [('config/mcpServer/reload', None), ('mcpServerStatus/list', {})])
    # Reload is asynchronous in the installed native. Observe the actual server state.
    deadline = asyncio.get_running_loop().time() + config['native_timeout']
    while True:
        result, = await native_rpc(config, [('mcpServerStatus/list', {})])
        app = next((item for item in result.get('data', []) if item.get('name') == 'codex_app'), {})
        # Native aggregate inventory omits runtimeStatus; a thread-scoped query
        # supplies it. A fresh installed-plugin catalog is available in both forms.
        if (app.get('runtimeStatus') in {None, 'connected'} and isinstance(app.get('tools'), dict)
                and app['tools'] and app.get('toolsError') is None
                and app.get('pluginId') == 'codex-app-tools@openai-bundled'):
            return
        if asyncio.get_running_loop().time() >= deadline:
            raise RuntimeError('The interface connected, but its tools are still unavailable. '
                               'Close and reopen the interface normally to try again. The server was preserved.')
        await asyncio.sleep(1)
        if app.get('runtimeStatus') == 'failed' or app.get('toolsError') is not None:
            # The renderer may not expose its catalog at the first GUI RPC.
            # Refresh failed startup only; this never replays an app-tool call.
            await native_rpc(config, [('config/mcpServer/reload', None)])


def monitor_app_proxy_main():
    import signal
    binding, directory = None, None
    async def relay(config, launch, parent):
        nonlocal binding, directory
        owner = monitor_shared_owner(config)
        directory = monitor_app_tools_directory(config)
        binding = monitor_app_tools_bind(directory, Path(os.environ['CODEX_APP_TOOLS_PIPE_PATH']),
                                         parent, monitor_process(os.getpid()), monitor_id())
        connect = websockets_connect()
        tasks = []
        try:
            async with connect(owner['socket'], compression=None, open_timeout=config['native_timeout'],
                               close_timeout=3, max_size=MONITOR_RELAY_LIMIT, max_queue=4) as connection:
                def verify():
                    if not same_process(parent) or monitor_shared_peer(config, connection) != owner:
                        raise RuntimeError('The interface or its server changed during connection.')
                reader = asyncio.StreamReader(limit=MONITOR_RELAY_LIMIT + 1)
                loop = asyncio.get_running_loop()
                transport, _ = await loop.connect_read_pipe(lambda: asyncio.StreamReaderProtocol(reader), sys.stdin.buffer)
                output, protocol = await loop.connect_write_pipe(lambda: asyncio.streams.FlowControlMixin(loop=loop), sys.stdout.buffer)
                writer = asyncio.StreamWriter(output, protocol, None, loop)
                handshake = loop.create_future()
                async def tools_ready():
                    receipt = await handshake
                    await reload_tools(config)
                    verify()
                    monitor_runtime_write(support()['monitor_shared_runtime'](config) / 'gui-ready.json',
                        {'gui': parent, 'proxy': monitor_process(os.getpid()), 'native': owner['native'],
                         'binding': binding, 'handshake': receipt})
                    await asyncio.to_thread(message,
                        'Interface connected to the shared server. Application tools are available.', gui=True)
                protocol_task = asyncio.create_task(monitor_relay_protocol(connection, reader, writer,
                    verify=verify, on_ready=handshake.set_result, timeout=config['native_timeout']))
                tools_task = asyncio.create_task(tools_ready())
                tasks.extend([protocol_task, tools_task])
                try:
                    done, _ = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
                    if tools_task in done:
                        try:
                            tools_task.result()
                        except Exception as error:
                            monitor_runtime_write(support()['monitor_shared_runtime'](config) / 'gui-error.json',
                                {'gui': parent, 'phase': 'tools', 'message': str(error)})
                            await asyncio.to_thread(message, str(error), gui=True, error=True)
                    await protocol_task
                finally:
                    transport.close()
                    writer.close()
        finally:
            for task in tasks:
                task.cancel()
            if tasks:
                await asyncio.gather(*tasks, return_exceptions=True)
    def interrupted(signum, frame):
        raise KeyboardInterrupt
    for signum in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(signum, interrupted)
    try:
        launch_path = Path(os.environ['CODEX_STATS_APP_LAUNCH'])
        monitor_private(launch_path)
        launch = json.loads(launch_path.read_text())
        config = support()['mq_config'](Path(launch['config']))
        runtime = support()['monitor_shared_runtime'](config)
        if launch_path != runtime / 'launch.json':
            raise RuntimeError('The startup descriptor does not belong to this Codex Monitor.')
        parent = monitor_process(os.getppid())
        main = (parent['pid'] == launch['gui']['pid'] and parent['birth'] == launch['gui']['birth']
            and parent['exe'] == launch['app'] and os.environ.get('CODEX_HOME') == launch['codex_home']
            and os.environ.get('CODEX_INTERNAL_ORIGINATOR_OVERRIDE') == 'Codex Desktop'
            and support()['monitor_main_bootstrap'](sys.argv[1:]))
        if 'app-server' in sys.argv[1:]:
            monitor_runtime_write(runtime / 'proxy-start.json', {'main': main, 'parent': parent,
                'reserved_gui': launch['gui'], 'home_matches': os.environ.get('CODEX_HOME') == launch['codex_home'],
                'originator_matches': os.environ.get('CODEX_INTERNAL_ORIGINATOR_OVERRIDE') == 'Codex Desktop',
                'bootstrap_matches': support()['monitor_main_bootstrap'](sys.argv[1:])})
        if not main:
            environment = dict(os.environ)
            environment.pop('CODEX_STATS_APP_LAUNCH', None)
            environment['CODEX_CLI_PATH'] = launch['codex']
            os.execve(launch['codex'], [launch['codex'], *sys.argv[1:]], environment)
        def revalidate():
            monitor_private(launch_path)
            if not same_process(parent) or json.loads(launch_path.read_text()) != launch:
                raise RuntimeError('The GUI launch changed during native reconnection.')
        # Verification is synchronous and may run its own event loop; finish admission
        # before starting the relay loop. Existing connections remain generation-bound.
        register_gui_native(config, revalidate)
        asyncio.run(relay(config, launch, parent))
        return 0
    except KeyboardInterrupt:
        return 130
    except Exception as error:
        message(str(error), gui=True, error=True)
        return 1
    finally:
        if binding is not None:
            try:
                monitor_app_tools_unbind(directory, binding)
                ready = support()['monitor_shared_runtime'](config) / 'gui-ready.json'
                if ready.exists():
                    monitor_private(ready)
                    saved = json.loads(ready.read_text())
                    if saved.get('binding') == binding:
                        ready.unlink()
            except Exception as error:
                print('Codex Monitor: failed to remove the closed connection: ' + str(error), file=sys.stderr)


def launch_operation(function, *arguments):
    import subprocess
    try:
        return function(*arguments)
    except subprocess.TimeoutExpired as error:
        raise RuntimeError('The native manager did not confirm startup in time. '
                           'The server may have started; it was preserved. Try opening again '
                           'to verify the connection before stopping anything.') from error
    except subprocess.CalledProcessError as error:
        raise RuntimeError('Could not bring the Codex window to the front. '
                           'The application and your work were preserved.') from error
    except (OSError, ValueError, KeyError, RuntimeError):
        raise
    except Exception as error:
        # Transport-library exceptions are command-local and must use the same user-facing channel.
        raise RuntimeError('The startup connection failed (' + type(error).__name__ + '). '
                           'The server and your work were preserved; try again.') from error


def monitor_launch_app(config, path, app, codex, app_args):
    return launch_operation(_monitor_launch_app, config, path, app, codex, app_args)


def monitor_launch_cli(config, codex, cli, arguments):
    return launch_operation(_monitor_launch_cli, config, codex, cli, arguments)
