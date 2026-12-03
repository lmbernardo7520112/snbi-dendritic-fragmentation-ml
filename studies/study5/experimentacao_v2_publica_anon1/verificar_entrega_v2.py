"""Read-only scientific checks and two-mode validation; never imports PyTorch."""
from pathlib import Path
import json,hashlib,base64,argparse,sys,re
import nbformat
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'apoio'))
from dominio import validate_execution_mode,metrics_from_confusion
P=argparse.ArgumentParser();P.add_argument('--mode',choices=['standard','optional-io'],default='standard');P.add_argument('--verify-originals',action='store_true');args=P.parse_args()
if args.verify_originals:raise ValueError('Origens privadas não distribuídas; confira a custódia pública e o manifesto de derivação.')
load=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
manifest=load(D/'MANIFESTO_DADOS.json')
for name,item in manifest['files'].items():
 p=D/name
 if not p.is_file():raise FileNotFoundError('Artefato preservado ausente: '+name)
 assert sha(p)==item['sha256'],name
nb=nbformat.read(D/'Study5_Experimentacao_Trilha3_2_1_4_v2.ipynb',as_version=4);nbformat.validate(nb)
codes=[c for c in nb.cells if c.cell_type=='code'];assert [c.execution_count for c in codes]==list(range(1,len(codes)+1))
assert all(o.output_type!='error' for c in codes for o in c.outputs)
embedded=[];captions=0
for c in codes:
 for i,o in enumerate(c.outputs):
  if 'image/png' in o.get('data',{}):
   embedded.append(base64.b64decode(o['data']['image/png']))
   assert i+1<len(c.outputs) and 'Leitura da figura' in c.outputs[i+1].get('data',{}).get('text/markdown',''),c.id
   captions+=1
figs=list((D/'figuras').glob('*.png'))+[D/'dados/figuras_historicas/A_REJEITADA_B_PROPOSTA_NA_CRIACAO.png',D/'dados/figuras_historicas/ESM1_68_69_forward_comparacao.png']
assert sorted(hashlib.sha256(b).hexdigest() for b in embedded)==sorted(sha(p) for p in figs)
assert sha(D/'MANIFESTO_DADOS.json') in next(c.source for c in codes if c.id=='preparar')
source=D/'dados/temporal/RESPOSTA_HUMANA_FINAL.json';assert sha(source)=='4740ece1b2da43664b5d862cf524de443fe098747b9e167ac337b46517be3e36'
h=load(source);assert len(h['history'])==5 and h['scientific_measurements'] is None
bench=load(D/'resultados/reapresentacao/METRICAS_NOMINAIS_DETALHADAS_V2.json')
for arm,expected in [('B1',[2745,3094,2012,32185]),('B2',[2678,1335,2079,33944])]:
 actual=[bench[arm]['metrics'][k] for k in ['TP','FP','FN','TN']]
 assert actual==expected,(arm,actual)
 assert bench[arm]['known_occurrences']==40036 and bench[arm]['valid_occurrences']==917440
 calculated=metrics_from_confusion(*actual,include_terms=True)
 for key,value in calculated.items():assert bench[arm]['metrics'][key]==value
assert abs(bench['B1']['dice_macro_historical']-.5346213188121752)<1e-12
assert abs(bench['B2']['dice_macro_historical']-.6571726555552488)<1e-12
loss=load(D/'resultados/reapresentacao/EXEMPLO_PERDA_V2.json')['terms']
assert abs(loss['bce']-.2231435513142097)<1e-12 and abs(loss['total']-.4231434513142597)<1e-12
ft=load(D/'resultados/reapresentacao/DIDATICO_RECONTADO.json');assert abs(ft['initial_loss_numpy']-.9444091320037842)<1e-6
assert abs(ft['post_loss_numpy']-.6963581442832947)<1e-6
products=load(D/'resultados/reapresentacao/FCS_POR_BRACO_PRODUTO_V2.json')
for arm,total in [('B1',5674),('B2',5641)]:
 for product in ['raw','selected']:
  r=next(r for r in products if r['arm']==arm and r['branch']=='S' and r['product']==product)
  assert r['positive_hit']==total and r['positive_total']==5674 and r['negative_included']==r['negative_total']==65
  assert r['arm_full_criterion'] is False
interval=load(D/'resultados/reapresentacao/INTERVALOS_REPRODUZIDOS.json');assert interval['relative']==[-34,-46,36,30]
session=load(D/'resultados/reapresentacao/RECIBO_SESSAO_ATUAL.json');assert session['execution_mode']==args.mode
io=load(D/session['optional_io']['receipt_path']) if args.mode=='optional-io' else None
mode=validate_execution_mode(session,args.mode,io)
assert not session['loaded_neural_modules']
flag='REPETIR_IO_ESTRITO='+str(args.mode=='optional-io');assert flag in next(c.source for c in codes if c.id=='I-opcional')
recipes=load(D/'RECEITAS_EXPERIMENTAIS_V2.json');assert len(recipes['recipes'])==9
assert sha(D/'RECEITAS_EXPERIMENTAIS_V2.json')==sha(D/'dados/RECEITAS_EXPERIMENTAIS_V2.json')
for source_info in recipes['source_files']:
 assert sha(D/source_info['portable_path'])==source_info.get('public_sha256',source_info['sha256'])
originals=0
if args.verify_originals:
 baseline=load(D/'registros/PRESERVACAO_V1_ANTES.json')['v1_files']
 for name,item in baseline.items():
  assert Path(name).is_file() and sha(Path(name))==item['sha256'],name
  originals+=1
 # Check all historical sources, without running historical code.
 for name,item in load(D/'registros/V1_MANIFESTO_FONTES.json')['sources'].items():
  p=Path(name);p=p if p.is_absolute() else D.parent/p
  assert sha(p)==item['sha256'],name
 if io:
  assert sha(Path(io['source']))==io['source_sha256_before']
report={'status':'PASS','execution_mode':args.mode,'notebook_cells':len(nb.cells),'executed_code_cells':len(codes),'embedded_figures_byte_verified':len(embedded),'figures_with_immediate_interpretation':captions,'frozen_files_verified':len(manifest['files']),'canonical_loss_metrics_and_historical_macro_verified':True,'v1_baseline_files_unchanged':originals,'current_parent_checkpoint_loads':0,'current_optional_checkpoint_loads':mode['optional_checkpoint_loads'],'current_neural_forwards':0,'current_optimizer_updates':0,'new_flow_fields':0,'historical_training_demonstrated':True,'new_training_required_by_supplied_text':False,'independent_test_established':False,'remote_Colab_verified':False}
print(json.dumps(report,ensure_ascii=False))
