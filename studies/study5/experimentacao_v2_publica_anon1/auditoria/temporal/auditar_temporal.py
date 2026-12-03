"""Read preserved Study5 arrays and reproduce arithmetic only; never estimate fields."""
from pathlib import Path
import collections, hashlib, json
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).resolve().parent
C=Path('TRILHA3_214_215_CONTINUIDADE_20261129')
P=Path('PILOTO_FLUXO_C01_EXECUCAO_20261129_234422')
A=Path('PILOTO_FLUXO_C01_PREPARACAO_20261129_204306')
V=Path('C01_REFERENCIA_SUCESSORA_68_20261130_071906')
I=Path('C01_COMPLEMENTO_INTERVALAR_RB_RELATIVO_20261202_092701')
sources={}
def note(path,inspection='direct_document_or_array_inspection'):
 p=ROOT/path
 sources[str(path)]={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'inspection':inspection}
 return p
def read(path):return json.loads(note(path).read_text())
def array(path):
 with np.load(note(path),allow_pickle=False) as z:return {k:z[k] for k in z.files}
def counts(z):return {str(k):int(v) for k,v in zip(*np.unique(z,return_counts=True))}
manifest=read(C/'MANIFESTO_DADOS_E_EXPOSICAO.json')
native=[]
for row in manifest['rows']:
 path=C/row['file']; im=np.asarray(Image.open(note(path)))
 same=bool(np.array_equal(im[...,0],im[...,1]) and np.array_equal(im[...,1],im[...,2]))
 assert tuple(im.shape)==(row['height'],row['width'],3)
 assert sources[str(path)]['sha256']==row['sha256']
 assert same
 native.append({'case':row['case'],'source':row['acquisition'],'frame':row['native_frame'],'path':str(path),'sha256':sources[str(path)]['sha256'],'shape_hwc':list(im.shape),'dtype':str(im.dtype),'RGB_equal':same,'historical_B1_context_xyxy':row['context_B1_proposed'],'physical_scale_um_per_px':None,'physical_time_s':None,'independent_test':False})
parent=array(C/'dados/historicos/dados/C01_68_referencia.npz');v2=array(V/'referencia/REFERENCIA_C01_68_V2.npz');delta=array(V/'referencia/DELTA_U1_690.npz')['added_positive']
assert np.array_equal(parent['valid'],v2['valid'])
assert np.array_equal(v2['labels']==1,(parent['labels']==1)|delta)
assert not (delta&(parent['labels']==1)).any()
assert ((parent['labels']!=v2['labels'])==delta).all()
versions={'parent':counts(parent['labels']),'delta_positive':int(delta.sum()),'V2':counts(v2['labels']),'validity_equal':True,'parent_preserved':True,'derived_later_analysis_not_model_improvement':True,'version_record':str(V/'REGISTRO_REFERENCIA_C01_68_V2.json')}
read(V/'REGISTRO_REFERENCIA_C01_68_V2.json');read(V/'referencia/REFERENCIA_C01_68_V2.json')
p01=array(C/'dados/historicos/dados/P01_65_referencia.npz')
versions['P01_65_separate_support']=counts(p01['labels'])
# G01: reconstruct editorial masks and native geometry, never scientific labels.
edit=read(C/'dados/historicos/dados/editorial_masks.json')['ESM4']
valid=np.ones((edit['height'],edit['width']),bool)
for b in edit['excluded_boxes']:
 x0,y0,x1,y1=b['box'];valid[y0:y1,x0:x1]=False
geom=array(C/'resultados/G01_40_SUPORTE_GEOMETRICO.npz')
assert geom['inside_native'].sum()==454*488
assert geom['valid'].sum()==valid[:454,436:924].sum()
g01={'native_valid':int(valid.sum()),'native_excluded':int((~valid).sum()),'context_xyxy':[436,-34,924,454],'context_total':488*488,'outside_native':int((~geom['inside_native']).sum()),'native_intersection':int(geom['inside_native'].sum()),'editorial_invalid_inside':int((geom['inside_native']&~geom['valid']).sum()),'context_valid':int(geom['valid'].sum()),'contains_membership_labels':False,'censorship':'Upper native-field intersection and crop boundaries do not establish physical terminations. Historical AI observation; no new human adjudication.'}
read(C/'resultados/DIAGNOSTICO_ESPACIAL_G01_40.json')
# Reproduce documented scale-bar raster diagnostic (not a physical calibration).
scale=[]
for row in native:
 im=np.asarray(Image.open(ROOT/row['path']))[...,0]
 dark=im[918,750:]<32
 runs=[];start=None
 for k,on in enumerate(np.r_[dark,False]):
  if on and start is None:start=k
  if not on and start is not None:
   if k-start>=100:runs.append([750+start,750+k,k-start])
   start=None
 scale.append({'path':row['path'],'horizontal_dark_runs_x_start_stop_length_y918':runs})
note(C/'registros/COUNCIL_A_FISICA.md')
# Scientific metrics are diagnostics of saved fields, never EPE.
decision=read(P/'DECISAO_CIENTIFICA.json')
note(P/'RELATORIO_CIENTIFICO_C01.md')
metrics=read(P/'campos_execucao_unica/METRICS.json')
primary=[r for r in metrics if r['case'].startswith('ESM1_')]
sens=[r for r in metrics if r['case'].startswith('sensitivity_')]
assert (len(primary),len(sens))==(24,8)
recounts=[]
for r in primary:
 path=P/'campos_execucao_unica'/f"{r['case']}_{r['method']}_{r['direction']}.npz"
 z=array(path);assert z['flow_native_px'].shape==(380,340,2)
 roi=np.zeros((380,340),bool);roi[60:360,70:290]=True
 support=z['support']&roi;accepted=z['accepted']&roi
 magnitude=np.linalg.norm(z['flow_native_px'],axis=-1)
 p95=float(np.percentile(magnitude[support],95))
 assert int(accepted.sum())==r['accepted'] and int(support.sum())==r['observable']
 assert np.isclose(p95,r['magnitude']['p95'])
 assert r['EPE'] is None
 recounts.append({'case':r['case'],'method':r['method'],'direction':r['direction'],'observable':int(support.sum()),'accepted':int(accepted.sum()),'coverage':float(accepted.sum()/roi.sum()),'p95_magnitude_px':p95,'real_EPE':None})
zeros=sorted((ROOT/P/'campos_execucao_unica').glob('ESM1_*_ZERO_*.npz'))
assert len(zeros)==12
for zpath in zeros:assert not array(zpath.relative_to(ROOT))['flow_native_px'].any()
# Known-transform controls: compute forward EPE only where known truth exists.
controlmetrics=read(A/'controles/RUN_006/METRICS.json');controls=[]
for r in controlmetrics:
 if r['direction']!='forward':continue
 z=array(A/'controles/RUN_006'/f"{r['case']}_inputs.npz")
 f=array(A/'controles/RUN_006'/f"{r['case']}_{r['method']}_forward.npz")['flow_native_px']
 known=z['known']&np.isfinite(f).all(-1)&np.isfinite(z['synthetic_truth']).all(-1)
 e=np.linalg.norm(f-z['synthetic_truth'],axis=-1)[known]
 mean=float(e.mean()) if e.size else None
 assert np.isclose(mean,r['EPE']['mean'])
 controls.append({'case':r['case'],'method':r['method'],'known_pixels':int(known.sum()),'EPE_mean_px':mean,'reported_EPE_mean_px':r['EPE']['mean'],'coverage_reported':r['coverage'],'truth':'synthetic known transformation only'})
note(A/'src/study5_flow/runner.py');note(A/'src/study5_flow/geometry.py');note(A/'controles/LEIA_ME_CONTROLES.md')
# Inclusive native pixel-centre indices; latest registered response is authoritative.
human=read(I/'referencias/C01_68_69_RB_RESPOSTAS_2026-12-02T12-13-55.442Z.json')
last=human['history'][4]; assert last['id']=='e3069d16-a26d-4355-8011-c459feb3260f'
response=last['response'];bounds={};intervals={}
def diff(a,b):return [b[0]-a[2],b[1]-a[3],b[2]-a[0],b[3]-a[1]]
for feature in ['T','R_B']:
 bounds[feature]={frame:response[feature]['locations'][frame]['bounds'] for frame in ['68','69']}
 intervals[feature]=diff(bounds[feature]['68'],bounds[feature]['69'])
intervals['relative']=diff(intervals['R_B'],intervals['T'])
assert intervals=={'T':[-16,-25,17,10],'R_B':[-19,-20,18,21],'relative':[-34,-46,36,30]}
read(I/'RESULTADO_INTERVALAR_DERIVADO.json')
read(Path('C01_ENCERRAMENTO_T67_20261201_182706/T67_VIGENTE.json'))
for path in [C/'revisao_assistida/received_statements/C01_REJEICAO_A_20261129_182926/MENSAGEM_HUMANA_LITERAL.txt',C/'revisao_assistida/received_statements/C01_CONFIRMACAO_B_20261129_183655/MENSAGEM_HUMANA.txt']:
 note(path)
# Scoped inventories: file counts, native-frame keys and case instances are separate.
m0=read(Path('m0/manifestos/frames.json'));m0sources=read(Path('m0/manifestos/sources.json'))
M0count={'manifest_rows':len(m0),'unique_manifest_paths':len({r['path'] for r in m0}),'unique_native_source_frame_keys':len({(r['source_id'],r['index_zero_based']) for r in m0}),'by_acquisition':dict(collections.Counter(r['source_id'] for r in m0)),'inspection':'manifest recounted; 311 image files not opened or rehashed in this audit'}
acquisitions=[{'id':s['source_id'],'modality':s.get('modality'),'acquisition':s.get('acquisition_documented'),'historical_full_video_frame_count':(s.get('historical_metadata') or {}).get('frame_count'),'current_inspection':'manifest read only; original video not rehashed/decoded'} for s in m0sources['sources']]
counts_scope={'M0':M0count,'continuity_selected_case_instances':len(native),'continuity_selected_unique_native_images':len({(r['source'],r['frame']) for r in native}),'continuity_selected_unique_PNG_hashes':len({r['sha256'] for r in native}),'continuity_selected_by_case':dict(collections.Counter(r['case'] for r in native)),'historical_training_presentations_global':None,'historical_training_presentations_reason':'Must be taken per experiment from execution receipts; no universal count inferred from frame or pixel counts.','crop_count_in_this_audit':0,'global_repository_file_count':None,'global_repository_file_count_reason':'Versioned copies, reports and environments do not define an experimental sample denominator.'}
figures=[C/'figuras/05_G01_DIAGNOSTICO_ESPACIAL.png',V/'SUCESSORA_E_ACRESCIMOS.png',A/'controles/CONTRASTE_E_COBERTURA.png',A/'controles/ARMADILHAS_ARTIFICIAIS.png',P/'vistas/ESM1_65_66_forward_comparacao.png',P/'vistas/ESM1_68_69_forward_comparacao.png',P/'vistas/SENSIBILIDADE_noise1_forward.png',I/'INTERVALOS_APARENTES_RELATIVOS.png']
for path in figures:note(path,'existing_figure_file_hashed; not_new_observation')
minimal=[r['path'] for r in native]+[str(C/'dados/historicos/dados/C01_68_referencia.npz'),str(C/'dados/historicos/dados/P01_65_referencia.npz'),str(C/'dados/historicos/dados/editorial_masks.json'),str(C/'resultados/G01_40_SUPORTE_GEOMETRICO.npz'),str(V/'referencia/REFERENCIA_C01_68_V2.npz'),str(V/'referencia/DELTA_U1_690.npz'),str(I/'referencias/C01_68_69_RB_RESPOSTAS_2026-12-02T12-13-55.442Z.json'),str(I/'RESULTADO_INTERVALAR_DERIVADO.json'),str(P/'primarios/METRICAS.json'),str(P/'sensibilidade/METRICAS.json')]+[str(p) for p in figures]
for method in ['TVL1','SEA_RAFT']:
 minimal += [str(P/'campos_execucao_unica'/f'ESM1_65_66_{method}_forward.npz'),str(A/'controles/RUN_006'/f'B_translate_contrast_64_{method}_forward.npz')]
minimal.append(str(A/'controles/RUN_006/B_translate_contrast_64_inputs.npz'))
for path in minimal:
 if path not in sources:note(Path(path))
report={'schema':'study5.temporal.audit.v1','scope':'read preserved sources; recalculate masks, diagnostics, synthetic EPE and interval arithmetic only','native_images':native,'acquisitions_reported':acquisitions,'counts_by_explicit_scope':counts_scope,'references_recounted':versions,'G01_recounted':g01,'scale_discrepancy':{'historical_report_px':170,'documented_raster_run_px':357,'new_raster_recount':scale,'nominal_label_um_reported':500,'physical_conversion_authorized':False,'use_units':['px','px2','native_px_per_interval'],'scientific_scale':None},'flow':{'primary':24,'sensitivity':8,'zero_analytic':12,'shape_hwc':[380,340,2],'origin_xy':[900,520],'context_xyxy':[900,520,1240,900],'ROI_xyxy':[970,580,1190,880],'axis':'H,W,(dx,dy); x right,y down','units':'native pixels per adjacent frame interval','primary_recounts':recounts,'synthetic_forward_EPE_recounts':controls,'conclusion':'C: evidence insufficient for relative motion using fixed recipe; not immobility, material identity, detachment, or transport. Later human recognition is assisted and does not retroactively establish dense flow truth.','real_EPE':None,'physical_accuracy':None,'coverage_is_accuracy':False,'new_fields':0,'decision_source':decision},'interval_reproduction':{'authority':'history[4].response','registered_id':last['id'],'bounds_inclusive_pixel_centres':bounds,'delta_69_minus_68':intervals,'probabilistic':False,'centres_used':False,'new_observations':0,'conclusion':'Esta tentativa não resolve uma direção relativa na precisão disponível.'},'semantics':{'A_to_B':'A guide rejected by human; B accepted as approximate location only in frame65. Guide pixels are not target labels; no propagation.','T67':'Approximate region confirmed; termination indeterminate; review closed.','T68_T69':'Human comparable apparent termination after AI proposal/adjustment; shape changed and69confounding noted; location limits, not contour or material path.','R_B':'Human comparable bright patch near apparent B root; larger/different shape in69; growth is human hypothesis, not verified physical cause; stationary or rigid B not established.'},'figures_existing':[str(p) for p in figures],'minimum_temporal_package_sources':minimal,'source_manifest':sources,'operations_current_audit':{'unique_native_images_loaded':len(native),'native_image_load_calls':2*len(native),'preserved_estimated_flow_arrays_loaded':24+24,'analytic_zero_arrays_loaded':12,'new_flow':0,'new_ECC':0,'training':0,'inference':0,'new_segmentation':0,'transport':0,'CVAT_writes':0,'human_reviews_reopened':0}}
preservation={path:(hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==entry['sha256']) for path,entry in sources.items()}
assert all(preservation.values())
report['source_preservation_rechecked_after_audit']={'all_unchanged':True,'files':len(preservation)}
(OUT/'AUDITORIA_TEMPORAL.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
(OUT/'PACOTE_MINIMO_TEMPORAL.json').write_text(json.dumps({p:sources[p] for p in minimal},ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'native_images':len(native),'reference_counts':versions,'G01':g01,'primary_fields':len(primary),'synthetic_forward_EPE_recounts':len(controls),'intervals':intervals,'sources_hashed':len(sources)},ensure_ascii=False,indent=2))
