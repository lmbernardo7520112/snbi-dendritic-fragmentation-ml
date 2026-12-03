"""Build the didactic replay from inspected primary artifacts. No neural calls."""
from pathlib import Path
import json,hashlib,textwrap
import nbformat as nbf
D=Path(__file__).resolve().parent
cells=[];mapping=[]
def md(tag,text):
 c=nbf.v4.new_markdown_cell(textwrap.dedent(text).strip());c['id']=tag;cells.append(c);return tag
def code(tag,text):
 c=nbf.v4.new_code_cell(textwrap.dedent(text).strip());c['id']=tag;cells.append(c);return tag
md('abertura','''
# Study5 · Experimentação: Parte 1
### Trilha 3 · 2.1.4 · trajetória até C01/68→69
**Leonardo Maximino Bernardo · IF Goiano — Campus Urutaí**

**Como construir e avaliar uma segmentação assistida de uma porção dendrítica e investigar se as imagens permitem acompanhar sua evolução e atribuir movimento ou transporte?**

O estudo contém execuções espaciais e temporais reais. O desfecho atual é **direção relativa não resolvida na precisão disponível; transporte físico não demonstrado**. Isso não demonstra imobilidade.

Percurso principal: **38 minutos**, blocos A–K. Os aprofundamentos e a auditoria ficam no final. As saídas estão incorporadas para leitura sem instalar PyTorch ou enviar pesos. Para reexecutar, extraia o pacote junto ao notebook; no Colab, envie o ZIP quando solicitado. **Validado localmente; Colab remoto não verificado.**

**Quatro tempos de execução:** histórico científico (treinos e inferências já realizados); esta preparação (arrays, métricas, figuras e I/O estrito); sessão atual (reapresentação não neural); pendências científicas. Selecionar **Executar tudo** não treina nem executa redes, fluxo ou transporte. Ausência de insumo interrompe com erro, sem preencher resultados.
''')
code('preparar',r'''
from pathlib import Path
import os,sys,json,hashlib,zipfile,stat
RAIZ=Path.cwd()
NOME_ZIP='Study5_214_Pacote_Portatil_v2.zip'
if not (RAIZ/'ID_EDICAO.json').is_file():
    candidatos=[RAIZ/'Study5_214_pacote',RAIZ/'TRILHA3_214_REVISAO_V2_20261202_155520']
    existente=next((p for p in candidatos if (p/'ID_EDICAO.json').is_file()),None)
    if existente:RAIZ=existente
    else:
        pacote=Path.cwd()/NOME_ZIP
        if not pacote.is_file():
            try:
                from google.colab import files
            except ImportError:
                raise FileNotFoundError('Pacote ausente. Extraia '+NOME_ZIP+' junto ao notebook; nenhum modelo será executado.')
            print('Envie somente o pacote portátil desta edição; pesos não são necessários.')
            uploads=files.upload()
            if NOME_ZIP not in uploads:raise FileNotFoundError('Envie '+NOME_ZIP)
        destino=Path.cwd()/'Study5_214_pacote';destino.mkdir(exist_ok=True)
        with zipfile.ZipFile(pacote) as z:
            if len(z.infolist())>2000 or sum(i.file_size for i in z.infolist())>1_000_000_000:raise ValueError('Pacote excede o escopo esperado')
            for i in z.infolist():
                alvo=(destino/i.filename).resolve()
                if not alvo.is_relative_to(destino.resolve()) or stat.S_ISLNK(i.external_attr>>16):raise ValueError('Caminho inválido no ZIP')
            z.extractall(destino)
        RAIZ=destino
edicao=json.loads((RAIZ/'ID_EDICAO.json').read_text())
assert edicao['id']=='Study5_214_20261202_v2'
manifesto=RAIZ/'MANIFESTO_DADOS.json'
assert hashlib.sha256(manifesto.read_bytes()).hexdigest()=='__DATA_HASH__','Manifesto diferente da edição esperada'
sys.path.insert(0,str(RAIZ/'apoio'))
os.environ.setdefault('MPLCONFIGDIR',str(RAIZ/'resultados/cache_matplotlib'))
import apresentacao as ap
ap.install_guard()
import numpy as np
import matplotlib.pyplot as plt
from PIL import Image
from IPython.display import display,Markdown
from dominio import counts,crop,interval_difference,balanced_loss_numpy,loss_breakdown,metrics_from_confusion,grouped_macro,reference_union_audit
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
verificados=ap.verify_inputs()
print('Edição portátil conferida:',verificados,'artefatos. Modo padrão: arrays preservados, zero redes.')
''')
md('A-perguntas','''
## A · Uma imagem, perguntas diferentes · 4 min
**Pergunta:** que tarefa o dado permite avaliar? **Entradas:** radiografias editoriais PNG e metadados de aquisição/caso. **Operação:** abrir e comparar nas coordenadas nativas. **Saída:** panorama de C01, P01 e G01. **Alcance:** visualização não estabelece pertencimento, identidade ou evento.

Uma guia localiza a atenção; uma máscara adjudica pixels de um alvo definido; ligação/separação descreve aparência na projeção; correspondência associa feições entre instantes; diferença de posição mede mudança aparente no referencial declarado. Transporte de área projetada exige uma fronteira e correspondência pertinentes. Contagem/taxa de eventos exige uma definição de evento e um denominador temporal/observacional próprio. Nenhuma dessas saídas substitui automaticamente as outras.

Os Estudos 1–4 são retomados **apenas pelo handoff disponível**: classificação de recortes/localizações associadas a marcações publicadas e fundo candidato, depois com contexto temporal. Não se lhes atribui segmentação autônoma, detecção física ou pesos transferidos e validados neste estudo. Os suplementos ESM1/4 são radiografias; outros suplementos representam campos ou marcações e não são novos ensaios independentes.
''')
code('A-panorama','''
fig,axs=plt.subplots(1,3,figsize=(13,4),layout='constrained')
for ax,(case,source,t,box) in zip(axs,[('C01','ESM1',68,[970,580,1190,880]),('P01','ESM4',65,[815,390,1040,610]),('G01','ESM4',40,[436,0,924,454])]):
    im=ap.image(source,t)
    ap.native(ax,im,box,f'{case} · {source}/{t} · original')
ap.publish(fig,'01_panorama.png')
temporal=ap.js('auditoria/temporal/AUDITORIA_TEMPORAL.json')
splits=ap.js('dados/recibos/SPLITS_AUDITADOS.json')
ap.table([
 {'escopo':'M0, manifesto recontado','unidade':'chaves aquisição/frame','quantidade':311,'limite':'151 ESM1 +160 ESM4; não 311 ensaios'},
 {'escopo':'seleção atual de casos','unidade':'PNG nativo distinto','quantidade':9,'limite':'C01 7; P01 1; G01 1'},
 {'escopo':'banco nominal B1/B2','unidade':'unidade imagem/alvo','quantidade':13,'limite':'9 TRAIN +4 validação retrospectiva'},
 {'escopo':'dois braços do banco','unidade':'entrada preparada','quantidade':26,'limite':'2×13; não 26 observações independentes'}])
print('Vídeos:294 ESM1 e395 ESM4 são contagens históricas relatadas; não foram decodificados nesta preparação.')
print('Arquivos/recortes globais do repositório: não adotados como denominador experimental.')
''')
md('B-carga','''
## B · Ler antes de medir · 3 min
**Pergunta:** o arquivo representa o mesmo campo e a mesma escala de intensidade? **Entradas:** PNGs nativos e máscaras editoriais. **Operação:** conferir canais, dimensões, recortar sem resize e subtrair com inteiros com sinal. **Saída:** intensidade e diferença radiométrica. **Limite:** diferença de intensidade não é vetor de movimento.

Os PNGs são derivados editoriais sem perda, não dados brutos do detector. Os três canais só são reduzidos a cinza depois de confirmar igualdade. x cresce à direita, y para baixo; recortes usam bordas semiabertas `[x0,y0,x1,y1)`. A escala de exibição fixa 70–170 preserva a comparabilidade, sem normalizar cada frame separadamente.
''')
code('B-codigo','''
with Image.open(RAIZ/'dados/base213/ESM1_0068.png') as arquivo:
    rgb=np.array(arquivo)
assert rgb.shape==(1018,1278,3) and rgb.dtype==np.uint8
assert np.array_equal(rgb[...,0],rgb[...,1]) and np.array_equal(rgb[...,1],rgb[...,2])
cinza=rgb[...,0]  # Só após a conferência dos canais.
I68=cinza;I69=ap.image('ESM1',69)
diferenca=I69.astype(np.int16)-I68.astype(np.int16)  # uint8 daria wrap-around.
box=[970,580,1190,880];x0,y0,x1,y1=box
recorte=I68[y0:y1,x0:x1];assert recorte.shape==(300,220)
fig,axs=plt.subplots(1,3,figsize=(12,4),layout='constrained')
ap.native(axs[0],I68,box,'ESM1/68 · original')
ap.native(axs[1],I69,box,'ESM1/69 · original')
p=axs[2].imshow(diferenca[y0:y1,x0:x1],cmap='coolwarm',vmin=-30,vmax=30,extent=(x0-.5,x1-.5,y1-.5,y0-.5));axs[2].set_title('69−68 · intensidade, não deslocamento');fig.colorbar(p,ax=axs[2],label='níveis digitais')
ap.publish(fig,'02_carga_diferenca.png')
print('Forma:',rgb.shape,'tipo:',rgb.dtype,'recorte:',recorte.shape,'diferença:',diferenca.dtype)
''')
md('B-g01','''
### G01/40 · padding e censura
O contexto histórico é `[436,−34,924,454)`: parte dele fica acima do PNG nativo. A reflexão fornece contexto ao cálculo, **sem criar observações válidas**. Validade editorial e pertencimento são camadas distintas; o array de geometria G01 não fornece uma máscara científica nova.

O topo do campo e a borda do recorte podem censurar a estrutura. Isso não define uma terminação física. G01/40 foi exposto na seleção histórica e não é teste independente nem evidência de movimento nesta apresentação. A discrepância entre barra histórica de 170 px e trecho raster de 357 px permanece: **não se converte para µm ou velocidade física**.
''')
code('B-validade','''
G=ap.image('ESM4',40);VG=ap.validity('ESM4');contexto_G=[436,-34,924,454]
refletido,inside=crop(G,contexto_G,reflect=True)
vlocal,_=crop(VG,contexto_G,fill=False)
geom=ap.arrays('dados/referencias/G01_40_SUPORTE.npz')
assert np.array_equal(inside,geom['inside_native']) and np.array_equal(vlocal,geom['valid'])
fig,axs=plt.subplots(1,3,figsize=(13,4),layout='constrained')
ap.native(axs[0],G,[436,0,924,454],'G01/40 · original, interseção nativa')
ap.native(axs[1],G,contexto_G,'Contexto refletido; linha y=0');axs[1].axhline(0,color='#EBA448')
axs[2].imshow(np.where(~inside,0,np.where(vlocal,2,1)),extent=(435.5,923.5,453.5,-34.5),cmap='viridis',vmin=0,vmax=2,interpolation='nearest');axs[2].set_title('0 padding · 1 inválido editorial · 2 válido')
ap.publish(fig,'03_g01_validade.png')
ap.table([{'camada':'total do contexto','pixels':inside.size},{'camada':'fora do PNG, inválido','pixels':int((~inside).sum())},{'camada':'inválido editorial dentro','pixels':int((inside&~vlocal).sum())},{'camada':'observação válida','pixels':int(vlocal.sum())}])
assert int(vlocal.sum())==220576 and int((~inside).sum())==16592
''')
md('C-referencias','''
## C · Rótulo humano e suporte desconhecido · 3 min
**Pergunta:** quais pixels foram efetivamente adjudicados? **Entradas:** referências preservadas. **Operação:** conferir conjuntos e uniões exatas. **Saída:** 607+690=1.297 positivos. **Limite:** ampliar referência não muda retroativamente um treino ou melhora uma rede congelada.

**1** pertence ao alvo especificado; **0** não pertence ao alvo quando explicitamente anotado; **−1** desconhecido/ignorado na supervisão. Unknown não é automaticamente uma terceira classe treinada. Negativo do alvo não significa necessariamente líquido: outra dendrita pode ser negativa para a porção selecionada. Validade editorial é separada.

Pontos positivos/negativos que orientam a entrada são **prompts**; pixels positivos/negativos da perda são **rótulos**. Um prompt não equivale a um contorno ou a uma classe semântica completa.
''')
code('C-uniao','''
v1=ap.arrays('dados/base213/C01_68_referencia.npz');v2=ap.arrays('dados/referencias/C01_68_V2.npz');u1=ap.arrays('dados/referencias/C01_68_U1.npz')['added_positive']
assert np.array_equal(v1['valid'],v2['valid'])
added=(v2['labels']==1)&(v1['labels']==-1)
assert np.array_equal(added,u1) and not np.any(u1&~v2['valid'])
uniao=reference_union_audit(v1['labels'],v2['labels'],v2['valid'])
assert (uniao['original_positive'],uniao['added_positive'],uniao['successor_positive'])==(607,690,1297)
box_C=[985,585,1190,802];fig,axs=plt.subplots(1,4,figsize=(14,4),layout='constrained')
for ax,title,mask,color in zip(axs,['Original68','V1 ·607 positivos','U1 ·690 acrescentados','V2 ·1297 positivos'],[None,v1['labels']==1,u1,v2['labels']==1],['#65D349']*4):
    ap.native(ax,I68,box_C,title)
    if mask is not None:ap.overlay(ax,mask,box_C,color,.48)
ap.publish(fig,'04_referencias_c01.png')
print(uniao,'; negativos C01:',int((v2['labels']==0).sum()),'; exterior continua desconhecido.')
''')
code('C-p01','''
P01=ap.arrays('dados/base213/P01_65_referencia.npz');P65=ap.image('ESM4',65);box_P=[845,415,1010,551]
fig,axs=plt.subplots(1,3,figsize=(12,4),layout='constrained')
for ax in axs:ap.native(ax,P65,box_P,'P01/65 · suporte próprio')
axs[0].set_title('Original P01/65')
ap.overlay(axs[1],P01['labels']==1,box_P,ap.COLORS['positive']);ap.overlay(axs[1],P01['labels']==0,box_P,ap.COLORS['negative']);axs[1].set_title('Verde:1 · rosa:0 adjudicado')
ap.overlay(axs[2],(P01['labels']==-1)&P01['valid'],box_P,ap.COLORS['unknown'],.3);axs[2].set_title('Azul:unknown; fora da perda')
ap.publish(fig,'05_referencia_p01.png')
assert int((P01['labels']==1).sum())==1180 and int((P01['labels']==0).sum())==65
print('P01/65:1180 positivos e65 negativos dirigidos. Não somar seu denominador ao de C01.')
''')
md('D-modelos','''
## D · O que a rede recebe e devolve? · 4 min
**Pergunta:** que informação chega ao modelo? **Entradas:** tensores preparados reais e código histórico. **Operação:** abrir canais e exibir implementação literal. **Saída:** arquitetura e representações, sem novo forward. **Limite:** contexto temporal não transforma B2 em rastreador de identidade.

B1 recebe intensidade central + distância ao prompt positivo + distância aos prompts negativos. B2 recebe cinco intensidades `t−2…t+2` + os dois mapas centrais. Intensidade é normalizada por `I/127,5−1`; distâncias por 64 e saturadas em1. Não é RGB. B2 é retrospectiva e usa futuro em relação ao centro.

A U-Net tem encoder/decoder 16–32–64–128 canais, blocos de duas convoluções com GroupNorm/ReLU, conexões por concatenação, interpolação bilinear e cabeça1×1. B1 tem537.201 parâmetros; B2,537.777. São implementações compactas treinadas no Study5; SAM2.1 tem pré-treinamento externo e recebe prompts.
''')
code('D-canais','''
hist=ap.arrays('dados/arrays/historical_b1b2_portable.npz')
idx=ap.js('dados/recibos/HISTORICO_ARRAY_INDEX.json')
fig,axs=plt.subplots(2,4,figsize=(13,6),layout='constrained')
X=hist['B2_C01_68_input'][0]
assert X.shape==(7,488,488) and hist['B1_C01_68_input'].shape==(1,3,488,488)
for k,ax in enumerate(axs.flat):
    if k==7:ax.axis('off');continue
    ax.imshow(X[k],cmap='gray' if k<5 else 'magma',vmin=-1 if k<5 else 0,vmax=1,interpolation='nearest')
    ax.set_title(['I66','I67','I68:central B1','I69','I70','Distância positiva','Distância negativa'][k],fontsize=10);ax.set_xticks([]);ax.set_yticks([])
ap.publish(fig,'06_canais_reais.png')
ap.snippet(0);ap.snippet(4)
''')
code('D-arquitetura','''
from matplotlib.patches import FancyBboxPatch
fig,ax=plt.subplots(figsize=(13,4.1));ax.set_xlim(0,16);ax.set_ylim(-.6,4.3);ax.axis('off')
nodes=[(1,3,'enc0\\n16×488²'),(3,2,'enc1\\n32×244²'),(5,1,'enc2\\n64×122²'),(7,0,'enc3\\n128×61²'),(9,1,'dec0\\n64×122²'),(11,2,'dec1\\n32×244²'),(13,3,'dec2\\n16×488²'),(15,3,'cabeça\\n1×488²')]
for x,y,label in nodes:
    ax.add_patch(FancyBboxPatch((x-.68,y-.28),1.36,.56,boxstyle='round,pad=.05',facecolor='#D5ECE7',zorder=3));ax.text(x,y,label,ha='center',va='center',fontsize=9,zorder=4)
for (x,y,_),(xx,yy,_) in zip(nodes,nodes[1:]):ax.annotate('',(xx-.74,yy),(x+.74,y),arrowprops={'arrowstyle':'->','color':'#277C68'},zorder=1)
for left,right,y in [(1,13,3),(3,11,2),(5,9,1)]:
    ax.annotate('',(right-.74,y),(left+.74,y),arrowprops={'arrowstyle':'->','color':'#C97919'},zorder=1);ax.text(7,y+.16,'concatenação',ha='center',fontsize=9,bbox={'facecolor':'white','edgecolor':'none'})
ax.text(8,3.85,'B1:3 canais · B2:7 canais · 2D · saída em logits · nenhum forward nesta sessão',ha='center',fontsize=11)
ap.publish(fig,'07_arquitetura.png')
''')
md('D-saidas','''
### Logits, raw, selected e SAM
`sigmoid(z)` transforma logits em probabilidades operacionais; o limiar binário não é uma adjudicação humana. No nominal e na demonstração B1, **raw usa z≥0**; selected mantém a componente8-conexa que contém o prompt positivo. SAM por imagem usa **z>0**. Uma rotina histórica shared.selected usava `>0`: não se uniformizam versões retroativamente.

SAM2.1 por imagem em C01: campo nativo, redimensionamento interno1024×1024, um ponto positivo histórico, **sem caixa**, três candidatos e seleção pelo maior score interno; sem propagação. B1 usa contexto488×488. O SAM temporal histórico P01 usou prompts/caixa, contexto e propagação próprios. Esses protocolos não têm informação igual; não constituem ranking controlado de arquiteturas. Score interno SAM não é acurácia observacional.
''')
code('D-comparar','''
b1=ap.arrays('dados/execucao213/B1_C01_68.npz');sam=ap.arrays('dados/execucao213/SAM_C01_68.npz');cfg=ap.js('dados/recibos/CONFIGURACAO_FIXA.json')
ctx=cfg['C01']['context'];raw_native=ap.restore(b1['raw'],ctx,I68.shape);selected_native=ap.restore(b1['selected'],ctx,I68.shape)
fig,axs=plt.subplots(1,4,figsize=(14,4),layout='constrained')
for ax,title,mask,color in zip(axs,['Original68','B1 raw · z≥0','B1 selected · componente','SAM · maior score interno'],[None,raw_native,selected_native,sam['raw']],['#EBA448','#EBA448','#11A99B','#C966CC']):
    ap.native(ax,I68,box_C,title)
    if mask is not None:ap.overlay(ax,mask,box_C,color,.45)
ap.publish(fig,'08_raw_selected_sam.png')
ap.snippet(14)
print('SAM candidato:',int(sam['selected_index']),'scores internos:',sam['scores'].round(4).tolist(),'; não são acurácia.')
''')
code('D-sam-protocolos','''
sam_temporal=ap.js('dados/recibos/SAM_P01_A1_RECEIPT.json');sam_config=ap.js('dados/recibos/SAM_TEMPORAL_CONFIG.json')
case=sam_temporal['case']
ap.table([
 {'informação':'campo/entrada','C01 por imagem':'ESM1 nativo;1024² interno','P01 temporal':'ESM4 nativo1012×1278;1024² interno'},
 {'informação':'pontos','C01 por imagem':[[1058,700]],'P01 temporal':case['points']},
 {'informação':'rótulos dos pontos','C01 por imagem':[1],'P01 temporal':case['labels']},
 {'informação':'caixa','C01 por imagem':'nenhuma','P01 temporal':case['box']},
 {'informação':'tempo','C01 por imagem':'65,68,70 sem propagação','P01 temporal':'65–110;âncora80;forward e reverse'}])
print('SAM temporal:RGB completo→1024² bilinear;ImageNet mean/std;logits retornam à grade nativa;limiar0;postprocessing=False.')
print('A1 reutilizou A0:',sam_temporal['reuse_from'],';nova inferência:',sam_temporal['new_inference'],';não é réplica independente.')
print('No registro contextual histórico P01/SAM,65/65 negativos dirigidos foram incluídos em65;resultado relatado no artefato,sem nova recontagem dessas máscaras nesta sessão.')
''')
md('E-perda',r'''
## E · Que erro é minimizado? · 3 min
**Pergunta:** como positivos, negativos e unknown participam? **Entradas:** logits e rótulos conhecidos. **Operação:** BCE por classe presente + Dice suave. **Saída:** escalar de otimização. **Limite:** perda não é acurácia nem teste de movimento.

Para K={pixels com y≥0}, classes presentes C⊆{0,1} e p=σ(z):

\[L=\frac{1}{|C|}\sum_{c\in C}\frac{1}{|K_c|}\sum_{i\in K_c}\mathrm{BCELogits}(z_i,y_i)+1-\frac{2\sum_{i\in K}p_i y_i+10^{-6}}{\sum_{i\in K}p_i+\sum_{i\in K}y_i+10^{-6}}.\]

Só classes presentes entram na média BCE. Sem rótulos conhecidos, o código recusa o exemplo. Unknown e inválido não entram na perda. A média entre exemplos não equivale à média indiscriminada entre pixels. No nominal: média por ocasião→identidade→grupo; os pesos de treino refletem essa estrutura. No F/C/S, nove exemplos base somam0,5 e quatro termos adicionais somam0,5, mantendo o mesmo orçamento em C/S.
''')
code('E-exemplo','''
ap.snippet(2)
# Exemplo EXPLICITAMENTE SINTÉTICO, somente NumPy: nenhum modelo.
y=np.array([1,0,-1]);p=np.array([.8,.2,.999]);z=np.log(p/(1-p))
known=y>=0
classes=[c for c in (0,1) if np.any(y==c)]
bce=np.mean([np.logaddexp(0,z[y==c] if c==0 else -z[y==c]).mean() for c in classes])
pr=1/(1+np.exp(-z[known]));yy=y[known]
soft_dice=(2*(pr*yy).sum()+1e-6)/(pr.sum()+yy.sum()+1e-6)
loss=bce+1-soft_dice
assert abs(loss-balanced_loss_numpy(z,y)['total'])<1e-12
ap.table([{'termo':'positivo p=.8','contribuição BCE':float(-np.log(.8))},{'termo':'negativo p=.2','contribuição BCE':float(-np.log(1-.2))},{'termo':'unknown p=.999','contribuição BCE':'excluído, não é negativo'},{'termo':'média BCE +1−Dice suave','contribuição BCE':float(loss)}])
ap.snippet(8)
''')
md('F-divisao','''
## F · O que foi treino, seleção e avaliação? · 4 min
**Pergunta:** os resultados são sobre dados novos? **Entradas:** bancos, papéis e curvas reais. **Operação:** conferir partições e logs preservados. **Saída:** alcances específicos de cada campanha. **Limite:** não há teste independente elegível.

Nominal B1/B2: nove unidades TRAIN em ESM1 e quatro em validação retrospectiva ESM4, com seleção do melhor checkpoint por perda agrupada. Há7 frames centrais únicos,13 unidades imagem/alvo e26 apresentações aos dois braços. B2 usa35 fontes temporais únicas entre os dois papéis. Ausência de sobreposição nesse banco não apaga exposição anterior, inicializações assistidas e escolhas retrospectivas.

F/C/S: reserva interna **exposta**65/66/73/74; intervenção82/83/91/92. Contextos B2 são disjuntos entre esses papéis nesta campanha, mas isso não cria um teste historicamente inédito. Didático2.1.3: P01/65, antes reserva interna, foi deliberadamente usado no próprio ajuste e na comparação antes/depois.
''')
code('F-papeis','''
reserve=set(splits['B2_reserve_sources']);intervention=set(splits['B2_intervention_sources'])
assert not reserve&intervention
fig,ax=plt.subplots(figsize=(11,2.6),layout='constrained')
for y,values,color,label in [(1,reserve,'#315A8A','contextos da reserva exposta'),(0,intervention,'#277C68','contextos da intervenção')]:
    ax.scatter(sorted(values),[y]*len(values),color=color,marker='s');ax.text(61,y+.2,label,fontsize=9)
ax.set_xlim(61,96);ax.set_ylim(-.5,1.6);ax.set_yticks([0,1],['intervenção','reserva']);ax.set_xlabel('frame ESM4');ax.set_title('F/C/S · disjunção interna dos contextos B2 ≠ ausência de exposição histórica')
ap.publish(fig,'09_papeis.png')
ap.table([{'experimento':'Nominal B1/B2','treino/seleção':'9 TRAIN;4 VAL retrospectiva','teste independente':'não estabelecido'}, {'experimento':'F/C/S','treino/seleção':'intervenção vs reserva interna exposta','teste independente':'não'}, {'experimento':'Didático10 passos','treino/seleção':'mesmo P01/65 antes e depois','teste independente':'não'}])
''')
code('F-curvas','''
curves=ap.js('dados/recibos/CURVAS_DIDATICAS_HISTORICAS.json')['historical_B1_B2']
fig,axs=plt.subplots(1,2,figsize=(12,3.7),layout='constrained')
for ax,arm,best in zip(axs,['B1','B2'],[6,44]):
    rows=curves[arm]
    ax.plot([r['epoch'] for r in rows],[r['train_grouped_loss'] for r in rows],label='treino agrupado')
    ax.plot([r['epoch'] for r in rows],[r['validation_grouped_loss'] for r in rows],label='validação retrospectiva')
    ax.axvline(best,color='#777',ls='--',label=f'best:época{best}');ax.set_title(f'{arm} · {len(rows)} épocas REAIS');ax.set_xlabel('época');ax.set_ylabel('perda agrupada');ax.legend(fontsize=8)
ap.publish(fig,'10_curvas_reais.png')
ap.snippet(11)
print('Histórico: forward calcula logits/perda; backward acumula gradientes; optimizer.step altera pesos. Nenhuma dessas operações foi reexecutada.')
''')
md('G-experimentos','''
## G · Três experiências, três alcances · 6 min
### 1. B1/B2 nominais e comparação contextual SAM
**Pergunta:** quais diferenças aparecem no suporte conhecido? **Entradas:** máscaras congeladas e rótulos correspondentes. **Operação:** recontar TP/FP/FN/TN restritos ao suporte conhecido válido. **Saída:** métricas condicionais. **Limite:** não são qualidade global nem detecção física.

A agregação histórica macro é: média das ocasiões por identidade; média das identidades por grupo; média dos grupos. Micro soma contagens. Na validação há3 identidades em um grupo ESM4; os quatro recortes não são quatro aquisições independentes. A melhora macro B2 concentra-se na porção vertical P01/80; o recall micro de positivos não aumentou.
''')
code('G-nominal','''
nominal_rows=[]
for row in idx['records']:
    keys=row['array_keys'];m=counts(hist[keys['raw']],hist[keys['labels']],hist[keys['valid']])
    nominal_rows.append({**{k:row[k] for k in ['arm','split','identity','group','frame','id']},**m})
def grouped_mean(rows,key):
    groups={}
    for r in rows:groups.setdefault(r['group'],{}).setdefault(r['identity'],[]).append(r[key])
    return float(np.mean([np.mean([np.mean(v) for v in ids.values()]) for ids in groups.values()]))
nominal_summary=[]
for arm in ['B1','B2']:
    rows=[r for r in nominal_rows if r['arm']==arm and r['split']=='VALIDATION_RETROSPECTIVE']
    tp,fp,fn,tn=[sum(r[k] for r in rows) for k in ['TP','FP','FN','TN']]
    nominal_summary.append({'modelo':arm,'Dice macro condicional':grouped_mean(rows,'conditional_dice'),'Dice micro condicional':2*tp/(2*tp+fp+fn),'recuperação micro':tp/(tp+fn)})
ap.table(nominal_summary)
refrows=[r for r in nominal_rows if r['arm']=='B1' and r['split']=='VALIDATION_RETROSPECTIVE']
print('Suporte conhecido:',sum(r['positive_total']+r['negative_total'] for r in refrows),'de',sum(r['valid_pixels'] for r in refrows),'ocorrências válidas; pixels reutilizados entre identidades não são ensaios novos.')
assert sum(r['positive_total']+r['negative_total'] for r in refrows)==40036
ap.write_result('NOMINAL_RECONTADO.json',{'rows':nominal_rows,'summary':nominal_summary})
''')
md('G-fcs','''
### 2. Ensaio controlado F/C/S
**F** é a referência histórica congelada. **C** controla otimização adicional, com0,5 de objetivo base e0,5 base adicional. **S** mantém o orçamento e troca a parcela adicional por supervisão localizada. São quatro ajustes de20 atualizações: **80 atualizações,1.040 forwards de treino e16 de avaliação**, separados do nominal e da demonstração didática.

O critério completo exige ganho mínimo5pp, não piorar blocos/raw/selected e **não aumentar inclusão nos negativos dirigidos**. Não basta recuperar mais positivos. A reserva tem5.674 positivos ao todo; os65 negativos conhecidos estão no frame65. Nos demais frames, ausência de negativos produz taxa não estimável, não taxa zero.
''')
code('G-fcs-recontagem','''
fcs=ap.arrays('dados/arrays/fcs_masks_labels_portable.npz');fcs_rows=[]
for arm in ['B1','B2']:
    for branch in ['F','C','S']:
        for product in ['raw','selected']:
            for t in [65,66,73,74]:
                m=counts(fcs[f'{arm}_{branch}_{t}_{product}'],fcs[f'labels_{t}'],fcs[f'valid_{t}'])
                fcs_rows.append({'arm':arm,'branch':branch,'product':product,'frame':t,**m})
fcs_summary=[]
for arm in ['B1','B2']:
    for branch in ['F','C','S']:
        rows=[r for r in fcs_rows if r['arm']==arm and r['branch']==branch and r['product']=='raw']
        block_rates=[sum(r['positive_hit'] for r in rows if r['frame'] in block)/sum(r['positive_total'] for r in rows if r['frame'] in block) for block in [[65,66],[73,74]]]
        fcs_summary.append({'arm':arm,'branch':branch,'macro':float(np.mean(block_rates)),'hit':sum(r['positive_hit'] for r in rows),'positive':sum(r['positive_total'] for r in rows),'negative_included':sum(r['negative_included'] for r in rows),'negative_total':sum(r['negative_total'] for r in rows)})
def block_rate(arm,branch,product,frames):
    rows=[r for r in fcs_rows if r['arm']==arm and r['branch']==branch and r['product']==product and r['frame'] in frames]
    return sum(r['positive_hit'] for r in rows)/sum(r['positive_total'] for r in rows)
comparison=[];criterion={};criterion_flags={}
def fcs_flags(a,b):
    return {'minimum_gain_5pp':a['raw']['macro']-b['raw']['macro']>=.05-1e-12,
            'blocks_no_loss':all(x>=y-1e-12 for x,y in zip(a['raw']['blocks'],b['raw']['blocks'])),
            'selected_no_loss':a['selected']['macro']>=b['selected']['macro']-1e-12,
            'negative_no_increase':all(a[p]['negative_count']<=b[p]['negative_count'] for p in ['raw','selected'])}
def contract_summary(arm,branch):
    out={}
    for product in ['raw','selected']:
        blocks=[block_rate(arm,branch,product,b) for b in [[65,66],[73,74]]]
        negative=sum(r['negative_included'] for r in fcs_rows if r['arm']==arm and r['branch']==branch and r['product']==product)
        out[product]={'macro':float(np.mean(blocks)),'blocks':blocks,'negative_count':negative}
    return out
for arm in ['B1','B2']:
    by={r['branch']:r for r in fcs_summary if r['arm']==arm}
    for control in ['C','F']:
        gain=100*(by['S']['macro']-by[control]['macro'])
        flags=fcs_flags(contract_summary(arm,'S'),contract_summary(arm,control))
        criterion_flags[arm+'/'+control]=flags
        comparison.append({'braço':arm,'contraste':'S−'+control,'ganho macro (pp)':gain,'negativos S / controle':f"{by['S']['negative_included']}/65 vs {by[control]['negative_included']}/65",'critério completo':'ATENDEU' if all(flags.values()) else 'FALHOU'})
    criterion[arm]=all(all(criterion_flags[arm+'/'+c].values()) for c in ['C','F'])
assert criterion=={'B1':False,'B2':False}
ap.table(comparison)
fig,axs=plt.subplots(1,2,figsize=(12,4),layout='constrained');labels=[r['arm']+'/'+r['branch'] for r in fcs_summary];colors=[{'F':'#8093A2','C':'#315A8A','S':'#277C68'}[r['branch']] for r in fcs_summary]
axs[0].bar(labels,[100*r['macro'] for r in fcs_summary],color=colors);axs[0].set_ylabel('recuperação positiva macro (%)');axs[0].set_title('Mais positivos recuperados…');axs[0].set_ylim(0,110)
axs[1].bar(labels,[100*r['negative_included']/r['negative_total'] for r in fcs_summary],color=colors);axs[1].set_ylabel('inclusão nos65 negativos dirigidos (%)');axs[1].set_title('…pode coexistir com falha de proteção negativa');axs[1].set_ylim(0,110)
ap.publish(fig,'11_fcs_ganho_falha.png')
ap.write_result('FCS_RECONTADO.json',{'rows':fcs_rows,'raw_summary':fcs_summary,'comparisons':comparison,'complete_criterion':criterion,'flags':criterion_flags})
''')
code('G-fcs-visual','''
ctxP=[683,236,1171,724];fig,axs=plt.subplots(1,3,figsize=(12,4),layout='constrained')
for ax,title,mask in zip(axs,['Original P01/65','B1/F · máscara congelada','B1/S · positivos e negativos incluídos'],[None,fcs['B1_F_65_raw'],fcs['B1_S_65_raw']]):
    ap.native(ax,P65,box_P,title)
    if mask is not None:ap.overlay(ax,ap.restore(mask,ctxP,P65.shape),box_P,ap.COLORS['raw'],.35)
    if mask is not None:ap.overlay(ax,P01['labels']==0,box_P,ap.COLORS['negative'],.9)
ap.publish(fig,'12_fcs_imagem_dificil.png')
print('Rosa:65 negativos dirigidos, não líquido presumido. Laranja:raw congelado. Não adjudicar expansão em unknown automaticamente.')
''')
md('G-didatico','''
### 3. Fine-tuning didático original · dez atualizações
Encoder congelado:294.480 parâmetros. Upsampling/decoder/cabeça treináveis:242.721 de537.201 (**45,18%**, não apenas uma cabeça pequena). O recibo histórico relata32 tensores congelados iguais e32 treináveis alterados; essa comparação antes/depois não foi refeita por carga de pesos nesta missão. A nova verificação de I/O, adiante, tem outro escopo.

P01/65 participou do próprio ajuste. A melhora de recuperação não é generalização: raw669/1180→1134/1180; negativos0/65→1/65; unknown previsto7.771→147.573. Não é possível atribuir uma causa isolada à expansão. A perda registrada antes do passo10 era0,667168; recalculada após esse passo,0,696358. Houve aumento no último passo, ainda abaixo do estado inicial0,944409.
''')
code('G-didatico-resultados','''
ft=ap.arrays('dados/arrays/didactic_saved_arrays_portable.npz');ft_receipt=ap.js('dados/recibos/DIDATICO_RECONTAGEM.json');ft_rows=[]
for stage in ['antes','depois_update10']:
    # Apenas limiar dos logits preservados; nenhum forward.
    raw=(ft[stage+'_logits']>=0)&ft['valid'];assert np.array_equal(raw,ft[stage+'_raw'])
    m=counts(raw,ft['labels'],ft['valid']);ft_rows.append({'estado':stage,'positivos':f"{m['positive_hit']}/{m['positive_total']}",'negativos incluídos':f"{m['negative_included']}/{m['negative_total']}",'previsto em unknown':m['unknown_predicted']})
ap.table(ft_rows)
post_loss=balanced_loss_numpy(ft['depois_update10_logits'],ft['labels'])['total']
assert abs(post_loss-ft_receipt['loss_after_update10'])<1e-6
fig,axs=plt.subplots(1,3,figsize=(13,4),layout='constrained')
for ax,stage in zip(axs[:2],['antes','depois_update10']):
    ap.native(ax,P65,box_P,'P01/65 ·'+stage);ap.overlay(ax,ap.restore(ft[stage+'_raw'],ctxP,P65.shape),box_P,ap.COLORS['raw'],.45)
axs[2].plot(range(10),ft_receipt['loss_before_each_update'],'o-',label='antes de cada passo');axs[2].plot(10,post_loss,'s',label='após o passo10');axs[2].set_xlabel('atualizações concluídas');axs[2].set_ylabel('BCE balanceada +1−Dice suave');axs[2].legend(fontsize=8);axs[2].set_title('Mesmo exemplo ajustado, curva real')
ap.publish(fig,'13_ajuste_didatico.png')
ap.snippet(13);ap.snippet(16)
ap.write_result('DIDATICO_RECONTADO.json',{'rows':ft_rows,'post_loss_numpy':post_loss,'independent_validation':False})
''')
md('H-metricas','''
## H · Métricas: o denominador é parte do resultado · 3 min
**Pergunta:** o que um número realmente resume? **Entradas:** previsão binária, P/N conhecidos, U desconhecido e V válido. **Operação:** contar no suporte declarado. **Saída:** recuperação, proteção negativa, unknown e métricas condicionais. **Limite:** referência dirigida e parcial não estima desempenho global.

- Recuperação positiva=|previsão∩P∩V|/|P∩V|. Inclusão negativa=|previsão∩N∩V|/|N∩V|. Sem negativos: **não estimável**, não zero.
- Quantidade prevista em U∩V não é falso positivo comprovado nem pertencimento confirmado.
- Precisão=TP/(TP+FP); recall=TP/(TP+FN); acurácia=(TP+TN)/(TP+TN+FP+FN); Dice/F1=2TP/(2TP+FP+FN); IoU=TP/(TP+FP+FN). Aqui, quando usadas, referem-se **somente ao suporte conhecido dirigido**. Nunca completar exterior desconhecido como fundo.
- Dice suave da perda usa probabilidades, constante e agregação próprios; não é automaticamente Dice binário micro global. Pixels e frames correlacionados não autorizam significância por tamanho de amostra pixelar.

A seguir, a V2 é usada apenas em uma **reavaliação posterior de produtos congelados**, autorizada nesta preparação. Mesmas previsões, referência diferente: não houve melhoria de modelo nem treino comV2.
''')
code('H-versoes','''
b2row=next(r for r in idx['records'] if r['arm']=='B2' and r['identity']=='C01_FAINT_SEGMENT')
b2mask=ap.restore(hist[b2row['array_keys']['raw']],ctx,I68.shape)
local_valid=b1['valid'] if 'valid' in b1 else ap.arrays('dados/base213/B1_C01_68_preparacao_historica.npz')['valid']
examined_b=ap.restore(local_valid,ctx,I68.shape).astype(bool)
version_rows=[]
for model,pred,support in [('B1 raw',raw_native,examined_b),('B2 raw',b2mask,examined_b),('SAM imagem',sam['raw'],v1['valid'])]:
    for name,ref in [('V1 histórica607',v1),('V2 posterior1297',v2)]:
        assert not np.any((ref['labels']>=0)&~support),'Referência conhecida fora do suporte: não recortar silenciosamente'
        m=counts(pred,ref['labels'],support)
        version_rows.append({'produto':model,'referência':name,'recuperados / positivos':f"{m['positive_hit']}/{m['positive_total']}",'taxa negativa':m['negative_fraction'],'U previsto / U examinado':f"{m['unknown_predicted']}/{m['unknown_total']}"})
ap.table(version_rows)
ap.write_result('C01_REAVALIACAO_V2_POSTERIOR.json',{'rows':version_rows,'new_training':False,'model_improvement_claim':False,'scope':'per-model examined valid support; not equal-information benchmark'})
print('B1/B2:contexto488²; SAM:campo completo. Unknown/denominadores examinados diferentes, sem ranking global.')
''')
md('I-io','''
## I · Salvar e recarregar: o que foi verificado? · 2 min
**Pergunta:** a cópia preserva o estado tensorial? **Entradas:** um checkpoint B1 existente, arquitetura literal e recibo novo. **Operação desta preparação:** carga segura e estrita, salvamento em novo diretório, recarga e igualdade. **Saída:**64 tensores/537.201 elementos iguais. **Limite:** sem forward; não prova equivalência de saídas ou generalização.

`best.pt` histórico contém pesos. O histórico `last.pt` foi escrito com modelo, otimizador, estado/passo, fingerprint e RNG Torch/NumPy/Python; o código antigo de retomada usa `weights_only=False`, **apenas exibido aqui, não executado**. A verificação nova seleciona um state_dict plano e exige `torch.load(weights_only=True,map_location='cpu')`, sem fallback inseguro ou import do runner histórico. Não se inventa estado de otimizador/RNG ausente num arquivo só de pesos.

Pesos e PyTorch não são necessários ao percurso padrão. A célula opcional seguinte só repete I/O se explicitamente ativada e com o pacote de pesos separado; mesmo nessa condição, o script proíbe forward/backward/optimizer.
''')
code('I-recibo','''
io=ap.js('auditoria/modelo_io/verificacao_executada/RECIBO_IO_ESTRITO.json')
assert io['status']=='PASS' and io['strict_initial_load'] and io['strict_reload']
assert io['key_names_shapes_dtypes_values_equal'] and io['source_unchanged']
assert io['neural_forwards']==io['backwards']==io['optimizer_steps']==0
ap.table([{'verificação':'carga/recarga estrita','resultado':True},{'verificação':'nomes/formas/tipos/valores iguais','resultado':True},{'verificação':'tensores / elementos','resultado':f"{io['tensor_count']} / {io['parameter_elements']}"},{'verificação':'forward/backward/step','resultado':'0 /0 /0'},{'verificação':'equivalência das saídas','resultado':'não testada'}])
ap.snippet(9);ap.snippet(10);ap.snippet(12)
''')
code('I-opcional','''
REPETIR_IO_ESTRITO=False  # Padrão: NÃO carrega checkpoints. Não requer torch.
if REPETIR_IO_ESTRITO:
    import subprocess,uuid
    checkpoint=RAIZ/'pesos_opcionais/B1_historica.pt'
    if not checkpoint.is_file():raise FileNotFoundError('Extraia o pacote opcional de pesos; não há download ou treinamento automático.')
    destino=RAIZ/'resultados'/('io_opcional_'+uuid.uuid4().hex)
    subprocess.run([sys.executable,str(RAIZ/'auditoria/modelo_io/verificar_io_estrito.py'),'--checkpoint',str(checkpoint),'--core-source',str(RAIZ/'codigo_historico/core.py'),'--output-dir',str(destino)],check=True)
    ap.SESSION['checkpoint_loads']+=2
else:
    print('I/O opcional desativado. Recibo da preparação disponível; zero cargas nesta sessão.')
''')
md('J-temporal','''
## J · A pergunta temporal e o desfecho atual · 5 min
**Pergunta:** é possível acompanhar uma feição e medir direção relativa? **Entradas:** sequência real C01, decisões humanas finais e campos já salvos. **Operação:** reapresentar evidências e reproduzir aritmética publicada. **Saída:** limites de movimento aparente. **Limite:** nenhum fluxo ou ponto material novo.

A foi rejeitada como localização; B, abaixo de A, foi confirmada apenas como **guia aproximada no frame65**, originalmente IA. Isso ensinou que especificar o alvo precede atribuir pertencimento ou identidade. A imagem histórica seguinte conserva o texto “pendente” da sua criação; o status posterior de B confirmado está preservado no JSON, sem alterar a figura antiga.

No67, a região T foi localizada, mas a terminação ficou **indeterminada por confusão com vizinho**: revisão encerrada. T68/T69 têm associação visual assistida e limites aceitos, com mudança de forma e confusão em69. R_B é uma mancha clara próxima à raiz aparente B, com mudança de extensão/contorno. “Flutuar” e “crescer” permanecem leituras humanas, não provas físicas. B não foi presumido imóvel, rígido ou correção de câmera.
''')
code('J-sequencia','''
fig,axs=plt.subplots(2,4,figsize=(14,8),layout='constrained')
for ax,t in zip(axs.flat,range(64,71)):ap.native(ax,ap.image('ESM1',t),[970,580,1190,880],f'ESM1/{t} · original sem guias')
axs.flat[-1].axis('off');axs.flat[-1].text(.05,.8,'67:terminação indeterminada\\n68/69:limites aceitos\\nSem trajetória propagada',fontsize=11,va='top')
ap.publish(fig,'14_sequencia_c01.png')
ap.saved_figure('dados/figuras_historicas/A_REJEITADA_B_PROPOSTA_NA_CRIACAO.png')
bhist=ap.js('dados/temporal/LOCALIZACAO_B_HISTORICA.json');assert bhist['human_location_confirmed'] is True
print('Status posterior preservado:',bhist['B']['decision'],'; A:',bhist['A']['decision'])
''')
code('J-limites-visuais','''
from matplotlib.patches import Rectangle
human_view=ap.js('dados/temporal/RESPOSTA_HUMANA_FINAL.json')['history'][-1]['response']
fig,axs=plt.subplots(2,3,figsize=(12,7),layout='constrained')
for row,t in enumerate([68,69]):
    im=ap.image('ESM1',t)
    ap.native(axs[row,0],im,[980,650,1100,850],f'{t} · original sem guias')
    for col,feature,box in [(1,'T',[1035,670,1085,725]),(2,'R_B',[990,790,1040,845])]:
        ax=axs[row,col];ap.native(ax,im,box,f'{feature}/{t} · limites humanos aceitos')
        x0,y0,x1,y1=human_view[feature]['locations'][str(t)]['bounds']
        ax.add_patch(Rectangle((x0-.5,y0-.5),x1-x0+1,y1-y0+1,fill=False,ec=ap.COLORS['proposal'],lw=1.4))
ap.publish(fig,'17_limites_humanos_ja_aceitos.png')
print('Magenta:limites de posição já aceitos,com assistência IA;nenhum centro,pixel de pertencimento ou nova correspondência.')
''')
md('J-piloto','''
### Piloto TV-L1 / SEA-RAFT: controles não são verdade nas imagens reais
Uma execução autorizada produziu24 campos primários (6 pares×2 métodos×2 sentidos),8 de sensibilidade e12 baselines zero analíticos. SEA-RAFT spring-M permaneceu congelada; TV-L1 é variacional. Não foram gerados campos nesta entrega. A decisão histórica **C** foi evidência insuficiente sob a receita fixa; reconhecimentos humanos posteriores não a reescrevem.

Nos controles artificiais, `synthetic_truth` define uma transformação conhecida e permite EPE. Crescimento/oclusão/sobreposição têm regiões sem verdade unívoca, excluídas por suporte. Nas radiografias reais, **EPE e acurácia física não são estabelecidos**. Consistência ida–volta mede concordância dos campos no destino correto, não identidade material. Cobertura é um filtro operacional; rejeição não é imobilidade. A sensibilidade fica separada dos resultados primários.
''')
code('J-controles','''
synthetic=ap.arrays('dados/temporal/B_translate_contrast_64_inputs.npz');control_rows=[]
for method in ['TVL1','SEA_RAFT']:
    field=ap.arrays('dados/temporal/B_translate_contrast_64_'+method+'_forward.npz')
    known=synthetic['known']&np.isfinite(field['flow_native_px']).all(axis=-1)
    epe=np.linalg.norm(field['flow_native_px']-synthetic['synthetic_truth'],axis=-1)
    control_rows.append({'método':method,'verdade':'translação artificial(2,−1)','EPE médio (px)':float(epe[known].mean()),'pixels com verdade':int(known.sum())})
ap.table(control_rows)
fig,axs=plt.subplots(1,3,figsize=(11,3),layout='constrained')
axs[0].imshow(synthetic['a'],cmap='gray');axs[0].set_title('Entrada artificial A')
axs[1].imshow(synthetic['b'],cmap='gray');axs[1].set_title('Translação conhecida + contraste')
axs[2].imshow(synthetic['known'],cmap='gray',vmin=0,vmax=1);axs[2].set_title('Suporte onde EPE é elegível')
ap.publish(fig,'15_controle_artificial.png')
ap.write_result('EPE_CONTROLE_RECONTADO.json',control_rows)
''')
code('J-fluxos-preservados','''
primary=ap.js('dados/temporal/PRIMARIOS_METRICAS.json');sensitivity=ap.js('dados/temporal/SENSIBILIDADE_METRICAS.json')
assert len(primary)==24 and len(sensitivity)==8
roi=np.zeros((380,340),bool);roi[580-520:880-520,970-900:1190-900]=True
real_rows=[];rejection_rows=[]
pilot_config=ap.js('dados/temporal/PILOTO_CONFIGURACAO_FIXADA.json')['diagnostics']
for method in ['TVL1','SEA_RAFT']:
    for direction in ['forward','backward']:
        saved=ap.arrays(f'dados/temporal/ESM1_68_69_{method}_{direction}.npz')
        assert saved['flow_native_px'].shape==(380,340,2)
        hit=int((saved['accepted']&roi).sum());total=int(roi.sum());ref=next(r for r in primary if r['case']=='ESM1_68_69' and r['method']==method and r['direction']==direction)
        assert hit==ref['accepted'] and ref['EPE'] is None
        texture_rejected=roi&(saved['texture']<pilot_config['texture_proposed_min_eigenvalue'])
        fb_rejected=roi&(saved['fb']>pilot_config['fb_proposed_px'])
        gate=saved['support']&(saved['fb']<=pilot_config['fb_proposed_px'])&(saved['texture']>=pilot_config['texture_proposed_min_eigenvalue'])
        assert np.array_equal(gate,saved['accepted'])
        rejection_rows.append({'método/sentido':method+'/'+direction,'rejeição textura':int(texture_rejected.sum()),'rejeição FB':int(fb_rejected.sum()),'sem suporte destino':int((roi&~saved['support']).sum())})
        real_rows.append({'método/sentido':method+'/'+direction,'aceitos / ROI':f'{hit}/{total}','cobertura operacional':hit/total,'FB mediana (px)':float(np.median(saved['fb'][roi&np.isfinite(saved['fb'])])),'EPE real':None})
ap.table(real_rows)
ap.table(rejection_rows)
print('Rejeições podem se sobrepor: não somar como classes exclusivas. Textura mínima1e−6; FB≤1px são filtros operacionais, não critérios físicos.')
ap.saved_figure('dados/figuras_historicas/ESM1_68_69_forward_comparacao.png')
print('Origem nativa(900,520); contexto[900,520,1240,900); vetores(dx,dy) em px/intervalo. Sem EPE real.')
print('Sensibilidade:8 campos, somente consulta separada aos diagnósticos preservados.')
ap.write_result('FLUXO_REAL_DIAGNOSTICO_RECONTADO.json',{'rows':real_rows,'rejections_nonexclusive':rejection_rows,'thresholds':pilot_config})
''')
md('J-intervalos','''
### Limites humanos, sem centros inventados
**Autoridade:** última resposta registrada `history[4].response`, ID `e3069d16-a26d-4355-8011-c459feb3260f`; hash da exportação `4740ece1b2da43664b5d862cf524de443fe098747b9e167ac337b46517be3e36`. Não usar a semente vazia da página histórica. Não reabrir os aceites.

Para regiões A e B de posições possíveis: `B−A=[bmin−amax,bmax−amin]` em cada eixo. Sentido69−68; `Δrel=ΔT−ΔR_B`. Limites são índices inclusivos de centros nativos de pixel, diferentes das bordas semiabertas dos recortes. São conjuntos descritivos, sem probabilidades, correlação presumida ou pontos centrais.

Incluir zero não prova imobilidade; admitir vetores não nulos não prova movimento. R_B incerta amplia o conjunto relativo; não estreita T. A enumeração aritmética independente do complemento publicado verifica extremos, **não é uma observação independente**.
''')
code('J-aritmetica','''
fonte=RAIZ/'dados/temporal/RESPOSTA_HUMANA_FINAL.json'
assert hashlib.sha256(fonte.read_bytes()).hexdigest()=='4740ece1b2da43664b5d862cf524de443fe098747b9e167ac337b46517be3e36'
human=ap.js('dados/temporal/RESPOSTA_HUMANA_FINAL.json');last=human['history'][-1];r=last['response']
assert last['id']=='e3069d16-a26d-4355-8011-c459feb3260f' and human['scientific_measurements'] is None
assert human['draft']==r
bounds={k:{n:r[k]['locations'][str(n)]['bounds'] for n in [68,69]} for k in ['T','R_B']}
# Matemática essencial explícita, sem centro ou correlação presumida.
def diferenca_inclusiva(B,A):return [B[0]-A[2],B[1]-A[3],B[2]-A[0],B[3]-A[1]]
dT=diferenca_inclusiva(bounds['T'][69],bounds['T'][68])
dB=diferenca_inclusiva(bounds['R_B'][69],bounds['R_B'][68])
dRel=diferenca_inclusiva(dT,dB)
assert dT==[-16,-25,17,10] and dB==[-19,-20,18,21] and dRel==[-34,-46,36,30]
interval_rows=[]
for name,v in [('T',dT),('R_B',dB),('relativa',dRel)]:
    interval_rows.append({'quantidade':name,'Δx (px/intervalo)':[v[0],v[2]],'Δy (px/intervalo)':[v[1],v[3]],'contém vetor zero':v[0]<=0<=v[2] and v[1]<=0<=v[3]})
ap.table(interval_rows)
fig,axs=plt.subplots(1,2,figsize=(11,3.5),layout='constrained')
for ax,j,title in zip(axs,[0,1],['x positivo à direita','y positivo para baixo']):
    for y,(label,v,color) in enumerate([('T',dT,'#315A8A'),('R_B',dB,'#277C68'),('relativa',dRel,'#9B3D59')]):
        lo,hi=v[j],v[j+2];ax.hlines(y,lo,hi,color=color,lw=3);ax.vlines([lo,hi],y-.09,y+.09,color=color)
        ax.text(lo,y+.13,str(lo),ha='center',fontsize=9);ax.text(hi,y+.13,'+'+str(hi),ha='center',fontsize=9)
    ax.axvline(0,color='#777',ls='--');ax.set_xlim(-50,50);ax.set_yticks([0,1,2],['T','R_B','relativa']);ax.set_ylim(-.5,2.6);ax.set_title(title);ax.set_xlabel('pixels por intervalo68→69')
ap.publish(fig,'16_intervalos_escala_comum.png')
ap.write_result('INTERVALOS_REPRODUZIDOS.json',{'record_id':last['id'],'T':dT,'R_B':dB,'relative':dRel,'zero_vector_included':True,'physical_motion_demonstrated':False})
print('Esta tentativa não resolve uma direção relativa na precisão disponível.')
''')
md('K-conclusao','''
## K · O que foi demonstrado e o que permanece aberto · 1 min

**Demonstrado no alcance declarado:** carregamento e geometria nativa; referências parciais versionadas; aprendizagem histórica B1/B2 e dez passos didáticos; recontagens de experimentos; falha F/C/S no critério completo; salvamento/recarga tensorial estrita; campos e controles existentes; reconhecimento assistido e propagação conservadora dos limites aceitos.

**Não demonstrado:** teste independente; qualidade global de segmentação com exterior desconhecido; rastreamento material autônomo; origem da porção em B; desprendimento físico; causa do crescimento aparente; acurácia densa real de fluxo; direção relativa resolvida; transporte físico.

**Evidência diferente necessária, sem solicitar nova campanha:** pertencimento mais completo para avaliar bordas e vizinhos; identidade e ligação/separação observáveis para atribuição material; posições/referência que discriminem sentidos sem estreitamento artificial; fronteira observável e suporte/censura pertinentes para transporte de área; definição e denominador observacional/temporal para taxa de eventos; escala/cadência reconciliadas para unidades físicas.

**DEPENDENCIA_EXPERIMENTAL_EXPLICITA** significa essas dependências específicas. Melhor segmentação, taxa de fragmentação e transporte de área projetada requerem referências e denominadores distintos. Encerrar esta tentativa temporal não encerra todo o Study5. O notebook demonstra a trajetória existente e sua reapresentação; não afirma atendimento integral da rubrica se ela exigir treino novo ou teste independente ausente.
''')
code('K-contadores','''
recibo=ap.finish()
ap.table([
 {'tempo':'histórico nominal B1','operações':'21 updates;189 forwards treino;84 validação;13 avaliação','alcance':'receita original, não reexecutada'},
 {'tempo':'histórico nominal B2','operações':'59 updates;531 forwards treino;236 validação;13 avaliação','alcance':'receita original, não reexecutada'},
 {'tempo':'histórico F/C/S','operações':'80 updates;1040 forwards treino;16 avaliação','alcance':'campanha separada'},
 {'tempo':'histórico didático','operações':'10 updates;10 forwards treino;2 avaliação','alcance':'próprio exemplo ajustado'},
 {'tempo':'esta preparação','operações':'2 cargas seguras;1 cópia;64 tensores comparados','alcance':'0 forwards,0 treinamento,0 novos campos'},
 {'tempo':'sessão atual padrão','operações':f"{recibo['neural_forwards']} forwards;{recibo['optimizer_updates']} updates;{recibo['checkpoint_loads']} cargas",'alcance':'arrays, métricas, figuras e aritmética'}])
print('Recibo da sessão:',RAIZ/'resultados/reapresentacao/RECIBO_SESSAO_ATUAL.json')
print('Validado localmente; Colab remoto não verificado. DEPENDENCIA_EXPERIMENTAL_EXPLICITA.')
''')
md('apendices','''
## Apêndices · opcional

**Síntese de10 minutos:** A/panorama e perguntas(1min); C/referência parcial e V2(1min); D/entradas e limites B2/SAM(2min); G/FCS favorável nos positivos e desfavorável nos negativos + didático(2min); J/controle versus real e intervalos(3min); K/conclusão(1min).

**Roteiro de38min:** A4; B3; C3; D4; E3; F4; G6; H3; I2; J5; K1. Código e figuras são os apoios principais; não ler tabelas de hashes durante a fala. Os tempos representam apresentação, não tempo de execução.

Arquivos auxiliares: `MATRIZ_ATENDIMENTO_214.csv` liga requisito→célula→código→execução→alcance→lacuna; `ROTEIRO_APRESENTACAO.md` detalha notas de fala; `MANIFESTO_FONTES.json` e auditorias distinguem inspeção direta de relato; `MANIFESTO_DADOS.json` fixa o payload; recibo de I/O e verificação portátil documentam o que foi realmente executado. Cronologia e hashes não substituem evidência científica.

Leitura dos logs: curvas reais existentes foram reapresentadas; nenhuma curva foi inventada a partir de um único valor final. Preservação tensorial do encoder no fine-tuning permanece informação do recibo original; a verificação nova só demonstra o I/O da cópia B1 escolhida. Contextos B2 disjuntos da campanha não garantem independência de toda a história.
''')
from revisao_didatica_v2 import revise
cells=revise(cells,D)
# Data manifest pins source data/code and helper behavior, excluding generated notebook outputs.
frozen={}
for directory in ['dados','codigo_historico','apoio','auditoria']:
 for p in sorted((D/directory).rglob('*')):
  if p.is_file() and p.suffix not in ['.pt','.pth','.pyc','.zip'] and '__pycache__' not in p.parts:
   frozen[str(p.relative_to(D))]={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size}
p=D/'registros/OPERACOES_PREPARACAO_V2.json';frozen[str(p.relative_to(D))]={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size}
manifest=D/'MANIFESTO_DADOS.json';manifest.write_text(json.dumps({'files':frozen,'weights_in_default_payload':False},ensure_ascii=False,indent=2)+'\n')
h=hashlib.sha256(manifest.read_bytes()).hexdigest()
for c in cells:
 if c['id']=='preparar':c['source']=c['source'].replace('__DATA_HASH__',h)
nb=nbf.v4.new_notebook(cells=cells,metadata={'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'language_info':{'name':'python','version':'3.12'},'colab':{'name':'Study5_Experimentacao_Trilha3_2_1_4_v2.ipynb'},'study5':{'mode':'NON_NEURAL_REPLAY','source_record_id':'e3069d16-a26d-4355-8011-c459feb3260f','remote_colab_verified':False}})
nbf.validate(nb);nbf.write(nb,D/'Study5_Experimentacao_Trilha3_2_1_4_v2.ipynb')
(D/'ID_EDICAO.json').write_text(json.dumps({'id':'Study5_214_20261202_v2','mode':'NON_NEURAL_REPLAY','title':'Revisão didática e técnica v2 até complemento intervalar C01/68→69'},ensure_ascii=False,indent=2)+'\n')
(D/'registros/MAPA_CELULAS_V2.json').write_text(json.dumps([{'index':i,'id':c['id'],'type':c['cell_type'],'first_line':c['source'].splitlines()[0]} for i,c in enumerate(cells)],ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'cells':len(cells),'code_cells':sum(c['cell_type']=='code' for c in cells),'frozen_payload_files':len(frozen),'manifest_sha256':h}))
