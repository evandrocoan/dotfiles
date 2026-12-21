"""Service lifecycle evidence, private-source minimization and real query API isolation."""
import fcntl
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import subprocess
import sys
import threading
import urllib.error
import urllib.parse

import pytest

import observability as obs
import service_observations as services
from test_observability import http_api, snapshot, ledger, module, queue, get


def unit():
    return dict(LoadState='loaded', ActiveState='inactive', SubState='dead', UnitFileState='static',
                Result='success', ExecMainCode='1', ExecMainStatus='0', NRestarts='0',
                ExecMainStartTimestampMonotonic='1000000', ExecMainExitTimestampMonotonic='2000000',
                ExecMainStartTimestamp='Thu 1970-01-01 00:15:01 UTC',
                ExecMainExitTimestamp='Thu 1970-01-01 00:15:02 UTC',
                InactiveEnterTimestampMonotonic='2000000')


def now():
    return {'boot': Path('/proc/sys/kernel/random/boot_id').read_text().strip(),
            'wall': 1000, 'mono': 100, 'boottime': 120}


def unavailable(url):
    raise OSError('PRIVATE_ERROR_CONTENT')


def inventory(scope, names):
    return {n: dict(unit(), Id=n) for n in names}


def document(tmp_path, timestamp=None):
    current = services.clock() if timestamp is None else timestamp
    return services.build_snapshot(current, inventory, unavailable, tmp_path / 'missing-core-summary')


def test_periodic_wait_is_not_failure_and_failed_wait_remains_failed():
    definition = services.UNITS[0]
    source = unit()
    source.update(ActiveState='activating', SubState='auto-restart', RestartUSec='10min')
    row = services.unit_row(definition, {'user': {definition[1]: source}}, now())
    assert row['state'] == 'waiting'
    assert row['last_run_success'] == 1
    assert row['next_run_ms'] == 1502000
    source.update(Result='exit-code', ExecMainStatus='1')
    row = services.unit_row(definition, {'user': {definition[1]: source}}, now())
    assert row['state'] == 'failed' and row['last_run_success'] == 0


def test_oneshot_timer_disabled_missing_and_never_run_have_distinct_evidence():
    definition = next(d for d in services.UNITS if d[1] == 'netdata-disk-alert.service')
    service = unit()
    source = {definition[1]: service, definition[4][0]: {'LoadState':'loaded', 'ActiveState':'active',
        'NextElapseUSecMonotonic':'2min', 'NextElapseUSecRealtime':'infinity'}}
    row = services.unit_row(definition, {'user':source}, now())
    assert row['state'] == 'waiting' and row['last_run_success'] == 1
    assert row['next_run_ms'] == 1020000
    service.update(ExecMainExitTimestampMonotonic='0', ExecMainStartTimestampMonotonic='0')
    row = services.unit_row(definition, {'user':source}, now())
    assert row['state'] == 'waiting' and row['last_run_success'] is None
    source.pop(definition[4][0])
    service.update(UnitFileState='disabled')
    assert services.unit_row(definition, {'user':source}, now())['state'] == 'disabled'
    service.update(LoadState='not-found')
    assert services.unit_row(definition, {'user':source}, now())['state'] == 'missing'
    assert services.unit_row(definition, {}, now())['state'] == 'unknown'


def test_timestamp_conversion_and_results_require_observed_exit():
    source = unit()
    row = services.unit_row(services.UNITS[0], {'user':{services.UNITS[0][1]:source}}, now())
    assert row['last_start_ms'] == 901000 and row['last_exit_ms'] == 902000
    assert row['duration_seconds'] == 1
    after_suspend = dict(now(), wall=now()['wall'] + 8 * 3600)
    resumed = services.unit_row(services.UNITS[0], {'user':{services.UNITS[0][1]:source}}, after_suspend)
    assert resumed['last_start_ms'] == row['last_start_ms']
    assert resumed['last_exit_ms'] == row['last_exit_ms']
    source.update(ExecMainExitTimestampMonotonic='999999999999999')
    row = services.unit_row(services.UNITS[0], {'user':{services.UNITS[0][1]:source}}, now())
    assert row['last_run_success'] is None and row['last_exit_ms'] is None
    assert services.timespan('3w 5d 2h 6min 41.065908s') == pytest.approx(2254001.065908)
    assert services.timespan('infinity') is None and services.timespan('unrecognized') is None
    assert services.realtime('Sun 2026-11-29 22:45:00 UTC') == 1795992300


def test_manager_reader_requires_complete_exact_identities_and_safe_properties(monkeypatch):
    commands = []
    def execute(args, **options):
        commands.append(args)
        return 'Id=docker.service\nLoadState=loaded\nActiveState=active\nSubState=running\n'
    monkeypatch.setattr(services, 'command_reader', lambda: execute)
    assert services.read_units('system', ['docker.service'])['docker.service']['SubState'] == 'running'
    assert not any('ExecStart' in a or 'Environment' in a for a in commands[0])
    with pytest.raises(ValueError, match='incomplete'):
        services.read_units('system', ['docker.service','other.service'])
    with pytest.raises(ValueError, match='identities'):
        services.read_units('system', ['unrelated.service'])


def test_provider_failure_is_local_and_private_diagnostics_are_not_exported(tmp_path):
    def reader(scope, names):
        if scope == 'user':
            raise RuntimeError('PRIVATE_MANAGER_ERROR')
        return inventory(scope, names)
    value = services.build_snapshot(now(), reader, unavailable, tmp_path/'missing')
    assert all(r['state']=='unknown' for r in value['tables']['units'] if r['scope']=='user')
    assert any(r['last_run_success']==1 for r in value['tables']['units'] if r['scope']=='system')
    assert 'PRIVATE_' not in json.dumps(value)
    services.validate_tables(value)


def test_public_queries_minimize_private_values_and_track_source_age(tmp_path):
    core = tmp_path/'core.json'
    core.write_text(json.dumps({'version':1,'boot_id':now()['boot'],'sample_time':110,'files':['a'*64]}))
    def fetch(url):
        if url.endswith('screen-status'):
            return {'status':'locked','raw_output':'PRIVATE_SCREEN_DETAILS'}
        if url.endswith('notifications'):
            return {'state':'mention','sources':2,'messages':'PRIVATE_NOTIFICATION'}
        if url.endswith('/health'):
            return {'status':'ok','activeSessions':3,'private':'PRIVATE_MCP_DATA'}
        return {'status':True,'alarms':{'disk_space./.disk_space_usage':{
            'chart':'disk_space./','status':'CLEAR','value':42,'last_updated':990,
            'exec':'PRIVATE_NETDATA_ARGUMENTS'}}}
    value = services.build_snapshot(now(), inventory, fetch, core)
    by_id={r['id']:r for r in value['tables']['probes']}
    assert by_id['pending-cores']['value']==1 and by_id['pending-cores']['state']=='warning'
    assert by_id['mattermost-browser']['value']==2 and by_id['screen-api']['state']=='ok'
    assert by_id['disk-root']['value']==42 and by_id['disk-home']['state']=='unknown'
    public = json.dumps(value)
    assert 'PRIVATE_' not in public and 'a'*64 not in public
    assert '"locked"' not in public and '"mention"' not in public
    derived = services.materialize(value, 1171, True)
    assert next(r for r in derived['probes'] if r['id']=='pending-cores')['state']=='unknown'
    assert next(r for r in derived['probes'] if r['id']=='disk-root')['value'] is None


@pytest.mark.parametrize('response,expected_state', [
    ({'status':'healthy','service':'mcp-server-mattermost','private':'PRIVATE_SESSION'}, 'ok'),
    ({'status':'unhealthy','service':'mcp-server-mattermost'}, 'failed'),
    ({'status':'healthy','service':'unrelated-service'}, 'failed'),
    ({}, 'failed'),
    (OSError('PRIVATE_CONNECTION_ERROR'), 'failed'),
    (ValueError('PRIVATE_INVALID_JSON'), 'failed'),
])
def test_mattermost_mcp_health_is_independent_and_excludes_private_data(tmp_path, response, expected_state):
    requested = []
    def fetch(url):
        requested.append(url)
        if url == 'http://127.0.0.1:3003/health':
            if isinstance(response, Exception):
                raise response
            return response
        if url == 'http://127.0.0.1:3002/health':
            return {'status':'healthy','activeSessions':3}
        return unavailable(url)
    value = services.build_snapshot(now(), inventory, fetch, tmp_path/'missing-core-summary')
    probes = {r['id']:r for r in value['tables']['probes']}
    assert requested.count('http://127.0.0.1:3003/health') == 1
    assert probes['mattermost-mcp']['state'] == expected_state
    assert probes['mattermost-mcp']['group_id'] == 'mcp'
    assert probes['gitlab-mcp']['state'] == 'ok'
    assert probes['mcp-sessions']['value'] == 3
    assert 'PRIVATE_' not in json.dumps(value)
    services.validate_tables(value)


@pytest.mark.parametrize('bad', [None, 'observability-api', 'prometheus', 'grafana'])
def test_monitoring_probes_validate_readiness_independently_and_honor_ports(tmp_path, bad):
    settings = tmp_path/'compose.env'
    settings.write_text("OBSERVABILITY_API_PORT='13011'\nOBSERVABILITY_PROMETHEUS_PORT=19095 # local\n"
                        'OBSERVABILITY_GRAFANA_PORT="13005"\n')
    responses = {
        'http://127.0.0.1:13011/healthz': ('observability-api', {'status': 'ok'}),
        'http://127.0.0.1:19095/api/v1/status/runtimeinfo':
            ('prometheus', {'status': 'success', 'data': {'reloadConfigSuccess': True}}),
        'http://127.0.0.1:13005/api/health': ('grafana', {'database': 'ok'}),
    }
    requested = []
    def fetch(url):
        requested.append(url)
        key, value = responses[url]
        return {'private': 'PRIVATE_RESPONSE'} if key == bad else value
    rows = services.monitoring_probes(fetch, settings)
    assert requested == list(responses)
    assert {r['id']: r['state'] for r in rows} == {
        key: ('failed' if key == bad else 'ok') for key in ['observability-api', 'prometheus', 'grafana']}
    assert 'PRIVATE_' not in json.dumps(rows)


@pytest.mark.parametrize('port', ['0', '65536', '${OTHER_PORT}', '3005 extra'])
def test_unverified_monitoring_port_is_unknown_without_querying_wrong_endpoint(tmp_path, port):
    settings = tmp_path/'compose.env'
    settings.write_text('OBSERVABILITY_GRAFANA_PORT=' + port + '\n')
    requested = []
    rows = services.monitoring_probes(lambda url: requested.append(url), settings)
    assert not requested
    assert {row['id']: row['state'] for row in rows} == {
        'observability-api': 'unknown', 'prometheus': 'unknown', 'grafana': 'unknown'}


def test_added_system_services_reach_api_metrics_and_dashboard_choices(http_api, tmp_path):
    base, directory, _ = http_api
    changes = {
        'cron.service': {'ActiveState':'active','SubState':'running','UnitFileState':'enabled'},
        'NetworkManager.service': {'ActiveState':'failed','SubState':'failed',
                                  'Result':'exit-code','ExecMainStatus':'1'},
        'avahi-daemon.service': {'ActiveState':'active','SubState':'running'},
        'upower.service': {'UnitFileState':'disabled'},
        'systemd-logind.service': {'LoadState':'not-found'},
        'sysstat.service': {'ActiveState':'active','SubState':'exited'},
    }
    def reader(scope, names):
        rows = inventory(scope, names)
        if scope == 'system':
            assert changes.keys() <= rows.keys()
            assert 'avahi-daemon.socket' in rows
            for name, values in changes.items():
                rows[name].update(values)
            rows['avahi-daemon.socket'].update(ActiveState='active')
        return rows
    value = services.build_snapshot(services.clock(), reader, unavailable, tmp_path/'missing-core-summary')
    obs.atomic_json(directory/'custom-services.json', value)
    rows = json.loads(get(base, '/api/v1/services/custom-services/tables/units'))
    observed = {r['unit']:(r['group_id'],r['state']) for r in rows if r['unit'] in changes}
    assert observed == {
        'cron.service': ('maintenance','running'),
        'NetworkManager.service': ('network','failed'),
        'avahi-daemon.service': ('network','running'),
        'upower.service': ('session','disabled'),
        'systemd-logind.service': ('session','missing'),
        'sysstat.service': ('recorders','completed'),
    }
    network = json.loads(get(base, '/api/v1/services/custom-services/tables/units?group=network'))
    assert {r['unit'] for r in network} == {'NetworkManager.service','avahi-daemon.service'}
    assert next(r for r in network if r['unit']=='avahi-daemon.service')['schedule'] == 'Ativo'
    probes = json.loads(get(base, '/api/v1/services/custom-services/tables/probes?group=mcp'))
    assert {r['id']:r['state'] for r in probes} == {'gitlab-mcp':'failed','mattermost-mcp':'failed'}
    metrics = get(base, '/metrics')
    assert 'local_custom_unit_state{group_id="network",scope="system",state="failed",unit="NetworkManager.service"} 1.0' in metrics
    assert 'local_custom_probe_state{group_id="mcp",probe="mattermost-mcp",state="failed"} 1.0' in metrics
    groups = json.loads(get(base, '/api/v1/services/custom-services/tables/groups'))
    dashboard = json.loads((Path(obs.__file__).parent/'local-observability/dashboards/service-detail.json').read_text())
    chooser = next(v for v in dashboard['templating']['list'] if v['name']=='group')
    choices = ['Todos', *[r['group'] for r in groups]]
    assert chooser['query'].split(',') == choices
    assert [o['value'] for o in chooser['options']] == choices
    assert [o['text'] for o in chooser['options']] == choices


@pytest.mark.parametrize('changes',[{'boot_id':'old-boot'},{'sample_time':121},{'sample_time':0},{'files':['private-name']}])
def test_unproven_core_summary_never_becomes_zero(tmp_path, changes):
    value={'version':1,'boot_id':now()['boot'],'sample_time':110,'files':[]}
    value.update(changes)
    current=now(); current['boottime']=300 if changes=={'sample_time':0} else 120
    core=tmp_path/'cores.json';core.write_text(json.dumps(value))
    row=next(r for r in services.public_probes(current, unavailable, core) if r['id']=='pending-cores')
    assert row['state']=='unknown' and row['value'] is None


def test_http_transport_refuses_redirect_and_bounds_response(monkeypatch, tmp_path):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass
        def do_GET(self):
            if self.path=='/redirect':
                self.send_response(302); self.send_header('Location','/ok'); self.end_headers()
            elif self.path=='/truncated':
                self.send_response(200); self.send_header('Transfer-Encoding','chunked'); self.end_headers()
                self.wfile.write(b'10\r\n{}'); self.close_connection = True
            else:
                self.send_response(200); self.end_headers()
                self.wfile.write(b'{}' if self.path=='/ok' else b' '* (2*1024*1024+1))
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    thread=threading.Thread(target=server.serve_forever,daemon=True); thread.start()
    base='http://127.0.0.1:'+str(server.server_port)
    monkeypatch.setenv('http_proxy','http://127.0.0.1:1')
    try:
        assert services.http_json(base+'/ok')=={}
        with pytest.raises(urllib.error.HTTPError): services.http_json(base+'/redirect')
        with pytest.raises(ValueError,match='oversize'): services.http_json(base+'/large')
        with pytest.raises(ValueError,match='invalid local HTTP'): services.http_json(base+'/truncated')
        # The same transport failure stays inside the affected probe; core evidence still runs.
        def fetch(url):
            return services.http_json(base+'/truncated')
        rows = services.public_probes(now(), fetch, tmp_path/'missing-core-summary')
        assert next(r for r in rows if r['id']=='screen-api')['state']=='failed'
        assert next(r for r in rows if r['id']=='pending-cores')['state']=='unknown'
    finally:
        server.shutdown(); server.server_close(); thread.join(timeout=3)


def test_real_api_group_filter_staleness_boot_and_codex_isolation(http_api,tmp_path):
    base,directory,_=http_api
    value=document(tmp_path)
    path=directory/'custom-services.json';obs.atomic_json(path,value)
    rows=json.loads(get(base,'/api/v1/services/custom-services/tables/units?group=clock'))
    assert len(rows)==3 and all(r['group_id']=='clock' for r in rows)
    human=urllib.parse.quote(services.GROUPS['clock'])
    assert json.loads(get(base,'/api/v1/services/custom-services/tables/units?group='+human))==rows
    assert json.loads(get(base,'/api/v1/services/custom-services/tables/summary'))[0]['data_fresh']==1
    assert 'local_custom_unit_last_run_success' in get(base,'/metrics')
    value['last_success_at']-=181;obs.atomic_json(path,value)
    rows=json.loads(get(base,'/api/v1/services/custom-services/tables/units'))
    assert all(r['state']=='unknown' for r in rows)
    assert all(r['last_run_success'] is None and r['next_run_ms'] is None and r['restart_count'] is None
               and r['last_start_ms'] is None and r['last_exit_ms'] is None
               and r['result']=='Não verificado' and r['enabled']=='Não verificado'
               and r['schedule']=='Não verificado' for r in rows)
    assert 'local_custom_unit_last_run_success' not in get(base,'/metrics')
    assert json.loads(get(base,'/api/v1/services/codex-monitor/tables/summary'))[0]['completed_reviews']==1
    value=document(tmp_path);value['boot_id']='previous-boot';obs.atomic_json(path,value)
    assert json.loads(get(base,'/api/v1/services/custom-services/status'))[0]['fresh'] is False
    rows=json.loads(get(base,'/api/v1/services/custom-services/tables/units'))
    assert all(r['last_run_success'] is None and r['result']=='Não verificado' for r in rows)


@pytest.mark.parametrize('table,field',[('units','last_run_success'),('units','status'),('probes','value_unit'),('sources','scope')])
def test_corrupt_custom_snapshot_is_quarantined_without_breaking_codex(http_api,tmp_path,table,field):
    base,directory,_=http_api
    value=document(tmp_path)
    value['tables'][table][0][field]={'invalid':'PRIVATE_MARKER'}
    obs.atomic_json(directory/'custom-services.json',value)
    with pytest.raises(urllib.error.HTTPError) as error:
        get(base,'/api/v1/services/custom-services/status')
    assert error.value.code==503
    text=get(base,'/metrics')
    assert 'local_service_collection_success{service="custom-services"} 0.0' in text
    assert 'codex_monitor_reviews_completed_total{' in text and 'PRIVATE_MARKER' not in text


def test_independent_collector_preserves_last_success_and_respects_own_lock(tmp_path):
    value=document(tmp_path)
    assert obs.collect_services(tmp_path, lambda:value)==0
    path=tmp_path/'snapshots/custom-services.json'
    with (tmp_path/'services-collect.lock').open('a+') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        assert obs.collect_services(tmp_path,lambda:1/0)==0
    def failure(): raise OSError('PRIVATE_EXCEPTION')
    assert obs.collect_services(tmp_path,failure)==1
    failed=obs.load_json(path)
    assert failed['last_success_at']==value['last_success_at'] and failed['collection_ok'] is False
    assert 'PRIVATE_EXCEPTION' not in json.dumps(failed)
    assert failed['tables']==value['tables']


@pytest.mark.parametrize('manager_error', [False, True])
def test_stop_works_on_previous_installation_without_hiding_manager_errors(tmp_path, manager_error):
    commands = tmp_path/'commands.jsonl'
    executables = tmp_path/'bin'; executables.mkdir()
    fake = '''import json, os, sys
from pathlib import Path
with open(os.environ['SERVICE_TEST_LOG'], 'a') as stream:
    stream.write(json.dumps([Path(sys.argv[0]).name, *sys.argv[1:]])+'\\n')
if Path(sys.argv[0]).name == 'systemctl' and 'show' in sys.argv:
    if os.environ['SERVICE_TEST_ERROR'] == '1':
        print('manager unavailable', file=sys.stderr)
        sys.exit(1)
    missing = any(arg.startswith('local-service-observations.') for arg in sys.argv)
    print('not-found' if missing else 'loaded')
    sys.exit(4 if missing else 0)
'''
    for name in ('systemctl','docker'):
        path=executables/name
        path.write_text('#!'+sys.executable+'\n'+fake);path.chmod(0o755)
    environment=dict(os.environ, PATH=str(executables)+os.pathsep+os.environ['PATH'],
                     SERVICE_TEST_LOG=str(commands),SERVICE_TEST_ERROR=str(int(manager_error)))
    result=subprocess.run([sys.executable,str(Path(obs.__file__).with_name('start_local_observability.py')),'stop'],
                          env=environment,capture_output=True,text=True,timeout=15)
    calls=[json.loads(line) for line in commands.read_text().splitlines()]
    if manager_error:
        assert result.returncode!=0 and 'manager unavailable' in result.stderr
        assert not any(c[0]=='docker' for c in calls)
    else:
        assert result.returncode==0, result.stderr
        assert ['systemctl','--user','stop','local-observability-collect.service'] in calls
        assert any(c[0]=='docker' and c[-1]=='stop' for c in calls)
        mutations=[c for c in calls if c[0]=='systemctl' and 'show' not in c]
        assert not any('local-service-observations' in arg for c in mutations for arg in c)
