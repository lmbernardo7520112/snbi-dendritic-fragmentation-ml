"""Additive editorial revision of v1 cells; canonical calculations remain separate."""
import json,re,textwrap
import nbformat as nbf

def revise(cells,D):
    def find(tag):return next(c for c in cells if c['id']==tag)
    def replace(tag,text):find(tag)['source']=textwrap.dedent(text).strip()
    def add_after(tag,new):
        i=next(i for i,c in enumerate(cells) if c['id']==tag);cells[i+1:i+1]=new
    def md(tag,text):
        c=nbf.v4.new_markdown_cell(textwrap.dedent(text).strip());c['id']=tag;return c
    def code(tag,text):
        c=nbf.v4.new_code_cell(textwrap.dedent(text).strip());c['id']=tag;return c
    replace('abertura',r"""
# Study5 · Experimentação: Parte 1 · v2
### Trilha 3 · 2.1.4 · trajetória até C01/68→69
**Leonardo Maximino Bernardo · IF Goiano — Campus Urutaí**

**Como construir e avaliar uma segmentação assistida de uma porção dendrítica e investigar se as imagens permitem acompanhar sua evolução e atribuir movimento ou transporte?**

Esta v2 melhora a explicação das receitas, perdas e métricas, preservando os experimentos e a trajetória C01/P01/G01. A ausência de transporte demonstrado não invalida uma entrega sobre experimentação em segmentação. Segmentação, correspondência, desprendimento, taxa de eventos e transporte continuam sendo perguntas distintas.

Percurso principal: **40 minutos**; síntese: **10 minutos**. Há saídas incorporadas para leitura sem PyTorch ou pesos. **Validado localmente; Colab remoto não verificado.** Não se atribui nota ou atendimento institucional integral automático.

Identificações usadas sem depender só de cores: **EXPERIMENTO HISTÓRICO** (execução real passada, código apenas exibido); **RECÁLCULO NESTA EXECUÇÃO** (arrays preservados, métricas e figuras); **DEMONSTRAÇÃO OPCIONAL** (I/O seguro explicitamente ativado); **ETAPA NÃO REALIZADA** (por exemplo, teste independente e transporte físico).

Ao selecionar **Executar tudo**, o padrão não treina, não faz inferência ou fluxo e não carrega checkpoint. Ausência/corrupção de artefatos interrompe sem fallback. A verificação de I/O da preparação v2 tem recibo próprio; não é o recibo antigo da v1. O desfecho temporal permanece: **direção relativa não resolvida na precisão disponível; isso não demonstra imobilidade**.
""")
    add_after('D-sam-protocolos',[
        md('R-receitas',"""
## Receitas experimentais consolidadas · 2 min
**EXPERIMENTO HISTÓRICO → RECÁLCULO NESTA EXECUÇÃO.** Pergunta: o que foi realmente executado em cada campanha? Entram configurações, código e recibos reais; a operação abaixo lê fichas com proveniência por campo. Não cria otimizador nem inicializa redes.

As tabelas separam nominais, F/C/S e ajuste didático. Época, forward e atualização não são sinônimos: no nominal há um exemplo físico por forward e nove exemplos ponderados acumulados antes de um step. No F/C/S são13 slots ponderados por step; no didático, um. A referência F é o checkpoint nominal congelado, sem ajuste novo na campanha F/C/S.

Arquitetura, composição dos canais, origem dos pesos, congelamento, ponderação, seleção, parada, seeds e determinismo têm fichas detalhadas em `RECEITAS_EXPERIMENTAIS_V2.json` e no CSV, com arquivo/localização/hash por valor. Betas e epsilon nominais não explicitados nos registros consultados permanecem **não localizados**, sem completar por defaults da biblioteca.
"""),
        code('R-tabelas',"""
receitas=ap.js('dados/RECEITAS_EXPERIMENTAIS_V2.json')
t=receitas['comparison_tables']['nominal']
ap.table([dict(zip(t['columns'],row)) for row in t['rows']])
t=receitas['comparison_tables']['fcs_didactic']
compact=[]
for parameter,F,C,S,FT in t['rows']:
    compact.append({'parâmetro':parameter,'F/C/S: C e S por candidato':C if C==S else 'C: '+C+'; S: '+S,'didático: próprio P01/65':FT})
ap.table(compact)
print('F é a referência congelada, sem novos updates. Totais F/C/S: quatro candidatos×20=80 updates,1040 forwards de treino e16 de avaliação. Não somar como uma execução com o nominal ou o didático.')
print('Valores/fonte por campo:', 'RECEITAS_EXPERIMENTAIS_V2.json; ausências conservadas:',receitas['absence_literal'])
""")])
    replace('E-perda',r"""
## E · Qual erro foi minimizado? · 4 min
**EXPERIMENTO HISTÓRICO.** Pergunta: como os rótulos contribuem? Entram logits z, rótulos y e validade V. A implementação histórica usa BCE média entre classes presentes + (1−Dice suave), só nos pixels conhecidos válidos. Na supervisão histórica, inválidos já recebiam −1; a implementação NumPy também aceita a validade explícita.

**Logit** é a saída real da cabeça binária; a **sigmoid** p=1/(1+exp(−z)) a transforma em probabilidade operacional. y=1 significa pertence ao alvo; y=0, não pertence ao alvo explicitamente anotado. y=−1 é unknown: não é classe negativa nem terceira classe treinada. Inválidos são excluídos, independentemente da aparência.

Para K={i: yᵢ≥0 e Vᵢ}, Kc={i∈K:yᵢ=c} e classes presentes C⊆{0,1}:

\[L=\underbrace{\frac1{|C|}\sum_{c\in C}\frac1{|K_c|}\sum_{i\in K_c}\mathrm{BCELogits}(z_i,y_i)}_{\text{BCE média por classe presente}}+\left(1-\frac{2\sum_{i\in K}p_i y_i+10^{-6}}{\sum_{i\in K}p_i+\sum_{i\in K}y_i+10^{-6}}\right).\]

A redução BCE dá o mesmo peso às classes presentes, não a cada pixel globalmente. Só uma classe presente não é dividida por dois; sem conhecidos o exemplo é recusado. A ponderação **entre exemplos** do nominal segue ocasião→identidade→grupo; a do F/C/S segue a receita selada, não a contagem bruta de pixels.

Perda não é acurácia. Dice suave usa probabilidades e não equivale automaticamente ao Dice binário de avaliação. Reduzir perda de treino não garante generalização. **Softmax é uma transformação de logits, não, isoladamente, uma função de perda**; esta cabeça binária usa sigmoid/BCE, não uma softmax multiclasses.
""")
    replace('E-exemplo',"""
ap.snippet(2)  # Função histórica literal; apenas exibida.
# Exemplo SINTÉTICO explícito. O quarto pixel é inválido, embora tenha y=1.
y=np.array([1,0,-1,1]);p=np.array([.8,.2,.999,.01]);valid=np.array([True,True,True,False])
z=np.log(p/(1-p))
loss_terms=loss_breakdown(z,y,valid)  # Uma implementação canônica, sem modelo.
ap.table([{'termo':'BCE positiva','valor calculado':loss_terms['bce_positive']},
          {'termo':'BCE negativa','valor calculado':loss_terms['bce_negative']},
          {'termo':'BCE média por classe presente','valor calculado':loss_terms['bce']},
          {'termo':'Dice suave','valor calculado':loss_terms['soft_dice']},
          {'termo':'1 − Dice suave','valor calculado':loss_terms['one_minus_soft_dice']},
          {'termo':'Perda total: BCE média +1−Dice suave','valor calculado':loss_terms['total']}])
print('Unknown ignorado:',loss_terms['unknown_ignored'],'; inválido ignorado:',loss_terms['invalid_ignored'])
ap.show_domain('loss_breakdown')
ap.snippet(8)
ap.write_result('EXEMPLO_PERDA_V2.json',{'synthetic':True,'probabilities':p.tolist(),'labels':y.tolist(),'valid':valid.tolist(),'terms':loss_terms})
""")
    replace('G-nominal',"""
nominal_rows=[]
for row in idx['records']:
    keys=row['array_keys']
    m=counts(hist[keys['raw']],hist[keys['labels']],hist[keys['valid']])
    nominal_rows.append({**{k:row[k] for k in ['arm','split','identity','group','frame','id']},**m})
nominal_summary=[];benchmark={}
for arm in ['B1','B2']:
    rows=[r for r in nominal_rows if r['arm']==arm and r['split']=='VALIDATION_RETROSPECTIVE']
    tp,fp,fn,tn=[sum(r[k] for r in rows) for k in ['TP','FP','FN','TN']]
    m=metrics_from_confusion(tp,fp,fn,tn,include_terms=True)
    known=tp+fp+fn+tn;valid_occurrences=sum(r['valid_pixels'] for r in rows)
    benchmark[arm]={'metrics':m,'dice_macro_historical':grouped_macro(rows,'conditional_dice'),
                    'valid_occurrences':valid_occurrences,'known_occurrences':known,
                    'reference_coverage':known/valid_occurrences,'unknown_predicted':sum(r['unknown_predicted'] for r in rows),
                    'unknown_occurrences':sum(r['unknown_total'] for r in rows),'units':len(rows)}
    nominal_summary.append({'modelo':arm,'Dice macro condicional':benchmark[arm]['dice_macro_historical'],
                            'Dice micro condicional':m['conditional_dice'],'recuperação micro':m['positive_recovery']})
ap.table([{'contagem no suporte conhecido':k,'B1':benchmark['B1']['metrics'][k],'B2':benchmark['B2']['metrics'][k]} for k in ['TP','FP','FN','TN']])
metric_labels=[('Recuperação positiva','positive_recovery'),('Inclusão nos negativos conhecidos','negative_fraction'),('Dice micro condicional','conditional_dice'),('IoU micro condicional','conditional_iou')]
ap.table([{'métrica':label,'B1':benchmark['B1']['metrics'][key],'B2':benchmark['B2']['metrics'][key]} for label,key in metric_labels]+
         [{'métrica':'Dice macro histórico:ocasiões→identidades→grupos','B1':benchmark['B1']['dice_macro_historical'],'B2':benchmark['B2']['dice_macro_historical']},
          {'métrica':'Cobertura da referência conhecida','B1':benchmark['B1']['reference_coverage'],'B2':benchmark['B2']['reference_coverage']},
          {'métrica':'Previsões em unknown não adjudicado','B1':benchmark['B1']['unknown_predicted'],'B2':benchmark['B2']['unknown_predicted']},
          {'métrica':'Ocorrências unknown válidas','B1':benchmark['B1']['unknown_occurrences'],'B2':benchmark['B2']['unknown_occurrences']}])
print('Em posição secundária: métricas condicionais, não qualidade global.')
ap.table([{'métrica secundária':label,'B1':benchmark['B1']['metrics'][key],'B2':benchmark['B2']['metrics'][key]} for label,key in [('Precisão condicional','conditional_precision'),('Acurácia condicional','conditional_accuracy')]])
assert benchmark['B1']['known_occurrences']==benchmark['B2']['known_occurrences']==40036
assert benchmark['B1']['valid_occurrences']==benchmark['B2']['valid_occurrences']==917440
print(f"Referência:40036/917440={100*benchmark['B1']['reference_coverage']:.2f}% das ocorrências válidas; não pixels únicos ou ensaios independentes.")
ap.write_result('NOMINAL_RECONTADO.json',{'rows':nominal_rows,'summary':nominal_summary})
ap.write_result('METRICAS_NOMINAIS_DETALHADAS_V2.json',benchmark)
""")
    add_after('G-nominal',[
        md('G-contagens-explicar',"""
### Da máscara à métrica: qual é o denominador?
**RECÁLCULO NESTA EXECUÇÃO.** TP é positivo conhecido que a máscara incluiu; FP é negativo conhecido que a máscara incluiu; FN é positivo conhecido que ficou fora; TN é negativo conhecido que ficou fora. Unknown previsto não é FP comprovado. Fora da validade, não há contagem elegível.

A figura seguinte usa **um exemplo G01/40** para mostrar o mecanismo. As tabelas e substituições numéricas resumem as **quatro unidades da validação retrospectiva**, inclusive suportes reutilizados por identidades distintas. Não confundir o exemplo local com o agregado. Micro soma contagens; macro faz ocasião→identidade→grupo, sem substituir por média simples de frames.
"""),
        code('G-contagemvisual',"""
from matplotlib.colors import ListedColormap
example=next(r for r in idx['records'] if r['arm']=='B1' and r['id']=='G01_40_G01_TRUNK')
k=example['array_keys'];pred=hist[k['raw']];labels=hist[k['labels']];valid=hist[k['valid']]
example_counts=counts(pred,labels,valid)
context=example['context'];fig,axs=plt.subplots(1,4,figsize=(14,4),layout='constrained')
for ax in axs:ap.native(ax,G,context,'G01/40 · exemplo de suporte')
axs[0].set_title('Original + contexto; padding inválido')
ap.overlay(axs[1],ap.restore(pred,context,G.shape),context,ap.COLORS['raw'],.45);axs[1].set_title('Máscara raw preservada')
for mask,color in [(labels==1,ap.COLORS['positive']),(labels==0,ap.COLORS['negative'])]:
    ap.overlay(axs[2],ap.restore(mask&valid,context,G.shape),context,color,.6)
axs[2].set_title('Referência1/0 e validade separada')
conf=np.full(labels.shape,4,np.int8);conf[~valid]=5
conf[(labels==1)&valid&pred]=0;conf[(labels==0)&valid&pred]=1
conf[(labels==1)&valid&~pred]=2;conf[(labels==0)&valid&~pred]=3
x0,y0,x1,y1=context
axs[3].imshow(conf,cmap=ListedColormap([ap.COLORS['positive'],ap.COLORS['negative'],ap.COLORS['raw'],ap.COLORS['selected'],ap.COLORS['unknown'],ap.COLORS['invalid']]),vmin=0,vmax=5,extent=(x0-.5,x1-.5,y1-.5,y0-.5),interpolation='nearest')
axs[3].set_title('TP verde/FP rosa/FN âmbar/TN turquesa',fontsize=9)
ap.publish(fig,'18_contagens_suporte_nominal.png')
ap.table([{'G01/40: exemplo local':key,'pixels':example_counts[key]} for key in ['TP','FP','FN','TN','unknown_predicted','invalid_pixels']])
"""),
        code('G-substituicoes',"""
# Fórmula, substituição e resultado vêm da mesma função canônica dos arrays.
for arm in ['B1','B2']:
    print(arm,'· agregado retrospectivo, suporte conhecido dirigido')
    terms=benchmark[arm]['metrics']['metric_terms']
    names={'positive_recovery':'recuperação positiva','negative_fraction':'inclusão negativa','conditional_dice':'Dice micro','conditional_iou':'IoU micro','conditional_precision':'precisão condicional','conditional_accuracy':'acurácia condicional'}
    ap.table([{'métrica/fórmula':names[key]+': '+t['formula'],'substituição numérica':t['substitution'],'resultado':t['value']} for key,t in terms.items()])
a=benchmark['B1']['metrics'];b=benchmark['B2']['metrics']
print(f"B2 reduz FP de{a['FP']} para{b['FP']}, mas TP passa de{a['TP']} para{b['TP']} e FN de{a['FN']} para{b['FN']}.")
print('Assim, Dice/IoU podem melhorar pela redução das inclusões negativas, sem melhorar a recuperação positiva micro.')
print(f"Negativos conhecidos:{a['negative_total']}/40036={100*a['negative_total']/40036:.2f}% do suporte; sua composição influencia a acurácia condicional.")
print('Não se estimam qualidade global, significância por pixels correlacionados, nem generalização independente.')
ap.show_domain('metrics_from_confusion');ap.show_domain('grouped_macro')
""")])
    old=find('G-fcs-recontagem')['source']
    old=old.replace("ap.publish(fig,'11_fcs_ganho_falha.png')", "ap.publish(fig,'11_fcs_ganho_falha.png',values={r['arm']+'_'+r['branch']+'_'+key:r[key] for r in fcs_summary for key in ['hit','positive','negative_included','negative_total']})")
    old += """
product_summary=[]
for arm in ['B1','B2']:
    for product in ['raw','selected']:
        for branch in ['F','C','S']:
            rr=[r for r in fcs_rows if r['arm']==arm and r['branch']==branch and r['product']==product]
            product_summary.append({'arm':arm,'product':product,'branch':branch,'positive_hit':sum(r['positive_hit'] for r in rr),'positive_total':sum(r['positive_total'] for r in rr),'negative_included':sum(r['negative_included'] for r in rr),'negative_total':sum(r['negative_total'] for r in rr),'arm_full_criterion':criterion[arm]})
for arm in ['B1','B2']:
    print(arm,'· desfecho por produto; critério completo do braço:',criterion[arm])
    ap.table([{'produto/ramo':r['product']+'/'+r['branch'],'positivos recuperados':str(r['positive_hit'])+'/'+str(r['positive_total']),'negativos incluídos':str(r['negative_included'])+'/'+str(r['negative_total'])} for r in product_summary if r['arm']==arm])
ap.write_result('FCS_POR_BRACO_PRODUTO_V2.json',product_summary)
"""
    replace('G-fcs-recontagem',old)
    ft_code=find('G-didatico-resultados')['source']
    ft_code=ft_code.replace("post_loss=balanced_loss_numpy(ft['depois_update10_logits'],ft['labels'])['total']", "before_loss=loss_breakdown(ft['antes_logits'],ft['labels'],ft['valid'])['total']\npost_loss=loss_breakdown(ft['depois_update10_logits'],ft['labels'],ft['valid'])['total']\nassert abs(before_loss-ft_receipt['loss_before_each_update'][0])<1e-6\nft_numeric={stage:counts(ft[stage+'_raw'],ft['labels'],ft['valid']) for stage in ['antes','depois_update10']}")
    ft_code=ft_code.replace("ap.publish(fig,'13_ajuste_didatico.png')", "ap.publish(fig,'13_ajuste_didatico.png',values={'initial_loss':before_loss,'final_loss':post_loss,'pre_final_loss':ft_receipt['loss_before_each_update'][-1],**{stage+'_'+key:r[key] for stage,r in ft_numeric.items() for key in ['positive_hit','positive_total','negative_included','negative_total','unknown_predicted']}})")
    ft_code=ft_code.replace("'post_loss_numpy':post_loss", "'initial_loss_numpy':before_loss,'post_loss_numpy':post_loss,'numeric_counts':ft_numeric")
    replace('G-didatico-resultados',ft_code)
    replace('I-recibo',"""
io=ap.js('auditoria/io_v2/execucao_preparacao/RECIBO_IO_ESTRITO.json')
assert io['status']=='PASS' and io['strict_initial_load'] and io['strict_reload']
assert io['key_names_shapes_dtypes_values_equal'] and io['source_unchanged']
assert io['neural_forwards']==io['backwards']==io['optimizer_steps']==0
ap.table([{'verificação da preparação v2':'cargas seguras / cargas estritas','resultado':'2 /2'},
          {'verificação da preparação v2':'tensores / elementos iguais','resultado':f"{io['tensor_count']} / {io['parameter_elements']}"},
          {'verificação da preparação v2':'forward/backward/step','resultado':'0 /0 /0'},
          {'verificação da preparação v2':'equivalência de saídas','resultado':'não testada'}])
print('Este é o recibo próprio da preparação v2. O recibo antigo da v1 foi preservado como histórico, sem reatribuição.')
ap.snippet(9);ap.snippet(10);ap.snippet(12)
""")
    replace('I-opcional',"""
REPETIR_IO_ESTRITO=False  # Ativação explícita. Padrão sem torch e sem checkpoint.
if REPETIR_IO_ESTRITO:
    import subprocess,uuid
    manifest_path=RAIZ/'pesos_opcionais/MANIFESTO_PESOS_OPCIONAIS_V2.json'
    if not manifest_path.is_file():
        raise FileNotFoundError('Extraia Study5_214_Pesos_Opcionais_v2.zip ao lado dos dados; veja LEIA_ME_V2.md. Nenhum download ou treino automático.')
    optional_manifest=json.loads(manifest_path.read_text())
    if optional_manifest['schema_version']!='study5.optional_weights.v2.1':raise ValueError('Pacote opcional incompatível')
    if optional_manifest['checkpoint']['path']!='pesos_opcionais/B1_historica.pt' or optional_manifest['checkpoint']['sha256']!='0859b6771f36977e16a60a9f5e63d7c23e702db4d51a187443824be2ac0b237b':raise ValueError('Checkpoint opcional não corresponde à edição')
    for item,key,expected_path in [('procedure','script','auditoria/modelo_io/verificar_io_estrito.py'),('architecture','path','auditoria/modelo_io/core_historico.py')]:
        if optional_manifest[item][key]!=expected_path or ap.sha(RAIZ/expected_path)!=optional_manifest[item]['sha256']:raise ValueError('Código/arquitetura do pacote opcional incompatível')
    checkpoint=RAIZ/optional_manifest['checkpoint']['path']
    if not checkpoint.is_file():raise FileNotFoundError('Checkpoint do pacote opcional ausente')
    destino=RAIZ/'resultados'/('io_opcional_'+uuid.uuid4().hex)
    subprocess.run([sys.executable,str(RAIZ/optional_manifest['procedure']['script']),'--checkpoint',str(checkpoint),'--core-source',str(RAIZ/optional_manifest['architecture']['path']),'--output-dir',str(destino)],check=True)
    ap.record_optional_io(destino/'RECIBO_IO_ESTRITO.json')
    print('I/O opcional documentado:',ap.SESSION['optional_io'],'; nenhum forward.')
else:
    ap.badge('ETAPA NÃO REALIZADA')
    print('Demonstração opcional não ativada nesta sessão. Recibo da preparação v2 disponível;zero cargas de checkpoints no modo padrão.')
""")
    source=find('I-io')['source']
    source += '\n\nPara repetir: extraia **Study5_214_Pesos_Opcionais_v2.zip**, que contém somente o checkpoint necessário, manifesto e instruções, ao lado dos dados. Disponha de PyTorch compatível (a validação local usou2.7.1+cpu) e ative a célula seguinte. A rotina usa novo diretório, `weights_only=True` e CPU, sem fallback inseguro. O verificador aceita `--mode standard` ou `--mode optional-io`, com recibos e contadores separados. O kernel principal permanece sem imports neurais; o I/O explícito ocorre em processo separado.'
    replace('I-io',source)
    s=find('J-aritmetica')['source'];s=s.replace("def diferenca_inclusiva(B,A):return [B[0]-A[2],B[1]-A[3],B[2]-A[0],B[3]-A[1]]","diferenca_inclusiva=interval_difference  # Uma definição canônica; fórmula descrita acima.")
    replace('J-aritmetica',s)
    replace('K-conclusao',"""
## K · Conclusão e alcance curricular · 2 min

**Demonstrado:** dados e tratamento nativos; referências parciais versionadas; treinos e ajuste históricos reais; recontagens de métricas e benchmarks; perda decomposta; I/O seguro com igualdade tensorial; controles e campos preservados; reprodução dos limites humanos aceitos.

**Não demonstrado:** teste independente; qualidade global da segmentação com exterior desconhecido; identidade material autônoma; origem física em B; desprendimento físico; direção relativa resolvida; transporte físico. Ausência de teste independente não equivale a ausência de treinamento real. Não se deve chamar validação retrospectiva, reserva exposta ou próprio exemplo ajustado de teste independente.

**DEPENDENCIA_EXPERIMENTAL_EXPLICITA:** pertencimento mais completo para bordas/vizinhos; persistência observável para identidade; ligação/separação para atribuição material; referência e resolução pertinentes para direção relativa; fronteira/correspondência/censura para área transportada; definição e denominador observacional/temporal próprios para taxa de eventos; escala/cadência reconciliadas para unidades físicas. Isto não solicita nova campanha nem bloqueia a revisão editorial concluída.

O texto curricular recebido **não exige expressamente novo treinamento ou aquisição externa**. Há execuções históricas reais de treino e avaliações internas documentadas. O atendimento deve ser considerado no alcance admitido para essas avaliações, mantendo a lacuna científica do teste independente explícita, sem atribuir nota ou atendimento integral automático. A ausência de transporte demonstrado não invalida a experimentação em segmentação. Encerrar esta tentativa relativa não encerra todo o Study5.
""")
    replace('K-contadores',"""
recibo=ap.finish()
ap.table([
 {'tempo':'EXPERIMENTO HISTÓRICO: nominal B1','operações':'21 updates;189 forwards treino;84 seleção;13 avaliação','alcance':'não reexecutado'},
 {'tempo':'EXPERIMENTO HISTÓRICO: nominal B2','operações':'59 updates;531 treino;236 seleção;13 avaliação','alcance':'não reexecutado'},
 {'tempo':'EXPERIMENTO HISTÓRICO: F/C/S','operações':'80 updates;1040 forwards treino;16 avaliação','alcance':'campanha separada'},
 {'tempo':'EXPERIMENTO HISTÓRICO: didático','operações':'10 updates;10 forwards treino;2 avaliação','alcance':'próprio exemplo ajustado'},
 {'tempo':'PREPARAÇÃO DA V2: I/O delimitado','operações':'2 cargas seguras;1 cópia;64 tensores iguais','alcance':'0 forward/backward/step'},
 {'tempo':'RECÁLCULO NESTA EXECUÇÃO: kernel','operações':f"{recibo['neural_forwards']} forwards;{recibo['optimizer_updates']} updates;{recibo['checkpoint_loads']} cargas diretas",'alcance':'arrays/métricas/figuras'},
 {'tempo':'DEMONSTRAÇÃO OPCIONAL: processo filho','operações':str(recibo['mode_validation']['optional_checkpoint_loads'])+' cargas seguras documentadas','alcance':'0 forward/backward/step'}])
print('Modo validado:',recibo['execution_mode'],'; recibo:resultados/reapresentacao/RECIBO_SESSAO_ATUAL.json')
print('Validado localmente;Colab remoto não verificado. A rubrica não impõe expressamente treino novo ou aquisição externa.')
""")
    add_after('K-conclusao',[
        md('K-matriz-titulo',"""
### Matriz compacta: o que é evidência de quê?
Cada linha distingue requisito, célula/evidência, tipo de execução e limite. **Recontagem e reapresentação** do benchmark não são um novo treino ou nova inferência. A matriz detalhada e as fichas de receitas ficam nos arquivos auxiliares.
"""),
        code('K-matriz-compacta',"""
ap.table(ap.js('dados/MATRIZ_COMPACTA_V2.json'))
""")])
    replace('apendices',"""
## Apêndices · roteiro e aprofundamentos

Percurso40min:A3,B3,C3,D3,receitas2,E4,F3,G5,H5,I2,J5,K2. As interpretações acompanham cada figura; não dependem apenas da fala. Não ler tabelas de hashes durante a apresentação.

Síntese10min:pergunta/casos1;referências e canais2;receita/perda/métricas2;F/C/S e ajuste2;intervalos e limites2;conclusão1. Código literal, fichas completas, eventos de treino e fontes são aprofundamentos opcionais.

Arquivos: `MATRIZ_ATENDIMENTO_214_V2.md` e CSV; `RECEITAS_EXPERIMENTAIS_V2.json` e CSV; `ROTEIRO_APRESENTACAO_V2.md`; `RELATORIO_REVISAO_V2.md`; manifestos de dados/fontes e recibos próprios da preparação/kernel/pacotes. Ausências de parâmetros têm busca e fonte documentadas; não se completaram por convenção.

MSE,RMSE eR² não foram adicionados: não são métricas pertinentes à máscara binária parcial desta avaliação. AUC também não é apresentada como substituto de teste independente ou qualidade global. Nada foi preenchido para apenas completar uma lista de nomes.
""")
    # Stable labels and ordinary Portuguese spacing in narrative, without changing code/hashes/IDs.
    historical_tags={'D-modelos','D-saidas','E-perda','F-divisao','G-experimentos','G-fcs','G-didatico'}
    for c in cells:
        if c['cell_type']=='code' and c['id']!='preparar':
            typ='DEMONSTRAÇÃO OPCIONAL' if c['id']=='I-opcional' else 'RECÁLCULO NESTA EXECUÇÃO'
            c['source']="ap.badge("+repr(typ)+")\n"+c['source']
        elif c['cell_type']=='markdown':
            text=c['source']
            text=re.sub(r'\b(de|em|com|por|após|antes|passo|época|tem|há|no|na|os|as|são|aos|dos|nos|foram|para|célula)(?=\d)',r'\1 ',text,flags=re.I)
            text=re.sub(r'(\d)(?=(?:células|figuras|tensores|elementos|positivos|negativos|atualizações|forwards|updates|épocas|min|testes|arquivos|unidades|slots)\b)',r'\1 ',text)
            text=re.sub(r'([,;])(?=[A-Za-zÀ-ÿ])',r'\1 ',text)
            if c['id'] in historical_tags and 'EXPERIMENTO HISTÓRICO' not in text:text+='\n\n**EXPERIMENTO HISTÓRICO**: o treinamento/campo pertence à execução original; ao abrir esta v2 ocorre apenas sua recontagem ou exibição.'
            c['source']=text
    m={c['id']:i+1 for i,c in enumerate(cells)}
    compact=[
      {'requisito':'Carregamento/tratamento','evidência/célula':f"B-codigo ({m['B-codigo']}); B-validade ({m['B-validade']})",'tipo de execução':'RECÁLCULO NESTA EXECUÇÃO','alcance/lacuna':'dados reais;pixel/validade;escala física não reconciliada'},
      {'requisito':'Divisão e papéis','evidência/célula':f"F-papeis ({m['F-papeis']}); R-tabelas ({m['R-tabelas']})",'tipo de execução':'EXPERIMENTO HISTÓRICO + conferência','alcance/lacuna':'treino e seleção próprios;reserva interna exposta'},
      {'requisito':'Treinamento base/ajuste','evidência/célula':f"F-curvas ({m['F-curvas']}); G-didatico-resultados ({m['G-didatico-resultados']})",'tipo de execução':'EXPERIMENTO HISTÓRICO','alcance/lacuna':'treino real não repetido ao abrir;didático no próprio exemplo'},
      {'requisito':'Validação e teste','evidência/célula':f"G-nominal ({m['G-nominal']}); G-substituicoes ({m['G-substituicoes']})",'tipo de execução':'histórico + RECÁLCULO NESTA EXECUÇÃO','alcance/lacuna':'validação retrospectiva;teste independente não estabelecido'},
      {'requisito':'Perda e métricas','evidência/célula':f"E-exemplo ({m['E-exemplo']}); G-substituicoes ({m['G-substituicoes']})",'tipo de execução':'RECÁLCULO NESTA EXECUÇÃO','alcance/lacuna':'perda sintética;contagens reais;suporte conhecido dirigido'},
      {'requisito':'Benchmarking/análise','evidência/célula':f"G-fcs-recontagem ({m['G-fcs-recontagem']}); H-versoes ({m['H-versoes']})",'tipo de execução':'RECÁLCULO NESTA EXECUÇÃO','alcance/lacuna':'recontagem/reapresentação de benchmark histórico;sem novas redes'},
      {'requisito':'Salvaguarda/recarga','evidência/célula':f"I-recibo ({m['I-recibo']}); I-opcional ({m['I-opcional']})",'tipo de execução':'preparação v2 + DEMONSTRAÇÃO OPCIONAL','alcance/lacuna':'I/O seguro/estrito;sem forward;saídas não comparadas'},
      {'requisito':'Teste independente/objetivo físico','evidência/célula':f"K-conclusao ({m['K-conclusao']})",'tipo de execução':'ETAPA NÃO REALIZADA','alcance/lacuna':'sem teste independente ou transporte demonstrado;sem inventar partição'}]
    (D/'dados/MATRIZ_COMPACTA_V2.json').write_text(json.dumps(compact,ensure_ascii=False,indent=2)+'\n')
    return cells
