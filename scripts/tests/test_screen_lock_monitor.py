"""Active-provider selection and HTTP behavior with controlled desktop command processes."""
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request

import pytest

import monitor_screen_lock as monitor


@pytest.fixture
def desktop(tmp_path, monkeypatch):
    tools = tmp_path / 'bin'
    tools.mkdir()
    # A real process with the provider's executable name lets production inspect /proc normally.
    locker = tools / 'light-locker'
    shutil.copyfile('/usr/bin/sleep', locker)
    locker.chmod(0o755)
    process = subprocess.Popen([str(locker), '120'])
    command_log = tmp_path / 'commands.jsonl'
    monkeypatch.setenv('PATH', str(tools))
    monkeypatch.setenv('DISPLAY', ':9')
    monkeypatch.setenv('LOCKER_PID', str(process.pid))
    monkeypatch.setenv('LOCKER_SESSION', 'c9')
    monkeypatch.setenv('COMMAND_LOG', str(command_log))
    monkeypatch.setenv('LOCKER_UID', str(os.getuid()))
    monkeypatch.setenv('LOCKER_MODE', 'light')
    monkeypatch.setenv('LOCKER_ACTIVE', 'false')
    monkeypatch.setenv('LOCKER_ACTIVE_DELAY', '0')
    monkeypatch.setenv('LOCKER_LOCKED', 'no')
    monkeypatch.setenv('LOCKER_DISPLAY', ':9')
    monkeypatch.setenv('LOCKER_XOUTPUT', 'xscreensaver-command: screen non-blanked since Sun Nov 29 20:00:00 2026')
    fake = '''import json, os, sys, time
from pathlib import Path
name = Path(sys.argv[0]).name
args = sys.argv[1:]
with open(os.environ['COMMAND_LOG'], 'a') as stream:
    stream.write(json.dumps([name, *args])+'\\n')
mode = os.environ['LOCKER_MODE']
if name == 'gdbus':
    if 'org.freedesktop.DBus.GetNameOwner' in args:
        if mode == 'bus-error':
            print('Could not connect to session bus', file=sys.stderr); sys.exit(1)
        if mode == 'xscreensaver':
            print('org.freedesktop.DBus.Error.NameHasNoOwner', file=sys.stderr); sys.exit(1)
        print("(':1.51',)")
    elif 'org.freedesktop.DBus.GetConnectionUnixProcessID' in args:
        print('(uint32 '+os.environ['LOCKER_PID']+',)')
    elif 'org.freedesktop.ScreenSaver.GetActive' in args:
        time.sleep(float(os.environ['LOCKER_ACTIVE_DELAY']))
        if mode == 'light-error':
            print('Light Locker disappeared', file=sys.stderr); sys.exit(1)
        print('('+os.environ['LOCKER_ACTIVE']+',)')
    elif 'org.freedesktop.login1.Manager.GetSessionByPID' in args:
        assert '--system' in args and args[-1] == os.environ['LOCKER_PID'], args
        print("(objectpath '/org/freedesktop/login1/session/"+os.environ['LOCKER_SESSION']+"',)")
    elif 'org.freedesktop.DBus.Properties.Get' in args:
        assert '--system' in args and args[-2:] == ['org.freedesktop.login1.Session', 'Id'], args
        assert args[args.index('--object-path')+1] == '/org/freedesktop/login1/session/'+os.environ['LOCKER_SESSION'], args
        print("(<'"+os.environ['LOCKER_SESSION']+"'>,)")
    else:
        raise SystemExit('unexpected bus operation')
elif name == 'loginctl':
    if 'show-user' in args:
        print('c9')
    elif 'show-session' in args:
        print('User='+os.environ['LOCKER_UID']+'\\nType=x11\\nClass=user\\nRemote=no\\nDisplay='+os.environ['LOCKER_DISPLAY']+'\\nLockedHint='+os.environ['LOCKER_LOCKED'])
    else:
        raise SystemExit('unexpected session operation')
elif name == 'xscreensaver-command':
    assert args == ['-time'], args
    if mode == 'x-error':
        print('no screensaver running on display', file=sys.stderr); sys.exit(1)
    print(os.environ['LOCKER_XOUTPUT'])
else:
    raise SystemExit('unexpected command')
'''
    for name in ('gdbus', 'loginctl', 'xscreensaver-command'):
        path = tools / name
        path.write_text('#!' + sys.executable + '\n' + fake)
        path.chmod(0o755)
    try:
        yield tools, command_log
    finally:
        process.terminate()
        process.wait(timeout=5)


def calls(desktop):
    return [json.loads(line) for line in desktop[1].read_text().splitlines()]


@pytest.mark.parametrize('active,locked,expected', [
    ('false','no','unlocked'), ('true','no','blank'), ('true','yes','locked'), ('false','yes','locked')])
def test_light_locker_reads_matching_session_and_wins_over_installed_xscreensaver(desktop, monkeypatch, active, locked, expected):
    monkeypatch.delenv('DISPLAY')
    monkeypatch.setenv('LOCKER_ACTIVE', active)
    monkeypatch.setenv('LOCKER_LOCKED', locked)
    result = monitor.get_screen_status()
    assert result.model_dump() == {'status':expected, 'raw_output':f'light-locker: active={active}, locked={str(locked=="yes").lower()}'}
    observed = calls(desktop)
    assert not any(c[0]=='xscreensaver-command' for c in observed)
    query = next(c for c in observed if 'org.freedesktop.ScreenSaver.GetActive' in c)
    assert query[query.index('--dest')+1] == ':1.51'
    assert any('show-session' in c and 'c9' in c for c in observed)


@pytest.mark.parametrize('native,expected', [
    ('screen non-blanked since Sun Nov 29 20:00:00 2026', 'unlocked'),
    ('xscreensaver-command: screen blanked since Sun Nov 29 20:00:00 2026', 'blank'),
    ('xscreensaver-command: screen locked since Sun Nov 29 20:00:00 2026', 'locked')])
def test_running_xscreensaver_uses_native_reply(desktop, monkeypatch, native, expected):
    monkeypatch.setenv('LOCKER_MODE', 'xscreensaver')
    monkeypatch.setenv('LOCKER_XOUTPUT', native)
    result = monitor.get_screen_status()
    assert result.model_dump() == {'status':expected, 'raw_output':native.lower()}
    assert calls(desktop)[-1] == ['xscreensaver-command','-time']
    assert not any(c[0]=='loginctl' for c in calls(desktop))


def test_xscreensaver_works_without_session_bus_or_dbus_client(desktop, monkeypatch):
    monkeypatch.setenv('LOCKER_MODE', 'bus-error')
    assert monitor.get_screen_status().status == 'unlocked'
    (desktop[0]/'gdbus').unlink()
    assert monitor.get_screen_status().status == 'unlocked'


def test_unrelated_bus_provider_is_not_mistaken_for_light_locker(desktop, monkeypatch):
    monkeypatch.setenv('LOCKER_PID', str(os.getpid()))
    result = monitor.get_screen_status()
    assert result.raw_output.startswith('xscreensaver-command:')
    assert calls(desktop)[-1] == ['xscreensaver-command','-time']


@pytest.mark.parametrize('output', ['unrecognized output','screen unlocked','screen non-blanked since a\nscreen locked since b',''])
def test_unrecognized_xscreensaver_response_is_unavailable(desktop, monkeypatch, output):
    monkeypatch.setenv('LOCKER_MODE', 'xscreensaver')
    monkeypatch.setenv('LOCKER_XOUTPUT', output)
    with pytest.raises(monitor.HTTPException) as error:
        monitor.get_screen_status()
    assert error.value.status_code == 503


@pytest.mark.parametrize('field,value', [('LOCKER_SESSION','c8'), ('LOCKER_DISPLAY',''), ('LOCKER_LOCKED','unknown'),
                                       ('LOCKER_UID','65534'), ('LOCKER_ACTIVE','invalid')])
def test_light_locker_does_not_use_another_or_unproven_session(desktop, monkeypatch, field, value):
    monkeypatch.setenv(field, value)
    with pytest.raises(monitor.HTTPException) as error:
        monitor.get_screen_status()
    assert error.value.status_code == 503
    assert not any(c[0]=='xscreensaver-command' for c in calls(desktop))


def test_selected_light_locker_failure_does_not_fall_back_to_other_installed_provider(desktop, monkeypatch):
    monkeypatch.setenv('LOCKER_MODE','light-error')
    with pytest.raises(monitor.HTTPException) as error:
        monitor.get_screen_status()
    assert error.value.status_code == 503
    assert not any(c[0]=='xscreensaver-command' for c in calls(desktop))


def test_missing_optional_xscreensaver_only_affects_its_provider(desktop, monkeypatch):
    (desktop[0]/'xscreensaver-command').unlink()
    assert monitor.get_screen_status().status == 'unlocked'
    monkeypatch.setenv('LOCKER_MODE','xscreensaver')
    with pytest.raises(monitor.HTTPException) as error:
        monitor.get_screen_status()
    assert error.value.status_code == 503


def test_native_query_failure_is_not_accepted_as_an_active_provider(desktop, monkeypatch):
    monkeypatch.setenv('LOCKER_MODE','x-error')
    # Remove the bus client so only the native XScreenSaver query can establish a provider.
    (desktop[0]/'gdbus').unlink()
    with pytest.raises(monitor.HTTPException) as error:
        monitor.get_screen_status()
    assert error.value.status_code == 503


def test_query_deadline_is_bounded(desktop, monkeypatch):
    with pytest.raises(TimeoutError, match='deadline'):
        monitor.screen_query(['gdbus'], time.monotonic()-1)
    # Only this external command is slow; the production subprocess timeout must terminate it.
    path=desktop[0]/'gdbus'
    path.write_text('#!'+sys.executable+'\nimport time\ntime.sleep(10)\n');path.chmod(0o755)
    with pytest.raises(subprocess.TimeoutExpired):
        monitor.screen_query(['gdbus'], time.monotonic()+.1)


@pytest.mark.parametrize('query_delay', ['0', '0.4'])
def test_real_http_route_and_notification_isolation(desktop, monkeypatch, query_delay):
    monkeypatch.delenv('DISPLAY')
    monkeypatch.setenv('LOCKER_ACTIVE_DELAY', query_delay)
    with socket.socket() as listener:
        listener.bind(('127.0.0.1',0));listener.listen(16)
        port=listener.getsockname()[1]
        process=subprocess.Popen([sys.executable,'-m','uvicorn','monitor_screen_lock:app','--ws','none',
            '--fd',str(listener.fileno()),'--log-level','warning'],cwd=Path(monitor.__file__).parent,
            pass_fds=(listener.fileno(),))
    base='http://127.0.0.1:'+str(port)
    try:
        # The inherited listener queues this request until Uvicorn finishes startup.
        with urllib.request.urlopen(base+'/mattermost/notifications',timeout=10) as response:
            assert json.load(response)=={'state':'unknown','sources':0}
        with urllib.request.urlopen(base+'/screen-status',timeout=3) as response:
            result=json.load(response)
        assert result=={'status':'unlocked','raw_output':'light-locker: active=false, locked=false'}
        # Fail the selected provider after startup; notification reads must remain available.
        (desktop[0]/'gdbus').unlink()
        (desktop[0]/'xscreensaver-command').unlink()
        with pytest.raises(urllib.error.HTTPError) as error:
            urllib.request.urlopen(base+'/screen-status',timeout=3)
        assert error.value.code==503
        with urllib.request.urlopen(base+'/mattermost/notifications',timeout=3) as response:
            assert json.load(response)=={'state':'unknown','sources':0}
    finally:
        process.terminate()
        process.wait(timeout=10)
        assert process.returncode in (0,-15)
