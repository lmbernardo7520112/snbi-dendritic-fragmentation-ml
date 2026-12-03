from pathlib import Path
import json,csv,hashlib,shutil,subprocess,importlib.metadata
D=Path(__file__).resolve().parent
load=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
mapa=load(D/'registros/MAPA_CELULAS_V2.json');indices={r['id']:r['index']+1 for r in mapa}
compact=load(D/'dados/MATRIZ_COMPACTA_V2.json')
# Explain the same evidence and scope without inventing an institutional mandate.
full=[]
for r in compact:
 full.append({**r,'documento auxiliar':'RECEITAS_EXPERIMENTAIS_V2.json' if 'receita' in r['evidência/célula'] or 'R-tabelas' in r['evidência/célula'] else 'registros/EXECUCAO_NOTEBOOK_V2.json','classificacao':'limitado ao alcance descrito; não é nota institucional'})
with (D/'MATRIZ_ATENDIMENTO_214_V2.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(full[0]));w.writeheader();w.writerows(full)
(D/'MATRIZ_ATENDIMENTO_214_V2.md').write_text('# Atendimento curricular 2.1.4 — v2\n\nA matriz compacta está incorporada no notebook. Esta versão amplia sua leitura e vincula os IDs ao mapa de células da v2.\n\n'+''.join('## '+r['requisito']+'\n\n- Evidência: '+r['evidência/célula']+'.\n- Tipo: '+r['tipo de execução']+'.\n- Alcance/lacuna: '+r['alcance/lacuna']+'.\n\n' for r in compact)+'''O requisito também contempla carregamento de modelo pré-treinado ou não inicializado. A arquitetura e inicialização nominais estão nas receitas e no código histórico; a carga estrita de um checkpoint B1 foi executada na preparação v2. Não houve novo forward nesta missão.

Não falta treinamento porque ele não é repetido ao abrir: há execuções históricas reais documentadas. As avaliações são distintas: validação retrospectiva para seleção, reserva interna exposta no F/C/S e próprio exemplo ajustado no didático. Teste independente não foi estabelecido. O texto fornecido não impõe expressamente treino novo ou aquisição externa. O atendimento depende do alcance admitido para avaliação interna, sem chamá-la independente e sem nota ou atendimento integral automático. A ausência de transporte demonstrado não invalida a entrega sobre experimentação em segmentação.
''')
shutil.copyfile(D/'auditoria/receitas/RECEITAS_EXPERIMENTAIS_V2.csv',D/'RECEITAS_EXPERIMENTAIS_V2.csv')
(D/'ROTEIRO_APRESENTACAO_V2.md').write_text('''# Roteiro principal — 40 minutos

| Bloco | Tempo | Apoio e interpretação |
|---|---:|---|
| A | 3min | Pergunta e panorama C01/P01/G01; tarefas distintas. |
| B | 3min | Canais iguais, inteiros com sinal, geometria/validade/censura. |
| C | 3min | Referência 607+690=1297; unknown e negativos não se confundem. |
| D | 3min | Entradas e arquitetura reais; raw/selected; protocolos SAM diferentes. |
| Receitas | 2min | Nominais e F/C/S/didático separados; fonte por parâmetro. |
| E | 4min | Logits/sigmoid; seis termos de perda; pesos entre pixels e exemplos. |
| F | 3min | Treino/seleção/avaliação e curvas reais; sobreajuste compatível. |
| G | 5min | TP/FP/FN/TN, agregação, falha F/C/S por braço e produto, didático. |
| H | 5min | Fórmulas/substituições; precisão/acurácia secundárias; V1/V2 posterior. |
| I | 2min | Recibo atual de I/O; diferença entre igualdade de pesos e saídas. |
| J | 5min | História humana, controles versus fluxo real, limites aparentes. |
| K | 2min | Matriz curricular e dependências físicas explícitas. |

A cada figura, ler o parágrafo de interpretação: observação, comparação válida, conclusão e limitação. Não depender só da fala ou da cor. Não gastar o percurso principal lendo hashes; as fichas de receitas e os apêndices conservam as fontes.

Síntese de10min: pergunta/casos1; referências/canais2; receita/perda/métricas2; F/C/S e didático2; intervalos/limites2; conclusão1.

Notas: B2 nominal melhora Dice/IoU principalmente ao reduzir inclusões negativas, mas não aumenta a recuperação positiva micro. S não é promovido:65/65 negativos incluídos nos dois braços; B1/S5674/5674 e B2/S5641/5674 positivos. No didático, perda final menor que inicial não impede o aumento no último passo, e o próprio exemplo foi ajustado. Mesma previsão versus referência posterior não melhora rede. EPE artificial não é erro real. Zero incluído não prova imobilidade. A rubrica não exige expressamente novo treino ou aquisição externa; avaliação interna continua limitada.
''')
(D/'LEIA_ME_V2.md').write_text('''# Study5 · Experimentação 2.1.4 · revisão v2

Abra **Study5_Experimentacao_Trilha3_2_1_4_v2.ipynb**. A v2 preserva a trajetória científica e melhora receitas, perda, métricas e interpretação junto às figuras. O mapa está em registros/MAPA_CELULAS_V2.json; os IDs permanecem estáveis.

## Abrir e executar o padrão

Para ler/apresentar, basta abrir o notebook com suas saídas incorporadas. Para Colab: faça upload do notebook, selecione Executar tudo e envie Study5_214_Pacote_Portatil_v2.zip quando solicitado. Para Jupyter local: extraia o pacote em pasta nova e abra o notebook ali. Dependências mínimas em requirements_reapresentacao_v2.txt; automação em requirements_validacao_v2.txt. Não são necessários pesos nem PyTorch para o padrão.

O padrão lê artefatos preservados, recalcula métricas/figuras e mantém REPETIR_IO_ESTRITO=False. Imports neurais e abertura direta de checkpoints estão bloqueados no kernel. Ausência/corrupção interrompe com erro claro, sem treinamento, inferência ou resultados artificiais de reserva. Não use scripts históricos para reexecutar ciência.

## I/O opcional explícito

Study5_214_Pesos_Opcionais_v2.zip contém exatamente um checkpoint seguro necessário, manifesto de origem/hash e instruções. Extraia-o ao lado do pacote principal, preservando pesos_opcionais/. Em Colab, envie esse ZIP separadamente e extraia-o somente se quiser repetir a demonstração. Disponha de PyTorch com weights_only=True (localmente validado com2.7.1+cpu); nada é instalado ou baixado automaticamente.

Mude REPETIR_IO_ESTRITO para True apenas na célula I-opcional. O procedimento usa CPU, carga segura e estrita, salvamento em diretório novo, recarga e comparação de nomes/formas/dtypes/valores. Não há forward/backward/optimizer.step ou fallback weights_only=False. O kernel principal continua sem torch: o I/O ocorre em processo separado. As duas cargas do processo filho e o recibo ficam em resultados/io_opcional_<id>/. Igualdade de state_dict não é equivalência das saídas.

O verificador reconhece ambos os modos: `python verificar_entrega_v2.py --mode standard` e `python verificar_entrega_v2.py --mode optional-io`. O segundo só passa com ativação explícita e recibo real correspondente. Para automação em kernel próprio: `python executar_notebook_v2.py --kernel <kernel disponível> --mode standard`. A opção --mode optional-io é destinada a uma cópia de validação em pasta nova; o notebook principal da entrega permanece no padrão False.

## O que mudou

Receitas efetivamente executadas com proveniência por campo; perda em seis termos corretamente rotulados; uma definição canônica de métricas/perda; TP/FP/FN/TN reais e substituições; macro histórico preservado; interpretação após cada figura; rótulos de tempos de execução; matriz curricular incorporada; pacote opcional com um checkpoint e dois modos verificáveis.

As contagens continuam B1:2745/3094/2012/32185 e B2:2678/1335/2079/33944 (TP/FP/FN/TN), no suporte dirigido.40036/917440 são ocorrências conhecidas/válidas, cerca de4,36%, não pixels únicos ou ensaios independentes. V1/V2 de referência e desconhecidos permanecem intactos. Resultados F/C/S desfavoráveis e o ajuste no próprio P01/65 não foram suavizados.

Treino e inferências são históricos. Nesta preparação houve somente auditorias/recontagens/figuras/aritmética já publicada e I/O delimitado, com recibo v2 próprio. A sessão atual e a operação opcional têm contadores separados; recibos da v1 não viraram novas execuções.

## Validação e limites

Validação local em kernel Jupyter novo e pacote extraído em outra pasta. Ambiente novo reutiliza distribuições existentes somente para leitura; não é instalação limpa. **Colab remoto não verificado.** Não se promete equivalência bit a bit entre plataformas. Executar a suíte: `python -m unittest discover -s tests -v`.

Não há teste independente estabelecido, direção relativa resolvida ou transporte físico demonstrado. O texto curricular não exige expressamente novo treino ou aquisição externa; há treino histórico real e avaliações internas com alcances distintos. O atendimento depende do alcance admitido para essas avaliações, sem nota ou atendimento integral automático. A ausência de transporte não invalida a experimentação em segmentação.

Fontes: RECEITAS_EXPERIMENTAIS_V2.json/CSV, MATRIZ_ATENDIMENTO_214_V2.md/CSV, ROTEIRO_APRESENTACAO_V2.md, RELATORIO_REVISAO_V2.md e manifestos. Notebook, ZIP, pesos e resultados v1 foram preservados; o ZIPv1 está em Downloads e foi autenticado pelo hash oficial e todos os membros, não presumido oficial por localização.
''')
versions={k:importlib.metadata.version(k) for k in ['numpy','pillow','matplotlib','ipython','nbformat','nbclient','ipykernel']}
(D/'requirements_reapresentacao_v2.txt').write_text('\n'.join(k+'=='+versions[k] for k in ['numpy','pillow','matplotlib','ipython'])+'\n')
(D/'requirements_validacao_v2.txt').write_text('-r requirements_reapresentacao_v2.txt\n'+'\n'.join(k+'=='+versions[k] for k in ['nbformat','nbclient','ipykernel'])+'\n')
save(D/'registros/DEPENDENCIAS_V2.json',{'versions':versions,'standard_requires_PyTorch':False,'optional_IO_PyTorch':'2.7.1+cpu locally verified','clean_installation':False,'remote_Colab_verified':False})
g=subprocess.run(['git','rev-parse','--show-toplevel'],cwd=D.parent,capture_output=True,text=True)
save(D/'registros/GIT_V2.json',{'exit_code':g.returncode,'message':(g.stdout+g.stderr).strip(),'new_git_repo_created':False,'commits_simulated':False})
save(D/'registros/LOCALIZACAO_SECOES_V2.json',{k:{'cell_number':indices[k],'id':k} for k in ['R-tabelas','E-exemplo','G-nominal','G-contagemvisual','G-substituicoes','I-recibo','I-opcional','K-matriz-compacta']})
save(D/'registros/PRESERVACAO_FONTES_DEFINIDAS_V2.json',{'v1_baseline':'PRESERVACAO_V1_ANTES.json','human_source_sha256':sha(D/'dados/temporal/RESPOSTA_HUMANA_FINAL.json'),'C01_reference_V2_sha256':sha(D/'dados/referencias/C01_68_V2.npz'),'frozen_existing_inputs_hashes':'MANIFESTO_DADOS.json','current_metrics_implementation_sha256':sha(D/'apoio/dominio.py'),'historical_metric_or_loss_recipe_changed':False})
print(json.dumps({'sections':load(D/'registros/LOCALIZACAO_SECOES_V2.json'),'recipe_fields':sum(len(v) for v in load(D/'RECEITAS_EXPERIMENTAIS_V2.json')['recipes'].values()),'git_operational':g.returncode==0},ensure_ascii=False))
