"""Real queue normalization, durable deduplication and the live HTTP read-only boundary."""
import copy
import fcntl
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request

import pytest

import observability as obs
import start_local_observability as launcher
from test_codex_gitlab_queue import module, queue, enqueue, flow, CLI


@pytest.fixture
def ledger(tmp_path):
    database = obs.open_ledger(tmp_path / "ledger.sqlite3")
    yield database
    database.close()


def status(module, queue):
    queue.config.update(project_id=11, project_path="team/repo", generation_status="current",
                        cwd=str(queue.path.parent), claude_home=str(queue.path.parent / "claude"),
                        claude_bin="claude")
    return module["mq_status"](queue.config)


def finish_stage(queue, job, reviewer, *, outcome="complete", error=None):
    stage = queue.stage_start(job, reviewer, "bounded review", session="session-" + reviewer)
    queue.stage_end(job, stage["id"], result=None if error else {"outcome": outcome, "head": job["head"]},
                    error={"message": error} if error else None, terminal=True)
    return stage["id"]


def test_count_actual_complete_stages_not_questions_or_coalesced_jobs(module, queue, ledger):
    enqueue(queue)
    job = queue.reserve({11})
    finish_stage(queue, job, "claude", outcome="question")
    finish_stage(queue, job, "codex")
    queue.finish(queue.job(job["id"]), "reviewed")
    other = enqueue(queue, marker="coalesced")
    other = queue.reserve({11})
    queue.finish(other, "coalesced; not reviewed")
    document = obs.normalize(status(module, queue), {}, "missing health", "https://gitlab.example.test", ledger, 1000)
    summary = document["tables"]["summary"][0]
    assert summary["completed_reviews"] == 1
    assert summary["reviewed_rounds"] == 1
    assert document["tables"]["reviews"] == [
        {"origin": "https://gitlab.example.test", "repository_id": 11, "project": "team/repo",
         "mr": 82, "reviewer": "codex", "completed": 1, "failed_attempts": 0}]
    assert document["tables"]["health"] == [
        {"check": "health-source", "status": "unknown",
         "message": "Falha reportada. Consulte o registro privado ou a conversa original."}]


def test_ledger_survives_repeated_scrapes_rotation_and_generation_change(module, queue, ledger):
    enqueue(queue)
    job = queue.reserve({11})
    finish_stage(queue, job, "claude")
    first = status(module, queue)
    args = ({}, None, "https://gitlab.example.test", ledger, 1000)
    obs.normalize(first, *args)
    duplicate = copy.deepcopy(first)
    duplicate["jobs"][0]["rounds"] = [{"reason": "archived", "stages": duplicate["jobs"][0]["stages"]}]
    assert obs.normalize(duplicate, *args)["tables"]["summary"][0]["completed_reviews"] == 1
    empty = dict(first, jobs=[], queue_file="/new-generation.sqlite3")
    assert obs.normalize(empty, *args)["tables"]["summary"][0]["completed_reviews"] == 1
    # A truly distinct native stage in the new generation adds one observation.
    following = copy.deepcopy(first)
    following["queue_file"] = empty["queue_file"]
    following["jobs"][0]["stages"][0]["id"] = "new-stage"
    assert obs.normalize(following, *args)["tables"]["summary"][0]["completed_reviews"] == 2


def test_real_selective_retry_preserves_success_and_counts_each_completed_stage_once(module, queue, ledger, monkeypatch):
    clock = [1000]
    monkeypatch.setitem(queue.stage_start.__globals__, 'mq_stamp', lambda: clock[0])
    queue.config['interval_minutes'] = 1
    enqueue(queue)
    job = queue.reserve({11})
    finish_stage(queue, job, "claude", error="provider unavailable")
    finish_stage(queue, job, "codex")
    first = status(module, queue)
    args = ({}, None, "https://gitlab.example.test", ledger, 1000)
    assert obs.normalize(first, *args)["tables"]["summary"][0]["failed_jobs"] == 1
    assert queue.requeue_failed(queue.job(job['id'])) is True
    clock[0] += 61
    retry = queue.reserve({11})
    assert queue.next_reviewer(retry) == 'claude'
    finish_stage(queue, retry, 'claude')
    recovered = obs.normalize(status(module, queue), *args)
    assert recovered["tables"]["summary"][0]["failed_jobs"] == 0
    assert [(r['reviewer'], r['completed'], r['failed_attempts']) for r in recovered['tables']['reviews']] == [
        ('claude', 1, 1), ('codex', 1, 0)]


def test_collector_failure_preserves_rows_and_marks_unknown(tmp_path, monkeypatch):
    state = tmp_path / "state"
    target = state / "snapshots/codex-monitor.json"
    before = {"version": 1, "service": obs.SERVICE, "title": "Codex Monitor", "last_success_at": 123,
        "collected_at": 123, "stale_after_seconds": 180, "collection_ok": True, "collection_error": "",
        "tables": {"jobs": [{"mr": 82}]}}
    obs.atomic_json(target, before)
    # An unavailable external monitor source must not fabricate empty successful results.
    assert obs.collect(state, cli=tmp_path / "PRIVATE_NATIVE_MARKER") == 1
    after = obs.load_json(target)
    assert after["tables"] == before["tables"]
    assert after["last_success_at"] == 123
    assert after["collection_ok"] is False
    assert "FileNotFoundError" in after["collection_error"]
    assert 'PRIVATE_NATIVE_MARKER' not in json.dumps(after)
    assert obs.metrics(after, time.time()).startswith('local_service_collection_success{service="codex-monitor"} 0.0\n')


def test_authoritative_reader_is_observational_and_rejects_other_generation_health(flow):
    f = flow
    enqueue(f.q)
    f.m['mq_health_begin'](f.config, f.q)
    f.m['mq_health_publish'](f.config, f.q, 'finished')
    jobs_before = f.q.jobs()
    config_before = f.config_path.read_bytes()
    status, health, error, origin = obs.read_monitor(CLI, f.config_path)
    assert status['initialized'] is True
    assert len(status['jobs']) == 1
    assert health['phase'] == 'finished'
    assert error is None
    assert origin == 'https://gitlab.example.test'
    assert f.q.jobs() == jobs_before
    assert f.config_path.read_bytes() == config_before
    assert not f.launched and not f.sends
    path = Path(f.config['queue_file']).with_name('health.json')
    obs.atomic_json(path, dict(health, queue_id='a different generation'))
    path.chmod(0o600)
    status, health, error, origin = obs.read_monitor(CLI, f.config_path)
    assert health == {}
    assert error == 'health belongs to another monitor generation'
    assert f.q.jobs() == jobs_before


@pytest.fixture
def snapshot(module, queue, ledger, tmp_path):
    enqueue(queue)
    job = queue.reserve({11})
    finish_stage(queue, job, "claude")
    health = {"wall_time": time.time(), "interval_seconds": 900, "checks": {}}
    document = obs.normalize(status(module, queue), health, None, "https://gitlab.example.test", ledger, time.time())
    directory = tmp_path / "snapshots"
    obs.atomic_json(directory / "codex-monitor.json", document)
    return directory, document


@pytest.fixture
def http_api(snapshot):
    directory, document = snapshot
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen(16)
        port = listener.getsockname()[1]
        environment = dict(os.environ, OBSERVABILITY_SNAPSHOTS=str(directory))
        process = subprocess.Popen([sys.executable, "-m", "uvicorn", "observability:create_app", "--factory",
            "--ws", "none", "--fd", str(listener.fileno()), "--log-level", "warning"], env=environment,
            cwd=Path(obs.__file__).parent, pass_fds=(listener.fileno(),), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    base = "http://127.0.0.1:" + str(port)
    try:
        deadline = time.monotonic() + 10
        while True:
            try:
                with urllib.request.urlopen(base + "/healthz", timeout=0.2):
                    break
            except (OSError, urllib.error.URLError):
                if process.poll() is not None or time.monotonic() >= deadline:
                    raise RuntimeError("HTTP application did not start")
        yield base, directory, document
    finally:
        process.terminate()
        stdout, stderr = process.communicate(timeout=10)
        assert process.returncode in (0, -15), (stdout, stderr)


def get(base, path):
    with urllib.request.urlopen(base + path, timeout=3) as response:
        return response.read().decode()


def test_real_http_filters_metrics_and_denies_mutation(http_api):
    base, directory, document = http_api
    rows = json.loads(get(base, "/api/v1/services/codex-monitor/tables/reviews?project=team&reviewer=claude"))
    assert rows == [{"origin": "https://gitlab.example.test", "repository_id": 11, "project": "team/repo",
        "mr": 82, "reviewer": "claude", "completed": 1, "failed_attempts": 0}]
    assert json.loads(get(base, "/api/v1/services/codex-monitor/tables/reviews?reviewer=codex")) == []
    assert 'codex_monitor_reviews_completed_total{mr="82",origin="https://gitlab.example.test",repository_id="11",reviewer="claude"} 1.0' in get(base, "/metrics")
    with pytest.raises(urllib.error.HTTPError) as denied:
        urllib.request.urlopen(urllib.request.Request(base + "/api/v1/services/codex-monitor/tables/jobs", data=b"{}", method="POST"))
    assert denied.value.code == 405
    assert obs.load_json(directory / "codex-monitor.json") == document


def test_stale_or_failed_source_does_not_keep_exporting_business_metrics(http_api):
    base, directory, document = http_api
    document["last_success_at"] = time.time() - 181
    obs.atomic_json(directory / "codex-monitor.json", document)
    output = get(base, "/metrics")
    assert 'local_service_collection_success{service="codex-monitor"} 0.0' in output
    assert not any(line.startswith("codex_monitor_reviews_completed_total{") for line in output.splitlines())
    summary = json.loads(get(base, "/api/v1/services/codex-monitor/tables/summary"))[0]
    assert summary["data_fresh"] == 0
    # Last known rows remain available with an explicit stale status, never a fake zero.
    assert summary["completed_reviews"] == 1


def test_api_rejects_symlink_and_malformed_snapshots(http_api, tmp_path):
    base, directory, document = http_api
    external = tmp_path / "private.json"
    obs.atomic_json(external, dict(document, service="private"))
    (directory / "private.json").symlink_to(external)
    with pytest.raises(urllib.error.HTTPError) as denied:
        get(base, "/api/v1/services/private/status")
    assert denied.value.code == 503
    (directory / "broken.json").write_text("{}")
    with pytest.raises(urllib.error.HTTPError) as invalid:
        get(base, "/api/v1/services/broken/status")
    assert invalid.value.code == 503
    assert 'local_service_collection_success{service="broken"} 0.0' in get(base, "/metrics")


def test_additional_service_uses_same_read_only_envelope(http_api):
    base, directory, document = http_api
    another = dict(document, service="other-checker", title="Another service", tables={"checks": [{"ok": True}]})
    obs.atomic_json(directory / "other-checker.json", another)
    assert json.loads(get(base, "/api/v1/services/other-checker/tables/checks")) == [{"ok": True}]
    assert [s["service"] for s in json.loads(get(base, "/api/v1/services"))] == ["codex-monitor", "other-checker"]


def test_private_native_final_is_never_exported_in_job_stage_or_health(module, queue, ledger):
    enqueue(queue)
    job = queue.reserve({11})
    text = 'Estado da revisão: não concluída\nPRIVATE_NATIVE_MARKER secret-token=private-fixture'
    result, error = module['mq_direct_result'](job, {}, {'text': text, 'anchor': 'native-final'})
    assert result is None
    assert error == {'message': text}  # Prove the real upstream boundary contains the private text.
    stage = queue.stage_start(job, 'claude', 'bounded request')
    queue.stage_end(job, stage['id'], error=error, terminal=True)
    job = queue.job(job['id'])
    job['last_error'] = error
    queue.save(job)
    health = {'checks': {'reviewer:fixture': {'status': 'failed', 'message': text,
        'kind': 'PRIVATE_NATIVE_MARKER', 'failures': 1, 'threshold': 1, 'last_seen': 1000}}}
    document = obs.normalize(status(module, queue), health, text, 'https://gitlab.example.test', ledger, 1000)
    exported = json.dumps(document)
    assert 'PRIVATE_NATIVE_MARKER' not in exported
    assert 'secret-token' not in exported
    assert document['tables']['stages'][0]['error'] == 'Falha reportada. Consulte o registro privado ou a conversa original.'
    assert document['tables']['jobs'][0]['failed'] is True


def test_question_continuation_counts_only_the_effective_completed_review(module, queue, ledger):
    enqueue(queue)
    job = queue.reserve({11})
    finish_stage(queue, job, 'claude', outcome='question')
    args = ({}, None, 'https://gitlab.example.test', ledger, 1000)
    assert obs.normalize(status(module, queue), *args)['tables']['summary'][0]['completed_reviews'] == 0
    saved = queue.job(job['id'])
    result, error = module['mq_direct_result'](saved, saved['stages'][0], {
        'text': 'Estado da revisão: concluída\nCommit revisado: ' + saved['head'], 'anchor': 'answer-final'})
    assert error is None
    saved['stages'][0]['continuations'] = [{'outcome': {'state': 'succeeded', 'result': result, 'error': None}}]
    queue.save(saved)
    assert obs.normalize(status(module, queue), *args)['tables']['summary'][0]['completed_reviews'] == 1
    assert obs.normalize(status(module, queue), *args)['tables']['summary'][0]['completed_reviews'] == 1


def test_project_rename_and_reused_path_keep_authenticated_repository_identity(module, queue, ledger):
    enqueue(queue)
    job = queue.reserve({11})
    finish_stage(queue, job, 'claude')
    first = status(module, queue)
    obs.normalize(first, {}, None, 'https://gitlab.example.test', ledger, 1000)
    queue.config['projects'] = [{'id': 11, 'path': 'moved/repo'}, {'id': 22, 'path': 'team/repo'}]
    renamed = obs.normalize(status(module, queue), {}, None, 'https://gitlab.example.test', ledger, 1001)
    assert [(r['repository_id'], r['project'], r['completed']) for r in renamed['tables']['reviews']] == [(11, 'moved/repo', 1)]
    queue.finish(queue.job(job['id']), 'context changed; completed publications preserved')
    enqueue(queue, repository=22)
    job = queue.reserve({11, 22})
    finish_stage(queue, job, 'claude')
    document = obs.normalize(status(module, queue), {}, None, 'https://gitlab.example.test', ledger, 1002)
    assert [(r['repository_id'], r['project'], r['completed']) for r in document['tables']['reviews']] == [
        (11, 'moved/repo', 1), (22, 'team/repo', 1)]
    another_origin = copy.deepcopy(first)
    another_origin['queue_file'] = '/separate-native-generation.sqlite3'
    document = obs.normalize(another_origin, {}, None, 'https://another.example.test', ledger, 1003)
    assert len(document['tables']['reviews']) == 3
    assert {(r['origin'], r['repository_id']) for r in document['tables']['reviews']} == {
        ('https://gitlab.example.test', 11), ('https://gitlab.example.test', 22), ('https://another.example.test', 11)}


@pytest.mark.parametrize('inventory_interval', [60, 3600])
def test_health_uses_current_boot_monotonic_time_and_independent_cycle_cadence(flow, ledger, inventory_interval):
    f = flow
    f.m['mq_health_begin'](f.config, f.q)
    f.m['mq_health_publish'](f.config, f.q, 'finished')
    path = Path(f.config['queue_file']).with_name('health.json')
    health = json.loads(path.read_text())
    health.update(boot_id='current-boot', sampled=1000, wall_time=10, interval_seconds=inventory_interval)
    path.write_text(json.dumps(health))
    loaded = obs.read_health(path, health['queue_id'], {'boot': 'current-boot', 'mono': 3000})
    assert loaded['_cycle_age_seconds'] == 2000
    # Inventory cadence and wall-clock changes cannot change the expected 15-minute cycle.
    document = obs.normalize(f.m['mq_status'](f.config), loaded, None, f.config['gitlab_url'], ledger, 9000000)
    assert document['tables']['summary'][0]['monitor_interval_seconds'] == 900
    assert document['tables']['summary'][0]['monitor_cycle_age_at_collection'] == 2000
    with pytest.raises(ValueError, match='another boot'):
        obs.read_health(path, health['queue_id'], {'boot': 'new-boot', 'mono': 3000})
    with pytest.raises(ValueError, match='future'):
        obs.read_health(path, health['queue_id'], {'boot': 'current-boot', 'mono': 900})


@pytest.mark.parametrize('table,field', [('summary', 'pending'), ('summary', 'monitor_interval_seconds'),
                                        ('reviews', 'completed')])
def test_bad_codex_domain_schema_is_isolated_from_other_services(http_api, table, field):
    base, directory, document = http_api
    other = dict(document, service='other-checker', title='Another checker', tables={'checks': [{'ok': True}]})
    obs.atomic_json(directory / 'other-checker.json', other)
    del document['tables'][table][0][field]
    obs.atomic_json(directory / 'codex-monitor.json', document)
    output = get(base, '/metrics')
    assert 'local_service_collection_success{service="codex-monitor"} 0.0' in output
    assert 'local_service_collection_success{service="other-checker"} 1.0' in output
    assert json.loads(get(base, '/api/v1/services/other-checker/tables/checks')) == [{'ok': True}]
    with pytest.raises(urllib.error.HTTPError) as invalid:
        get(base, '/api/v1/services/codex-monitor/status')
    assert invalid.value.code == 503


def test_secret_directory_is_hardened_before_creation_and_existing_password_is_preserved(tmp_path):
    config, state = tmp_path / 'config', tmp_path / 'state'
    config.mkdir(mode=0o755)
    launcher.prepare_settings(config, state)
    assert config.stat().st_mode & 0o777 == 0o700
    assert state.stat().st_mode & 0o777 == 0o700
    password = (config / 'grafana-admin-password').read_bytes()
    assert len(password) > 32
    config.chmod(0o755)
    launcher.prepare_settings(config, state)
    assert config.stat().st_mode & 0o777 == 0o700
    assert (config / 'grafana-admin-password').read_bytes() == password


def test_settings_reject_symlink_without_touching_its_target(tmp_path):
    real = tmp_path / 'real'
    real.mkdir(mode=0o755)
    link = tmp_path / 'link'
    link.symlink_to(real, target_is_directory=True)
    with pytest.raises(RuntimeError, match='symlink'):
        launcher.prepare_settings(link, tmp_path / 'state')
    assert list(real.iterdir()) == []
    assert real.stat().st_mode & 0o777 == 0o755


def test_snapshot_symlink_cannot_publish_or_change_another_private_directory(tmp_path):
    state = tmp_path / 'state'
    state.mkdir()
    private = tmp_path / 'private'
    private.mkdir(mode=0o700)
    (private / 'private.txt').write_text('PRIVATE_NATIVE_MARKER')
    (state / 'snapshots').symlink_to(private, target_is_directory=True)
    with pytest.raises(RuntimeError, match='symlinks'):
        launcher.prepare_settings(tmp_path / 'config', state)
    with pytest.raises(RuntimeError, match='symlinks'):
        obs.collect(state)
    assert private.stat().st_mode & 0o777 == 0o700
    assert sorted(p.name for p in private.iterdir()) == ['private.txt']


def test_removed_repository_history_never_disappears_from_totals(module, queue, ledger):
    enqueue(queue)
    job = queue.reserve({11})
    finish_stage(queue, job, 'claude')
    value = status(module, queue)
    value['projects'] = [{'id': 22, 'path': 'other/repo'}]  # No current path for historical repo 11.
    document = obs.normalize(value, {}, None, 'https://gitlab.example.test', ledger, 1000)
    assert document['tables']['reviews'][0]['completed'] == 1
    assert document['tables']['reviews'][0]['repository_id'] == 11
    assert document['tables']['reviews'][0]['project'] == '11'
    assert document['tables']['jobs'][0]['url'] == ''


def test_repeated_collection_errors_do_not_reset_age_of_preserved_cycle(http_api):
    base, directory, document = http_api
    document.update(collection_ok=False, collection_error='Source unavailable',
                    last_success_at=time.time() - 7200, collected_at=time.time())
    document['tables']['summary'][0]['monitor_cycle_age_at_collection'] = 0
    obs.atomic_json(directory / 'codex-monitor.json', document)
    summary = json.loads(get(base, '/api/v1/services/codex-monitor/tables/summary'))[0]
    assert summary['monitor_cycle_age_seconds'] >= 7200
    assert summary['monitor_cycle_stale'] == 1
    document['collected_at'] = time.time()
    obs.atomic_json(directory / 'codex-monitor.json', document)
    following = json.loads(get(base, '/api/v1/services/codex-monitor/tables/summary'))[0]
    assert following['monitor_cycle_age_seconds'] >= 7200
    assert following['monitor_cycle_stale'] == 1


def test_competing_collector_keeps_existing_snapshot_and_does_not_create_ledger(tmp_path):
    state = tmp_path / 'state'
    target = state / 'snapshots/codex-monitor.json'
    obs.atomic_json(target, {'private-test': 'unchanged'})
    before = target.read_bytes()
    with (state / 'collect.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        assert obs.collect(state, cli=tmp_path / 'missing') == 0
    assert target.read_bytes() == before
    assert not (state / 'observations.sqlite3').exists()
