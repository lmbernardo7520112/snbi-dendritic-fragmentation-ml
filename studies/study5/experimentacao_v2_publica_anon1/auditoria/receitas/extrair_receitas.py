"""Auditoria somente de registros/texto. Não importa bibliotecas neurais nem abre pesos."""
from pathlib import Path
import collections
import csv
import hashlib
import json
import shutil

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
N = 'experimento_integrado/fechamento_cientifico_v2/'
A = 'CAMPANHA_FINAL_ASSISTIDA_CVAT_20261110_225059/'
F = A + 'ENSAIO_CIENTIFICO_FCS_P01_20261111_111157/'
S = F + 'registros/configuracao_selada/'
D = 'TRILHA3_213_SELECAO_MODELOS_STUDY5_20261122_124417/'
V1 = 'TRILHA3_214_EXPERIMENTACAO_STUDY5_20261202_103507/'
MISSING = 'não localizado nos registros consultados'
sources = {}

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def source(p):
    if p not in sources:
        original = ROOT / p
        target = HERE / 'fontes' / p
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(original, target)
        assert original.read_bytes() == target.read_bytes()
        sources[p] = {'path': p, 'sha256': sha(original), 'bytes': original.stat().st_size,
                      'portable_path': str(target.relative_to(HERE.parents[1]))}
    return p

def read(p):
    source(p)
    return json.loads((ROOT/p).read_text())

def ref(p, location):
    return {'file': source(p), 'location': location, 'sha256': sources[p]['sha256']}

def field(value, *provenance, status='registrado', note=None):
    result = {'value': value, 'status': status, 'provenance': list(provenance)}
    if note:
        result['note'] = note
    return result

def absent(scope, *provenance):
    result = field(MISSING, *provenance, status='não localizado')
    result['search_scope'] = scope
    return result

cfgp = N+'CONTRATO_CIENTIFICO_V2.json'
cfg = read(cfgp)['training']
bankp = N+'REFERENCIAS_V2/banco_comparavel_v1/BANCO_COMPARAVEL.json'
bank = read(bankp)
inputp = N+'REFERENCIAS_V2/banco_comparavel_v1/ENTRADAS.json'
inputs = read(inputp)['units']
resultp = N+'revisao_escopo_segmentacao_v1/execucao_b1b2_v1/RESULTADOS.json'
results = read(resultp)
rolep = S+'config/MANIFESTO_PAPEIS_ENSAIO.json'
roles = read(rolep)
planp = S+'config/PLANO_EXECUCAO.json'
plan = read(planp)
gridp = S+'config/GRADE_UPDATES_PLANEJADA.json'
grid = read(gridp)
fresultp = F+'resultados_nativos/RESULTADOS.json'
fresults = read(fresultp)
dcfgp = D+'registros/CONFIGURACAO_FIXA.json'
dcfg = read(dcfgp)
dreceiptp = D+'resultados/FT_P01_CONCLUIDO.json'
dreceipt = read(dreceiptp)
original = D+'registros/aula_EXECUTADA_ORIGINAL.py'
core = N+'src/core.py'
nominal = N+'src/nominal.py'
scoped = N+'src/segmentation.py'
numeric = S+'runner/numeric.py'
backend = S+'runner/backend.py'
contract = S+'runner/contract.py'
snapshot = S+'runner/source_snapshot.py'
for p in [V1+'auditoria/modelo_io/EVIDENCIAS_MODELO_PERDA.json',
          V1+'auditoria/fcs/SPLITS_AUDITADOS.json', V1+'auditoria/fcs/FONTES_INSPECIONADAS.json',
          core, nominal, scoped, numeric, backend, contract, snapshot, original,
          'experimento_integrado/coerencia_treino_inferencia/src/shared.py']:
    source(p)

recipes = {}
architecture = 'Model: encoder–decoder com skips; blocos Conv3×3/GroupNorm(4)/ReLU; larguras 16/32/64/128; upsampling bilinear; cabeça Conv1×1 de 1 logit'
loss = 'BCE média entre classes presentes (0 e 1) + 1 − Dice suave no suporte conhecido; epsilon Dice=1e-6; y=-1 excluído; inválidos marcados -1'

for arm in ('B1','B2'):
    rp = N+f'MODELOS/SEGMENTATION_SCOPE_1/{arm}/receipt.json'
    receipt = read(rp)
    row = {}
    row['architecture'] = field(architecture, ref(core,'lines 39–50'))
    row['channels'] = field(cfg[arm+'_channels'],ref(cfgp,'$.training.'+arm+'_channels'))
    row['channel_composition'] = field('1 intensidade central + distância ao prompt positivo + distância ao negativo' if arm=='B1' else '5 intensidades t−2…t+2 + distância ao prompt positivo + distância ao negativo', ref(core,'lines 15–23'))
    row['input_shape'] = field([1,cfg[arm+'_channels'],488,488],ref(inputp,'$.units[?(@.arm=="'+arm+'")].x_shape'))
    row['initialization'] = field(cfg['init'],ref(cfgp,'$.training.init'),ref(scoped,'lines 306–308'))
    row['optimizer'] = field('AdamW; todos os parâmetros do modelo',ref(nominal,'line 128'))
    row['scheduler_and_clipping'] = absent('Contrato training, corpo integral de fit_engine e caminho scoped: não há configuração/chamada explícita de scheduler ou gradient clipping nesses registros; não deduzir opções efetivas por convenção.',ref(cfgp,'$.training'),ref(nominal,'lines 121–167'),ref(scoped,'lines 285–341'))
    for key in ('lr','weight_decay','seed'):
        row[key] = field(cfg[key],ref(cfgp,'$.training.'+key))
    for key in ('betas','eps'):
        row[key] = absent('CONTRATO_CIENTIFICO_V2.json $.training; nominal.py fit_engine; segmentation.py caminho scoped; receipts B1/B2. Nenhum checkpoint foi desserializado para procurar defaults efetivos.',ref(cfgp,'$.training'),ref(nominal,'line 128'),ref(rp,'$'))
    row['physical_batch'] = field(1,ref(inputp,'$.units[?(@.arm=="'+arm+'")].x_shape[0]'),ref(nominal,'lines 145–149'),status='derivado diretamente do código/forma registrada')
    row['gradient_accumulation'] = field('9 apresentações ponderadas; zero_grad uma vez, backward por exemplo, step uma vez por época',ref(nominal,'lines 145–149'),ref(bankp,'$.summary.TRAIN'))
    for out,key in [('epochs_completed','epoch'),('optimizer_updates','updates'),('training_forwards','train_forwards'),('selection_forwards','validation_forwards')]:
        row[out] = field(receipt['state'][key],ref(rp,'$.state.'+key))
    row['evaluation_forwards'] = field(receipt['prediction_forwards_committed'],ref(rp,'$.prediction_forwards_committed'),note='13 produtos pós-seleção: 9 treino + 4 validação retrospectiva; contadores separados dos forwards de seleção.')
    row['freeze'] = field('Nenhum congelamento explícito nesse caminho; AdamW recebe model.parameters()',ref(scoped,'lines 306–314'),ref(nominal,'lines 128,145–149'))
    row['loss'] = field(loss,ref(core,'lines 29–37'),ref('experimento_integrado/coerencia_treino_inferencia/src/shared.py','lines 36–37'))
    row['sample_weighting'] = field(bank['summary']['TRAIN']['weights_by_unit'],ref(bankp,'$.summary.TRAIN.weights_by_unit'),ref(nominal,'lines 22–28'),note='Oito ocasiões com peso0.1; segmento tênue C01 com peso0.2. Igualdade entre identidades dentro do grupo, não entre todos os pixels.')
    row['selection_weighting'] = field(bank['summary']['VALIDATION_RETROSPECTIVE']['weights_by_unit'],ref(bankp,'$.summary.VALIDATION_RETROSPECTIVE.weights_by_unit'),ref(nominal,'lines 22–28,159'))
    row['checkpoint_selection'] = field({'rule':'menor perda ponderada de validação, melhora se value < best−1e-8','selected_epoch':results['arms'][arm]['selected_epoch'],'best_loss':receipt['state']['best'],'best_sha256':receipt['best_sha256']},ref(nominal,'lines 159–165'),ref(resultp,'$.arms.'+arm+'.selected_epoch'),ref(rp,'$.state.best; $.best_sha256'))
    row['stop_rule'] = field({'configured':{'epochs_max':cfg['epochs_max'],'patience':cfg['patience'],'minutes_per_fit_max':cfg['minutes_per_fit_max']},'triggered':results['arms'][arm]['stopping_conditions_met'],'bad_epochs':receipt['state']['bad_epochs']},ref(cfgp,'$.training.epochs_max; $.training.patience; $.training.minutes_per_fit_max'),ref(nominal,'lines 139–144'),ref(resultp,'$.arms.'+arm+'.stopping_conditions_met'),ref(rp,'$.state.bad_epochs'),note='Orçamento de30min é tempo acumulado medido de treino/validação, checado entre épocas; não corte rígido de relógio.')
    row['determinism'] = field({'seed_python_numpy_torch':17,'torch_threads':4,'deterministic_algorithms':MISSING},ref(scoped,'lines 306–308'),status='parcialmente registrado',note='Busca: configuração training, corpo do caminho scoped, fit_engine e receipts. Não assumir ativação de algoritmos determinísticos pelo título de core.py.')
    for output,split in [('training_data','TRAIN'),('selection_data','VALIDATION_RETROSPECTIVE')]:
        units=[u for u in inputs if u['arm']==arm and u['split']==split]
        row[output]=field([{'id':u['id'],'indices':u['indices'],'group':u['group'],'identity':u['identity'],'file':u['file'],'sha256':u['sha256']} for u in units],ref(inputp,'$.units[?(@.arm=="'+arm+'" && @.split=="'+split+'") ]'),ref(bankp,'$.summary.'+split))
    row['evaluation_data'] = field('Mesmas9 unidades de treino (ressubstituição) + mesmas4 de seleção (validação retrospectiva exposta); teste independente não estabelecido',ref(scoped,'lines 329–345'),ref(bankp,'$.evaluation; $.historical_exposure'))
    row['exposure_and_limits'] = field({'historical_exposure':bank['historical_exposure'],'partial_labels_only':bank['partial_labels_only'],'reference_classes':bank['reference_classes'],'evaluation':bank['evaluation'],'unit_semantics':bank['unit_semantics']},ref(bankp,'$.historical_exposure; $.partial_labels_only; $.reference_classes; $.evaluation; $.unit_semantics'))
    recipes[arm+'_nominal'] = row

fcs_event_check = {}
for arm in ('B1','B2'):
    for branch in ('F','C','S'):
        row={}
        row['architecture']=field(architecture,ref(snapshot,'class Block; class Model'),ref(V1+'auditoria/modelo_io/EVIDENCIAS_MODELO_PERDA.json','$.architecture_and_loss_same_ast_core_vs_fcs'))
        row['channels']=field(3 if arm=='B1' else 7,ref(backend,'lines 11,75'))
        row['channel_composition']=recipes[arm+'_nominal']['channel_composition']
        row['input_shape']=field([1,3 if arm=='B1' else 7,488,488],ref(numeric,'lines 28–31'))
        row['initialization']=field(plan['parent_checkpoints'][arm],ref(planp,'$.parent_checkpoints.'+arm),ref(backend,'lines 70–76'),note='F preserva o parent; C/S partem de cópias estritas do mesmo parent, estados de otimizador novos e iguais.')
        row['loss']=field(loss,ref(snapshot,'balanced_loss'),ref(V1+'auditoria/modelo_io/EVIDENCIAS_MODELO_PERDA.json','$.architecture_and_loss_same_ast_core_vs_fcs.balanced_loss'))
        if branch=='F':
            for key in ('optimizer','lr','weight_decay','betas','eps','physical_batch','gradient_accumulation','sample_weighting'):
                row[key]=field('não aplicável: comparador histórico congelado, sem ajuste no ensaio F/C/S',ref(backend,'lines 85–86'))
            row['optimizer_updates']=field(0,ref(backend,'lines 78–86'),note='Zero novos updates de F neste ensaio; a origem possui o treinamento nominal descrito separadamente.')
            row['training_forwards']=field(0,ref(backend,'lines 78–86'))
            row['selection_forwards']=field(0,ref(backend,'lines 85–86'))
            row['evaluation_forwards']=field(0,ref(backend,'lines 85–86'),note='Zero novos forwards de F no ensaio: métricas congeladas lidas do arquivo; não é contador da inferência histórica que originou F.')
            row['historical_baseline_forwards']=absent('PLANO_EXECUCAO.frozen_metrics_path, resultados F/C/S e leitura de comparadores em backend.py: há linhas históricas de produto, mas não recibo de contagem total da campanha que originou F.',ref(planp,'$.frozen_metrics_path'),ref(backend,'lines 85–86'))
            row['freeze']=field('Pesos históricos mantidos como comparador; sem otimização',ref(backend,'lines 85–86'))
            row['checkpoint_selection']=field('best.pt já selecionado no nominal; nenhum novo checkpoint de F selecionado na reserva F/C/S',ref(planp,'$.parent_checkpoints.'+arm),ref(backend,'lines 85–86'))
            row['stop_rule']=field('não aplicável: nenhuma otimização de F neste ensaio',ref(backend,'lines 85–86'))
            row['training_data']=field('não aplicável a F neste ensaio; origem nominal registrada em '+arm+'_nominal',ref(backend,'lines 85–86'))
            row['seed']=field('não aplicável a novas operações neurais de F neste ensaio; origem nominal seed17',ref(backend,'lines 85–86'),ref(cfgp,'$.training.seed'))
            row['determinism']=field('não aplicável a novas operações neurais de F neste ensaio',ref(backend,'lines 85–86'))
        else:
            eventp=F+f'resultados_nativos/{arm}_{branch}/EVENTOS.jsonl'
            source(eventp)
            events=[json.loads(line) for line in (ROOT/eventp).read_text().splitlines()]
            counts=collections.Counter(e['event'] for e in events)
            assert counts['STEP_COMMITTED']==20 and counts['TRAIN_COMMITTED']==260 and counts['RESERVE_COMMITTED']==4
            actual_presentations=[(e['unit'],e['weight']) for e in events if e['event']=='TRAIN_COMMITTED']
            expected_presentations=[]
            for update in grid:
                expected_presentations.extend(zip(update['base_units'],update['base_weights']))
                expected_presentations.extend(zip(update['extra_control_units' if branch=='C' else 'extra_supervision_units'],update['extra_weights']))
            assert actual_presentations==expected_presentations
            # The official sealed copy preserves exactly the originally audited pilot log bytes.
            pilot=A+f'EXECUTOR_FCS_20261111_095626/runs/piloto_fcs_01/{arm}_{branch}/EVENTOS.jsonl'
            assert (ROOT/eventp).read_bytes()==(ROOT/pilot).read_bytes()
            fcs_event_check[arm+'_'+branch]={'counts':dict(counts),'event_file':eventp,'same_bytes_as_v1_audited_pilot':True,'pilot_file':pilot,'sha256':sha(ROOT/eventp),'all_260_unit_weight_pairs_match_sealed_grid':True}
            row['optimizer']=field('AdamW; todos os parâmetros; estados reiniciados igualmente entre C/S',ref(numeric,'lines 18–25'),ref(planp,'$.optimizer.reset_all_states_in_both_candidates'))
            row['scheduler_and_clipping']=field({'scheduler':plan['optimizer']['scheduler'],'gradient_clipping':plan['optimizer']['gradient_clipping']},ref(planp,'$.optimizer.scheduler; $.optimizer.gradient_clipping'),ref(backend,'lines 47–53'))
            for key in ('lr','weight_decay','betas','eps'):
                row[key]=field(plan['optimizer'][key],ref(planp,'$.optimizer.'+key),ref(numeric,'line 22'))
            row['physical_batch']=field(1,ref(gridp,'$[*].planned_physical_batch'),ref(numeric,'line 29'))
            row['gradient_accumulation']=field('13 apresentações/backwards ponderados por update; uma chamada step após os13',ref(contract,'lines 41–49'),ref(backend,'lines 47–55'))
            for output,event in [('optimizer_updates','STEP_COMMITTED'),('training_forwards','TRAIN_COMMITTED'),('evaluation_forwards','RESERVE_COMMITTED')]:
                row[output]=field(counts[event],ref(eventp,'JSONL: count(event=="'+event+'")'),status='recontado nos eventos históricos')
            row['selection_forwards']=field(0,ref(backend,'lines 54–65'),note='Reserva só após checkpoint fixo; não seleciona checkpoint.')
            row['freeze']=field('Nenhum congelamento explícito; AdamW(model.parameters())',ref(numeric,'lines 18–25'),ref(backend,'lines 47–53'))
            row['sample_weighting']=field({'base_units':grid[0]['base_units'],'base_weights':grid[0]['base_weights'],'extra_units':'4 repetições da base conforme grade por update' if branch=='C' else grid[0]['extra_supervision_units'],'extra_weights':grid[0]['extra_weights'],'total_weight':1.0},ref(gridp,'$[*].base_units; $[*].base_weights; $[*].extra_'+('control' if branch=='C' else 'supervision')+'_units; $[*].extra_weights'),ref(contract,'lines 30–49'),note='0.5×objetivo-base histórico +0.5×quatro slots extras. A composição de C varia segundo a grade preservada.')
            row['checkpoint_selection']=field('FIXED_FINAL_NO_RESERVE_SELECTION: final_update20.pt',ref(backend,'lines 54–57'),ref(eventp,'JSONL event=="FINAL_SAVED"'))
            row['stop_rule']=field('20 updates fixos; sem early stopping/seleção por reserva',ref(contract,'lines 41–49'),ref(backend,'lines 54–59'))
            row['seed']=field(17,ref(numeric,'lines 14–15'),ref(backend,'lines 79–81'))
            row['determinism']=field({'deterministic_algorithms':True,'torch_threads':4,'interop_threads':1,'equal_initial_states':fresults['initial_equality'][arm]},ref(backend,'line 68'),ref(fresultp,'$.initial_equality.'+arm))
            row['training_data']=field('9 unidades ESM1 da base; '+('4 repetições dessa base por update conforme grade' if branch=='C' else '4 unidades P01/ESM4 intervenção82,83,91,92;7062 positivos/0 negativos dirigidos'),ref(rolep,'$.base_train_units; $.role_counts.INTERVENCAO_INTERNA_EXPOSTA'),ref(gridp,'$[*]'))
        row['epochs_completed']=absent('O ensaio F/C/S é registrado por updates/slots; PLANO_EXECUCAO, grade, contract.run_branch e EVENTOS não registram épocas.',ref(planp,'$.updates'),ref(contract,'lines 41–49'))
        row['selection_data']=field('Nenhum dado de reserva para seleção do checkpoint: final update20 fixo em C/S; F usa best nominal já existente',ref(backend,'lines 54–65,85–86'))
        row['evaluation_data']=field(roles['role_counts']['RESERVA_INTERNA_EXPOSTA'],ref(rolep,'$.role_counts.RESERVA_INTERNA_EXPOSTA'),note='65,66,73,74;5674 positivos/65 negativos dirigidos. Produtos raw e selected preservados separadamente.')
        row['exposure_and_limits']=field({k:roles[k] for k in ('independent_test','reservation_claim','selected_by','historical_results_already_known','B2_source_overlap_between_roles')},ref(rolep,'$.independent_test; $.reservation_claim; $.selected_by; $.historical_results_already_known; $.B2_source_overlap_between_roles'),note='Sem interseção de fontes B2 entre os papéis não torna a reserva cega/independente; resultados já conhecidos motivaram a intervenção.')
        recipes[arm+'_'+branch]=row

row={}
row['architecture']=field(architecture,ref(core,'lines 39–50'),ref(original,'lines 18–22,75–76'))
row['channels']=field(3,ref(original,'line 76'))
row['channel_composition']=recipes['B1_nominal']['channel_composition']
row['input_shape']=field([1,3,488,488],ref(original,'lines 59–60,133'))
row['initialization']=field({'parent_checkpoint':D+'pesos/B1_historica.pt','sha256':recipes['B1_nominal']['checkpoint_selection']['value']['best_sha256'],'origin':N+'MODELOS/SEGMENTATION_SCOPE_1/B1/best.pt'},ref(V1+'auditoria/modelo_io/EVIDENCIAS_MODELO_PERDA.json','$.checkpoint_chain'),ref(original,'lines 75–76,132'))
row['optimizer']=field(dcfg['fine_tuning']['optimizer'],ref(dcfgp,'$.fine_tuning.optimizer'),ref(original,'line 136'))
row['scheduler_clipping_augmentation']=field({k:dcfg['fine_tuning'][k] for k in ('scheduler','gradient_clipping','augmentations')},ref(dcfgp,'$.fine_tuning.scheduler; $.fine_tuning.gradient_clipping; $.fine_tuning.augmentations'),ref(original,'lines 133–142'))
for key in ('lr','weight_decay','betas','eps'):
    row[key]=field(dcfg['fine_tuning'][key],ref(dcfgp,'$.fine_tuning.'+key),ref(original,'line 136'))
row['physical_batch']=field(dcfg['fine_tuning']['batch_size'],ref(dcfgp,'$.fine_tuning.batch_size'),ref(original,'line 133'))
row['gradient_accumulation']=field('Sem acumulação entre exemplos:1 forward/backward e1 step em cada update; zero_grad a cada passo',ref(original,'lines 139–142'))
row['epochs_completed']=absent('CONFIGURACAO_FIXA.fine_tuning, run_finetune original e FT_P01_CONCLUIDO: orçamento registrado como10 updates sobre o mesmo exemplo, sem contador de épocas.',ref(dcfgp,'$.fine_tuning'),ref(original,'lines 129–158'))
for key in ('optimizer_updates','training_forwards','evaluation_forwards'):
    row[key]=field(dreceipt[key],ref(dreceiptp,'$.'+key))
row['selection_forwards']=field(0,ref(original,'lines 139–149'),note='Antes/depois são2 forwards de avaliação sobre o próprio exemplo; não selecionam checkpoint.')
row['freeze']=field({'frozen_prefix':dcfg['fine_tuning']['frozen_prefix'],'trainable_prefixes':dcfg['fine_tuning']['trainable_prefixes'],'frozen_elements':sum(p['numel'] for p in dreceipt['parameters'] if not p['trainable']),'trainable_elements':sum(p['numel'] for p in dreceipt['parameters'] if p['trainable'])},ref(dcfgp,'$.fine_tuning.frozen_prefix; $.fine_tuning.trainable_prefixes'),ref(dreceiptp,'$.parameters[*].numel; $.parameters[*].trainable'),ref(original,'lines 24–27,140'))
row['loss']=field(loss,ref(original,'lines 18–22,140'),ref(core,'lines 29–37'))
row['sample_weighting']=field('Um exemplo P01/65 repetido em10 passos; sem coeficiente adicional entre exemplos; BCE balanceia classes presentes internamente',ref(original,'lines 133–142'))
row['checkpoint_selection']=field(dcfg['fine_tuning']['selection'],ref(dcfgp,'$.fine_tuning.selection'),ref(original,'lines 139–149'),note='Cada estado é salvo; o desfecho é exatamente update10, sem escolha pela menor perda.')
row['stop_rule']=field('10 updates fixos; falha guarda estado e interrompe; sem reinício automático',ref(original,'lines 139–161'),ref(dcfgp,'$.fine_tuning.retry'))
row['seed']=field(dcfg['seed'],ref(dcfgp,'$.seed'),ref(original,'lines 66–67,132'))
row['determinism']=field({'deterministic_algorithms':True,'device':dcfg['device'],'dtype':dcfg['dtype'],'threads':dcfg['threads']},ref(dcfgp,'$.device; $.dtype; $.threads'),ref(original,'lines 66–67,132'))
row['training_data']=field({'source':'ESM4','frame':65,'known_positive':1180,'known_negative':65,'context':dcfg['P01']['context'],'positive_prompt':dcfg['P01']['positive'],'negative_prompts':dcfg['P01']['negative']},ref(dcfgp,'$.P01'),ref(original,'lines 57–60,133'))
row['selection_data']=field('Nenhum conjunto para selecionar checkpoint; update10 fixo',ref(original,'lines 139–149'))
row['evaluation_data']=field('O próprio exemplo P01/65 utilizado para ajuste; antes e após update10',ref(dreceiptp,'$.title; $.source; $.frame; $.generalization_evaluated'),ref(original,'lines 133–158'))
row['exposure_and_limits']=field({'exposure':dcfg['P01']['exposure'],'generalization_evaluated':dreceipt['generalization_evaluated'],'applied_to_C01':dreceipt['applied_to_C01']},ref(dcfgp,'$.P01.exposure'),ref(dreceiptp,'$.generalization_evaluated; $.applied_to_C01'))
row['loss_trajectory']=field({'before_each_update':dreceipt['loss_before_each_update'],'after_update10':dreceipt['loss_after_update10']},ref(dreceiptp,'$.loss_before_each_update; $.loss_after_update10'),note='0.696358 final é menor que0.944409 inicial, mas maior que0.667168 imediatamente antes do último passo.')
recipes['didatico_10_updates']=row

tables={
 'nominal':{'columns':['Parâmetro','B1 nominal','B2 nominal'],'rows':[
 ['Entrada','3 canais;1 frame','7 canais;5 frames'],['Inicialização','aleatória;seed17','aleatória;seed17'],
 ['AdamW lr / wd','0.0003 /0.0001','0.0003 /0.0001'],['Batch / acumulação','1 /9 exemplos ponderados','1 /9 exemplos ponderados'],
 ['Épocas / updates','21 /21','59 /59'],['Forwards treino / seleção','189 /84','531 /236'],['Forwards pós-seleção','13 (9 treino+4 seleção)','13 (9 treino+4 seleção)'],
 ['Melhor época / parada','6 /paciência15','44 /paciência15'],['Treino','9 unidades ESM1','mesmas9 unidades'],['Seleção e avaliação','4 unidades ESM4 expostas','mesmas4 unidades'],
 ['Pesos dos exemplos','8×0.1 +1×0.2','iguais a B1'],['Congelamento explícito','não localizado nesse caminho','não localizado nesse caminho'],
 ['Betas/eps explícitos',MISSING,MISSING],['Teste independente','não estabelecido','não estabelecido']]},
 'fcs_didactic':{'columns':['Parâmetro','F','C (por braço)','S (por braço)','Didático'], 'rows':[
 ['Pesos iniciais','best nominal','best nominal','best nominal','best B1'],['Canais','B1:3;B2:7','B1:3;B2:7','B1:3;B2:7','3'],
 ['Updates novos','0','20','20','10'],['Forwards treino / avaliação','0 /0 novos','260 /4','260 /4','10 /2'],
 ['Batch / acumulação','não se aplica','1 /13 slots','1 /13 slots','1 /1'],['AdamW lr / wd','não se aplica','0.0003 /0.0001','0.0003 /0.0001','0.0003 /0.0001'],
 ['Betas / eps','não se aplica','(0.9,0.999) /1e−8','(0.9,0.999) /1e−8','(0.9,0.999) /1e−8'],
 ['Objetivo','comparador histórico','0.5 base+4 repetições','0.5 base+4 P01','P01/65 repetido'],
 ['Peso dos4 extras','não se aplica','4×0.125','4×0.125','não se aplica'],['Checkpoint','best nominal','update20 fixo','update20 fixo','update10 fixo'],
 ['Congelamento','sem ajuste','nenhum explícito','nenhum explícito','encoder enc.'],['Avaliação','reserva histórica','65,66,73,74','65,66,73,74','mesmo P01/65'],
 ['Alcance','reserva exposta','reserva exposta','reserva exposta','ressubstituição'],['Épocas do ensaio',MISSING,MISSING,MISSING,MISSING]]}}

payload={'schema':'STUDY5_EXECUTED_RECIPES_V2_1','kind':'HISTORICAL_RECORDS_ONLY_NO_NEURAL_OPERATIONS',
 'absence_literal':MISSING,'provenance_rule':'Cada campo tem value, status e provenance com arquivo, localização e SHA256; fontes copiadas byte a byte. Ausências delimitam busca; não foram preenchidos defaults de bibliotecas.',
 'scope':'B1/B2 nominal=SEGMENTATION_SCOPE_1; F/C/S=STUDY5_FCS_LOCAL_1; didático=TRILHA3_213 10updates. Não somar campanhas como um único treino.',
 'recipes':recipes,'comparison_tables':tables,'fcs_event_recount':fcs_event_check,
 'curriculum':'O texto curricular exige demonstrar pipeline, treinamento, validação/teste, métricas e I/O, mas não expressa obrigação de novo treinamento nem aquisição externa. Há treino histórico real; a avaliação interna exposta não estabelece teste independente. Atendimento depende do alcance admitido e não é integral automático.',
 'source_files':list(sources.values()),'operations':{'checkpoint_loads':0,'neural_forwards':0,'backwards':0,'optimizer_steps':0,'historical_source_writes':0}}
(HERE/'RECEITAS_EXPERIMENTAIS_V2.json').write_text(json.dumps(payload,indent=2,ensure_ascii=False)+'\n')
with (HERE/'RECEITAS_EXPERIMENTAIS_V2.csv').open('w',newline='') as f:
    writer=csv.writer(f);writer.writerow(['experimento','parametro','valor_json','status','proveniencia_json','alcance_busca','nota'])
    for experiment,values in recipes.items():
        for parameter,item in values.items():
            writer.writerow([experiment,parameter,json.dumps(item['value'],ensure_ascii=False),item['status'],json.dumps(item['provenance'],ensure_ascii=False),item.get('search_scope',''),item.get('note','')])
markdown=[]
for name,table in tables.items():
    markdown += [('B1/B2 nominal' if name=='nominal' else 'F/C/S e demonstração de10updates'),'', '| '+' | '.join(table['columns'])+' |','| '+' | '.join(['---']*len(table['columns']))+' |']
    markdown += ['| '+' | '.join('NR¹' if cell==MISSING else cell for cell in r)+' |' for r in table['rows']]
    markdown += ['','¹ NR = “não localizado nos registros consultados”; o alcance de cada busca está na ficha correspondente do JSON/CSV. Valores com proveniência por parâmetro no JSON/CSV. F registra zero operações novas no ensaio; isso não apaga o treino nominal nem a inferência que produziu o comparador histórico.','']
(HERE/'TABELAS_RECEITAS_V2.md').write_text('\n'.join(markdown))
(HERE/'RELATORIO_RECEITAS_V2.md').write_text('''Receitas extraídas de configurações, implementações e recibos históricos, sem carregar checkpoint e sem forward/backward/update. O JSON e o CSV registram proveniência por parâmetro. As fontes consultadas foram copiadas em `fontes/` byte a byte e vinculadas por SHA256.

B1 nominal concluiu21 épocas/21 updates, com189 forwards de treino e84 de seleção; escolheu época6. B2 concluiu59/59, com531/236; escolheu época44. Ambos pararam por paciência15. Cada época acumula nove apresentações ponderadas em um único update: não equivale a nove updates nem a batch físico9. Mais13 forwards pós-seleção por braço produziram as9 ressubstituições e4 avaliações retrospectivas.

O F/C/S é outra campanha: quatro candidatos (B1_C,B1_S,B2_C,B2_S), cada qual com20 updates,260 forwards de treino e4 avaliações na reserva interna exposta. As contagens foram recontadas de EVENTOS.jsonl. As cópias seladas desses eventos são idênticas byte a byte aos arquivos do piloto auditados na v1. F lê métricas congeladas, sem nova inferência nesse ensaio. Configurações de preparação conservam marcas antigas “não executar”/“training_executed=false”; são propostas preservadas, não recibos de execução. A execução é sustentada pelos eventos e resultados nativos, sem reescrever as marcas históricas.

Em C/S, os nove exemplos-base recebem metade do peso histórico; quatro slots extras recebem0.125 cada. C repete exemplos-base pela grade; S usa P01/82,83,91,92 com7062 positivos e nenhum negativo dirigido. O checkpoint é o update20 fixo e não o melhor resultado da reserva. Os braços e os produtos raw/selected permanecem distintos. O aumento de recuperação de S não atende à proteção negativa: S inclui65/65 negativos; F/C,0/65, nos dois braços e produtos preservados.

O didático é um terceiro ajuste, exclusivo de B1 em P01/65:10 updates,10 forwards de treino,2 de avaliação no próprio exemplo. Congela294480 elementos do encoder e ajusta242721 elementos de up/dec/head; o checkpoint do update10 é fixo. Não demonstra generalização. A perda final0.696358 é menor que a inicial0.944409, mas maior que0.667168 antes do último passo.

Não se preencheram betas/eps nominais por convenção. Não se converteu o orçamento de updates de F/C/S e do didático em épocas. O determinismo nominal registra seeds e threads; a ativação explícita de algoritmos determinísticos não foi localizada no caminho consultado. Cada ausência informa o alcance da busca. As tabelas compactas são resumo; fichas e fontes preservam a composição detalhada.

O requisito curricular recebido não exige expressamente novo treinamento nem aquisição externa. Há treino histórico efetivamente realizado. A lacuna científica é o teste independente não estabelecido: seleção e avaliações retrospectivas expostas e avaliação do próprio exemplo não devem ser renomeadas como teste independente. O atendimento depende do alcance admitido, sem nota institucional ou alegação de atendimento integral automático.
''')
assert all(sha(ROOT/s['path'])==s['sha256'] for s in sources.values())
print(json.dumps({'recipes':len(recipes),'parameter_fields':sum(map(len,recipes.values())),'source_files':len(sources),'source_bytes_preserved':True,'neural_operations':0},ensure_ascii=False))
