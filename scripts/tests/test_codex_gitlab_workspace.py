"""Workspace hand-off through the real FIFO/adapters; native wires are fixtures."""
import copy
import json
from pathlib import Path
import subprocess
import uuid

import pytest

from test_codex_gitlab_queue import flow, module, domain, rendered, assessment, compact


@pytest.fixture
def project(flow, monkeypatch):
    f = flow
    base = Path(f.config['cwd'])
    roots = [str(base / ('source '+str(i))) for i in range(5)]
    for root in roots:
        Path(root).mkdir()
    identifier = str(uuid.uuid4())
    raw = dict(f.raw)
    for key in ('cwd','model','effort'):
        raw.pop(key)
    raw['analysis_config'] = 'analysis.toml'
    raw['codex_project_binding'] = {'id':identifier,'name':'workspace 7','roots':roots[:],
                                    'existing_threads':{}}
    analysis = base/'analysis.toml'
    analysis.write_text('codex_model="gpt-6.1-sol"\ncodex_effort="xhigh"\ncodex_project_name="workspace 7"\n')
    analysis.chmod(0o600)
    f.config_path.write_text(json.dumps(raw))
    f.config.clear()
    f.config.update(f.m['mq_config'](f.config_path))
    native = f.m['monitor_native']
    claude = f.m['mq_claude_command']
    f.live = {'id':identifier,'name':'workspace 7','roots':roots}
    f.wire, f.claude_wire = [], []
    def wire(config, method, params, **kwargs):
        f.wire.append((method,copy.deepcopy(params)))
        if method == 'project/list':
            return {'data':[{**f.live,'roots':[{'path':p} for p in f.live['roots']]}], 'nextCursor':None}
        if method == 'mcpServer/tool/call':
            if params['tool'] == 'list_projects':
                result={'schemaVersion':2,'projects':[{'projectKind':'local','hostId':'local',
                    'label':'workspace 7','projectId':identifier,'path':f.live['roots'][0]}]}
            else:
                assert params['tool'] == 'move_thread_to_project'
                result=params['arguments']
            return {'content':[{'type':'text','text':json.dumps(result)}]}
        return native(config,method,params,**kwargs)
    def cli(config, args):
        if args[0] == '--print':
            f.claude_wire.append((config['cwd'],args[:]))
        return claude(config,args)
    monkeypatch.setitem(f.m,'monitor_native',wire)
    monkeypatch.setitem(f.m,'mq_claude_command',cli)
    return f


def enqueue(f, key='one', kind='code'):
    return f.q.enqueue(11,82,source_key=key,kind=kind,head='a'*40,
        source={'origin':'automatic'},context=copy.deepcopy(f.context))


def additional(args):
    start=args.index('--add-dir')+1
    end=next(i for i in range(start,len(args)) if args[i].startswith('--'))
    return args[start:end]


@pytest.mark.parametrize('model,expected',[(None,'claude-opus-5-5'),('claude-sonnet-5-5','claude-sonnet-5-5')])
def test_claude_default_and_toml_override_reach_native_cli(project,model,expected):
    f=project
    analysis=f.config_path.parent/'analysis.toml'
    if model is not None:
        with analysis.open('a') as stream:stream.write('claude_model='+json.dumps(model)+'\n')
    loaded=f.m['mq_activate'](f.m['mq_config'](f.config_path),replace=True)
    f.q.close()
    f.q=f.m['MonitorQueue'](loaded)
    f.config.clear();f.config.update(loaded)
    enqueue(f);f.drain()
    args=f.claude_wire[0][1]
    assert args.count('--model')==1
    assert args[args.index('--model')+1]==expected
    assert f.q.jobs()[0]['state']=='completed'
    assert f.sends==[]


@pytest.mark.parametrize('model,effort',[('gpt-6.1-sol','xhigh'),('gpt-6-astra','medium')])
def test_codex_toml_settings_reach_native_dispatch(project,model,effort):
    f=project
    analysis=f.config_path.parent/'analysis.toml'
    analysis.write_text('codex_model='+json.dumps(model)+'\ncodex_effort='+json.dumps(effort)+
                        '\ncodex_project_name="workspace 7"\n')
    loaded=f.m['mq_activate'](f.m['mq_config'](f.config_path),replace=True)
    f.q.close()
    f.q=f.m['MonitorQueue'](loaded)
    f.config.clear();f.config.update(loaded)
    enqueue(f);f.drain()
    starts=[p for method,p in f.wire if method=='thread/start']
    turns=[p for method,p in f.wire if method=='turn/start']
    assert len(starts)==len(turns)==1
    assert starts[0]['model']==turns[0]['model']==model
    assert starts[0]['config']['model_reasoning_effort']==turns[0]['effort']==effort
    job=f.q.jobs()[0]
    codex=next(stage for stage in job['stages'] if stage['reviewer']=='codex')
    assert codex['model_selection']=={'model':model,'effort':effort}
    assert job['state']=='completed'
    assert f.sends==[]


def test_same_five_roots_reach_both_real_dispatchers_without_global_writes(project):
    f=project
    config_before=f.config_path.read_bytes()
    native_before=(Path(f.config['codex_home'])/'config.toml').read_bytes()
    enqueue(f)
    f.drain()
    assert f.launched == ['claude','codex']
    job=f.q.jobs()[0]
    roots=f.live['roots']
    assert job['workspace']['roots'] == roots
    assert f.claude_wire[0][0] == roots[0]
    assert additional(f.claude_wire[0][1]) == roots[1:]
    args=f.claude_wire[0][1]
    assert '--setting-sources' in args and args[args.index('--setting-sources')+1] == ''
    assert str(f.q.path.parent/'inputs') not in additional(args)
    settings=json.loads(args[args.index('--settings')+1])
    assert settings['sandbox'] == {'enabled':False}
    assert 'Bash' in args and 'Read,Grep,Glob,Bash,Edit,Write' in args
    starts=[p for method,p in f.wire if method=='thread/start']
    assert starts[0]['runtimeWorkspaceRoots'] == roots
    assert starts[0]['permissions'] == ':danger-full-access'
    assert starts[0]['config']['features.network_proxy'] is False
    for stage in job['stages']:
        data=stage['input_context']
        assert data['workspace'] == job['workspace']
    assert f.config_path.read_bytes() == config_before
    assert (Path(f.config['codex_home'])/'config.toml').read_bytes() == native_before
    assert f.sends == []


def test_folder_addition_during_round_and_restart_only_changes_the_next_round(project):
    f=project; first=enqueue(f)
    f.step()
    saved=f.q.job(first['id'])['workspace']
    extra=Path(f.config['cwd']).parent/'new folder';extra.mkdir()
    f.live['roots'].append(str(extra))
    reopened=f.m['MonitorQueue'](f.config)
    try:
        for _ in range(10):
            if not f.step(reopened):break
        else:pytest.fail('restarted round did not terminate')
    finally:reopened.close()
    first=f.q.job(first['id'])
    assert first['workspace'] == saved
    assert f.launched == ['claude','codex']
    assert len([p for method,p in f.wire if method=='project/list']) == 1
    assert [p for method,p in f.wire if method=='thread/start'][0]['runtimeWorkspaceRoots'] == saved['roots']
    old=f.q.mr(11,82)['chats']['codex']
    enqueue(f,'two');f.drain()
    record=f.q.mr(11,82)
    assert record['chats']['codex'] != old
    assert record['codex_contexts'][old]['roots'] == saved['roots']
    assert f.q.jobs()[1]['workspace']['roots'] == f.live['roots']
    assert f.launched == ['claude','codex','claude','codex']


def native_human(f, session, text, result=None):
    turn=str(uuid.uuid4());source_id='human-'+turn
    f.turns[session].insert(0,{'id':turn,'status':'completed'})
    f.items[turn]=[{'type':'userMessage','id':source_id,'content':[{'type':'text','text':text}]}]
    if result:
        f.items[turn].append({'type':'agentMessage','id':'final-'+turn,'phase':'final_answer','text':compact(result)})
    return {'origin':'human','provider':'codex','session':session,'turn_id':turn,
        'source_id':source_id,'texts':[text],'cwd':f.chats[session]['cwd'],
        'project_id':f.chats[session]['projectId'],'mixed':False,'automated':False}


def test_original_codex_hold_context_survives_later_project_folder_change(project):
    f=project;f.results['codex']=domain(outcome='question',question='Qual regra devo usar?')
    original=enqueue(f);f.drain();hold=f.q.mr(11,82)['hold'];old=hold['session']
    frozen=copy.deepcopy(f.q.job(original['id'])['workspace'])
    extra=Path(f.config['cwd']).parent/'added';extra.mkdir();f.live['roots'].append(str(extra))
    native_human(f,old,'preciso explicar melhor a regra')
    before=f.q.jobs();f.m['mq_intake'](f.config,f.q,f.q.mr(11,82))
    assert f.q.jobs()==before and f.q.mr(11,82)['hold']==hold
    source=native_human(f,old,'use a regra atual e continue')
    f.items[source['turn_id']].append({'type':'agentMessage','id':'answer-final','phase':'final_answer',
        'text':'Estado da revisão: concluída\nCommit revisado: '+'a'*40})
    f.m['mq_intake'](f.config,f.q,f.q.mr(11,82));f.drain()
    assert f.q.mr(11,82)['hold'] is None and f.q.mr(11,82)['chats']['codex']==old
    assert f.q.job(original['id'])['workspace']==frozen and frozen['roots']!=f.live['roots']
    assert f.sends==[] and len(f.q.jobs())==1


def test_stale_missing_folder_does_not_block_current_project_read(project):
    f=project
    removed=Path(f.live['roots'].pop())
    removed.rmdir()
    fresh=f.m['mq_config'](f.config_path)
    job=enqueue(f)
    f.drain()
    assert f.q.job(job['id'])['state'] == 'completed'
    assert f.q.job(job['id'])['workspace']['roots'] == f.live['roots']
    assert fresh['codex_project_binding']['roots'][-1] == str(removed)


def test_same_name_different_project_is_not_authorized(project):
    f=project;f.live['id']=str(uuid.uuid4())
    enqueue(f)
    with pytest.raises(RuntimeError,match='native project identity changed'):
        f.step()
    assert f.launched == [] and f.sends == []


def test_claude_file_tool_metadata_grants_do_not_include_main_checkout_code(flow):
    f=flow;base=Path(f.config['cwd']); main=base/'main';work=base/'worktree'
    subprocess.run(['git','init','-q',str(main)],check=True)
    subprocess.run(['git','-C',str(main),'-c','user.name=Fixture','-c','user.email=fixture@example.invalid',
        'commit','-q','--allow-empty','-m','Fixture'],check=True)
    subprocess.run(['git','-C',str(main),'worktree','add','--detach',str(work),'HEAD'],
                   check=True,capture_output=True,text=True)
    roots=[str(work)]
    metadata=f.m['mq_git_metadata'](roots)
    assert str(main/'.git') in metadata and str(main) not in metadata
    config={**f.config,'_workspace':{'roots':roots,'git_metadata':metadata},'_workspace_write':True}
    args=f.m['mq_claude_arguments'](config,'fixture','name')
    settings=json.loads(args[args.index('--settings')+1])
    assert settings['sandbox'] == {'enabled':False}
    assert 'Edit(/'+str(main)+'/**)' not in args
    assert all('Edit(/'+path+'/**)' in args for path in metadata)
    assert '--add-dir' not in args


@pytest.mark.parametrize('writable',[False,True])
def test_codex_profile_verification_is_exact_for_launch_purpose(flow,writable):
    f=flow;c={**f.config,'_workspace_write':writable}
    expected={'id':':danger-full-access','extends':None} if writable else {
        'id':f.m['MQ_PERMISSION_PROFILE'],'extends':':read-only'}
    f.m['mq_verify_permission_selection'](c,{'activePermissionProfile':expected})
    other={'id':f.m['MQ_PERMISSION_PROFILE'],'extends':':read-only'} if writable else {
        'id':':danger-full-access','extends':None}
    with pytest.raises(RuntimeError,match='reviewer permission profile'):
        f.m['mq_verify_permission_selection'](c,{'activePermissionProfile':other})


def test_claude_does_not_copy_global_extra_folders_or_hooks(flow):
    f=flow
    home=Path(f.config['claude_home']);home.mkdir()
    source={'model':'original-model','effortLevel':'high','permissions':{'additionalDirectories':['/not-workspace']},
            'hooks':{'PreToolUse':[{'command':'unexpected'}]}}
    (home/'settings.json').write_text(json.dumps(source))
    job=enqueue(f);job=f.q.reserve({11})
    config=f.m['mq_workspace'](f.config,f.q,job)
    args=f.m['mq_claude_arguments'](config,'fixture','name')
    settings=json.loads(args[args.index('--settings')+1])
    assert settings['model'] == 'original-model' and settings['effortLevel'] == 'high'
    assert '/not-workspace' not in json.dumps(settings) and 'hooks' not in settings
    assert args[args.index('--setting-sources')+1] == ''
