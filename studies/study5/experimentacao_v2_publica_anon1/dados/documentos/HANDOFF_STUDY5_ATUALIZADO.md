# Handoff do Study5 atualizado após a comparação B1 e B2

**Responsável científico:** Leonardo Maximino Bernardo  
**Finalidade:** retomar o desenvolvimento no Codex/Antigravity a partir do último resultado, preservar o trabalho aceito e orientar uma execução finita até a avaliação do objetivo original.  
**Estado de referência:** relatório de execução de 20/10/2026 e resposta final preservada em Texto colado(20261021-004157).txt.  
**Natureza desta entrega:** reconstrução documental com revisão adversarial. Os resultados científicos históricos foram recuperados de documentos; os modelos, os arrays, o ECC e os testes do repositório não foram reexecutados nesta retomada.

## 1. Retomada imediata

O Study5 procura construir e avaliar um instrumento assistido por CNN para localizar regiões e transições aparentes compatíveis com desprendimento dendrítico, acompanhar porções observáveis e quantificar sua contribuição para mudanças de ocupação sólida projetada em radiografias. O alcance é bidimensional e deve permanecer explícito. [F2, F3]

O marco mais recente está concluído no escopo documentado: B1 espacial e B2 temporal foram treinadas no banco ampliado e comparadas nas mesmas unidades de validação retrospectiva. B2 apresentou maior Dice e IoU macro, com melhora concentrada na porção vertical de P01. O resultado não valida, por si só, evento, identidade temporal, movimento ou transporte. [F1, F4]

**Próxima ação executável:** aplicar os checkpoints atuais de B1/B2, congelados, às sequências pertinentes; avaliar a continuidade da porção; integrar referências de movimento e pertencimento já existentes; e avançar à avaliação do transporte e da ocupação no suporte que efetivamente permitir medida. A execução deve concluir com resultados e uma decisão, inclusive quando houver limitação observacional ou desempenho insuficiente.

**Não reiniciar:** preparação do banco aceito, anotação humana C01 já incorporada, treinamento comparativo B1/B2, discussões antigas de ativação ou estudos classificatórios anteriores. Uma reabertura exige defeito material demonstrado e correção restrita.

### Estado em quatro dimensões

| Dimensão | Estado recuperado | Consequência |
|---|---|---|
| Treinamento B1/B2 | Executado e documentado | Preservar checkpoints, receita, entradas e recibos. |
| Segmentação interna | Avaliada em referência parcial e retrospectiva | Usar a vantagem de B2 como evidência delimitada. |
| Cadeia temporal dos checkpoints novos | Ainda não demonstrada como trajetória completa avaliada | Este é o próximo incremento útil. |
| Objetivo científico integral | Ainda não demonstrado | Exige evidência pertinente de evento, identidade, movimento, transporte e ocupação, conforme o domínio declarado. |

## 2. Objetivo original e definição do encerramento

A pergunta científica recuperada do handoff anterior é:

> Quando a ocupação sólida projetada muda em uma região da radiografia, quanto dessa mudança pode ser relacionado ao transporte de uma estrutura observável através da fronteira da região? [F2]

A campanha V2 explicita também a localização de regiões/transições compatíveis com desprendimento e o acompanhamento das estruturas. Portanto, encerrar em uma máscara ou em um novo Dice deixaria partes essenciais da pergunta sem resposta. [F3]

A cadeia possui tarefas diferentes:

1. **Pertencimento:** identificar pixels da porção indicada, distinguindo alvo, vizinhos, desconhecidos e suporte inválido.
2. **Transição aparente:** localizar uma alteração ligado→separado na projeção, quando observável, com intervalo temporal e ambiguidades.
3. **Identidade:** sustentar a correspondência da porção antes, durante e depois do trecho acompanhado, ou registrar a perda dessa correspondência.
4. **Movimento:** estimar a transformação da porção no referencial declarado, separando registro automático, referência geométrica e deriva.
5. **Transporte:** calcular entrada, saída e saldo de área projetada através de uma fronteira fixa sob máscara e transformação declaradas.
6. **Ocupação:** relacionar o subtotal acompanhado à variação da ocupação sólida total no mesmo suporte e intervalo.
7. **Avaliação:** demonstrar quais erros e incertezas foram medidos, contra qual referência, com qual cobertura e utilidade.

Um evento de desprendimento pode ser indeterminado enquanto o transporte posterior de uma porção é mensurável. Isso autoriza uma conclusão parcial sobre transporte, sem certificar a origem por desprendimento. Também não é necessário provar separação material em 3D para avaliar uma transição explicitamente projetada em 2D.

O encerramento definitivo deve ser uma decisão sustentada: objetivo cumprido no domínio declarado, avaliação que não atendeu aos critérios, ou dependência experimental explicitamente localizada. A conclusão técnica de um pacote não substitui essa decisão científica.

## 3. Fontes recuperadas e alcance desta reconstrução

| Código | Documento efetivamente lido | Utilidade |
|---|---|---|
| F1 | Texto colado(20261021-004157).txt | Última resposta do chat anterior; comparação B1/B2, análise de C01 e recomendação temporal. |
| F2 | HANDOFF_STUDY5_DIDATICO_CRONOLOGICO.md | Estado integrado de 18/10/2026; cronologia, dados, arquitetura, movimento, transporte e lacunas. |
| F3 | PROMPT_CODEX_STUDY5_CAMPANHA_CIENTIFICA_V2.md | Objetivo autoral operacionalizado, workspace, contratos, comparação B1/B2 e condições de avaliação. |
| F4 | Markdown colado(20261020-235044).md | Relatório posterior da execução real B1/B2; receita, unidades, matrizes, artefatos e integridade relatada. |
| F5 | PROMPT_CODEX_STUDY5_PACOTE_C01_PARA_ANALISE.md | Identidade e contexto do caso C01, frames 64–70 e intervalo candidato. |
| F6 | CHAMADO_CODEX_STUDY5_APROVACAO.md | Registro histórico de dificuldades de aprovação; rascunho de suporte, sem autorização ou resolução técnica presumida. |

A busca de contexto pessoal ajudou a localizar o percurso e os documentos. Ela não recuperou uma transcrição integral verificável do chat nem o estado Git atual. Datas de documentos e relatos anteriores foram preservados sem apresentá-los como nova execução.

A fonte F4 é posterior ao diagnóstico em que B1/B2 tinham apenas treino reduzido. Ela prevalece quanto ao estado da execução nominal. F2 continua válido para o histórico, mas não descreve os checkpoints novos ou o banco ampliado.

As frases em primeira pessoa de F1, como “recalculei os arrays”, pertencem à análise anterior. Nesta retomada foram conferidos os documentos e a consistência aritmética das tabelas; não houve repetição daquela auditoria de arquivos binários.

## 4. Contexto experimental e legado preservado

O domínio documentado é a solidificação direcional de Sn–39,5% em massa de Bi, em radiografias publicadas. As duas aquisições estruturais são ESM1 e ESM4. O piloto M0 usou 10 janelas, 320 posições documentais e 311 frames únicos. Os contêineres descritos em F2 têm 294 frames para ESM1 e 395 para ESM4, com rasters 1278×1018 e 1278×1012, respectivamente. Esses números descrevem o inventário histórico, não novos experimentos independentes. [F2]

O vídeo publicado é uma derivação comprimida. Seus frames não equivalem ao detector bruto, e o FPS de reprodução não substitui a cadência física. As imagens, overlays, escalas e tempos devem manter sua procedência.

Dos estudos anteriores foram herdados IDs, manifestos, controle de dependência temporal, tratamento de weak labels e IGNORE, preservação de resultados negativos e separação entre classificação e evidência física. Scores de classificação e pesos do Study4 não foram automaticamente transferidos para a validação do Study5. [F2]

### Casos e intervalos históricos do experimento integrado

| Caso | Aquisição | Intervalo inclusivo | Papel nesta retomada |
|---|---|---:|---|
| P01 | ESM4 | 65–110 | Examinar a persistência da melhora da porção vertical e retomar a mensuração na região DEV. |
| C01 | ESM1 | 55–90 | Verificar o alcance temporal da supervisão do alvo tênue; contexto de treino, não teste independente. |
| G01 | ESM4 | 30–65 | Controle de estrutura ligada e preservação dos exemplos desfavoráveis. |
| C02 | ESM1 | 20–50 | Controle histórico secundário e referência para regressões pertinentes. |

Os intervalos são recuperados de F2. O executor deverá conciliá-los com o contrato e os manifestos vigentes, sem substituir silenciosamente uma definição posterior. A elegibilidade do centro de B2 também depende da disponibilidade válida dos cinco frames de contexto. A janela de contexto pode exigir frames adjacentes fora do intervalo central, mas nunca atravessar aquisição, lacuna ou partição proibida.

## 5. Cronologia consolidada

### 5.1 Preparação e observabilidade

**M0:** conferência de procedência, ordem, dimensões e hashes; extração de frames e viewer. Estado registrado: prontidão técnica, revisão humana pendente e física não estabelecida.

**M1:** curadoria de casos e revisão localizada; relatos humanos preservados sem inventar coordenadas ou converter aceitação qualitativa em geometria. Foram organizados sete registros provisórios sobre o piloto.

**Baseline de mudança:** 302 pares únicos e 46.651 componentes de mudança; 32 pares sem regiões retidas. O algoritmo descrevia alteração radiométrica, sem equivalência automática com fragmento.

**Episódios:** 20.452 episódios e 32.150 ligações; 84,40% ocupavam um único par. A abundância e os agrupamentos extensos mostraram que mudança temporal e objeto material exigiam critérios diferentes. [F2]

### 5.2 Correspondência, contorno e candidatos

A correspondência de aparência usou ZNCC e templates locais. Algumas feições sustentaram continuidade visual, mas o entorno podia dominar a correspondência. A04/A05 permitiram análise local de extensão e conexão sem sustentar desligamento físico.

C01 originou o intervalo candidato (65,68]: frame 65 ligado aparente; 66–67 ambíguos; 68 primeiro separado distinguível; 69–70 continuidade aparente. Trata-se de proposta na projeção, sem certificação de identidade material. C02 e outros casos não sustentaram transição no trecho examinado. [F2, F5]

Na geometria local, C01 não forneceu um marco único confiável em 64–70; C02 forneceu incrementos condicionados a marcos propostos. Essas medidas não estabeleceram uma referência física global. [F2]

### 5.3 Primeiro experimento integrado

Foram comparados SAM, assistência delimitada e uma U-Net regional de 536.913 parâmetros. A U-Net regional tinha um canal e aprendia ocupação estrutural, mas podia fundir alvo e vizinho. O resultado inicial da CNN foi zero pares elegíveis para transporte.

P01/SAM sustentou 45 pares condicionais. Na região central original, os valores zero de transporte descreviam a relação com aquela fronteira; não provavam ausência de movimento. A região DEV inferior foi introduzida como condição de desenvolvimento, preservando a região original. [F2]

### 5.4 U-Net condicionada, coerência e controlador

A U-Net condicionada B_OBJ passou a receber imagem mais distâncias aos prompts positivo e negativo: 537.201 parâmetros e contexto coerente de 488×488. Houve correção de uma seleção que favorecia máscaras vazias e de diferenças entre contextos de treino e inferência. As 28 comparações de paridade no mesmo contexto tiveram diferença de logits e divergência binária zero, sem resolver sozinhas o problema de identidade.

O controlador persistente separou memória aceita e candidato. Uma proposta recusada deixou de substituir o alvo. Sem novo treinamento nessa etapa, a cobertura chegou a 49/145 pares inicializados e 50/145 assistidos; P01 sustentou 45/45 pares condicionais. Esses totais pertencem ao sistema histórico, não são resultados das B1/B2 atuais. [F2]

### 5.5 Entrega integrada de 18/10

A comparação parcial CNN×SAM usou seis origens correlacionadas de ESM4 e 8.569 ocorrências conhecidas: 88 positivas e 8.481 negativas. A CNN apresentou Dice micro 0,684825 e IoU 0,520710. Esse suporte e essa agregação diferem da comparação B1/B2 posterior; os números não formam uma série direta de melhora ou piora. [F2]

Foi entregue uma cadeia rastreável por par, com índice visual, model card, resultados, replay e decisão. A entrega técnica ficou concluída no alcance integrado; a avaliação científica permaneceu parcial.

### 5.6 Campanha V2 e supervisão pertinente

A campanha V2 retomou explicitamente o objetivo original e previu B1 espacial versus B2 temporal, com referência do alvo tênue C01, separação por aquisições/linhagens e avaliação da cadeia completa.

O diagnóstico inicial ainda não equivalia à comparação nominal. O alvo tênue C01 também precisava ser distinguido do remanescente ligado. A anotação humana posteriormente utilizada em C01/68 resolveu a falta de positivos daquele alvo específico; não forneceu automaticamente negativos, borda completa, identidade temporal ou movimento de referência. [F1, F3, F4]

### 5.7 Marco mais recente de 20/10

O relatório F4 registra execução pública dos dois braços, com banco comum de nove unidades TRAIN e quatro de validação retrospectiva. As 26 entradas preparadas correspondem a 13 unidades para cada braço, e não a 26 observações independentes.

A receita foi executada, os checkpoints foram selecionados, as predições foram salvas e a comparação foi concluída. Este é o ponto correto de retomada. O diagnóstico antigo de “treino nominal ainda não executado” está superado. [F4]

## 6. Resultado B1/B2 que deve permanecer congelado

### Arquitetura e receita

| Item | B1 espacial | B2 temporal |
|---|---|---|
| Família | U-Net condicionada ao objeto | U-Net 2.5D condicionada ao objeto |
| Entrada prevista e documentada | Imagem central + duas distâncias aos prompts | Cinco imagens t−2…t+2 + duas distâncias aos prompts centrais |
| Natureza temporal | Frame central | Retrospectiva; utiliza futuro relativo ao centro |
| Parâmetros relatados | 537.201 | 537.777 |
| Épocas / atualizações nominais | 21 / 21 | 59 / 59 |
| Época best | 6 | 44 |
| Perda no checkpoint selecionado | 1,329876 | 1,032916 |

A semente comum foi 17, com até 100 épocas, paciência 15 e seleção pela perda agrupada de validação. O relatório registra uma atualização por época e nove forwards de treino por época. Não confundir épocas, forwards e atualizações. Inicializações foram aleatórias; checkpoints diagnósticos não foram promovidos. [F3, F4]

B1 e a B_OBJ histórica têm a mesma contagem de parâmetros relatada, mas não devem ser tratados como o mesmo checkpoint. Identificar cada versão por caminho, origem, configuração e hash.

O comando científico registrado foi:

~~~bash
experimento_integrado/ambiente/venv/bin/python -B experimento_integrado/fechamento_cientifico_v2/src/run.py segment --scope V2_SEGMENTATION_SCOPE_1
~~~

**Esse é um comando histórico, não a instrução para a nova missão.** Repeti-lo por automatismo pode repetir o treinamento encerrado. O novo executor deve localizar ou implementar o caminho de inferência congelada.

### Métricas principais

| Indicador | B1 | B2 |
|---|---:|---:|
| Dice macro TRAIN | 0,629585 | 0,981872 |
| IoU macro TRAIN | 0,474615 | 0,968127 |
| Dice macro validação retrospectiva | 0,534621 | 0,657173 |
| IoU macro validação retrospectiva | 0,379981 | 0,494397 |
| Dice micro validação retrospectiva | 0,518120 | 0,610718 |
| IoU micro validação retrospectiva | 0,349637 | 0,439593 |

A diferença macro registrada é aproximadamente +0,122551 em Dice, ou 12,26 pontos na escala percentual. Nesta retomada, a recomposição aritmética das matrizes tabuladas em F4 produziu Dice macro 0,5346213188 e 0,6571726556, com diferença 0,1225513367. Subtrair os valores já arredondados da tabela produz 0,122552; a diferença decorre do arredondamento e não justifica reabrir a execução. Essa conferência usa contagens publicadas, sem reabrir arrays ou redes. [F1, F4]

### Unidades retrospectivas

| Unidade | Dice B1 | Dice B2 | Leitura |
|---|---:|---:|---|
| G01/40, tronco | 0,456522 | 0,548309 | Melhora |
| G01/60, tronco | 0,564087 | 0,541827 | Piora |
| P01/80, vizinho esquerdo | 0,727273 | 0,714210 | Piora |
| P01/80, porção vertical | 0,366287 | 0,712240 | Maior contribuição positiva |

A regra macro é: média das ocasiões de cada identidade; média das identidades de cada grupo; média dos grupos. Nesta validação, as três identidades são G01_TRUNK, P01_LEFT_NEIGHBOR e P01_VERTICAL_PORTION, pertencentes ao mesmo grupo ESM4_ALL_LINEAGES. G01 e P01 são casos, não duas aquisições. [F4]

### Matriz micro e cobertura

| Contagem na referência conhecida | B1 | B2 |
|---|---:|---:|
| TP | 2.745 | 2.678 |
| FP | 3.094 | 1.335 |
| FN | 2.012 | 2.079 |
| TN | 32.185 | 33.944 |
| Precisão dos positivos previstos | 47,01% | 66,73% |
| Recuperação dos positivos conhecidos | 57,70% | 56,30% |

B2 reduziu os FP em 1.759, aproximadamente 56,85%, e aumentou os FN em 67. Portanto, o resultado não autoriza “detecta mais fragmentos” nem “recupera mais positivos no total”.

A referência cobre 40.036 ocorrências conhecidas em 917.440 válidas, ou 4,3639%. Restam 877.404 desconhecidas. O padding inválido, 35.136 ocorrências, é separado e excluído. Suportes reutilizados em identidades diferentes não criam observações experimentais independentes. [F4]

## 7. C01 e o significado da anotação humana

No exemplo de treino C01/68, os 607 positivos humanos foram efetivamente incorporados segundo os artefatos e o relato recuperados. B1 recuperou 285; B2, 607. O exemplo contém positivos e desconhecidos, sem negativos próprios. [F1, F4]

A análise anterior registra 14.381 positivos previstos por B2 no suporte espacial válido: 607 conhecidos e 13.774 em pixels sem referência. Assim:

- os 13.774 não podem ser contabilizados automaticamente como falsos positivos;
- também não são parte confirmada do fragmento;
- Dice igual a 1 nesse suporte não avalia precisão ou delimitação completa;
- C01 continua sendo contexto de treino, mesmo quando a aplicação é estendida a frames vizinhos.

A próxima tarefa deve verificar se a máscara corresponde à porção pretendida e permanece associada a ela. Não pedir ao autor que repita os 607 traços já recebidos. Uma solicitação complementar, se indispensável, deve identificar a lacuna exata: borda relevante, vizinho, correspondência temporal ou ocupação.

A identidade deve partir de âncoras existentes e rastreáveis. Propagação para trás e para frente pode ser retrospectiva, mas a continuidade através do intervalo candidato (65,68] não pode ser presumida a partir da inicialização em 68.

## 8. Pendência metrológica que não pode desaparecer

O transporte já havia sido calculado no sistema histórico, sob diferentes máscaras e movimentos. Em P01/DEV, a troca de movimento alterou inclusive o sinal:

| Cenário histórico | Máscara | Movimento | Entrada | Saída | Saldo em px² |
|---|---|---|---:|---:|---:|
| SS | SAM | Histórico S | 151,035810 | 2,263935 | +148,771875 |
| CS | CNN | Histórico S | 172,173083 | 1,870667 | +170,302416 |
| SC | SAM | Cadeia CNN C | 62,490061 | 77,852484 | −15,362423 |
| CC | CNN | Cadeia CNN C | 63,367918 | 103,868892 | −40,500974 |

São resultados condicionais correlacionados. Não eleger o cenário que produza a narrativa desejada, não tomar a faixa entre cenários como intervalo de confiança e não atribuir essa diferença exclusivamente à rede. [F2]

As leituras humanas L1/L3 eram sessões de localização do mesmo ponto, e L2 não forneceu localização. L1/L3 não são dois marcos geométricos independentes. A discordância entre deslocamentos não constitui, sozinha, uma incerteza calibrada. Uma correspondência pontual não determina automaticamente o movimento de um corpo que pode transladar, girar ou deformar. [F2, F3]

O projeto ainda não estabeleceu Phi_REF nem erro físico de transporte para toda a sequência. O registro automático deve permanecer candidato a movimento, com referencial, suporte, qualidade e limites declarados.

### Relação com a ocupação

No suporte DEV e intervalo 65–110, o histórico documenta variação de ocupação estrutural de +4.176,6 px², enquanto a máscara parcial P01 variou +118 px². Usando o saldo CC, o resíduo descritivo registrado foi +4.217,100974 px². Esses números não provam que o transporte explica a ocupação. [F2]

A nova avaliação deve manter:

- Q líquido = entrada − saída;
- variação de ocupação = área da ocupação sólida total no fim − área no início, no mesmo domínio;
- resíduo = variação de ocupação − subtotal de transporte das porções efetivamente acompanhadas.

O resíduo pode conter outras estruturas, mudança de forma/contraste, fenômenos físicos não modelados e erro. Não renomeá-lo como crescimento, refusão ou massa. Na projeção, a união de estruturas e a sobreposição também impedem somar áreas indiscriminadamente.

## 9. Mapa operacional para o executor

**Workspace histórico documentado:**  
local-anon://p-68b1a5d5a489187da9357c54

Esse caminho veio de F3/F5. Sua presença atual, branch, HEAD e alterações locais não foram verificados neste ambiente. O executor deverá registrá-los em leitura inicial. Não inventar um SHA nem criar outra worktree por automatismo.

| Finalidade | Caminho relativo documentado |
|---|---|
| Entrada integrada histórica | experimento_integrado/entrega_integrada/resultados.html |
| Relatório e decisão históricos | experimento_integrado/entrega_integrada/RELATORIO_FINAL.md e DECISAO_FINAL.json |
| Model card histórico | experimento_integrado/entrega_integrada/MODEL_CARD.md |
| Campanha atual | experimento_integrado/fechamento_cientifico_v2/ |
| Ponto de entrada da campanha | experimento_integrado/fechamento_cientifico_v2/src/run.py |
| Modelos atuais | MODELOS/SEGMENTATION_SCOPE_1/B1/ e B2/, a resolver pela raiz real da campanha |
| Saídas dos modelos | best.pt, last.pt, curve.json, receipt.json, metrics.json e predictions/ |
| Comparação conjunta | MODELOS/SEGMENTATION_SCOPE_1/paired_metrics.json e receipt.json |
| Preparação compartilhada | experimento_integrado/coerencia_treino_inferencia/ |
| Identidade persistente | experimento_integrado/controle_identidade_fluxo/ |
| Referência de movimento | experimento_integrado/referencia_movimento_p01/ |
| Coleção de identificabilidade | experimento_integrado/identificabilidade_p01/ |
| Contexto do candidato C01 | m2/casos_transicao/ |

Os caminhos MODELOS são relativos nos links de F4. O executor deve resolver a localização exata pelos recibos, sem supor que este handoff transporta os pesos.

### Integridade e permissões no histórico

F4 registra 76 testes aprovados e verificação de 50 hashes no ambiente de execução. F1 descreve uma auditoria do ZIP com 49 desses arquivos presentes; a dependência externa coerencia_treino_inferencia/src/shared.py não estava naquela cópia. São escopos de conferência diferentes, não necessariamente uma divergência.

F4 também registra 26 predições vinculadas aos checkpoints best e ausência de ATIVACAO_TECNICA.json. O problema antigo de aprovação não deve ser reaberto como se o treinamento ainda não tivesse ocorrido. Isso não autoriza criar uma permissão fictícia para ações novas.

Uma negativa técnica real deve ser respeitada e relatada com ação e motivo, prosseguindo no trabalho independente permitido. Arquivos de aprovação autoral não substituem eventos de permissão do ambiente.

## 10. Missão de continuidade proposta

Esta seção é o desenho do próximo trabalho, não um resultado já executado.

### Etapa A — congelar e executar a aplicação temporal

Ler o mínimo necessário, conferir as dependências efetivamente usadas, registrar checkpoints/configuração/limiar/preparação e reutilizar o banco. Executar os dois braços sobre os intervalos centrais pertinentes com a mesma regra de suporte e contexto 488×488.

Reutilizar o controlador de identidade. As condições devem ter a mesma política de inicialização e assistência; seus prompts propagados podem divergir e essa divergência deve ficar registrada. Não alimentar B1 com decisões futuras de B2 nem usar rótulos de avaliação como prompts sem declarar a condição assistida. Distinguir memória armazenada de observação efetivamente aceita; uma reaquisição após lacuna não autoriza preencher a trajetória ou somar transporte através dela.

Priorizar P01, C01 e G01. C02 entra apenas como controle pertinente ou regressão necessária. Manter ramos e sentidos de propagação explícitos, sem preencher lacunas por aparência de continuidade.

**Produto:** máscaras/logits quando necessários, tabela por frame/par e visualização temporal pareada, com memória aceita, recusas, perdas, reaquisições, fusões, divisões, assistência e motivos de censura.

### Etapa B — avaliar e completar somente a referência indispensável

Separar a avaliação das previsões congeladas da assistência operacional. A referência deve ter origem e exposição descritas; copiar a previsão avaliada não cria gabarito independente.

Reutilizar toda informação pertinente já recebida. Para C01, distinguir alvo tênue, remanescente ligado e vizinho. Para P01, concentrar a análise na identidade e na geometria relevantes à fronteira. Para G01, conservar o controle desfavorável.

Se faltar evidência humana, preparar um único pacote já contextualizado, com frames nativos e contexto, frames adjacentes, ROI, identidade, pergunta geométrica, campos existentes e campos faltantes. Permitir “não distinguível”. Não pedir outra leitura genérica do mesmo ponto nem montar uma plataforma nova.

Avaliar eventos somente quando houver positivos e negativos revisados com cobertura declarada. Janelas escolhidas porque já contêm candidatos não sustentam recuperação global de eventos; devem ser avaliadas como casos dirigidos. Para medir recuperação no intervalo, a revisão deve poder encontrar também os eventos omitidos por ambos os modelos, e não apenas adjudicar a união de suas propostas.

**Produto:** métricas válidas e denominadores; lacunas localizadas por caso/par; pacote mínimo de referência apenas quando necessário.

### Etapa C — movimento, transporte e ocupação

Onde a referência for suficiente, usar o núcleo geométrico existente e avaliar separadamente o efeito da máscara, do movimento e da cadeia conjunta. Reaproveitar registros adequados; novos ajustes somente para novos insumos ou defeito material, sem repetir ECC idêntico.

Manter fronteira, intervalo e suporte fixos. Preservar entradas e saídas separadas, rejeitar ambiguidades impeditivas e reportar cobertura não avaliada. Sem referência de movimento, um transporte calculável continua condicional.

Retornar à ocupação total e apresentar o subtotal acompanhado e o resíduo. O transporte de uma porção não equivale automaticamente à sua contribuição exclusiva para a mudança da união projetada: sobreposição e a convenção de atribuição precisam ser tratadas. Só converter unidades quando escala e tempo de aquisição estiverem sustentados; caso contrário, usar pixels, px² e índices de frame, sem velocidade física fabricada.

**Produto:** tabela por par e agregados rastreáveis, comparação com referência no suporte suficiente e decisão sobre a contribuição mensurável.

### Etapa D — decisão e encerramento

Entregar uma integração final com:

1. resultado temporal B1/B2, incluindo falhas;
2. estado de cada componente do objetivo;
3. erro e cobertura das medidas avaliáveis;
4. limite da inferência e dependência remanescente, se houver;
5. ação seguinte única e concreta, somente quando a conclusão depender de dado externo ou decisão científica.

Não abrir automaticamente novos modelos, sementes, arquiteturas, bases ou ciclos de ajuste.

## 11. Critérios de aceitação e de parada

### Aceitação técnica desta missão

- Os artefatos utilizados estão identificados, e os pesos congelados permanecem preservados.
- Todo frame/par do escopo tem produto ou exclusão motivada, com os dois braços comparáveis.
- Candidatos recusados não atualizam a memória aceita.
- A avaliação separa referência conhecida, desconhecidos e suporte inválido.
- As métricas e medidas publicadas podem ser recompostas dos produtos preservados.
- O índice de resultados abre e permite inspecionar casos favoráveis e desfavoráveis.
- Regressões relevantes passam, sem repetir auditorias sem risco concreto.

Essa aceitação não depende de B2 vencer, de produzir transporte diferente de zero ou de confirmar desprendimento.

### Aceitação científica

A campanha anterior propôs Dice macro ≥0,85 e precisão/recuperação de eventos ≥0,80. Esses números eram propostas, não tolerâncias autorais já aprovadas, e não validam transporte. Não promovê-los a critérios retroativos. [F3]

O contrato precisa explicitar menor efeito de interesse, tolerância de medida, suporte, referência e uso pretendido antes da avaliação destinada ao aceite. Quando isso ainda não existe, o executor deve preparar a proposta apoiada no piloto/referência e prosseguir nas tarefas técnicas independentes. Não escolher tolerância depois de ver o erro para fazer o modelo passar.

As metas históricas citadas em F3 incluem intervalo temporal de um frame, nominalmente 1,18 s, e carga humana de até cinco minutos por trajetória e trinta por lote. Verificar sua fonte e aplicabilidade; não presumir calibração temporal pelo FPS nem afirmar que o intervalo C01 (65,68] já atende a um frame.

A conclusão pode ser válida no domínio retrospectivo declarado sem demonstrar generalização externa. Nova aquisição é necessária para a alegação de transferência correspondente, não como exigência automática para todo resultado local.

### Estados finais propostos

| Estado | Quando usar |
|---|---|
| OBJETIVO_INTEGRAL_CUMPRIDO_NO_DOMINIO | Todas as tarefas requeridas no domínio e suas avaliações pertinentes atendem ao contrato previamente definido. |
| AVALIADO_NAO_ATENDEU | A avaliação é suficiente e o método não atende aos critérios, com falhas preservadas. |
| DEPENDENCIA_EXPERIMENTAL_EXPLICITA | Falta referência/dado/decisão indispensável, identificado após executar o trabalho possível. |
| BLOQUEIO_TECNICO_REAL | Uma restrição observada impede a operação necessária; ação, motivo e trabalho restante são documentados. |

Registrar a conclusão técnica separadamente. Um resultado científico negativo pode acompanhar uma entrega técnica concluída.

### Limite de iteração

Uma execução nominal e uma revisão adversarial final. Correções locais de defeitos materiais podem ser agrupadas numa rodada, reexecutando apenas o afetado. Falha científica não é bug de implementação; não autoriza treinamento novo nesta missão.

Se a imagem não sustenta a geometria necessária, encerrar essa tentativa com o item exato que falta e a forma de obtê-lo. Não repetir inspeções equivalentes indefinidamente e não declarar impossibilidade de todo o corpus a partir de um caso.

## 12. Regras permanentes contra deriva

1. B2 é candidata prioritária por seu resultado interno, sem certificação física antecipada.
2. C01/68 é treino e referência parcial; os 607 positivos não definem borda completa.
3. Unknown não vira negativo; padding não vira área avaliada.
4. B2 usa contexto futuro relativo ao frame central; o modo é retrospectivo.
5. Mesma aquisição e vizinhança temporal não criam novo teste independente.
6. Múltiplos pixels, janelas, objetos aparentados ou sementes não criam aquisições independentes.
7. Movimento de centroide ou alta correlação não substituem referência de movimento da porção.
8. Não redefinir o alvo para acompanhar um vizinho mais fácil.
9. Não selecionar fronteira, caso ou cenário pelo sinal conveniente do transporte.
10. Não converter área projetada em massa, volume, causa física ou mecanismo 3D.
11. Não converter as sessões L1/L3 em marcos simultâneos distintos.
12. Não repetir a anotação recebida, o treinamento encerrado ou a preparação aceita sem defeito material.
13. Preservar resultados anteriores e separar novos produtos de evidências históricas.
14. Não criar aprovação técnica, assinatura humana ou estado científico como constante para satisfazer um gate.
15. Encerrar com evidência ou dependência concreta, nunca apenas com outra proposta abstrata de planejamento.

## 13. Uso do prompt e preservação do contexto

O arquivo PROMPT_STUDY5_EVOLUCAO_E_FECHAMENTO.txt contém a instrução executiva correspondente. Enviar esse prompt ao executor que tenha acesso ao workspace e disponibilizar este handoff.

O executor deve começar pelo estado local e pela documentação vigente, sem tentar acessar links sandbox antigos. Os arquivos e checkpoints científicos permanecem no ambiente do projeto; esta entrega não os substitui.

Se a sessão precisar ser interrompida, registrar a última unidade concluída, os caminhos dos produtos, a configuração congelada e a próxima ação. A retomada usa os recibos para continuar, sem treinar ou inferir novamente unidades já concluídas com a mesma configuração.

**Decisão central preservada:** o avanço demonstrado é a comparação B1/B2 executada. O avanço necessário é ligar as máscaras novas à continuidade da porção e à avaliação de movimento, transporte e ocupação, com fechamento finito e alcance científico explícito.

