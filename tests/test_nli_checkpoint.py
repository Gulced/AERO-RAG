import json
import pytest
from src.verification.checkpoint import identity,load_or_create,save
import evaluation.nli_checkpoint_run as runner

def test_identity_mismatch_and_atomic_resume(tmp_path):
    dataset=tmp_path/'data.json';dataset.write_text('one');p=tmp_path/'checkpoint.json';i=identity(dataset,'development')
    state=load_or_create(p,i);state['results']['one']={'prediction':{'nli_label':'neutral'}};save(p,state)
    assert load_or_create(p,i)['results']['one']['prediction']['nli_label']=='neutral'
    dataset.write_text('two')
    with pytest.raises(ValueError,match='uyuşmuyor'):load_or_create(p,identity(dataset,'development'))
    assert not list(tmp_path.glob('.nli_checkpoint_*'))

def test_resume_skips_completed_and_no_partial_metrics(tmp_path,monkeypatch):
    from src.verification.checkpoint import load_or_create,save
    data=tmp_path/'input.json';cases=[{'id':str(i),'language':'tr','expected':'neutral','premise':'x','hypothesis':'test'} for i in range(3)];data.write_text(json.dumps({'examples':cases}))
    monkeypatch.setattr(runner,'ROOT',tmp_path);monkeypatch.setitem(runner.DATASETS,'development',data);seen=[]
    def stop(req):
        state=load_or_create(req['checkpoint_path'],req['identity']);x=req['items'][0];seen.append(x['id']);state['results'][x['id']]={'prediction':{'nli_label':'neutral'}};save(req['checkpoint_path'],state);raise RuntimeError('bellek')
    monkeypatch.setattr(runner,'run_worker',stop);out=runner.execute('development',2)
    assert out['completed']==1 and out['status']=='stopped'
    assert 'metrics' not in json.loads((tmp_path/'results/nli_checkpoint_development_78ce5d9.json').read_text())
    out=runner.execute('development',2);assert seen==['0','1'] and out['completed']==2

def test_checkpoint_detects_revision_and_group_changes(tmp_path):
    dataset=tmp_path/'data';dataset.write_text('same');p=tmp_path/'cp.json';old=identity(dataset,'development',3);save(p,load_or_create(p,old))
    with pytest.raises(ValueError):load_or_create(p,identity(dataset,'development',2))
    revised=json.loads(json.dumps(old));revised['config']['revision']='different'
    with pytest.raises(ValueError):load_or_create(p,revised)
