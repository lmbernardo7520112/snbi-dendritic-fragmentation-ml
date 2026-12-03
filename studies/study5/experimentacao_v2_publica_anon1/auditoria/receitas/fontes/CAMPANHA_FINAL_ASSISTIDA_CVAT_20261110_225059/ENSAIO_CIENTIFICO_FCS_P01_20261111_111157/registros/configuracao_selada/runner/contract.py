"""Pure contract and orchestration; no scientific imports."""
import hashlib, math, re
from pathlib import Path
SCOPE='STUDY5_FCS_LOCAL_1';RFRAMES=[65,66,73,74];IFRAMES=[82,83,91,92]
def digest(data):return hashlib.sha256(data).hexdigest()
def require(ok,message):
 if not ok:raise ValueError(message)
def read_verified(root,name,pins):
 root=Path(root).resolve();p=(root/name).resolve()
 require(p.is_relative_to(root) and name in pins,'unlisted input or path escape: '+name)
 data=p.read_bytes();require(digest(data)==pins[name],'hash mismatch: '+name);return data
def verify_files(root,pins):
 for name in pins:read_verified(root,name,pins)
 return len(pins)
def validate_design(roles,grid):
 base=roles['base_train_units'];records=roles['records'];ids=[b['id'] for b in base]
 require(len(base)==9 and len(set(ids))==9 and all(b['source']=='ESM1' for b in base),'nine distinct base ESM1 units required')
 require([b['weight_in_original_grouped_loss'] for b in base]==[.1]*8+[.2],'base weights')
 require(len(records)==8,'eight local records required')
 for role,frames in [('RESERVA_INTERNA_EXPOSTA',RFRAMES),('INTERVENCAO_INTERNA_EXPOSTA',IFRAMES)]:
  rr=[r for r in records if r['role_proposed']==role];require([r['frame'] for r in rr]==frames,'role/order drift')
  for r in rr:
   require(r['source']=='ESM4' and r['id']==f"P01_ESPACIAL_{r['frame']}",'local identity')
   require(r['context']==[683,236,1171,724] and r['positive_prompt_frozen']==[[928,490]] and r['negative_prompts_frozen']==[[975,510],[899,480]],'geometry/prompts drift')
   require([i['index'] for i in r['inputs']['B1']]==[r['frame']],'B1 window')
   require([i['index'] for i in r['inputs']['B2']]==list(range(r['frame']-2,r['frame']+3)),'B2 window')
 a={i['index'] for r in records if r['frame'] in RFRAMES for i in r['inputs']['B2']};b={i['index'] for r in records if r['frame'] in IFRAMES for i in r['inputs']['B2']}
 require(not a&b,'B2 source leakage');require(not roles['human_CVAT_points_used_as_training_labels_or_prompts'],'CVAT labels forbidden')
 require(len(grid)==20,'fixed budget requires 20 updates')
 for n,row in enumerate(grid,1):
  require(row['planned_optimizer_update_1_based']==n,'update order')
  require(row['base_units']==ids and row['base_weights']==[.05]*8+[.1],'base objective drift')
  require(len(row['extra_control_units'])==4 and all(u in ids for u in row['extra_control_units']),'control repeats base only')
  require(row['extra_supervision_units']==[f'P01_ESPACIAL_{i}' for i in IFRAMES],'intervention only')
  require(row['extra_weights']==[.125]*4,'extra objective drift')
  require(row['planned_physical_batch']==1 and row['planned_train_presentations']==13,'batch/budget drift')
 return {'updates':80,'train_forwards':1040,'reserve_forwards':16,'total_forwards':1056}
def slots(row,branch):
 require(branch in ('C','S'),'branch must be C or S')
 return list(zip(row['base_units'],row['base_weights']))+list(zip(row['extra_control_units' if branch=='C' else 'extra_supervision_units'],row['extra_weights']))
def run_branch(backend,grid,branch,reserve):
 require(len(grid)==20 and len(reserve)==4 and len(set(reserve))==4,'budget')
 for n,row in enumerate(grid,1):
  require(row['planned_optimizer_update_1_based']==n,'update order');objective=slots(row,branch)
  require(len(objective)==13 and abs(sum(w for _,w in objective)-1)<1e-12,'objective')
  backend.zero_grad()
  for unit,weight in objective:backend.backward(unit,weight)
  backend.step()
 backend.save_final(20)
 return [backend.evaluate(unit) for unit in reserve]
def require_permission(auth,utility,pins,run_name):
 require(auth.get('scope')==SCOPE and all(auth.get(k) is True for k in ['authorized','training','forwards']),'explicit scientific authorization missing')
 require(all(isinstance(auth.get(k),str) and auth[k].strip() for k in ['actor','declared_at','nonce']),'authorization incomplete')
 require(re.fullmatch(r'[A-Za-z0-9_-]{1,80}',auth['nonce']) is not None,'invalid nonce')
 require(re.fullmatch(r'[A-Za-z0-9_-]{1,80}',run_name or '') is not None and auth.get('run_name')==run_name,'run name mismatch')
 require(auth.get('pins')==pins,'authorization pins mismatch')
 require(utility.get('approved') is True and bool(utility.get('approved_by','').strip()),'utility not approved')
 gain=utility.get('minimum_gain_raw_macro');require(type(gain) in (int,float) and math.isfinite(gain) and 0<gain<=1,'utility gain must be finite, positive and filled')
 require(utility.get('metric')=='raw_block_macro' and utility.get('compare_to')==['C','F'],'endpoint drift')
 require(utility.get('block_no_loss') is True and utility.get('selected_no_loss') is True and utility.get('additional_directed_negatives_max')==0,'mandatory guards missing')
 require(utility.get('transport_validation') is False,'spatial utility cannot validate transport')
def summarize(rows):
 require(len(rows)==8,'exactly four frames and both products required')
 require({(r['frame'],r['product']) for r in rows}=={(f,p) for f in RFRAMES for p in ['raw','selected']},'duplicate/missing endpoint');out={}
 for product in ['raw','selected']:
  rr=[r for r in rows if r['product']==product]
  for r in rr:
   for n,d in [('positive_recovered','positive_eligible'),('predicted_on_directed_negative','negative_eligible')]:require(type(r[n]) is int and type(r[d]) is int and 0<=r[n]<=r[d],'invalid count')
   require(r['positive_eligible']>0,'positive support absent')
  blocks=[sum(r['positive_recovered'] for r in rr if r['frame'] in b)/sum(r['positive_eligible'] for r in rr if r['frame'] in b) for b in [[65,66],[73,74]]]
  neg=sum(r['negative_eligible'] for r in rr);pred=sum(r['predicted_on_directed_negative'] for r in rr)
  block_counts=[]
  for frames in [[65,66],[73,74]]:
   br=[r for r in rr if r['frame'] in frames];bn=sum(r['negative_eligible'] for r in br);bp=sum(r['predicted_on_directed_negative'] for r in br)
   block_counts.append({'frames':frames,'positive_recovered':sum(r['positive_recovered'] for r in br),'positive_eligible':sum(r['positive_eligible'] for r in br),'directed_negative_support':bn,'predicted_on_directed_negative':bp,'directed_negative_fraction':bp/bn if bn else None})
  out[product]={'macro':sum(blocks)/2,'blocks':blocks,'block_counts':block_counts,'micro':sum(r['positive_recovered'] for r in rr)/sum(r['positive_eligible'] for r in rr),'negative_count':pred,'negative_support':neg,'directed_negative_fraction':pred/neg if neg else None}
 return out
def assess(s,c,f,minimum_gain):
 require(type(minimum_gain) in (int,float) and math.isfinite(minimum_gain) and 0<minimum_gain<=1,'invalid minimum utility')
 summary={k:summarize(v) for k,v in [('S',s),('C',c),('F',f)]}
 sig=lambda rr:sorted((r['frame'],r['product'],r['positive_eligible'],r['negative_eligible']) for r in rr)
 require(sig(s)==sig(c)==sig(f),'support mismatch');guards={}
 for ref in ['C','F']:
  a,b=summary['S'],summary[ref];gain=a['raw']['macro']-b['raw']['macro']
  guards[ref]={'raw_gain':gain,'minimum_gain':gain>=minimum_gain-1e-12,'blocks_no_loss':all(x>=y-1e-12 for x,y in zip(a['raw']['blocks'],b['raw']['blocks'])),'selected_no_loss':a['selected']['macro']>=b['selected']['macro']-1e-12,'negative_no_increase':all(a[p]['negative_count']<=b[p]['negative_count'] for p in ['raw','selected'])}
 return {**summary,'comparisons':guards,'spatial_utility_met':all(all(v for k,v in g.items() if k!='raw_gain') for g in guards.values()),'transport_validated':False,'scientific_state':'DEPENDENCIA_EXPERIMENTAL_EXPLICITA'}
