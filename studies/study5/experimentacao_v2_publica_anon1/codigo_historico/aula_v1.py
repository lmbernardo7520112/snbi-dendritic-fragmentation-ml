"""Auxiliares da aula. Funções históricas selecionadas por AST, sem runners antigos."""
from pathlib import Path
import ast, hashlib, json, os, time, random, platform, importlib.metadata, resource
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from PIL import Image
from scipy import ndimage
ROOT=Path(__file__).resolve().parents[1]

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read_json(path):return json.loads(Path(path).read_text())
def write_json(path,obj):
 p=Path(path);p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_text(json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False));tmp.replace(p)
# A mesma técnica da implementação auditada: nenhum import de base/run/nominal/gates.
_ns={'np':np,'torch':torch,'nn':nn,'F':F,'arrsha':lambda a:hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()}
for filename,names in [('shared.py',{'window_for','reflected','extract','prepare_input','supervision','restore'}),('core.py',{'balanced_loss','Block','Model'})]:
 tree=ast.parse((ROOT/'fontes_historicas'/filename).read_text());nodes=[n for n in tree.body if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name in names]
 assert {n.name for n in nodes}==names
 exec(compile(ast.Module(body=nodes,type_ignores=[]),filename,'exec'),_ns)
for name in ['prepare_input','supervision','extract','restore','Model','balanced_loss']:globals()[name]=_ns[name]

def freeze_encoder(model):
 for n,p in model.named_parameters():p.requires_grad_(not n.startswith('enc.'))
 model.enc.eval()
 return [{'name':n,'shape':list(p.shape),'numel':p.numel(),'trainable':p.requires_grad} for n,p in model.named_parameters()]
def select_component(raw,point):
 x,y=map(int,point)
 if not (0<=y<raw.shape[0] and 0<=x<raw.shape[1]) or not raw[y,x]:return np.zeros_like(raw,bool)
 labels,_=ndimage.label(raw,structure=np.ones((3,3)));return labels==labels[y,x]
def partial_counts(pred,y,valid):
 assert pred.shape==y.shape==valid.shape and valid.dtype==bool and pred.dtype==bool
 assert np.isin(y,[-1,0,1]).all() and np.all(y[~valid]==-1)
 pos=(y==1)&valid;neg=(y==0)&valid;unknown=(y==-1)&valid
 hit=int((pred&pos).sum());p=int(pos.sum());inc=int((pred&neg).sum());n=int(neg.sum())
 return dict(positive_hit=hit,positive_total=p,positive_recovery=hit/p if p else None,negative_included=inc,negative_total=n,negative_fraction=inc/n if n else None,unknown_predicted=int((pred&unknown).sum()),unknown_total=int(unknown.sum()),valid_pixels=int(valid.sum()))
def image(source,t):
 a=np.array(Image.open(ROOT/'dados'/f'{source}_{t:04d}.png').convert('RGB'));assert np.array_equal(a[:,:,0],a[:,:,1]) and np.array_equal(a[:,:,1],a[:,:,2]);return a[:,:,0]
def validity(source):
 spec=read_json(ROOT/'dados/editorial_masks.json')[source];v=np.ones((spec['height'],spec['width']),bool)
 for b in spec['excluded_boxes']:
  x0,y0,x1,y1=b['box'];v[y0:y1,x0:x1]=False
 assert v.sum()==spec['valid_pixels'];return v
def reference(case):
 with np.load(ROOT/'dados'/('C01_68_referencia.npz' if case=='C01' else 'P01_65_referencia.npz'),allow_pickle=False) as d:y=d['labels'].copy();v=d['valid'].copy()
 assert np.all(y[~v]==-1);return y,v
def prepared(case,t):
 cfg=read_json(ROOT/'registros/CONFIGURACAO_FIXA.json')[case];source=cfg['source'];im=image(source,t);v=validity(source)
 x,vlocal,meta=prepare_input(im,v,cfg['positive'],cfg['negative'],cfg['context']);return x,vlocal,meta

def verify_inputs():
 manifest=read_json(ROOT/'registros/INSUMOS_SHA256.json')
 for p,r in manifest.items():assert sha(ROOT/p)==r['sha256'],p
 for t in range(64,71):assert image('ESM1',t).shape==(1018,1278)
 assert image('ESM4',65).shape==(1012,1278)
 for case,source,npos,nneg in [('C01','ESM1',607,0),('P01','ESM4',1180,65)]:
  y,v=reference(case);assert np.array_equal(v,validity(source));assert (y==1).sum()==npos and (y==0).sum()==nneg
  x,vl,meta=prepared(case,68 if case=='C01' else 65);cfg=read_json(ROOT/'registros/CONFIGURACAO_FIXA.json')[case];yl=supervision(y,vl,cfg['context'])
  assert x.shape==(3,488,488) and (yl==1).sum()==npos and (yl==0).sum()==nneg
 x,vl,_=prepared('C01',68)
 with np.load(ROOT/'dados/B1_C01_68_preparacao_historica.npz',allow_pickle=False) as d:
  np.testing.assert_array_equal(x,d['x'][0]);np.testing.assert_array_equal(vl,d['valid'])
 return {'arquivos_conferidos':len(manifest),'C01_positivos':607,'C01_negativos':0,'P01_positivos':1180,'P01_negativos':65,'entrada_C01_68_igual_preparacao_historica':True}

def seed_all():
 random.seed(17);np.random.seed(17);torch.manual_seed(17);torch.set_num_threads(4);torch.use_deterministic_algorithms(True)
def environment():
 packages={}
 for name in ['torch','torchvision','numpy','pillow','matplotlib','scipy','hydra-core','nbclient','nbformat','ipykernel']:
  packages[name]=importlib.metadata.version(name)
 cpu=platform.machine()
 if Path('/proc/cpuinfo').exists():cpu=next((l.split(':',1)[1].strip() for l in Path('/proc/cpuinfo').read_text().splitlines() if l.startswith('model name')),cpu)
 return dict(python=platform.python_version(),os=platform.system(),cpu=cpu,logical_cpus=os.cpu_count(),cuda_available=torch.cuda.is_available(),device='cpu',dtype='float32',threads=4,versions=packages,local_time=__import__('datetime').datetime.now(__import__('zoneinfo').ZoneInfo('America/Fortaleza')).isoformat())
def load_b1():
 state=torch.load(ROOT/'pesos/B1_historica.pt',map_location='cpu',weights_only=True);m=Model(3);m.load_state_dict(state,strict=True);return m.eval()
def _claim(name):
 p=ROOT/'resultados'/f'{name}_INICIADO.json'
 # Exclusive creation makes a failed scientific phase non-repeatable automatically.
 with p.open('x') as f:json.dump({'config_sha256':sha(ROOT/'registros/CONFIGURACAO_FIXA.json'),'environment':environment()},f,indent=2)
def scientific_code_digest(source_path=None):
 tree=ast.parse(Path(source_path or __file__).read_text())
 names={'freeze_encoder','select_component','partial_counts','image','validity','reference','prepared','seed_all','load_b1','run_b1','run_sam','run_finetune'}
 nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names]
 assert {n.name for n in nodes}==names
 return hashlib.sha256(ast.dump(ast.Module(body=nodes,type_ignores=[]),include_attributes=False).encode()).hexdigest()

def _cached(name):
 p=ROOT/'resultados'/f'{name}_CONCLUIDO.json'
 if p.exists():
  r=read_json(p);assert r['config_sha256']==sha(ROOT/'registros/CONFIGURACAO_FIXA.json')
  assert r['scientific_code_ast_sha256']==scientific_code_digest(),'scientific code changed; do not reuse as a new run'
  for file,h in r['artifacts'].items():assert sha(ROOT/file)==h,file
  return r
 return None
def _finish(name,record,paths):
 record.update(scientific_code_ast_sha256=scientific_code_digest(),config_sha256=sha(ROOT/'registros/CONFIGURACAO_FIXA.json'),artifacts={str(p.relative_to(ROOT)):sha(p) for p in paths},peak_process_rss_MiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024)
 write_json(ROOT/'resultados'/f'{name}_CONCLUIDO.json',record);return record

def run_b1():
 old=_cached('B1_C01')
 if old:return old
 _claim('B1_C01');seed_all();tic=time.perf_counter();m=load_b1();cfg=read_json(ROOT/'registros/CONFIGURACAO_FIXA.json')['C01'];paths=[];rows=[];shapes={}
 hooks=[]
 for group in ['enc','dec','head']:
  obj=getattr(m,group)
  for i,block in enumerate(obj if group!='head' else [obj]):
   label=f'{group}.{i}';hooks.append(block.register_forward_hook(lambda mod,inp,out,label=label:shapes.__setitem__(label,list(out.shape))))
 for t in [65,68,70]:
  x,v,meta=prepared('C01',t);start=time.perf_counter()
  with torch.inference_mode():z=m(torch.from_numpy(x[None]))[0,0].numpy().copy()
  raw=(z>=0)&v;point=np.array(cfg['positive'][0])-np.array(cfg['context'][:2]);component=select_component(z>=0,point);selected=component&v
  p=ROOT/'resultados'/f'B1_C01_{t}.npz';np.savez_compressed(p,logits=z,raw=raw,selected=selected,valid=v);paths.append(p)
  rows.append(dict(frame=t,source='ESM1',seconds=time.perf_counter()-start,context=cfg['context'],positive=cfg['positive'],negative=cfg['negative'],input_hash=meta['tensor_sha256'],raw_area=int(raw.sum()),selected_area=int(selected.sum()),component_touches_edge=bool(component[0,:].any() or component[-1,:].any() or component[:,0].any() or component[:,-1].any()),component_invalid_overlap=bool((component&~v).any())))
 for h in hooks:h.remove()
 return _finish('B1_C01',dict(model='B1 historica congelada',parent_sha256=sha(ROOT/'pesos/B1_historica.pt'),forwards=3,optimizer_updates=0,seconds=time.perf_counter()-tic,rows=rows,activation_shapes=shapes),paths)

def run_sam():
 old=_cached('SAM_C01')
 if old:return old
 _claim('SAM_C01');seed_all();tic=time.perf_counter()
 from sam2.build_sam import build_sam2
 from sam2.sam2_image_predictor import SAM2ImagePredictor
 cfg=read_json(ROOT/'registros/CONFIGURACAO_FIXA.json');s=cfg['SAM'];model=build_sam2(s['config'],str(ROOT/'pesos/sam2.1_hiera_tiny.pt'),device='cpu',apply_postprocessing=False)
 model.requires_grad_(False);predictor=SAM2ImagePredictor(model,mask_threshold=0.0,max_hole_area=0.0,max_sprinkle_area=0.0);paths=[];rows=[]
 for t in [65,68,70]:
  start=time.perf_counter();im=image('ESM1',t);rgb=np.repeat(im[...,None],3,axis=2)
  with torch.inference_mode():
   predictor.set_image(rgb)
   masks,scores,lowres=predictor.predict(point_coords=np.asarray(cfg['C01']['positive'],np.float32),point_labels=np.ones(len(cfg['C01']['positive']),np.int32),box=None,multimask_output=True,return_logits=True)
  k=int(np.argmax(scores));assert masks.shape[1:]==im.shape
  valid=validity('ESM1');raw=(masks[k]>0)&valid
  p=ROOT/'resultados'/f'SAM_C01_{t}.npz';np.savez_compressed(p,selected_logits=masks[k],raw=raw,valid=valid,scores=scores,selected_index=np.array(k),all_masks=masks>0);paths.append(p)
  rows.append(dict(frame=t,source='ESM1',seconds=time.perf_counter()-start,scores=[float(v) for v in scores],selected_index=k,selected_score=float(scores[k]),mask_area_valid=int(raw.sum()),point=cfg['C01']['positive'],box=None,native_shape=list(im.shape),network_shape=[1024,1024]))
 return _finish('SAM_C01',dict(model='SAM2.1 Hiera Tiny',image_encodings=3,prompt_predictions=3,optimizer_updates=0,parent_sha256=sha(ROOT/'pesos/sam2.1_hiera_tiny.pt'),seconds=time.perf_counter()-tic,rows=rows,postprocessing='disabled explicitly; zero holes/sprinkles; logit>0; no CUDA extension required'),paths)

def run_finetune():
 old=_cached('FT_P01')
 if old:return old
 _claim('FT_P01');seed_all();tic=time.perf_counter();m=load_b1();params=freeze_encoder(m);cfg=read_json(ROOT/'registros/CONFIGURACAO_FIXA.json');assert params==cfg['parameters']
 initial={n:p.detach().clone() for n,p in m.named_parameters()};x,v,meta=prepared('P01',65);native_y,_=reference('P01');y=supervision(native_y,v,cfg['P01']['context']);xt=torch.from_numpy(x[None]);yt=torch.from_numpy(y[None,None].astype(np.float32))
 with torch.inference_mode():before=m(xt)[0,0].numpy().copy()
 np.savez_compressed(ROOT/'resultados/FT_P01_antes.npz',logits=before,valid=v,labels=y)
 opt=torch.optim.AdamW([p for p in m.parameters() if p.requires_grad],lr=cfg['fine_tuning']['lr'],weight_decay=cfg['fine_tuning']['weight_decay'],betas=(.9,.999),eps=1e-8)
 losses=[];completed=0;paths=[ROOT/'resultados/FT_P01_antes.npz']
 try:
  for step in range(1,11):
   m.train();m.enc.eval();opt.zero_grad(set_to_none=True);loss=balanced_loss(m(xt),yt)
   assert torch.isfinite(loss);loss.backward();assert all(p.grad is None or bool(torch.isfinite(p.grad).all()) for p in m.parameters())
   opt.step();completed=step;losses.append(float(loss.detach()))
   p=ROOT/'resultados'/f'FT_P01_estado_{step:02d}.pt'
   torch.save({'model':m.state_dict(),'optimizer':opt.state_dict(),'update':step,'selection':'FIXED_UPDATE_10_ONLY','parent_sha256':sha(ROOT/'pesos/B1_historica.pt'),'torch_rng':torch.get_rng_state()},p);paths.append(p)
   with (ROOT/'resultados/FT_P01_UPDATES.jsonl').open('a') as f:
    f.write(json.dumps(dict(update=step,loss_before_update=losses[-1],checkpoint_sha256=sha(p)))+'\n');f.flush();os.fsync(f.fileno())
   print(f'Atualização {step}/10 · perda antes do passo: {losses[-1]:.6f}',flush=True)
  m.eval()
  with torch.inference_mode():after=m(xt)[0,0].numpy().copy();final_loss=float(balanced_loss(torch.from_numpy(after[None,None]),yt))
  p=ROOT/'resultados/FT_P01_depois.npz';np.savez_compressed(p,logits=after,valid=v,labels=y);paths.append(p)
  differences=[]
  for n,p in m.named_parameters():
   delta=(p.detach()-initial[n]);differences.append(dict(name=n,trainable=p.requires_grad,numel=p.numel(),equal=torch.equal(p,initial[n]),l2=float(delta.double().square().sum().sqrt()),max_abs=float(delta.abs().max())))
  assert completed==10 and all(r['equal'] for r in differences if not r['trainable']) and any(not r['equal'] for r in differences if r['trainable'])
  rows=[];point=np.array(cfg['P01']['positive'][0])-np.array(cfg['P01']['context'][:2])
  for stage,z in [('antes',before),('depois_update10',after)]:
   for product,pred in [('raw',(z>=0)&v),('selected',select_component(z>=0,point)&v)]:rows.append(dict(stage=stage,product=product,**partial_counts(pred,y,v)))
  return _finish('FT_P01',dict(title='Adaptação no próprio exemplo de treinamento',source='ESM4',frame=65,optimizer_updates=10,training_forwards=10,evaluation_forwards=2,loss_before_each_update=losses,loss_after_update10=final_loss,parameters=params,weight_differences=differences,rows=rows,seconds=time.perf_counter()-tic,config_input_hash=meta['tensor_sha256'],generalization_evaluated=False,applied_to_C01=False),paths)
 except BaseException as exc:
  torch.save({'model':m.state_dict(),'optimizer':opt.state_dict(),'updates_completed':completed},ROOT/'resultados/FT_P01_FALHA_ESTADO.pt')
  write_json(ROOT/'resultados/FT_P01_FALHA.json',dict(completed_updates=completed,error=repr(exc),automatic_restart=False));raise

def load_result(name):
 with np.load(ROOT/'resultados'/name,allow_pickle=False) as d:return {k:d[k].copy() for k in d.files}

def presentation_setup():
 import matplotlib.pyplot as plt
 plt.rcParams.update({'font.size':11,'axes.titlesize':12,'figure.facecolor':'white','savefig.facecolor':'white','axes.spines.top':False,'axes.spines.right':False})
def publish(fig,name):
 from IPython.display import Image as Show,display
 import matplotlib.pyplot as plt
 p=ROOT/'figuras'/name;fig.savefig(p,dpi=155,bbox_inches='tight');plt.close(fig);display(Show(filename=str(p)))
C_BOX=[985,585,1190,802];P_BOX=[845,415,1010,551]
def show_native(ax,im,box,title):
 x0,y0,x1,y1=box;ax.imshow(im[y0:y1,x0:x1],extent=(x0-.5,x1-.5,y1-.5,y0-.5),cmap='gray',vmin=70,vmax=170,interpolation='nearest');ax.set_title(title,loc='center',fontsize=11);ax.set_xlabel('x nativo (px)');ax.set_ylabel('y nativo (px)')
def overlay(ax,mask,box,color,alpha=.55):
 from matplotlib.colors import ListedColormap
 x0,y0,x1,y1=box;a=mask[y0:y1,x0:x1];ax.imshow(np.ma.masked_where(~a,a),extent=(x0-.5,x1-.5,y1-.5,y0-.5),cmap=ListedColormap([color]),vmin=0,vmax=1,alpha=alpha,interpolation='nearest')
def table(rows):
 from IPython.display import display,HTML
 import html
 if not rows:return
 keys=list(rows[0]);s='<table><thead><tr>'+''.join('<th>'+html.escape(str(k))+'</th>' for k in keys)+'</tr></thead><tbody>'
 for row in rows:s+='<tr>'+''.join('<td>'+html.escape(str(row.get(k,'')))+'</td>' for k in keys)+'</tr>'
 display(HTML(s+'</tbody></table>'))

def scene():
 import matplotlib.pyplot as plt
 fig,axes=plt.subplots(2,4,figsize=(15,8),layout='constrained')
 for ax,t in zip(axes.flat,range(64,71)):show_native(ax,image('ESM1',t),C_BOX,f'C01 · ESM1/{t} · original')
 ax=axes.flat[-1];show_native(ax,image('ESM1',68),C_BOX,'ESM1/68 · guias históricas de atenção')
 for label,pt,color in [('Porção candidata',(1066,674),'#2ce6cb'),('Remanescente',(1028,768),'#ffbd59'),('Vizinho',(1151,661),'#ed64e0')]:
  ax.scatter(*pt,s=60,facecolor='none',edgecolor=color,lw=2);ax.annotate(label,pt,xytext=(-22,-18),textcoords='offset points',fontsize=8,color=color)
 publish(fig,'01_cena_C01.png')
def baseline():
 import matplotlib.pyplot as plt
 im=image('ESM1',68);y,v=reference('C01');fig,axs=plt.subplots(1,3,figsize=(13,4.6),layout='constrained');rows=[]
 show_native(axs[0],im,C_BOX,'C01 · ESM1/68 · original')
 for ax,threshold in zip(axs[1:],[119,133]):
  x0,y0,x1,y1=C_BOX;a=im[y0:y1,x0:x1]>=threshold;labels,n=ndimage.label(a);pred=np.zeros_like(v);pred[y0:y1,x0:x1]=a
  show_native(ax,im,C_BOX,f'Cinza ≥ {threshold} · sem aprendizado');overlay(ax,pred,C_BOX,'#ffa62f');rows.append({'limiar fixo':threshold,'componentes 4-conexos no detalhe':n,'positivos cobertos / 607':f'{(pred&(y==1)).sum()} / 607'})
 publish(fig,'02_limiarizacao.png');table(rows)
def b1_channels():
 import matplotlib.pyplot as plt
 x,v,meta=prepared('C01',68);cfg=read_json(ROOT/'registros/CONFIGURACAO_FIXA.json')['C01'];fig,axs=plt.subplots(1,4,figsize=(14,4),layout='constrained')
 titles=['Imagem / 127,5 − 1','Distância ao prompt positivo / 64','Distância negativa (sem pontos = 1)','Validade editorial e geométrica']
 for ax,a,title in zip(axs,[*x,v],titles):
  p=ax.imshow(a,extent=(815.5,1303.5,944.5,456.5),cmap='gray' if ax is axs[0] else 'viridis',interpolation='nearest');ax.set_title(title,fontsize=10);ax.set_xlabel('x nativo');fig.colorbar(p,ax=ax,shrink=.65)
 fig.suptitle('C01 · ESM1/68 · entrada B1 histórica, contexto nativo 488×488');publish(fig,'03_entrada_B1.png');print('Tensor:',x.shape,'· válidos:',int(v.sum()),'· padding refletido:',meta['padding_pixels'])
def b1_architecture(record):
 import matplotlib.pyplot as plt
 from matplotlib.patches import FancyBboxPatch
 fig,ax=plt.subplots(figsize=(13,4.5));ax.set_xlim(0,14);ax.set_ylim(-.5,4.3);ax.axis('off')
 enc=[(1,3,'enc0\n16 × 488²'),(3,2,'enc1\n32 × 244²'),(5,1,'enc2\n64 × 122²'),(7,0,'enc3\n128 × 61²')];dec=[(9,1,'dec0\n64 × 122²'),(11,2,'dec1\n32 × 244²'),(13,3,'dec2 + head\n1 × 488²')]
 for x,y,text in enc+dec:ax.text(x,y,text,ha='center',va='center',bbox=dict(boxstyle='round,pad=.5',facecolor='#d9f0ed',edgecolor='#176965'),fontsize=11)
 for (x,y,_),(xx,yy,_) in zip(enc+dec,(enc+dec)[1:]):ax.annotate('',(xx-.7,yy),(x+.7,y),arrowprops=dict(arrowstyle='->',color='#285d64'))
 for (x,y,_),(xx,yy,_) in zip(enc[:3],reversed(dec)):ax.annotate('',(xx,y+.45),(x,y+.45),arrowprops=dict(arrowstyle='->',connectionstyle='arc3,rad=-.1',color='#c97919'))
 ax.text(7,3.9,'Conexões entre escalas: detalhes do encoder entram no decoder',ha='center',color='#a25b0c');publish(fig,'04_arquitetura_B1.png');table([{'bloco':k,'forma medida':v} for k,v in record['activation_shapes'].items()])
def b1_output():
 import matplotlib.pyplot as plt
 d=load_result('B1_C01_68.npz');z=d['logits'];prob=1/(1+np.exp(-np.clip(z,-80,80)));fig,axs=plt.subplots(1,3,figsize=(13,4.5),layout='constrained');cfg=read_json(ROOT/'registros/CONFIGURACAO_FIXA.json')['C01']
 for ax,a,title in zip(axs,[z,prob,d['raw']],['Logits B1 · ESM1/68','Sigmoide dos logits','Raw: logit ≥ 0 e validade']):
  p=ax.imshow(a,extent=(815.5,1303.5,944.5,456.5),cmap='coolwarm' if ax is axs[0] else 'viridis');ax.set_title(title);ax.set_xlabel('x nativo');fig.colorbar(p,ax=ax,shrink=.7)
 fig.suptitle('C01 · ESM1/68 · B1 histórica congelada');publish(fig,'05_logits_B1.png')
def sam_panels(record):
 import matplotlib.pyplot as plt
 cfg=read_json(ROOT/'registros/CONFIGURACAO_FIXA.json')['C01'];fig,axs=plt.subplots(1,3,figsize=(13,4.5),layout='constrained')
 for ax,row in zip(axs,record['rows']):
  t=row['frame'];im=image('ESM1',t);d=load_result(f'SAM_C01_{t}.npz');show_native(ax,im,C_BOX,f'SAM2.1 · ESM1/{t} · máscara {row["selected_index"]}');overlay(ax,d['raw'],C_BOX,'#e059cb')
  ax.scatter(*cfg['positive'][0],s=110,marker='*',c='#14e1d1',edgecolor='black',lw=.6);ax.text(.02,.02,f'Score interno: {row["selected_score"]:.3f}',transform=ax.transAxes,color='white',bbox=dict(facecolor='black',alpha=.6))
 publish(fig,'06_SAM_prompts.png');table([{'frame':r['frame'],'scores retornados':r['scores'],'índice escolhido (argmax)':r['selected_index']} for r in record['rows']])
def compare():
 import matplotlib.pyplot as plt
 cfg=read_json(ROOT/'registros/CONFIGURACAO_FIXA.json')['C01'];fig,axs=plt.subplots(3,4,figsize=(15,11),layout='constrained')
 for row,t in zip(axs,[65,68,70]):
  im=image('ESM1',t);d=load_result(f'B1_C01_{t}.npz');sam=load_result(f'SAM_C01_{t}.npz');raw,examined=restore(d['raw'],cfg['context'],im.shape);sel,_=restore(d['selected'],cfg['context'],im.shape)
  for ax,title,mask,color in zip(row,['Original','B1 raw','B1 selected','SAM · maior score'],[None,raw,sel,sam['raw']],['white','#ffc057','#2be0cc','#ee69d1']):
   show_native(ax,im,C_BOX,f'ESM1/{t} · {title}');ax.set_title(f'ESM1/{t} · {title}',fontsize=10)
   if mask is not None:overlay(ax,mask,C_BOX,color)
   if title!='Original':ax.scatter(*cfg['positive'][0],s=60,marker='*',c='#14e1d1',edgecolor='black',lw=.5)
 publish(fig,'07_comparacao_coordenadas.png')
def c01_metrics():
 cfg=read_json(ROOT/'registros/CONFIGURACAO_FIXA.json')['C01'];y,v=reference('C01');d=load_result('B1_C01_68.npz');sam=load_result('SAM_C01_68.npz');rows=[]
 for model,product,pred in [('B1','raw',restore(d['raw'],cfg['context'],y.shape)[0]),('B1','selected',restore(d['selected'],cfg['context'],y.shape)[0]),('SAM2.1','argmax score',sam['raw'])]:
  counts=partial_counts(pred,y,v);rows.append({'modelo':model,'produto':product,'recuperação / suporte humano':f'{counts["positive_hit"]} / {counts["positive_total"]}','recuperação (%)':f"{100*counts['positive_recovery']:.2f}",'negativos conhecidos':0,'precisão global':'não identificável'})
 table(rows);write_json(ROOT/'resultados/C01_68_METRICAS_PARCIAIS.json',rows)
 import matplotlib.pyplot as plt
 fig,axs=plt.subplots(1,2,figsize=(10,4.5),layout='constrained');im=image('ESM1',68)
 for ax in axs:show_native(ax,im,C_BOX,'C01 · ESM1/68')
 overlay(axs[0],y==1,C_BOX,'#20e6c0');axs[0].set_title('ESM1/68 · 607 positivos humanos; exterior unknown',fontsize=10);overlay(axs[1],v&(y==-1),C_BOX,'#405c8a',.35);axs[1].set_title('ESM1/68 · azul = suporte válido desconhecido',fontsize=10)
 publish(fig,'08_referencia_C01.png')
def ft_reference():
 import matplotlib.pyplot as plt
 y,v=reference('P01');fig,axs=plt.subplots(1,3,figsize=(13,4.6),layout='constrained');im=image('ESM4',65)
 for ax,mask,title,color in zip(axs,[y==1,y==0,(y==-1)&v],['Positivos conhecidos · 1.180','Negativos explícitos · 65','Desconhecidos · excluídos da perda'],['#24dac0','#ef6588','#5384bb']):show_native(ax,im,P_BOX,'P01 · ESM4/65');overlay(ax,mask,P_BOX,color);ax.set_title(f'ESM4/65 · {title}',fontsize=10)
 publish(fig,'09_supervisao_P01.png')
def ft_results(record):
 import matplotlib.pyplot as plt
 cfg=read_json(ROOT/'registros/CONFIGURACAO_FIXA.json')['P01'];im=image('ESM4',65);fig,axs=plt.subplots(1,3,figsize=(14,4.5),layout='constrained')
 for ax,filename,title in zip(axs[:2],['FT_P01_antes.npz','FT_P01_depois.npz'],['B1 histórica · antes','Cópia didática · após atualização 10']):
  d=load_result(filename);pred=restore((d['logits']>=0)&d['valid'],cfg['context'],im.shape)[0];show_native(ax,im,P_BOX,f'P01 · ESM4/65 · {title}');ax.set_title(f'ESM4/65 · {title}',fontsize=10);overlay(ax,pred,P_BOX,'#ffb454');ax.scatter(*cfg['positive'][0],marker='*',s=70,c='#12dfc5',edgecolor='black')
 axs[2].plot(range(10),record['loss_before_each_update'],'o-',label='Antes de cada passo');axs[2].plot(10,record['loss_after_update10'],'s',label='Após o passo 10');axs[2].set_xlabel('Atualizações já concluídas');axs[2].set_ylabel('BCE balanceada + 1 − softDice');axs[2].set_title('Mesmo exemplo usado no ajuste');axs[2].legend(fontsize=9);publish(fig,'10_fine_tuning.png')
 table([{'estado':r['stage'],'produto':r['product'],'positivos recuperados / elegíveis':f'{r["positive_hit"]} / {r["positive_total"]}','inclusões negativas / elegíveis':f'{r["negative_included"]} / {r["negative_total"]}','área prevista em unknown / unknown válido':f'{r["unknown_predicted"]} / {r["unknown_total"]}'} for r in record['rows']])
 differences=record['weight_differences'];table([{'grupo':'encoder congelado' if not trainable else 'decoder + cabeça treináveis','parâmetros escalares':sum(r['numel'] for r in differences if r['trainable']==trainable),'tensores iguais':sum(r['equal'] for r in differences if r['trainable']==trainable),'tensores alterados':sum(not r['equal'] for r in differences if r['trainable']==trainable),'norma L2 conjunta da mudança':sum(r['l2']**2 for r in differences if r['trainable']==trainable)**.5} for trainable in [False,True]])
 write_json(ROOT/'resultados/DIFERENCAS_PESOS.json',differences)
def historical_figure():
 import matplotlib.pyplot as plt
 r=read_json(ROOT/'fontes_historicas/RESULTADOS_FCS.json');rows=r['rows'];frows=r.get('SAM_contextual_historical_rows',[])
 # Micro counts are summed from the preserved native historical result, no neural call.
 vals={}
 for arm in ['B1','B2']:
  vals[arm]=[]
  for branch in ['F','C','S']:
   blocks=r['outcomes'][arm][branch]['raw']['block_counts']
   vals[arm].append(tuple(sum(b[k] for b in blocks) for k in ['positive_recovered','positive_eligible','predicted_on_directed_negative','directed_negative_support']))
 fig,axs=plt.subplots(1,2,figsize=(11,4),layout='constrained')
 for ax,(arm,v) in zip(axs,vals.items()):
  ax.bar(['F','C','S'],[a/b for a,b,c,d in v],color=['#4f6c83','#9eacb9','#31b6aa']);ax.set_ylim(0,1.25);ax.set_title(f'{arm} · HISTÓRICO F/C/S · raw micro');ax.set_ylabel('Recuperação no suporte positivo')
  for i,(a,b,c,d) in enumerate(v):ax.text(i,a/b+.025,f'{a}/{b}\nneg.: {c}/{d}',ha='center',fontsize=9)
 publish(fig,'11_HISTORICO_FCS.png');print('Fonte: relatório final F/C/S de 11/11/2026, tabelas B1/B2 raw MICRO_RESERVA. Nenhum destes valores foi produzido na demonstração nova.')

def reference_receipt(path,new_receipt):
 if Path(path).exists():
  original=read_json(path);assert original['counts']==new_receipt['counts'];return original
 write_json(path,new_receipt);return new_receipt

def finalize_runtime():
 records={n:_cached(n) for n in ['B1_C01','SAM_C01','FT_P01']};assert all(records.values());assert records['FT_P01']['optimizer_updates']==10
 updates=[json.loads(l) for l in (ROOT/'resultados/FT_P01_UPDATES.jsonl').read_text().splitlines()];assert [r['update'] for r in updates]==list(range(1,11))
 for r in updates:assert sha(ROOT/'resultados'/f'FT_P01_estado_{r["update"]:02d}.pt')==r['checkpoint_sha256']
 receipt=dict(environment=environment(),counts={'B1_C01_frozen_forwards':3,'SAM_image_encodings':3,'SAM_prompt_predictions':3,'B1_P01_train_forwards':10,'B1_P01_eval_forwards':2,'real_optimizer_updates':10,'B2_forwards':0,'B2_updates':0,'SAM_updates':0},phases_seconds={n:r['seconds'] for n,r in records.items()},phases_peak_process_rss_MiB={n:r['peak_process_rss_MiB'] for n,r in records.items()},scientific_state='DEPENDENCIA_EXPERIMENTAL_EXPLICITA',historical_promoted=False)
 return reference_receipt(ROOT/'registros/EXECUCAO_REAL.json',receipt)
