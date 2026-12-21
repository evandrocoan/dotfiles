"""Real collector exports and notification delivery, with no live Docker or desktop effects."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

import local_service_alert as alerts
import observability as obs
import service_observations as services


@pytest.fixture
def scenario(tmp_path):
    clock = dict(boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip(),
                 wall=10000., mono=5000., suspend=0.)
    args = argparse.Namespace(snapshot=tmp_path/'exports/snapshots/custom-services.json',
                              state=tmp_path/'alerts/state.json', notify_command=Path('/usr/bin/notify-send'))
    requests, notices = [], []
    urls = {
        'gitlab-mcp': 'http://127.0.0.1:3002/health',
        'observability-api': 'http://127.0.0.1:3011/healthz',
        'prometheus': 'http://127.0.0.1:9095/api/v1/status/runtimeinfo',
        'grafana': 'http://127.0.0.1:3005/api/health',
    }
    responses = {'gitlab-mcp': {'status': 'healthy'}, 'observability-api': {'status': 'ok'},
                 'prometheus': {'status': 'success', 'data': {'reloadConfigSuccess': True}},
                 'grafana': {'database': 'ok'}}

    def export(failed=(), docker=True):
        def reader(scope, names):
            rows = {name: dict(Id=name, LoadState='loaded', ActiveState='active', SubState='running',
                UnitFileState='enabled', Result='success') for name in names}
            if scope == 'system' and not docker:
                rows['docker.service'].update(ActiveState='inactive', SubState='dead')
            return rows

        def fetch(url):
            requests.append(url)
            for key, expected in urls.items():
                if url == expected:
                    if key in failed:
                        raise ConnectionRefusedError('PRIVATE_DAEMON_FAILURE')
                    return responses[key]
            raise OSError('PRIVATE_OTHER_ENDPOINT')

        current = dict(boot=clock['boot'], wall=clock['wall'], mono=clock['mono'], boottime=clock['mono'])
        assert obs.collect_services(args.snapshot.parent.parent, lambda: services.build_snapshot(
            current, reader, fetch, tmp_path/'no-core-summary', tmp_path/'no-compose-env')) == 0
        return json.loads(args.snapshot.read_text())

    def sender(command, title, body, recovered=False):
        notices.append((title, body, recovered))

    def check():
        return alerts.check(args, clock=clock, sender=sender)

    return argparse.Namespace(args=args, clock=clock, export=export, check=check,
                              requests=requests, notices=notices, sender=sender)


def test_two_distinct_failures_persist_deduplicate_remind_and_recover(scenario):
    s = scenario
    document = s.export(['gitlab-mcp'])
    assert document['collection_ok'] is True
    assert 'PRIVATE_' not in json.dumps(document)
    assert s.check() == {'status': 'checked', 'sent': 0, 'open_incidents': 0}
    assert s.check()['sent'] == 0  # Re-reading one sample cannot confirm persistence.
    assert json.loads(s.args.state.read_text())['incidents']['gitlab-mcp']['count'] == 1
    s.clock['wall'] += 60
    s.export(['gitlab-mcp'])
    before = list(s.requests)
    assert s.check() == {'status': 'checked', 'sent': 1, 'open_incidents': 1}
    assert s.requests == before  # The notifier consumes the export without repeating probes.
    assert s.notices[0][0] == 'Serviços locais: atenção em GitLab MCP'
    assert 'endpoint de saúde está indisponível' in s.notices[0][1]
    assert s.check()['sent'] == 0
    s.clock['wall'] += 3600
    s.export(['gitlab-mcp'])
    assert s.check()['sent'] == 1
    s.clock['wall'] += 60
    s.export()
    assert s.check() == {'status': 'checked', 'sent': 1, 'open_incidents': 0}
    assert s.notices[-1] == ('Serviços locais: recuperação de GitLab MCP',
                            'Uma nova verificação confirmou a recuperação de GitLab MCP.', True)
    assert json.loads(s.args.state.read_text())['incidents'] == {}


def test_docker_and_whole_stack_outage_still_produce_host_notifications(scenario):
    s = scenario
    failures = list(alerts.PROBES)
    first = s.export(failures, docker=False)
    assert first['collection_ok'] is True
    assert s.check()['sent'] == 0
    s.clock['wall'] += 60
    s.export(failures, docker=False)
    assert s.check() == {'status': 'checked', 'sent': 5, 'open_incidents': 5}
    assert {title for title, _, _ in s.notices} == {
        'Serviços locais: atenção em ' + name for name in ['Docker', *alerts.PROBES.values()]}
    assert all(not recovered for _, _, recovered in s.notices)
    assert 'PRIVATE_' not in json.dumps(s.notices)


@pytest.mark.parametrize('bad', ['missing', 'stale', 'previous-boot', 'failed', 'malformed'])
def test_unknown_collection_alerts_without_fabricating_service_recovery(scenario, bad):
    s = scenario
    s.export(['gitlab-mcp']); s.check()
    s.clock['wall'] += 60
    s.export(['gitlab-mcp']); s.check()
    assert len(s.notices) == 1
    if bad == 'missing':
        s.args.snapshot.unlink()
    else:
        document = json.loads(s.args.snapshot.read_text())
        if bad == 'stale':
            document['last_success_at'] -= 181
        elif bad == 'previous-boot':
            document['boot_id'] = 'other-boot'
        elif bad == 'failed':
            document['collection_ok'] = False
        else:
            document['tables']['probes'][0]['state'] = 'invalid'
        obs.atomic_json(s.args.snapshot, document)
    s.clock['wall'] += 60
    assert s.check()['sent'] == 0
    s.clock['wall'] += 60
    assert s.check() == {'status': 'checked', 'sent': 1, 'open_incidents': 2}
    assert s.notices[-1][0] == 'Serviços locais: atenção em Coleta de serviços'
    assert all(not recovered for _, _, recovered in s.notices)
    s.clock['wall'] += 60
    s.export()
    assert s.check() == {'status': 'checked', 'sent': 2, 'open_incidents': 0}


def test_delivery_failure_remains_pending_and_cannot_change_collector_success(scenario):
    s = scenario
    s.export(['grafana']); s.check()
    s.clock['wall'] += 60
    s.export(['grafana'])
    before = s.args.snapshot.read_bytes()

    def unavailable(*args):
        raise RuntimeError('notification server unavailable')

    with pytest.raises(RuntimeError, match='desktop delivery pending'):
        alerts.check(s.args, clock=s.clock, sender=unavailable)
    assert s.args.snapshot.read_bytes() == before
    assert json.loads(before)['collection_ok'] is True
    state = json.loads(s.args.state.read_text())['incidents']['grafana']
    assert state['count'] == 2 and state['notified'] is False
    assert s.check()['sent'] == 1
    s.clock['wall'] += 60
    s.export()
    with pytest.raises(RuntimeError, match='desktop delivery pending'):
        alerts.check(s.args, clock=s.clock, sender=unavailable)
    assert json.loads(s.args.state.read_text())['incidents']['grafana']['notified'] is True
    assert s.check() == {'status': 'checked', 'sent': 1, 'open_incidents': 0}


def test_missing_probe_is_unknown_and_cannot_be_reported_as_healthy(scenario):
    s = scenario
    for _ in range(2):
        document = s.export()
        document['tables']['probes'] = [r for r in document['tables']['probes'] if r['id'] != 'grafana']
        obs.atomic_json(s.args.snapshot, document)
        result = s.check()
        s.clock['wall'] += 60
    assert result['sent'] == 1
    assert s.notices == [('Serviços locais: atenção em Grafana local',
        'Endpoint não verificado.\nObservada desde ' +
        alerts.time.strftime('%d/%m %H:%M', alerts.time.localtime(10000)) +
        '; persistiu em duas verificações. Consulte o painel ou o journal.', False)]


def test_cli_runs_with_isolation_and_no_docker_executable(scenario, tmp_path):
    s = scenario
    notice_log = tmp_path/'notices.jsonl'
    sender = tmp_path/'notify'
    sender.write_text('#!' + sys.executable + '\nimport json, sys\nfrom pathlib import Path\n'
        'with Path(' + repr(str(notice_log)) + ').open("a") as out:\n'
        '    out.write(json.dumps(sys.argv[1:])+"\\n")\n')
    sender.chmod(0o700)
    env = dict(os.environ, PATH=str(tmp_path/'no-executables'))
    command = [sys.executable, '-I', alerts.__file__, '--snapshot', str(s.args.snapshot),
               '--state', str(s.args.state), '--notify-command', str(sender)]
    for _ in range(2):
        # CLI uses the real wall clock, so keep the export recent without introducing sleeps.
        s.clock['wall'] = alerts.modules()[0]['now']()['wall']
        s.export(['gitlab-mcp'])
        result = subprocess.run(command, env=env, capture_output=True, text=True, timeout=10)
        assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout) == {'status': 'checked', 'sent': 1, 'open_incidents': 1}
    delivered = [json.loads(line) for line in notice_log.read_text().splitlines()]
    assert len(delivered) == 1
    assert delivered[0][-2] == 'Serviços locais: atenção em GitLab MCP'
    assert '--app-name=Serviços locais' in delivered[0]


def test_lock_prevents_competing_notification_delivery(scenario):
    s = scenario
    s.export(['gitlab-mcp'])
    s.args.state.parent.mkdir(mode=0o700)
    with s.args.state.with_suffix('.lock').open('w') as lock:
        s.args.state.with_suffix('.lock').chmod(0o600)
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        assert s.check() == {'status': 'busy', 'sent': 0}
    assert not s.notices and not s.args.state.exists()
