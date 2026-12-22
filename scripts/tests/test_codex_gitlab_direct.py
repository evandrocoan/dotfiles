"""Direct publication uses native tools; queue/results retain their actual identities."""
import copy
import json
import sqlite3
from pathlib import Path

import pytest
from test_codex_gitlab_queue import CLI, module, flow, domain, human_turn, assessment


REVIEW_SKILL = CLI.resolve().parents[2] / '.claude/skills/gitlab-mr-review/SKILL.md'


@pytest.mark.parametrize('reviewer',['claude','codex'])
def test_dispatch_preserves_all_contributing_discussion_changes(flow,reviewer):
    f=flow
    before=[{'id':1,'discussion':'existing','revision':'old','resolved':False}]
    after=[{'id':1,'discussion':'existing','revision':'new','resolved':True},
           {'id':2,'discussion':'new','revision':'added','resolved':False}]
    first=f.q.enqueue(11,82,source_key='head-and-discussion',kind='code',head='a'*40,
        source={'origin':'automatic','head':'a'*40,'note_delta':{'before':before,'after':after}},
        context=copy.deepcopy(f.context),reviewers=[reviewer])
    f.q.enqueue(11,82,source_key='later-discussion',kind='discussion',head='a'*40,
        source={'origin':'automatic','note_delta':{'before':after,'after':after[:1]}},
        context=copy.deepcopy(f.context),reviewers=[reviewer])
    f.step()
    stage=f.q.job(first['id'])['stages'][0]
    if reviewer=='claude':
        delivered=f.m['mq_claude_records'](f.config,stage['session'])[0]['message']['content']
    else:
        delivered=f.items[stage['turn_id']][0]['content'][0]['text']
    assert delivered==stage['input']
    assert 'Observed discussion changes:' in delivered
    assert '"edited": [{"discussion": "existing", "note": 1}]' in delivered
    assert '"resolution_changed": [{"discussion": "existing", "note": 1}]' in delivered
    assert '"removed": [{"discussion": "new", "note": 2}]' in delivered
    assert delivered.count('Contributing event:')==2


@pytest.mark.parametrize('reviewer',['claude','codex'])
def test_dispatch_explicitly_reports_unknown_discussion_delta(flow,reviewer):
    job=automatic(flow,reviewers=[reviewer]);flow.step()
    stage=flow.q.job(job['id'])['stages'][0]
    assert 'Discussion delta unavailable:' in stage['input']


@pytest.mark.parametrize('old_format',[None,'message-v1','message-v2','message-v3','message-v4','message-v5'])
def test_only_current_input_is_accepted(flow,old_format):
    job=automatic(flow,reviewers=['codex']);flow.step()
    stage=copy.deepcopy(flow.q.job(job['id'])['stages'][0])
    if old_format is None:stage.pop('input_format')
    else:stage['input_format']=old_format
    with pytest.raises(RuntimeError,match='immutable reviewer input'):
        flow.m['mq_input_context'](flow.q,stage)


def test_model_change_keeps_queue_until_explicit_replacement(flow,monkeypatch):
    f=flow
    inventory_api(f,monkeypatch)
    f.context['mr'].update(target_project_id=11,target_branch='main')
    f.m['mq_inventory'](f.config,f.q);job=f.q.jobs()[0];f.drain()
    old_chat=f.q.mr(11,82)['chats']['codex']
    coverage=copy.deepcopy(f.q.mr(11,82)['reviewed_code_by_reviewer'])
    old_path=f.q.path
    old_config=dict(f.config)
    old_model=f.raw['model']
    paths=[]
    for model in ('different-model',old_model):
        f.raw['model']=model;f.config_path.write_text(json.dumps(f.raw))
        config=f.m['mq_config'](f.config_path)
        assert config['generation_status']=='current'
        assert config['queue_file']==str(f.q.path)
        status=f.m['mq_status'](config)
        assert status['initialized'] and status['mrs'][0]['reviewed_code_by_reviewer']==coverage
        reactivate(f);paths.append(f.q.path)
        assert f.q.jobs()==[]
        record=f.q.mr(11,82)
        assert record['reviewed_head']=='a'*40
        assert record['reviewed_code_by_reviewer']==coverage
        assert record['chats']=={} and record['hold'] is None
        f.m['mq_inventory'](f.config,f.q)
        assert f.q.jobs()==[]
    assert len({old_path,*paths})==3
    with sqlite3.connect(old_path.as_uri()+'?mode=ro',uri=True) as old:
        assert old.execute('SELECT state FROM jobs WHERE id=?',(job['id'],)).fetchone()[0]=='completed'
        assert json.loads(old.execute('SELECT value FROM mrs WHERE repository=11 AND iid=82').fetchone()[0])['chats']['codex']==old_chat
    with pytest.raises(RuntimeError,match='generation changed'):
        f.m['mq_require_generation'](old_config)
    f.context['head']=f.context['mr']['sha']=f.context['mr']['diff_refs']['head_sha']='d'*40
    f.context['diff']['head_commit_sha']='d'*40
    f.results.update(claude={**domain(),'head':'d'*40},codex={**domain(),'head':'d'*40})
    f.m['mq_inventory'](f.config,f.q);f.drain()
    assert f.q.mr(11,82)['chats']['codex']!=old_chat


def installed_files(f,monkeypatch):
    root=f.config_path.parent/'installed'
    script=root/'.local/bin/codex-session-stats'
    skill=root/'.claude/skills/gitlab-mr-review/SKILL.md'
    script.parent.mkdir(parents=True)
    skill.parent.mkdir(parents=True)
    script.write_bytes(CLI.read_bytes())
    skill.write_bytes(REVIEW_SKILL.read_bytes())
    helper=Path('scripts/codex_monitor_scratch_remove.py')
    (root/helper).parent.mkdir()
    (root/helper).write_bytes((CLI.resolve().parents[2]/helper).read_bytes())
    monkeypatch.setitem(f.m,'__file__',str(script))
    return script,skill


def test_compatible_update_reconciles_issued_turn_without_reactivation(flow,monkeypatch):
    from test_codex_gitlab_periodic import quiet_scan
    f=flow
    script,skill=installed_files(f,monkeypatch)
    quiet_scan(f,monkeypatch)
    job=automatic(f,reviewers=['codex'])
    f.step()
    stage=f.q.job(job['id'])['stages'][0]
    assert stage['delivery']=='accepted'
    selector=Path(f.config['generation_path'])
    saved=selector.read_bytes()
    epoch=f.q.epoch
    script.write_text(script.read_text()+'\n# unrelated CLI change\n')
    skill.write_text(skill.read_text()+'\nNew review guidance.\n')
    f.raw.update(reviewers=['claude'],model='updated-model',claude_effort='high')
    f.config_path.write_text(json.dumps(f.raw))
    f.tick()
    after=f.q.job(job['id'])
    assert after['outcome']=='reviewed' and after['state']=='completed'
    assert after['stages'][0]['turn_id']==stage['turn_id']
    assert after['stages'][0]['instructions_version']==stage['instructions_version']
    assert f.launched==['codex'] and selector.read_bytes()==saved
    assert f.q.meta('epoch')==epoch and f.q.mr(11,82)['reviewed_head']==job['head']


def test_installed_selector_keeps_exact_identity_without_source_comparison(flow):
    f=flow
    selector=Path(f.config['generation_path'])
    installed={**f.config['generation'],'fingerprint':'f'*64}
    with f.q.atomic():
        f.q.set_meta('identity',{**f.q.meta('identity'),'generation':installed})
    selector.write_text(json.dumps(installed))
    loaded=f.m['mq_config'](f.config_path)
    assert f.m['mq_status'](loaded)['initialized']
    assert loaded['generation']==installed
    selector.write_text(json.dumps({**installed,'fingerprint':'a'*64}))
    with pytest.raises(RuntimeError,match='identity mismatch'):
        f.m['mq_status'](f.m['mq_config'](f.config_path))


def test_selective_retry_uses_original_instructions_after_skill_change(flow,monkeypatch):
    f=flow
    _,skill=installed_files(f,monkeypatch)
    f.results['claude']=RuntimeError('terminal failure')
    job=automatic(f)
    f.drain()
    retry=f.q.job(job['id'])
    assert retry['wait_reason']=='reviewer_retry'
    skill.write_text(skill.read_text()+'\nOnly for new rounds.\n')
    monkeypatch.setitem(f.m,'mq_stamp',lambda:retry['retry_at']+1)
    f.results['claude']=domain()
    f.drain()
    done=f.q.job(job['id'])
    assert done['state']=='completed' and f.launched==['claude','codex','claude']
    assert done['stages'][-1]['instructions_version']==retry['stages'][0]['instructions_version']
    prompts=[cmd[cmd.index('--append-system-prompt')+1] for cmd in f.service.commands
             if cmd[0]=='systemd-run']
    assert len(prompts)==2 and prompts[0]==prompts[1] and 'Only for new rounds.' not in prompts[1]


@pytest.mark.parametrize('empty',[False,True])
def test_selected_database_must_exist_and_be_initialized(flow,empty,monkeypatch):
    from test_codex_gitlab_periodic import quiet_scan
    f=flow
    quiet_scan(f,monkeypatch)
    f.q.close()
    path=f.q.path
    path.unlink()
    if empty:path.touch(mode=0o600)
    selector=Path(f.config['generation_path'])
    original=selector.read_bytes()
    with pytest.raises(RuntimeError,match='selected monitor queue'):
        f.m['mq_tick'](f.config_path)
    with pytest.raises(RuntimeError,match='selected monitor queue'):
        f.m['mq_activate'](f.config)
    assert selector.read_bytes()==original
    assert path.exists() is empty
    if empty:assert path.stat().st_size==0


def test_preflight_reports_missing_queue_separately_from_clients(flow,monkeypatch,capsys):
    import sys
    f=flow
    inventory_api(f,monkeypatch)
    monkeypatch.setitem(f.m,'mq_claude_preflight',lambda config:None)
    monkeypatch.setitem(f.m,'monitor_native',lambda c,method,params:{'account':{'type':'chatgpt'}})
    monkeypatch.setattr(sys,'argv',['codex-session-stats','monitor-gitlab','--config',
                                    str(f.config_path),'preflight','--check-only'])
    assert f.m['mq_main']()==0
    result=json.loads(capsys.readouterr().out)
    assert result['ready']
    f.q.close()
    f.q.path.unlink()
    assert f.m['mq_main']()==1
    result=json.loads(capsys.readouterr().out)
    assert not result['ready'] and not result['queue_ready'] and result['clients_ready']
    assert 'selected monitor queue' in result['queue_error']
    assert not f.q.path.exists()


@pytest.mark.parametrize('contents,authenticated',[
    ('{"id":',True),
    ('{"id":"invalid"}',True),
    ('{"id":',False),
])
def test_preflight_reports_invalid_selector_and_client_status(flow,monkeypatch,capsys,contents,authenticated):
    import sys
    f=flow
    inventory_api(f,monkeypatch)
    selector=Path(f.config['generation_path'])
    selector.write_text(contents)
    before=set(selector.parent.iterdir())
    checked=[]
    def native(config,method,params):
        assert (method,params)==('account/read',{'refreshToken':False})
        checked.append('codex')
        return {'account':{'type':'chatgpt'}}
    def claude(config):
        checked.append('claude')
        if not authenticated:raise RuntimeError('Claude is not authenticated')
    monkeypatch.setitem(f.m,'monitor_native',native)
    monkeypatch.setitem(f.m,'mq_claude_preflight',claude)
    args=['codex-session-stats','monitor-gitlab','--config',str(f.config_path)]
    monkeypatch.setattr(sys,'argv',args+['preflight','--check-only'])
    assert f.m['mq_main']()==1
    report=capsys.readouterr()
    assert not report.err
    result=json.loads(report.out)
    assert not result['ready'] and not result['queue_ready'] and not result['writes_performed']
    assert 'active-generation.json' in result['queue_error']
    assert result['clients_ready'] is authenticated and sorted(checked)==['claude','codex']
    if not authenticated:assert result['clients_error']=='Claude is not authenticated'
    monkeypatch.setattr(sys,'argv',args+['status'])
    assert f.m['mq_main']()==1
    assert capsys.readouterr().err
    assert selector.read_text()==contents and set(selector.parent.iterdir())==before and not f.launched


@pytest.mark.parametrize('mode',[0o750,0o755])
def test_preflight_rejects_shared_queue_directory_without_changing_it(flow,monkeypatch,mode):
    f=flow
    inventory_api(f,monkeypatch)
    monkeypatch.setitem(f.m,'mq_claude_preflight',lambda config:None)
    monkeypatch.setitem(f.m,'monitor_native',lambda c,method,params:{'account':{'type':'chatgpt'}})
    root=f.q.path.parent
    root.chmod(mode)
    before=set(root.iterdir())
    result=f.m['mq_preflight'](f.config)
    assert not result['ready'] and not result['queue_ready'] and result['clients_ready']
    assert 'queue directory' in result['queue_error']
    assert not result['writes_performed'] and root.stat().st_mode & 0o777 == mode
    assert set(root.iterdir())==before and not f.launched


def test_preflight_checks_previously_admitted_clients_without_dispatch(flow,monkeypatch):
    f=flow
    inventory_api(f,monkeypatch)
    job=automatic(f,reviewers=['codex'])
    f.raw['reviewers']=['claude']
    f.config_path.write_text(json.dumps(f.raw))
    monkeypatch.setitem(f.m,'mq_claude_preflight',lambda config:None)
    def native(config,method,params):
        assert (method,params)==('account/read',{'refreshToken':False})
        return {'account':None}
    monkeypatch.setitem(f.m,'monitor_native',native)
    result=f.m['mq_preflight'](f.m['mq_config'](f.config_path))
    assert result['queue_ready'] and not result['clients_ready'] and not result['ready']
    assert result['clients_error']=='Codex is not authenticated'
    assert f.q.job(job['id'])==job and not f.launched


@pytest.mark.parametrize('phase,configured,required',[
    ('retry','claude',['claude']),
    ('interrupted','codex',['codex','claude']),
    ('superseded','codex',['codex']),
    ('running','codex',['codex']),
    ('question','codex',['codex','claude']),
])
def test_preflight_checks_only_outstanding_reviewers(flow,monkeypatch,phase,configured,required):
    f=flow
    if phase=='question':
        f.results['claude']=domain(outcome='question',question='Qual regra vale?')
    elif phase!='running':
        f.results['claude']=RuntimeError('provider capacity')
    original=automatic(f)
    if phase in {'interrupted','superseded'}:
        for _ in range(4):assert f.step()
        job=f.q.job(original['id'])
        outcome='reviewed' if phase=='interrupted' else 'superseded by a new head'
        f.q.finish(job,outcome,reviewed=phase=='interrupted')
    elif phase=='running':
        for _ in range(3):assert f.step()
    else:
        f.drain()
    before=f.q.job(original['id'])
    record=f.q.mr(11,82)
    launches=f.launched.copy()
    f.raw['reviewers']=[configured]
    f.config_path.write_text(json.dumps(f.raw))
    def claude(config):
        if configured!='claude':raise RuntimeError('Claude unavailable')
    def native(config,method,params):
        assert (method,params)==('account/read',{'refreshToken':False})
        return {'account':{'type':'chatgpt'} if configured=='codex' else None}
    monkeypatch.setitem(f.m,'mq_claude_preflight',claude)
    monkeypatch.setitem(f.m,'monitor_native',native)
    result=f.m['mq_preflight'](f.m['mq_config'](f.config_path))
    assert result['queue_ready'] and not result['writes_performed']
    assert result['reviewers']==required
    assert result['ready']==result['clients_ready']==(required==[configured])
    assert f.q.job(original['id'])==before and f.q.mr(11,82)==record and f.launched==launches


def inventory_api(f,monkeypatch):
    class API:
        def __init__(self,*a,**kw):pass
        def project(self):return {'id':11}
        def pages(self,*a,**kw):yield [{'iid':82}],True
    monkeypatch.setitem(f.m,'MonitorGitLab',API)


def reactivate(f):
    config=f.m['mq_activate'](f.m['mq_config'](f.config_path),replace=True)
    f.q.close()
    f.config.clear();f.config.update(config)
    f.q=f.m['MonitorQueue'](f.config)


def discussion_note():
    return {'id':10,'body':'Original concern','author':{'id':7},'system':False,
        'created_at':'2026-10-19T00:00:00Z','updated_at':'2026-10-19T00:00:00Z',
        'resolvable':True,'resolved':False}


@pytest.mark.parametrize('change',['removed','edited','resolved'])
def test_activation_preserves_uncovered_discussion_before_image(flow,monkeypatch,change):
    f=flow;inventory_api(f,monkeypatch)
    note=discussion_note();f.context['threads']=[{'id':'existing','notes':[note]}]
    f.m['mq_inventory'](f.config,f.q);f.drain()
    before=f.m['mq_note_versions'](f.context['threads'])
    if change=='removed':f.context['threads']=[]
    elif change=='edited':note.update(body='Edited concern',updated_at='2026-10-20T00:00:00Z')
    else:note.update(resolved=True,resolved_at='2026-10-20T00:00:00Z')
    after=f.m['mq_note_versions'](f.context['threads'])
    f.m['mq_inventory'](f.config,f.q)
    assert f.q.jobs('pending')[0]['kind']=='discussion'
    original_key=f.q.db.execute("SELECT source_key FROM jobs WHERE state='pending'").fetchone()[0]
    reactivate(f)
    assert len(f.q.jobs('pending'))==1 and f.q.mr(11,82)['reviewed_head']=='a'*40
    assert f.q.db.execute("SELECT source_key FROM jobs WHERE state='pending'").fetchone()[0]==original_key
    f.m['mq_inventory'](f.config,f.q)
    pending=f.q.jobs('pending')
    assert len(pending)==1 and pending[0]['kind']=='discussion'
    assert pending[0]['source']['note_delta']=={'before':before,'after':after}
    f.m['mq_inventory'](f.config,f.q)
    assert len(f.q.jobs())==1


def test_activation_readmits_unreviewed_head_with_independent_peer_baselines(flow,monkeypatch):
    f=flow;inventory_api(f,monkeypatch)
    f.context['mr'].update(target_project_id=11,target_branch='main')
    automatic(f,reviewers=['codex']);f.drain()
    f.m['mq_inventory'](f.config,f.q)
    f.context['head']=f.context['mr']['sha']=f.context['mr']['diff_refs']['head_sha']='d'*40
    f.context['diff']['head_commit_sha']='d'*40
    f.results.update(claude={**domain(),'head':'d'*40},codex={**domain(),'head':'d'*40})
    f.m['mq_inventory'](f.config,f.q)
    assert f.q.mr(11,82)['observed_head']=='d'*40
    f.context['threads']=[{'id':'new','notes':[discussion_note()]}]
    f.m['mq_inventory'](f.config,f.q)
    keys={row[0] for row in f.q.db.execute("SELECT source_key FROM jobs WHERE state!='completed' OR json_extract(value,'$.coalesced_into') IS NOT NULL")}
    reactivate(f)
    assert f.q.mr(11,82)['observed_head']=='d'*40
    assert set(f.q.mr(11,82)['reviewed_code_by_reviewer'])=={'codex'}
    assert {row[0] for row in f.q.db.execute('SELECT source_key FROM jobs')}==keys
    assert len(f.q.jobs())==2 and len(f.q.jobs('pending'))==1
    f.m['mq_inventory'](f.config,f.q)
    job=f.q.jobs('pending')[0]
    assert job['kind']=='code' and job['head']=='d'*40
    f.drain()
    stages={s['reviewer']:s for s in f.q.job(job['id'])['stages']}
    assert stages['claude']['input_context']['code_review_scope']['mode']=='complete'
    assert stages['codex']['input_context']['code_review_scope']['baseline']=='a'*40
    assert len(stages['codex']['input_context']['round_context']['events'])==2


def test_activation_does_not_cover_a_comment_published_during_review(flow,monkeypatch):
    f=flow;inventory_api(f,monkeypatch)
    f.results['codex']=domain(actions=[{'kind':'finding','key':'new','body':'Useful new concern'}])
    f.m['mq_inventory'](f.config,f.q);f.drain()
    assert f.context['threads']
    reactivate(f);f.m['mq_inventory'](f.config,f.q)
    pending=f.q.jobs('pending')
    assert len(pending)==1 and pending[0]['kind']=='discussion'
    delta=pending[0]['source']['note_delta']
    assert delta['before']==[] and delta['after']==f.m['mq_note_versions'](f.context['threads'])


def test_activation_drops_operator_restart_but_keeps_later_independent_change(flow,monkeypatch):
    f=flow;inventory_api(f,monkeypatch)
    f.m['mq_inventory'](f.config,f.q);f.drain()
    f.results['codex']=RuntimeError('provider failure')
    old=f.q.enqueue(11,82,source_key='old-native-work',kind='code',head='a'*40,
        source={'origin':'automatic','head':'a'*40},context=copy.deepcopy(f.context))
    f.drain()
    from test_codex_gitlab_restart_mr import restart
    restart(f,f.q.job(old['id']))
    assert f.q.job(old['id'])['operator_restart']
    f.context['threads']=[{'id':'later','notes':[discussion_note()]}]
    f.m['mq_inventory'](f.config,f.q)
    later=next(j for j in f.q.jobs('pending') if j['id']!=old['id'])
    source=copy.deepcopy(later['source'])
    source_key=f.q.db.execute('SELECT source_key FROM jobs WHERE id=?',(later['id'],)).fetchone()[0]
    reactivate(f);f.m['mq_inventory'](f.config,f.q)
    assert len(f.q.jobs())==1 and f.q.jobs()[0]['kind']=='discussion'
    assert f.q.jobs()[0]['source']==source
    assert f.q.db.execute('SELECT source_key FROM jobs').fetchone()[0]==source_key
    assert f.q.mr(11,82)['hold'] is None and f.q.mr(11,82)['chats']=={}


@pytest.mark.parametrize('baseline',['absent','hash_only'])
def test_unknown_discussion_baseline_is_quiet_and_only_later_changes_enqueue(flow,monkeypatch,baseline):
    f=flow;inventory_api(f,monkeypatch)
    record=f.q.mr(11,82);record['reviewed_head']='a'*40
    if baseline=='hash_only':record['observed_notes']='obsolete hash without note versions'
    with f.q.atomic():f.q.put_mr(record)
    reactivate(f);f.m['mq_inventory'](f.config,f.q)
    assert f.q.jobs()==[]
    assert f.q.mr(11,82)['observed_note_versions']==[]
    f.m['mq_inventory'](f.config,f.q)
    assert f.q.jobs()==[]
    f.context['threads']=[{'id':'later','notes':[discussion_note()]}]
    f.m['mq_inventory'](f.config,f.q)
    pending=f.q.jobs('pending');assert len(pending)==1 and pending[0]['kind']=='discussion'
    assert pending[0]['source']['note_delta']['before']==[]
    assert pending[0]['source']['note_delta']['after']==f.m['mq_note_versions'](f.context['threads'])


@pytest.mark.parametrize('execution',['hold','failed'])
def test_activation_keeps_unsettled_new_head_but_discards_native_execution(flow,monkeypatch,execution):
    f=flow;inventory_api(f,monkeypatch)
    f.m['mq_inventory'](f.config,f.q);f.drain()
    f.context['head']=f.context['mr']['sha']=f.context['mr']['diff_refs']['head_sha']='b'*40
    f.context['diff']['head_commit_sha']='b'*40
    failure=RuntimeError('provider unavailable')
    f.results.update(claude=({**domain(outcome='question',question='Qual regra vale?'),'head':'b'*40}
        if execution=='hold' else failure),codex=failure)
    f.m['mq_inventory'](f.config,f.q);f.drain()
    assert f.q.mr(11,82)['reviewed_head']=='a'*40
    job=next(j for j in f.q.jobs() if j['head']=='b'*40)
    if execution=='hold':assert f.q.mr(11,82)['hold']['job_id']==job['id']
    else:assert job['review_attempt'] and not f.q.mr(11,82).get('hold')
    key=f.q.db.execute('SELECT source_key FROM jobs WHERE id=?',(job['id'],)).fetchone()[0]
    reactivate(f)
    assert len(f.q.jobs())==1
    fresh=f.q.jobs('pending')[0]
    assert fresh['id']!=job['id'] and fresh['head']=='b'*40 and fresh['stages']==[]
    assert not fresh.get('review_attempt') and not fresh.get('retry_at')
    assert f.q.mr(11,82)['hold'] is None and f.q.mr(11,82)['chats']=={}
    assert f.q.db.execute('SELECT source_key FROM jobs').fetchone()[0]==key
    f.m['mq_inventory'](f.config,f.q)
    assert len(f.q.jobs())==1


def test_activation_does_not_repeat_settled_discussion_retry(flow,monkeypatch):
    f=flow;inventory_api(f,monkeypatch)
    f.m['mq_inventory'](f.config,f.q);f.drain()
    f.context['threads']=[{'id':'first','notes':[discussion_note()]}]
    f.results['codex']=RuntimeError('second reviewer unavailable')
    f.m['mq_inventory'](f.config,f.q);f.drain()
    old=f.q.jobs('pending')[0]
    assert old['completion_history'][-1]['outcome']=='reviewed'
    later=discussion_note();later['id']=11
    f.context['threads'].append({'id':'second','notes':[later]})
    f.m['mq_inventory'](f.config,f.q)
    expected=next(j for j in f.q.jobs('pending') if j['id']!=old['id'])
    reactivate(f)
    assert len(f.q.jobs())==1 and f.q.jobs()[0]['source']==expected['source']


def test_activation_keeps_a_real_return_to_a_previously_reviewed_head(flow,monkeypatch):
    f=flow;inventory_api(f,monkeypatch)
    f.m['mq_inventory'](f.config,f.q);f.drain()
    for head in ('b','a'):
        f.context['head']=f.context['mr']['sha']=f.context['mr']['diff_refs']['head_sha']=head*40
        f.context['diff']['head_commit_sha']=head*40
        f.m['mq_inventory'](f.config,f.q)
        if head=='b':previous=f.q.reserve({11})
    assert f.step() and f.q.job(previous['id'])['outcome']=='superseded by a new head'
    f.results.update(claude=RuntimeError('unavailable'),codex=RuntimeError('unavailable'))
    f.drain()
    pending=f.q.jobs('pending')[0]
    key=f.q.db.execute('SELECT source_key FROM jobs WHERE id=?',(pending['id'],)).fetchone()[0]
    assert pending['head']==f.q.mr(11,82)['reviewed_head']=='a'*40
    reactivate(f)
    assert len(f.q.jobs())==1 and f.q.jobs('pending')[0]['head']=='a'*40
    assert f.q.db.execute('SELECT source_key FROM jobs').fetchone()[0]==key


def test_first_inventory_of_a_new_mr_admits_one_code_review(flow,monkeypatch):
    f=flow;inventory_api(f,monkeypatch)
    f.m['mq_inventory'](f.config,f.q);f.m['mq_inventory'](f.config,f.q)
    assert len(f.q.jobs())==1
    assert f.q.jobs()[0]['kind']=='code' and f.q.jobs()[0]['head']=='a'*40


def test_activation_rejects_repository_removal_during_preparation(flow,monkeypatch):
    f=flow;previous=Path(f.config['generation_path']).read_bytes()
    automatic(f)
    read=f.m['mq_activation_state']
    def changed(config):
        value=read(config)
        f.raw.update(project_id=22,project_path='team/other')
        f.config_path.write_text(json.dumps(f.raw))
        return value
    monkeypatch.setitem(f.m,'mq_activation_state',changed)
    with pytest.raises(RuntimeError,match='selection changed during activation'):
        f.m['mq_activate'](f.config,replace=True)
    assert Path(f.config['generation_path']).read_bytes()==previous


@pytest.mark.parametrize('field,value',[('schema',1),('origin','https://different.example.test'),
    ('codex_home','/different-home')])
def test_activation_rejects_incompatible_checkpoint_identity(flow,field,value):
    f=flow;selector=Path(f.config['generation_path']).read_bytes()
    with f.q.atomic():f.q.set_meta('identity',{**f.q.meta('identity'),field:value})
    with pytest.raises(RuntimeError,match='fresh queue identity mismatch'):
        f.m['mq_activate'](f.config,replace=True)
    assert Path(f.config['generation_path']).read_bytes()==selector


def test_activation_and_dispatch_share_stable_locks(flow):
    import os
    f=flow
    lock=f.m['mq_lock'](f.config,'consumer')
    try:
        with pytest.raises(BlockingIOError):f.m['mq_activate'](f.config,replace=True)
    finally:os.close(lock)
    assert f.m['mq_config'](f.config_path)['queue_file']==str(f.q.path)


def test_activation_refuses_configuration_changed_after_selection(flow):
    f=flow
    previous=f.q.path.parent.joinpath('active-generation.json').read_bytes()
    f.raw['model']='changed-before-lock';f.config_path.write_text(json.dumps(f.raw))
    with pytest.raises(RuntimeError,match='selection changed'):
        f.m['mq_activate'](f.config,replace=True)
    assert f.q.path.parent.joinpath('active-generation.json').read_bytes()==previous


def test_tick_refuses_queue_directory_changed_while_acquiring_lock(flow,monkeypatch,tmp_path):
    f=flow
    raw={**f.raw,'queue_file':str(tmp_path/'other-queue'/'queue.sqlite3')}
    other=tmp_path/'other.json';other.write_text(json.dumps(raw));other.chmod(0o600)
    f.m['mq_activate'](f.m['mq_config'](other))
    lock=f.m['mq_lock'];opened=[];queue=f.m['MonitorQueue']
    def acquire(config,name,**kw):
        descriptor=lock(config,name,**kw)
        if name=='consumer':f.config_path.write_text(json.dumps(raw))
        return descriptor
    def open_queue(config,**kw):
        opened.append(config['queue_file'])
        return queue(config,**kw)
    monkeypatch.setitem(f.m,'mq_lock',acquire)
    monkeypatch.setitem(f.m,'MonitorQueue',open_queue)
    monkeypatch.setitem(f.m,'mq_scan',lambda *a:None)
    with pytest.raises(RuntimeError,match='selection changed'):
        f.m['mq_tick'](f.config_path)
    assert opened==[]


def test_activation_initializes_database_before_durable_selector_publication(flow,monkeypatch):
    import os
    import stat
    f=flow;sync=[];prepared=[]
    fsync=os.fsync;replace=os.replace;queue=f.m['MonitorQueue'];lock=f.m['mq_lock']
    old=f.q.path.parent.joinpath('active-generation.json').read_bytes()
    def flush(descriptor):
        sync.append('directory' if stat.S_ISDIR(os.fstat(descriptor).st_mode) else 'file')
        fsync(descriptor)
    def create(config,**kw):
        for name in ('consumer','work'):
            with pytest.raises(BlockingIOError):lock(config,name)
        result=queue(config,**kw)
        assert result.meta('identity') and result.meta('epoch')
        prepared.append(config['queue_file'])
        return result
    def publish(source,target):
        if Path(target).name=='active-generation.json':
            assert prepared and sync==['file']
            assert Path(target).read_bytes()==old
        replace(source,target)
    monkeypatch.setattr(os,'fsync',flush)
    monkeypatch.setattr(os,'replace',publish)
    monkeypatch.setitem(f.m,'MonitorQueue',create)
    config=f.m['mq_activate'](f.config,replace=True)
    assert prepared==[config['queue_file']] and sync==['file','directory']


@pytest.mark.parametrize('reviewer',['codex','claude'])
def test_configuration_changed_during_preparation_never_issues_model_input(flow,monkeypatch,reviewer):
    f=flow
    def change():
        f.raw['model']='changed-during-preparation';f.config_path.write_text(json.dumps(f.raw))
    if reviewer=='codex':
        native=f.m['monitor_native']
        def request(config,method,params,**kw):
            if method=='thread/name/set':change()
            return native(config,method,params,**kw)
        monkeypatch.setitem(f.m,'monitor_native',request)
    else:
        arguments=f.m['mq_claude_arguments']
        def prepare(*a,**kw):
            value=arguments(*a,**kw);change();return value
        monkeypatch.setitem(f.m,'mq_claude_arguments',prepare)
    job=automatic(f,reviewers=[reviewer]);f.step()
    stage=f.q.job(job['id'])['stages'][0]
    assert stage['state']=='failed' and stage['error']['not_started']
    assert f.launched==[] and f.sends==[]


@pytest.mark.parametrize('kind',['human','intake','presentation'])
def test_retired_job_kinds_are_not_accepted(flow,kind):
    with pytest.raises(RuntimeError,match='invalid queue job kind'):
        flow.q.enqueue(11,82,source_key='retired-kind',kind=kind,head='a'*40,
            source={'origin':'human','texts':['prior assessment']},context=flow.context)
    assert flow.q.jobs()==[]


def automatic(f,reviewers=None):
    return f.q.enqueue(11,82,source_key='direct-code',kind='code',head='a'*40,
        source={'origin':'automatic','head':'a'*40},context=copy.deepcopy(f.context),reviewers=reviewers)




@pytest.mark.parametrize('text',[
    '```text\nEstado da revisão: concluída\nCommit revisado: '+'a'*40,
    '~~~\nEstado da revisão: concluída\nCommit revisado: '+'a'*40,
    '````\nEstado da revisão: concluída\nCommit revisado: '+'a'*40+'\n```',
    'No status', '> Estado da revisão: concluída\nCommit revisado: '+'a'*40,
    '```text\nEstado da revisão: concluída\nCommit revisado: '+'a'*40+'\n```',
    'Estado da revisão: concluída\nEstado da revisão: concluída\nCommit revisado: '+'a'*40,
    'Estado da revisão: concluída', 'Estado da revisão: aguardando resposta\n',
    'Estado da revisão: concluída\nCommit revisado: `'+'a'*40,
    'Estado da revisão: concluída\nCommit revisado: `'+'a'*7+'`',
    'Estado da revisão: concluída\nCommit revisado: '+'a'*40+'\nCommit revisado: `'+'b'*40+'`',
])
def test_native_final_requires_unquoted_unambiguous_status_and_code_head(flow,text):
    job=automatic(flow)
    with pytest.raises(RuntimeError):
        flow.m['mq_direct_result'](job,{}, {'text':text,'anchor':'actual-final'})


def test_native_final_with_inline_code_settles_review_without_retry(flow):
    job=automatic(flow,reviewers=['codex'])
    assert flow.step()
    stage=flow.q.job(job['id'])['stages'][-1]
    # Recorded output shape from the retry loop, with synthetic content and commit ID.
    flow.items[stage['turn_id']][-1]['text']=(
        'Revisei o código e as discussões.\nCommit revisado: `'+'a'*40+'`\nEstado da revisão: concluída')
    flow.drain()
    saved=flow.q.job(job['id'])
    assert (saved['state'],saved['outcome'])==('completed','reviewed')
    assert [s['state'] for s in saved['stages']]==['succeeded']
    assert flow.q.mr(11,82)['reviewed_head']==job['head']


def test_different_reviewed_head_never_advances_admitted_checkpoint(flow):
    job=automatic(flow)
    flow.results.update(claude=domain(),codex=domain())
    flow.results['codex']['head']='b'*40
    flow.drain()
    assert flow.q.job(job['id'])['state']=='completed'
    assert flow.q.mr(11,82)['reviewed_head'] is None
    assert not flow.q.db.execute("SELECT name FROM sqlite_master WHERE name='effects'").fetchall()


@pytest.mark.parametrize('context_change',['head','closed','merged'])
def test_operational_context_change_settles_without_a_human_question(flow,context_change):
    job=automatic(flow,reviewers=['codex']);flow.step()
    if context_change=='head':flow.context['head']='b'*40
    else:flow.context['mr']['state']=context_change
    flow.drain()
    assert flow.q.job(job['id'])['state']=='completed'
    assert flow.q.mr(11,82)['hold'] is None
    assert flow.q.mr(11,82)['reviewed_head'] is None


def test_new_stage_uses_normal_gitlab_without_private_server(flow):
    job=automatic(flow);flow.step();saved=flow.q.job(job['id']);stage=saved['stages'][0]
    c=flow.m['mq_workspace_config'](flow.config,saved)
    selection=flow.m['mq_native_selection'](c)['config']
    assert stage['protocol']=='direct' and stage['input_format']=='current'
    assert 'gitlab_review' not in stage['input'] and 'Exact admitted head:' not in stage['input']
    assert 'mcp_servers.gitlab_review' not in selection
    server=selection['mcp_servers.gitlab']
    assert set(flow.m['MQ_GITLAB_WRITES'])<=set(server['enabled_tools'])
    assert all(server['tools'][n]['approval_mode']=='approve' for n in flow.m['MQ_GITLAB_WRITES'])
    assert 'merge_merge_request' not in server['enabled_tools']
    readonly=flow.m['mq_native_selection']({**c,'_workspace_write':False})['config']['mcp_servers.gitlab']
    assert not set(flow.m['MQ_GITLAB_WRITES']) & set(readonly['enabled_tools'])
    command=next(c for c in flow.service.commands if c[0]=='systemd-run')
    assert 'fixture-only' not in ' '.join(command)
    private=Path(command[command.index('--mcp-config')+1])
    assert private.stat().st_mode & 0o777==0o600
    assert json.loads(private.read_text())['mcpServers']['gitlab']['headers']['Private-Token']=='fixture-only'


def test_shared_instructions_require_peer_and_whole_thread_review(module):
    text=module['mq_instructions']()
    for requirement in ('other reviewer','every note','explain','no valid concern','different defects',
                        'uncertain sends','closed','same concern'):
        assert requirement in text
    assert 'call finish_review' not in text and 'gitlab_review' not in text


def assert_child_review_instructions(text):
    for requirement in ('child MRs explicitly linked as dependencies', 'old/new gitlink SHAs',
                        'same task/chat', 'MR owning the code',
                        'Closed or merged child MRs are read-only context',
                        'child MR links, examined commits/ranges and coverage gaps',
                        'full actual reviewed SHA of the supplied parent MR'):
        assert requirement in text


def assert_review_scratch_instructions(text):
    for requirement in ('supplied temporary directory', 'exported Git snapshots',
                        'Do not create .review-*', 'output/cache paths there',
                        'actual requested source edits'):
        assert requirement in text
    assert 'cleanup' not in text.lower()
    assert 'Stop the commands and containers' not in text


def assert_review_comment_instructions(text):
    assert text.count(REVIEW_SKILL.read_text(encoding='utf-8').strip())==1
    for label in ('Corrigir antes do merge', 'Corrigir em outra entrega',
                  'Sugestão opcional', 'Preciso de uma resposta para avaliar'):
        assert f'\n**[{label}]** ' in text
    assert 'already existed before this MR' in text


def test_codex_dispatch_receives_child_review_instructions(flow,monkeypatch):
    f=flow;request=f.m['monitor_native'];instructions=[]
    def native(c,method,params,**kw):
        if method=='thread/start':instructions.append(params['developerInstructions'])
        return request(c,method,params,**kw)
    monkeypatch.setitem(f.m,'monitor_native',native)
    job=automatic(f,reviewers=['codex']);f.step()
    assert f.launched==['codex'] and len(instructions)==1
    assert_child_review_instructions(instructions[0])
    assert_review_scratch_instructions(instructions[0])
    assert_review_comment_instructions(instructions[0])
    stage=f.q.job(job['id'])['stages'][0]
    assert stage['instructions_version']==f.q.mr(11,82)['instruction_versions'][stage['session']]


def test_codex_dispatch_forces_standard_speed_in_new_and_resumed_chats(flow,monkeypatch):
    f=flow;request=f.m['monitor_native'];calls=[]
    config_path=Path(f.config['codex_home'])/'config.toml'
    config_path.write_text('service_tier = "priority"\n'+config_path.read_text())
    original_config=config_path.read_bytes()
    def native(c,method,params,**kw):
        calls.append((method,copy.deepcopy(params)))
        return request(c,method,params,**kw)
    monkeypatch.setitem(f.m,'monitor_native',native)
    first=automatic(f,reviewers=['codex']);f.drain()
    second=f.q.enqueue(11,82,source_key='later-standard-speed',kind='discussion',head='a'*40,
        source={'origin':'automatic','head':'a'*40},context=copy.deepcopy(f.context),reviewers=['codex'])
    f.drain()
    starts=[p for method,p in calls if method=='thread/start']
    resumes=[p for method,p in calls if method=='thread/resume']
    turns=[p for method,p in calls if method=='turn/start']
    assert len(starts)==1 and len(resumes)==1 and len(turns)==2
    session=f.q.job(first['id'])['stages'][0]['session']
    assert resumes[0]['threadId']==session
    assert [p['threadId'] for p in turns]==[session,session]
    assert [p.get('serviceTierForTurn') for p in turns]==['default','default']
    assert all('serviceTier' not in p for _,p in calls)
    assert [(p['model'],p['effort']) for p in turns]==[(f.config['model'],f.config['effort'])]*2
    assert f.q.job(first['id'])['state']==f.q.job(second['id'])['state']=='completed'
    assert config_path.read_bytes()==original_config


def test_claude_dispatch_receives_child_review_instructions(flow):
    f=flow;job=automatic(f,reviewers=['claude']);f.step()
    command=next(c for c in f.service.commands if c[0]=='systemd-run')
    assert f.launched==['claude']
    instructions=command[command.index('--append-system-prompt')+1]
    assert_child_review_instructions(instructions)
    assert_review_scratch_instructions(instructions)
    assert_review_comment_instructions(instructions)
    stage=f.q.job(job['id'])['stages'][0]
    assert stage['instructions_version']==f.q.mr(11,82)['instruction_versions'][stage['session']]


@pytest.mark.parametrize('reviewer',['codex','claude'])
@pytest.mark.parametrize('content,diagnostic',[(b' \t\n','is empty'),(b'\xff','is not valid UTF-8')],
    ids=['empty','invalid-utf8'])
def test_invalid_review_skill_fails_before_dispatch_and_releases_fifo(flow,monkeypatch,tmp_path,
        reviewer,content,diagnostic):
    f=flow
    invalid_skill=tmp_path/'SKILL.md'
    invalid_skill.write_bytes(content)
    read_text=Path.read_text

    def read_skill(path,*args,**kwargs):
        return read_text(invalid_skill if path==REVIEW_SKILL else path,*args,**kwargs)

    job=automatic(f,reviewers=[reviewer])
    following=f.q.enqueue(11,83,source_key='following-mr',kind='code',head='a'*40,
        source={'origin':'automatic','head':'a'*40},context=copy.deepcopy(f.context),reviewers=[reviewer])
    with monkeypatch.context() as invalid:
        invalid.setattr(Path,'read_text',read_skill)
        assert f.step()

    failed=f.q.job(job['id'])['stages'][0]
    assert failed['state']=='failed'
    assert failed['error']=={'message':f'Review skill {REVIEW_SKILL} {diagnostic}','not_started':True}
    assert f.launched==[]

    f.drain()
    retry=f.q.job(job['id'])
    assert (retry['state'],retry['wait_reason'])==('pending','reviewer_retry')
    assert f.q.job(following['id'])['outcome']=='reviewed'
    assert f.launched==[reviewer]

    monkeypatch.setitem(f.m,'mq_stamp',lambda:retry['retry_at']+1)
    f.drain()
    f.m['mq_observe_direct_stages'](f.config,f.q)
    done=f.q.job(job['id'])
    assert (done['state'],done['outcome'])==('completed','reviewed')
    assert f.launched==[reviewer,reviewer]
    first,second=done['stages']
    assert first['state']=='failed' and second['state']=='succeeded'
    assert f.q.meta('output_observation:'+first['id']) is None
    assert first['output_collected'] and second['output_collected']
    f.m['mq_rotate_jobs'](f.q,0)
    assert f.q.job(job['id']) is None
    marker=f.q.retired_job('direct-code')
    assert marker['stage_ids']==[first['id'],second['id']]
    assert marker['sessions']==[{'provider':reviewer,'session':second['session']}]
    assert len(marker['input_digests'])==1


@pytest.mark.parametrize('evidence',[{'error':{}},{'session':'unknown'},{'input_context':{}},
                                     {'delivery':'sending'},{'source_id':'sent'},{'invocation':'started'}])
def test_empty_failed_stage_requires_proof_it_never_started(flow,evidence):
    f=flow
    automatic(f,reviewers=['codex'])
    job=f.q.reserve({11})
    stage=f.q.stage_start(job,'codex','')
    f.q.stage_end(job,stage['id'],error={'not_started':True},terminal=True)
    stage.update(evidence)
    with pytest.raises(RuntimeError,match='immutable reviewer input'):
        f.m['mq_native_gitlab_calls'](f.config,f.q,stage)
    with pytest.raises(RuntimeError,match='immutable reviewer input'):
        f.m['mq_retired_marker'](f.q,job)


def test_new_instructions_rotate_codex_chat_preserving_previous_round(flow,monkeypatch):
    f=flow
    _,skill=installed_files(f,monkeypatch)
    received=[]
    request=f.m['monitor_native']
    def native(c,method,params,**kw):
        if method=='thread/start':received.append(params['developerInstructions'])
        return request(c,method,params,**kw)
    monkeypatch.setitem(f.m,'monitor_native',native)
    first=automatic(f,reviewers=['claude','codex'])
    f.step()
    previous=f.m['mq_instructions']()
    skill.write_text(skill.read_text()+'\nNew review guidance.\n')
    f.drain()
    original=f.q.job(first['id']);old_session=original['stages'][1]['session']
    revision=original['stages'][0]['instructions_version']
    assert original['outcome']=='reviewed' and f.launched==['claude','codex']
    assert original['stages'][1]['instructions_version']==revision
    command=next(c for c in f.service.commands if c[0]=='systemd-run')
    assert command[command.index('--append-system-prompt')+1]==previous
    assert received==[previous]
    old_turns=copy.deepcopy(f.turns[old_session]);old_items=copy.deepcopy(f.items)
    next_job=f.q.enqueue(11,82,source_key='later-discussion',kind='discussion',head='a'*40,
        source={'origin':'automatic','head':'a'*40},context=copy.deepcopy(f.context),reviewers=['codex'])
    f.drain()
    record=f.q.mr(11,82);stage=f.q.job(next_job['id'])['stages'][0]
    assert stage['session']!=old_session and record['chats']['codex']==stage['session']
    assert record['instruction_versions'][old_session]==revision
    assert stage['instructions_version']!=revision
    assert received==[previous,f.m['mq_instructions']()]
    assert 'New review guidance.' in received[1]
    assert f.q.job(first['id'])==original and f.turns[old_session]==old_turns
    assert {key:f.items[key] for key in old_items}==old_items
    assert len(f.q.jobs())==2 and record['reviewed_head']=='a'*40 and f.sends==[]


def test_question_scope_includes_thread_created_by_previous_reviewer(flow):
    flow.results['claude']=domain(actions=[{'kind':'finding','body':'First concern','key':'one'}])
    flow.results['codex']=domain(outcome='question',question='Qual regra deve valer nesta discussão?')
    job=automatic(flow);flow.drain()
    hold=flow.q.mr(11,82)['hold'];thread=flow.context['threads'][0]['id']
    assert thread in hold['scope']['discussions']
    saved=flow.q.job(job['id']);assert saved['stages'][-1]['question_context']['threads'][0]['id']==thread
    reopened=flow.m['MonitorQueue'](flow.config)
    try:assert reopened.mr(11,82)['hold']==hold
    finally:reopened.close()


def test_question_snapshot_failure_preserves_final_and_blocks_only_same_mr(flow,monkeypatch):
    flow.results['codex']=domain(outcome='question',question='Qual regra vale?')
    job=automatic(flow,reviewers=['codex']);flow.step()
    original=flow.m['mq_context']
    monkeypatch.setitem(flow.m,'mq_context',lambda *a,**kw:(_ for _ in ()).throw(RuntimeError('read failed')))
    with pytest.raises(RuntimeError,match='read failed'):flow.step()
    saved=flow.q.job(job['id'])
    assert saved['wait_reason']=='question_scope' and saved['question_scope_pending']
    assert saved['stages'][0]['result']['question']=='Qual regra vale?'
    assert flow.q.mr(11,82)['hold'] is None
    later=flow.q.enqueue(11,82,source_key='later',kind='discussion',head='a'*40,source={'origin':'automatic'},context={})
    other=flow.q.enqueue(11,83,source_key='other',kind='discussion',head='a'*40,source={'origin':'automatic'},context={})
    reserved=flow.q.reserve({11});assert reserved['id']==other['id']
    flow.q.finish(reserved,'fixture other settled')
    with flow.q.atomic():saved['retry_at']=0;flow.q.save(saved)
    monkeypatch.setitem(flow.m,'mq_context',original);flow.drain()
    assert flow.q.mr(11,82)['hold']['question']=='Qual regra vale?'
    assert flow.q.job(later['id'])['state']=='pending'








@pytest.mark.parametrize('receipt',['full-before','full-after','projected','missing'])
def test_gitlab_inventory_admits_new_note_regardless_of_reviewer_output(flow,monkeypatch,receipt):
    f=flow
    class API:
        def __init__(self,*a):pass
        def project(self):return {'id':11}
        def pages(self,*a,**kw):yield [{'iid':82}],True
    monkeypatch.setitem(f.m,'MonitorGitLab',API)
    with f.q.atomic():
        record=f.q.mr(11,82);record.update(observed_head='a'*40,observed_notes=f.m['monitor_digest']([]),
            observed_note_versions=[]);f.q.put_mr(record)
    f.results['codex']=domain(actions=[{'kind':'finding','key':'one','body':'Real fixture concern'}])
    job=automatic(f,reviewers=['codex']);f.step()
    active=f.q.job(job['id']);stage=active['stages'][0]
    item=next(i for i in f.items[stage['turn_id']] if i.get('tool')=='create_merge_request_thread')
    note=f.context['threads'][0]['notes'][0]
    if receipt=='projected':
        item['arguments']['jmespath']='{id:id,notes:notes[].{id:id}}'
        item['result']={'content':[{'type':'text','text':json.dumps({
            'id':f.context['threads'][0]['id'],'notes':[{'id':str(note['id'])}]})}]}
    elif receipt=='missing':
        item['result']=None
    scoped=f.m['mq_workspace_config'](f.config,active)
    if receipt!='full-after':
        f.m['mq_observe_outputs'](scoped,f.q,active,stage)
    f.m['mq_inventory'](f.config,f.q)
    pending=f.q.jobs('pending')
    assert len(pending)==1 and pending[0]['kind']=='discussion'
    discussion=pending[0]
    delta=discussion['source']['note_delta']
    assert delta['before']==[] and [row['id'] for row in delta['after']]==[note['id']]
    if receipt=='full-after':
        f.m['mq_observe_outputs'](scoped,f.q,active,stage)
    assert f.q.job(discussion['id'])['state']=='pending'
    f.m['mq_inventory'](f.config,f.q)
    assert len(f.q.jobs())==2
    assert f.q.mr(11,82)['reviewed_head'] is None
    f.results['codex']=domain()
    f.drain()
    assert f.launched==['codex','claude','codex']
    assert f.q.job(discussion['id'])['outcome']=='reviewed'
    # A human edit under the same account is a new inventory revision.
    note.update(body='Human edit by the same account',updated_at='2026-10-20T00:00:00Z')
    f.m['mq_inventory'](f.config,f.q)
    assert len(f.q.jobs('pending'))==1
    assert f.q.jobs('pending')[0]['kind']=='discussion'
    f.drain()
    before=f.m['mq_note_versions'](f.context['threads'])
    note.update(body='Changed alongside the new head',updated_at='2026-10-21T00:00:00Z')
    f.context['head']='b'*40
    f.m['mq_inventory'](f.config,f.q)
    pending=f.q.jobs('pending')
    assert len(pending)==1 and pending[0]['kind']=='code'
    assert pending[0]['head']=='b'*40 and pending[0]['reviewers']==['claude','codex']
    assert pending[0]['source']['note_delta']=={
        'before':before,'after':f.m['mq_note_versions'](f.context['threads'])}




@pytest.mark.parametrize('change',['source','server','repository','mr','error','missing_result'])
def test_own_output_proof_requires_exact_native_target_and_success(flow,change):
    f=flow;f.results['codex']=domain(actions=[{'kind':'finding','key':'one','body':'A real fixture issue'}])
    job=automatic(f,reviewers=['codex']);f.step();active=f.q.job(job['id']);stage=active['stages'][0]
    item=next(i for i in f.items[stage['turn_id']] if i.get('tool')=='create_merge_request_thread')
    if change=='source':f.items[stage['turn_id']][0]['clientId']='foreign'
    if change=='server':item['server']='different'
    if change=='repository':item['arguments']['project_id']='99'
    if change=='mr':item['arguments']['merge_request_iid']='99'
    if change=='error':item['error']={'message':'uncertain response'}
    if change=='missing_result':item['result']=None
    if change=='source':
        with pytest.raises(RuntimeError,match='native input changed'):
            f.m['mq_observe_outputs'](f.config,f.q,active,stage)
    else:f.m['mq_observe_outputs'](f.config,f.q,active,stage)
    assert not f.q.mr(11,82).get('own_outputs')
    assert len(f.context['threads'])==1 # A real fixture send exists, but is not presumed own activity.




def test_fenced_question_keeps_exact_native_anchor_and_accepts_answer_after_restart(flow):
    from test_codex_gitlab_queue import compact
    f=flow;question='Aprova a regra abaixo?\n```diff\n-old\n+new\n```\nResponda sim ou não.'
    f.results['codex']=domain(outcome='question',question=question)
    job=automatic(f,reviewers=['codex']);f.drain();hold=f.q.mr(11,82)['hold']
    assert hold['question']==question
    source=human_turn(f,'Use a regra nova e continue')
    result=domain(assessment={'kind':'answer','summary':'Use the new rule',
        'text_basis':source['texts'],'scope':{'effects':['finding'],'discussions':[]},'question_anchor':hold['anchor']})
    f.items[source['turn_id']].append({'type':'agentMessage','id':'answer-final','phase':'final_answer','text':'Estado da revisão: concluída\nCommit revisado: '+'a'*40})
    reopened=f.m['MonitorQueue'](f.config)
    try:f.m['mq_intake'](f.config,reopened,reopened.mr(11,82))
    finally:reopened.close()
    f.results['codex']=domain();f.drain()
    assert f.q.mr(11,82)['hold'] is None
    assert f.q.mr(11,82)['hold_history'][0]['question']==question
    assert f.q.job(job['id'])['state']=='completed'


@pytest.mark.parametrize('value',['01','7.0',' 7','-1','1e0',True,None])
def test_only_canonical_mcp_numeric_ids_are_normalized(module,value):
    note={'id':'12','body':'Actual note','author':{'id':'7'},'created_at':'2026-10-22T00:00:00Z',
          'updated_at':'2026-10-22T00:00:00Z','system':False,'resolved':False}
    assert module['mq_mcp_note_versions']([{'id':'d','notes':[note]}])[0]['author_id']==7
    with pytest.raises(RuntimeError):module['monitor_note'](note,'d') # REST reader stays unchanged.
    note['id']=value
    with pytest.raises(RuntimeError):module['mq_mcp_note_versions']([{'id':'d','notes':[note]}])


def test_text_only_resolution_has_no_invented_revision_receipt(flow):
    from test_codex_gitlab_queue import resolution_fixture
    f=flow;f.results['codex']=domain(actions=[resolution_fixture(f)])
    job=automatic(f,reviewers=['codex']);f.drain()
    assert all(n.get('resolved') for n in f.context['threads'][0]['notes'])
    saved=f.q.job(job['id']);own=f.q.mr(11,82)['own_outputs']
    assert own and all(value is None for value in own.values()) # reply only, no guessed resolution delta
    resolve=next(i for i in f.items[saved['stages'][0]['turn_id']] if i.get('tool')=='resolve_merge_request_thread')
    assert f.m['mq_tool_payload'](resolve['result']) is None
    assert not f.q.db.execute("SELECT name FROM sqlite_master WHERE name='effects'").fetchall()


def native_hold(f,reviewers=None):
    f.results['codex']=domain(outcome='question',question='Qual regra devo usar?')
    job=automatic(f,reviewers=reviewers or ['codex']);f.drain()
    return job,f.q.mr(11,82)['hold']


def native_answer(f,text='Use a regra atual e continue',final=None,**options):
    source=human_turn(f,text,**options)
    f.items[source['turn_id']].append({'type':'agentMessage','id':'final-'+source['turn_id'],
        'phase':'final_answer','text':final or 'Revisei o código e as discussões.\nEstado da revisão: concluída\nCommit revisado: '+'a'*40})
    return source


@pytest.mark.parametrize('text,options',[
    ('responda na thread que a CSP foi corrigida e que o apontamento de memoização não procede, e marque como resolvida',{}),
    ('explique a CSP',{}),('prefiro a regra atual',{}),('publique?',{}),('publiquew',{}),
    ('publique',{'mixed':True}),('publique',{'automatic':True})])
def test_normal_post_review_messages_are_never_queued_or_classified(flow,monkeypatch,text,options):
    f=flow;job=automatic(f);f.drain()
    f.context['head']='b'*40
    source=native_answer(f,text,final='Estado da revisão: concluída\nCommit revisado: '+'b'*40,**options)
    before=copy.deepcopy(f.q.jobs());launches=f.launched.copy()
    def forbidden(*a,**kw):raise AssertionError('ordinary chat was read/classified')
    monkeypatch.setitem(f.m,'mq_human_candidates',forbidden)
    monkeypatch.setitem(f.m,'mq_session_candidates',forbidden)
    monkeypatch.setitem(f.m,'mq_inventory',lambda *a:True)
    monkeypatch.setitem(f.m,'monitor_is_open',lambda *a:False)
    import time
    f.config['_cycle_deadline']=time.monotonic()+10
    f.m['mq_scan'](f.config,f.q)
    assert f.q.jobs()==before and f.launched==launches and f.sends==[]
    assert f.q.mr(11,82)['reviewed_head']=='a'*40
    assert source['turn_id'] not in {s['turn_id'] for s in f.q.job(job['id'])['stages']}


def test_native_completion_preserves_original_final_and_progresses_after_restart(flow,monkeypatch):
    _,skill=installed_files(flow,monkeypatch)
    f=flow;job,hold=native_hold(f);original=copy.deepcopy(f.q.job(job['id'])['stages'][0])
    skill.write_text(skill.read_text()+'\nNew guidance.\n')
    source=native_answer(f)
    reopened=f.m['MonitorQueue'](f.m['mq_config'](f.config_path))
    assert reopened.mr(11,82)['hold']==hold
    try:f.m['mq_intake'](f.config,reopened,reopened.mr(11,82))
    finally:reopened.close()
    saved=f.q.job(job['id']);stage=saved['stages'][0]
    assert {k:v for k,v in stage.items() if k!='continuations'}==original
    assert len(stage['continuations'])==1 and stage['continuations'][0]['source']==source
    assert f.q.mr(11,82)['hold'] is None and f.q.mr(11,82)['reviewed_head'] is None
    f.m['mq_intake'](f.config,f.q,f.q.mr(11,82));f.drain()
    assert f.launched==['codex'] and len(f.q.jobs())==1 and f.sends==[]
    assert f.q.job(job['id'])['state']=='completed' and f.q.mr(11,82)['reviewed_head']=='a'*40
    status=f.m['mq_job_status'](f.q.job(job['id']))['stages'][0]
    assert status['result']['outcome']=='complete' and status['original_result']['outcome']=='question'


@pytest.mark.parametrize('case',['generic','insufficient','malformed','interrupted','failed','running','mixed','automatic','question','w','ambiguous','foreign-context','changed-question'])
def test_native_question_rejects_non_review_or_unproven_continuations(flow,case):
    f=flow;job,hold=native_hold(f)
    source=native_answer(f,'Use a regra atual?' if case=='question' else 'Continuew' if case=='w' else 'Continue',
        final='Explicação sem conclusão de revisão.' if case in {'generic','insufficient'} else
              'Estado da revisão: concluída' if case=='malformed' else None,
        mixed=case=='mixed',automatic=case=='automatic')
    if case in {'interrupted','failed','running'}:
        f.turns[source['session']][0]['status']='inProgress' if case=='running' else case
    if case=='ambiguous':f.items[source['turn_id']].append(copy.deepcopy(f.items[source['turn_id']][-1]))
    if case=='foreign-context':f.chats[source['session']]['cwd']='/foreign'
    if case=='changed-question':
        with f.q.atomic():
            r=f.q.mr(11,82);r['hold']['question']='changed';f.q.put_mr(r)
    before=f.q.job(job['id'])
    if case in {'foreign-context','changed-question'}:
        with pytest.raises(RuntimeError):f.m['mq_intake'](f.config,f.q,f.q.mr(11,82))
    else:f.m['mq_intake'](f.config,f.q,f.q.mr(11,82))
    assert f.q.job(job['id'])==before and f.q.mr(11,82)['hold'] is not None
    assert f.q.mr(11,82)['reviewed_head'] is None and f.sends==[] and f.launched==['codex']


@pytest.mark.parametrize('reuse_anchor',[False,True])
def test_followup_questions_are_consumed_in_native_causal_order(flow,reuse_anchor):
    f=flow;job,hold=native_hold(f)
    first=native_answer(f,final='Estado da revisão: aguardando resposta\nQual opção complementar usar?')
    second=native_answer(f,'Use a segunda opção e continue')
    if reuse_anchor:f.items[second['turn_id']][-1]['id']=f.items[first['turn_id']][-1]['id']
    f.m['mq_intake'](f.config,f.q,f.q.mr(11,82))
    next_hold=f.q.mr(11,82)['hold']
    assert next_hold['turn_id']==first['turn_id'] and next_hold['question']=='Qual opção complementar usar?'
    assert f.q.mr(11,82)['hold_history'][0]['native_anchor']==hold['native_anchor']
    f.m['mq_intake'](f.config,f.q,f.q.mr(11,82));f.drain()
    assert f.q.mr(11,82)['hold'] is None and f.q.job(job['id'])['state']=='completed'
    assert [o['source']['turn_id'] for o in f.q.job(job['id'])['stages'][0]['continuations']]==[first['turn_id'],second['turn_id']]
    assert f.launched==['codex']


def test_answer_observation_does_not_steal_occupied_automatic_slot(flow):
    f=flow;job,hold=native_hold(f,reviewers=['codex','claude'])
    other=f.q.enqueue(11,90,source_key='busy-mr',kind='code',head='a'*40,source={'origin':'automatic'},context=f.context)
    busy=f.q.reserve({11});assert busy['id']==other['id']
    native_answer(f);f.m['mq_intake'](f.config,f.q,f.q.mr(11,82))
    assert f.q.reserve({11})['id']==busy['id'] and f.launched==['codex']
    f.q.finish(busy,'fixture terminal');f.drain()
    assert f.launched==['codex','claude'] and f.q.job(job['id'])['state']=='completed'
    assert 'Revisei o código' in f.q.job(job['id'])['stages'][1]['input']


def test_resumed_review_failure_runs_remaining_reviewer_and_retries_only_failure(flow):
    f=flow;job,hold=native_hold(f,reviewers=['codex','claude'])
    native_answer(f,final='Falha no teste.\nEstado da revisão: não concluída')
    f.m['mq_intake'](f.config,f.q,f.q.mr(11,82));f.drain()
    saved=f.q.job(job['id'])
    assert f.q.mr(11,82)['hold'] is None and saved['wait_reason']=='reviewer_retry'
    assert saved['review_attempt']['reviewers']==['codex'] and f.launched==['codex','claude']
    assert f.m['mq_effective_stage'](saved['stages'][0])['state']=='failed'
    assert saved['stages'][0]['result']['outcome']=='question' and f.sends==[]


@pytest.mark.parametrize('context_change',['newhead','closed','merged'])
def test_genuine_held_completion_settles_changed_context_without_old_checkpoint(flow,context_change):
    f=flow;job,hold=native_hold(f)
    head='b'*40 if context_change=='newhead' else 'a'*40
    native_answer(f,final='Estado da revisão: concluída\nCommit revisado: '+head)
    if context_change=='newhead':f.context.update(head=head);f.context['mr']['sha']=head
    else:f.context['mr']['state']=context_change
    f.m['mq_intake'](f.config,f.q,f.q.mr(11,82));f.drain()
    assert f.q.mr(11,82)['hold'] is None and f.q.mr(11,82)['reviewed_head'] is None
    assert f.q.job(job['id'])['outcome']=='context changed; completed publications preserved' and f.sends==[]


def claude_answer(f,hold,*,parent=None,sealed=True,text=None):
    import uuid
    target=next((Path(f.config['claude_home'])/'projects').glob('*/'+hold['session']+'.jsonl'))
    source,final=str(uuid.uuid4()),str(uuid.uuid4())
    rows=[{'type':'user','uuid':source,'parentUuid':parent or hold['native_anchor'],'sessionId':hold['session'],
        'cwd':f.config['cwd'],'message':{'content':'Use a regra atual e continue'}},
        {'type':'assistant','uuid':final,'parentUuid':source,'sessionId':hold['session'],
         'message':{'id':'msg-'+final,'stop_reason':'end_turn','content':[{'type':'text','text':text or
              'Estado da revisão: concluída\nCommit revisado: '+'a'*40}]}}]
    if sealed:rows.append({'type':'system','subtype':'turn_duration','uuid':str(uuid.uuid4()),'parentUuid':final,'sessionId':hold['session']})
    with target.open('a') as stream:
        for row in rows:stream.write(json.dumps(row)+'\n')
    return source,final


@pytest.mark.parametrize('case',['actual','sibling','unsealed'])
def test_claude_held_continuation_requires_sealed_actual_ancestry(flow,case):
    f=flow;f.results['claude']=domain(outcome='question',question='Qual regra devo usar?')
    job=automatic(f);f.drain();hold=f.q.mr(11,82)['hold']
    original=f.q.job(job['id'])['stages'][0]
    source,final=claude_answer(f,hold,parent=original['source_id'] if case=='sibling' else None,sealed=case!='unsealed')
    f.m['mq_intake'](f.config,f.q,f.q.mr(11,82))
    if case=='actual':
        assert f.q.mr(11,82)['hold'] is None
        f.drain();saved=f.q.job(job['id'])
        assert saved['state']=='completed' and f.launched==['claude','codex']
        assert saved['stages'][0]['continuations'][0]['source']['source_id']==source
    else:
        assert f.q.mr(11,82)['hold']==hold and f.q.job(job['id'])['stages'][0]==original
        assert f.launched==['claude']
    assert f.sends==[]




@pytest.mark.parametrize('case',['original-input','original-final','foreign-chat'])
def test_new_question_requires_unchanged_original_native_identity(flow,case):
    f=flow;job,hold=native_hold(f)
    if case=='original-input':f.items[hold['turn_id']][0]['content'][0]['text']='tampered input'
    elif case=='original-final':f.items[hold['turn_id']][-1]['text']+=' changed final'
    else:
        import uuid
        other=str(uuid.uuid4());f.chats[other]={'id':other,'cwd':f.config['cwd'],'projectId':None}
        f.turns[other]=[]
        with f.q.atomic():
            r=f.q.mr(11,82);r['chats']['codex']=other;f.q.put_mr(r)
    native_answer(f)
    before=f.q.job(job['id'])
    if case=='foreign-chat':f.m['mq_intake'](f.config,f.q,f.q.mr(11,82))
    else:
        with pytest.raises(RuntimeError,match='original held native'):f.m['mq_intake'](f.config,f.q,f.q.mr(11,82))
    assert f.q.job(job['id'])==before and f.q.mr(11,82)['hold']==hold and f.sends==[]


def test_question_continuation_transaction_rolls_back_and_recovers_without_duplicate(flow,monkeypatch):
    f=flow;job,hold=native_hold(f);native_answer(f)
    save=type(f.q).save
    def interrupted(self,value):
        save(self,value)
        if value['id']==job['id'] and value['stages'][0].get('continuations'):
            raise OSError('crash before observation commit')
    before=(f.q.jobs(),f.q.mrs())
    monkeypatch.setattr(type(f.q),'save',interrupted)
    with pytest.raises(OSError,match='observation commit'):f.m['mq_intake'](f.config,f.q,f.q.mr(11,82))
    assert (f.q.jobs(),f.q.mrs())==before
    monkeypatch.setattr(type(f.q),'save',save)
    f.m['mq_intake'](f.config,f.q,f.q.mr(11,82));f.drain()
    assert len(f.q.job(job['id'])['stages'][0]['continuations'])==1 and f.q.mr(11,82)['hold'] is None
    assert f.launched==['codex'] and f.sends==[]


def test_claude_unrelated_leaf_marker_does_not_seal_an_unfinished_answer(flow):
    f=flow;f.results['claude']=domain(outcome='question',question='Qual regra devo usar?')
    job=automatic(f);f.drain();hold=f.q.mr(11,82)['hold']
    claude_answer(f,hold,sealed=False)
    path=next((Path(f.config['claude_home'])/'projects').glob('*/'+hold['session']+'.jsonl'))
    with path.open('a') as stream:
        stream.write(json.dumps({'type':'last-prompt','sessionId':hold['session'],
            'leafUuid':hold['native_anchor'],'lastPrompt':'Use a regra atual e continue'})+'\n')
    before=f.q.job(job['id']);f.m['mq_intake'](f.config,f.q,f.q.mr(11,82))
    assert f.q.job(job['id'])==before and f.q.mr(11,82)['hold']==hold and f.sends==[]




@pytest.mark.parametrize('limit',['pages','earlier-replies'])
def test_native_hold_observation_keeps_causal_progress_across_bounded_cycles(flow,monkeypatch,limit):
    f=flow;job,hold=native_hold(f)
    first=native_answer(f,'explique a regra',final='Explicação sem conclusão de revisão.')
    second=native_answer(f,'prefiro esta regra',final='Preferência anotada.')
    sufficient=native_answer(f)
    original=f.m['monitor_native'];calls=[];allow=[2];spent=[0]
    ordered=copy.deepcopy(f.turns[hold['session']])
    def bounded(c,method,params,**kw):
        if limit=='pages' and method=='thread/turns/list':
            if spent[0]>=allow[0]:raise f.m['MonitorCycleYield']('page share exhausted')
            spent[0]+=1;index=int(params.get('cursor','0'));calls.append(index)
            return {'data':[ordered[index]],'nextCursor':str(index+1) if index+1<len(ordered) else None}
        if limit=='earlier-replies' and method=='thread/items/list' and params['turnId'] in {first['turn_id'],second['turn_id']}:
            if spent[0]>=1:raise f.m['MonitorCycleYield']('reply share exhausted')
            spent[0]+=1;calls.append(params['turnId'])
        return original(c,method,params,**kw)
    monkeypatch.setitem(f.m,'monitor_native',bounded)
    with pytest.raises(f.m['MonitorCycleYield']):f.m['mq_intake'](f.config,f.q,f.q.mr(11,82))
    assert f.q.mr(11,82)['hold']==hold and f.launched==['codex']
    reopened=f.m['MonitorQueue'](f.config);spent[0]=0
    try:f.m['mq_intake'](f.config,reopened,reopened.mr(11,82))
    finally:reopened.close()
    assert f.q.mr(11,82)['hold'] is None
    expected=[0,1,2,3] if limit=='pages' else [first['turn_id'],second['turn_id']]
    assert calls==expected
    f.drain();saved=f.q.job(job['id'])
    assert saved['state']=='completed' and saved['stages'][0]['continuations'][0]['source']==sufficient
    assert f.launched==['codex'] and f.sends==[]


@pytest.mark.parametrize('provider',['codex','claude'])
def test_explicit_restart_uses_current_native_question_and_ignores_earlier_manual_context(flow,provider,monkeypatch):
    f=flow
    _,skill=installed_files(f,monkeypatch)
    f.context['threads']=[{'id':'original','notes':[discussion_note()]}]
    f.results[provider]=domain(outcome='question',question='Qual regra devo usar?')
    job=automatic(f,reviewers=[provider]);f.drain();hold=f.q.mr(11,82)['hold']
    if provider=='codex':
        native_answer(f,'explique a regra',final='Explicação sem conclusão de revisão.')
        native_answer(f,final='Estado da revisão: aguardando resposta\nQual opção complementar usar?')
    else:
        claude_answer(f,hold,text='Explicação sem conclusão de revisão.')
        claude_answer(f,hold,text='Estado da revisão: aguardando resposta\nQual opção complementar usar?')
    f.m['mq_intake'](f.config,f.q,f.q.mr(11,82));current=f.q.mr(11,82)['hold']
    assert current['question']=='Qual opção complementar usar?'
    original=f.q.job(job['id']);assert original['stages'][0]['result']['question']==hold['question']
    skill.write_text(skill.read_text()+'\nNew round.\n')
    result=f.m['mq_restart_review'](f.config,job['id'],hold['stage_id'],'explicit new review')
    assert result['restarted'] and f.q.mr(11,82)['hold'] is None
    saved=f.q.job(job['id'])
    assert saved['stages']==[] and saved['rounds'][-1]['stages']==original['stages']
    assert saved['rounds'][-1]['retirement']['question']==current and f.sends==[]
    assert f.m['mq_restart_review'](f.config,job['id'],hold['stage_id'],'explicit new review')==result
    f.context['threads']=[]
    f.results[provider]=domain();f.drain()
    done=f.q.job(job['id'])
    assert done['state']=='completed'
    assert done['stages'][0]['instructions_version']!=original['stages'][0]['instructions_version']






def test_transient_native_revalidation_retries_same_sufficient_answer(flow,monkeypatch):
    f=flow;job,hold=native_hold(f);source=native_answer(f)
    native=f.m['monitor_native'];reads=[]
    def unavailable(c,method,params,**kw):
        if method=='thread/read':
            reads.append(params['threadId'])
            if len(reads)==2:raise RuntimeError('temporary native read failure')
        return native(c,method,params,**kw)
    monkeypatch.setitem(f.m,'monitor_native',unavailable)
    import time
    f.config['_cycle_deadline']=time.monotonic()+10
    monkeypatch.setitem(f.m,'monitor_is_open',lambda *a:False)
    f.m['mq_scan'](f.config,f.q)
    assert f.q.mr(11,82)['hold']==hold and not f.q.job(job['id'])['stages'][0].get('continuations')
    reopened=f.m['MonitorQueue'](f.config)
    try:f.m['mq_scan'](f.config,reopened)
    finally:reopened.close()
    f.drain();saved=f.q.job(job['id'])
    assert saved['state']=='completed' and saved['stages'][0]['continuations'][0]['source']==source
    assert len(saved['stages'][0]['continuations'])==1 and f.launched==['codex'] and f.sends==[]
