"""Periodic consumer and native-Claude recovery regressions; no external services."""
import copy
import http.server
import json
from pathlib import Path
import subprocess
import threading
import time
import uuid

import pytest

from test_codex_gitlab_queue import assessment, domain, flow, human_turn, module, rendered, compact


def enqueue(f, iid=82):
    return f.q.enqueue(11,iid,source_key='periodic:'+str(iid),kind='code',head='a'*40,
        source={'origin':'automatic'},context=copy.deepcopy(f.context))


def quiet_scan(f, monkeypatch):
    monkeypatch.setitem(f.m,'mq_inventory',lambda *a:True)
    monkeypatch.setitem(f.m,'mq_intake',lambda *a:None)




@pytest.mark.parametrize('custom',[False,True])
def test_native_default_and_custom_preferences_environment(module,tmp_path,monkeypatch,custom):
    m=module['mq_step'].__globals__;captured={}
    home=tmp_path/'custom' if custom else Path.home()/'.claude'
    monkeypatch.setenv('CLAUDE_CONFIG_DIR','/inherited/unwanted')
    def run(argv,**kw):
        captured.update(kw['env']);kw['stdout'].write('[]')
        return subprocess.CompletedProcess(argv,0)
    monkeypatch.setattr(subprocess,'run',run)
    config={'claude_home':str(home.resolve()),'claude_bin':'fixture','cwd':str(tmp_path),'native_timeout':2}
    assert m['mq_claude_command'](config,['agents','--json','--all'])=='[]'
    assert captured.get('CLAUDE_CONFIG_DIR')==(str(home.resolve()) if custom else None)


def test_post_launch_missing_service_inventory_never_releases_serial_capacity(flow,monkeypatch):
    original=flow.m['mq_service_command']
    def command(c,args):
        if args[0]=='systemctl':raise FileNotFoundError('service inventory unavailable after launch')
        return original(c,args)
    monkeypatch.setitem(flow.m,'mq_service_command',command)
    job=enqueue(flow)
    flow.step()
    saved=flow.q.job(job['id'])
    assert saved['stages'][0]['state']=='running'
    assert saved['stages'][0]['delivery']=='sending'
    assert flow.launched==['claude']


@pytest.mark.parametrize('first_failure',[False,True])
def test_successive_ticks_resume_same_stage_then_advance_and_exit(flow,monkeypatch,first_failure):
    quiet_scan(flow,monkeypatch);job=enqueue(flow)
    if first_failure:flow.results['claude']=RuntimeError('terminal provider failure')
    for expected in (['claude'],['claude','codex'],['claude','codex']):
        result=flow.tick()
        assert result['cycle']=='checked'
        assert flow.launched==expected
    assert flow.q.job(job['id'])['state']==('pending' if first_failure else 'completed')
    assert flow.q.job(job['id'])['wait_reason']==('reviewer_retry' if first_failure else None)
    assert flow.q.mr(11,82)['reviewed_head']=='a'*40


def test_ticks_with_active_reviewer_do_not_wait_or_start_another(flow,monkeypatch):
    quiet_scan(flow,monkeypatch);job=enqueue(flow)
    flow.tick()
    flow.service.populated=True
    flow.tick()
    flow.tick()
    assert flow.launched==['claude']
    assert flow.q.job(job['id'])['stages'][0]['state']=='running'
    flow.service.populated=False
    flow.tick()
    assert flow.launched==['claude','codex']




@pytest.mark.parametrize('stop_confirmed',[False,True])
def test_expired_owned_reviewer_only_progresses_after_stop_confirmation(flow,monkeypatch,stop_confirmed):
    quiet_scan(flow,monkeypatch);job=enqueue(flow)
    flow.tick()
    job=flow.q.job(job['id']);stage=job['stages'][0]
    flow.m['mq_update_stage'](flow.q,job,stage['id'],review_deadline=1)
    flow.service.populated=True
    original=flow.m['mq_service_command']
    stopped=[]
    def stop(c,args):
        if args[:3]==['systemctl','--user','stop']:
            stopped.append(stage['session'])
            if not stop_confirmed:return ''
        return original(c,args)
    monkeypatch.setitem(flow.m,'mq_service_command',stop)
    flow.tick()
    saved=flow.q.job(job['id'])
    assert stopped==[stage['session']]
    assert bool(saved['stages'][0]['cancel_requested_at'])
    assert saved['stages'][0]['state']==('failed' if stop_confirmed else 'running')
    assert flow.launched==(['claude','codex'] if stop_confirmed else ['claude'])




def test_acceptance_and_mr_ownership_commit_together(flow,monkeypatch):
    original=flow.m['mq_claude_accept']
    monkeypatch.setitem(flow.m,'mq_claude_accept',lambda *a:None)
    job=enqueue(flow);flow.step()
    job=flow.q.job(job['id']);stage=job['stages'][0]
    assert stage['session'] and stage['delivery']=='sending'
    monkeypatch.setitem(flow.m,'mq_claude_accept',original)
    put=flow.q.put_mr
    monkeypatch.setattr(flow.q,'put_mr',lambda r:(_ for _ in ()).throw(InterruptedError('registration crash')))
    with pytest.raises(InterruptedError):original(flow.config,flow.q,job,stage)
    saved=flow.q.job(job['id'])
    assert saved['stages'][0]['session']==stage['session']
    assert saved['stages'][0]['delivery']=='sending'
    assert flow.q.mr(11,82)['chats']=={}
    monkeypatch.setattr(flow.q,'put_mr',put)
    original(flow.config,flow.q,saved,saved['stages'][0])
    session=flow.q.job(job['id'])['stages'][0]['session']
    assert flow.q.mr(11,82)['chats']['claude']==session
    assert flow.q.mr(11,82)['claude_contexts'][session]==flow.config['cwd']


def test_existing_accepted_registration_is_repaired_idempotently(flow,monkeypatch):
    job=enqueue(flow);flow.step()
    # Model the old version's interruption between its separate acknowledgment and mapping commits.
    with flow.q.atomic():flow.q.put_mr({'repository_id':11,'iid':82,'chats':{},'hold':None})
    flow.step()
    saved=flow.q.job(job['id']);session=saved['stages'][0]['session']
    assert flow.q.mr(11,82)['chats']['claude']==session
    assert flow.q.mr(11,82).get('claude_history',[])==[]


def test_budget_before_launch_preserves_prepared_attempt(flow,monkeypatch):
    quiet_scan(flow,monkeypatch);job=enqueue(flow)
    original=flow.m['mq_service_command']
    def yield_before(c,args):raise flow.m['MonitorCycleYield']('before spawn')
    monkeypatch.setitem(flow.m,'mq_service_command',yield_before)
    result=flow.tick()
    saved=flow.q.job(job['id']);attempt=saved['stages'][0]['id']
    assert result['yielded'] and saved['stages'][0]['delivery']=='prepared'
    assert saved['stages'][0]['state']=='running' and flow.launched==[]
    monkeypatch.setitem(flow.m,'mq_service_command',original)
    flow.tick()
    assert flow.q.job(job['id'])['stages'][0]['id']==attempt
    assert flow.launched==['claude']


def test_ready_progression_precedes_inventory_that_uses_its_budget(flow,monkeypatch):
    quiet_scan(flow,monkeypatch);job=enqueue(flow)
    flow.tick()
    def slow(*args):
        assert flow.launched==['claude','codex']
        raise flow.m['MonitorCycleYield']('slow inventory')
    monkeypatch.setitem(flow.m,'mq_inventory',slow)
    flow.tick()
    assert flow.launched==['claude','codex']






def test_slow_human_intake_rotates_to_later_mr_on_next_cycle(flow,monkeypatch):
    with flow.q.atomic():
        flow.q.put_mr({'repository_id':11,'iid':1,'chats':{},'hold':{'question':'first'}})
        flow.q.put_mr({'repository_id':11,'iid':2,'chats':{},'hold':{'question':'original'}})
    seen=[]
    def intake(c,q,r):
        seen.append(r['iid'])
        if r['iid']==1:raise flow.m['MonitorCycleYield']('slow first MR')
    monkeypatch.setitem(flow.m,'mq_intake',intake)
    monkeypatch.setitem(flow.m,'mq_inventory',lambda *a:True)
    flow.tick()
    assert seen==[1]
    flow.tick()
    assert seen[:2]==[1,2]
    assert flow.q.mr(11,2)['hold']=={'question':'original'}


def test_partial_inventory_continues_after_slow_mr_without_restarting_page(flow,monkeypatch):
    pages=[];seen=[]
    class API:
        def __init__(self,*a,**kw):pass
        def project(self):return {'id':11}
        def pages(self,route,*,start_page=1):
            pages.append(start_page)
            yield [{'iid':1},{'iid':2}],True
    def context(c,iid,**kw):
        seen.append(iid)
        if iid==1:raise flow.m['MonitorCycleYield']('slow first MR')
        result=copy.deepcopy(flow.context);result['iid']=iid;result['mr']['iid']=iid
        return result
    monkeypatch.setitem(flow.m,'MonitorGitLab',API)
    monkeypatch.setitem(flow.m,'mq_context',context)
    with pytest.raises(flow.m['MonitorCycleYield']):flow.m['mq_inventory'](flow.config,flow.q)
    assert seen==[1] and pages==[1]
    assert flow.m['mq_inventory'](flow.config,flow.q)
    assert seen==[1,2] and pages==[1]
    assert flow.q.jobs('pending')[0]['iid']==2




@pytest.mark.parametrize('logged_in',[False,True])
def test_print_preflight_checks_login_and_manager_without_background_inventory(module,tmp_path,monkeypatch,logged_in):
    m=module['mq_step'].__globals__;operations=[]
    def command(c,args):
        operations.append(args[0]);assert args==['auth','status','--json']
        return json.dumps({'loggedIn':logged_in})
    monkeypatch.setitem(m,'mq_claude_command',command)
    monkeypatch.setitem(m,'mq_service_identity',lambda c:operations.append('manager'))
    if logged_in:
        m['mq_claude_preflight']({})
        assert operations==['auth','manager']
    else:
        with pytest.raises(RuntimeError,match='not authenticated'):m['mq_claude_preflight']({})
        assert operations==['auth']






@pytest.mark.parametrize('method',['GET'])
def test_http_deadline_bounds_trickling_response_not_only_socket_inactivity(module,monkeypatch,method):
    m=module['mq_step'].__globals__;stop=threading.Event();requests=[]
    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def respond(self):
            requests.append(self.command)
            if self.command=='POST':self.rfile.read(int(self.headers['Content-Length']))
            body=b'{"ok":true}'+b' '*30
            self.send_response(200);self.send_header('Content-Length',str(len(body)));self.end_headers()
            for byte in body:
                if stop.wait(.01):break
                try:self.wfile.write(bytes([byte]));self.wfile.flush()
                except (BrokenPipeError,ConnectionResetError):break
        do_GET=respond
        do_POST=respond
    server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler)
    worker=threading.Thread(target=server.serve_forever,daemon=True);worker.start()
    monkeypatch.setitem(m,'monitor_credential',lambda c:(f'http://127.0.0.1:{server.server_port}','fixture-token'))
    config={'http_timeout':.08,'max_response_bytes':1024,'_cycle_deadline':time.monotonic()+.12}
    api=m['MonitorGitLab'](config)
    started=time.monotonic()
    try:
        with pytest.raises(m['MonitorCycleYield']) as yielded:
            api.get('/fixture')
        assert time.monotonic()-started<.3
        assert yielded.value.issued is (method=='POST')
        assert requests==[method]
    finally:
        stop.set();server.shutdown();server.server_close();worker.join(2)










def test_completed_chat_is_not_read_for_new_messages(flow,monkeypatch):
    enqueue(flow);flow.drain();human_turn(flow,'explique a regra atual')
    def forbidden(*a,**kw):raise AssertionError('completed chat was scanned')
    monkeypatch.setitem(flow.m,'monitor_native',forbidden)
    before=flow.q.jobs();flow.m['mq_intake'](flow.config,flow.q,flow.q.mr(11,82))
    assert flow.q.jobs()==before and flow.sends==[]
