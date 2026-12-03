# Arquitetura, perda e salvaguarda delimitada

Esta pasta contém leitura direta das fontes, trechos literais com linhas e uma única verificação autorizada de I/O. Nenhum runner histórico foi importado. Não houve forward, backward, passo de otimizador, treinamento ou inferência. A leitura de métricas e figuras congeladas não depende de PyTorch nem de pesos.

## Resultado da verificação executada

- Fonte carregada: `TRILHA3_213_SELECAO_MODELOS_STUDY5_20261122_124417/pesos/B1_historica.pt`.
- Origem documental e igualdade de bytes conferida: `experimento_integrado/fechamento_cientifico_v2/MODELOS/SEGMENTATION_SCOPE_1/B1/best.pt`.
- SHA-256 da fonte antes e depois: `0859b6771f36977e16a60a9f5e63d7c23e702db4d51a187443824be2ac0b237b`.
- Arquitetura: `core.Model(channels=3)` histórica; somente as classes `Block` e `Model` foram selecionadas por AST. Construtores preservados; forward substituído por recusa e ganchos de recusa em todos os módulos.
- Carga segura: `torch.load(..., weights_only=True, map_location='cpu')`, sem allowlisting ou fallback inseguro.
- Carga inicial e recarga com `load_state_dict(..., strict=True)`.
- Resultado: 64 nomes de tensores na mesma ordem; dimensões, tipos e valores iguais; 537.201 elementos. Metadados do state_dict preservados.
- Artefatos: `verificacao_executada/B1_copia_derivada.pt` e `verificacao_executada/RECIBO_IO_ESTRITO.json`.
- Cópia derivada SHA-256: `db0b493a8b78575411001e75e2e14aef80451139928849cc5c543b6758ddd900`.
- Ambiente realmente usado: Python 3.12.3; PyTorch 2.7.1+cpu; CPU, ambiente local já existente `experimento_integrado/ambiente/venv/bin/python`. Nenhum download/instalação.

A igualdade dos tensores não demonstra equivalência das saídas. Nenhuma saída da rede foi calculada. A diferença de hash entre arquivos não é uma diferença de pesos: a cópia foi serializada novamente.

## Repetição opcional

O pacote padrão deve apenas ler o recibo. Repetição exige opção explícita e pacote de pesos; executar em processo separado para manter bloqueadas as operações neurais do kernel padrão. `--output-dir` deve ser novo. O script não aceita sobrescrever fonte, saída ou recibo.

```bash
python -B verificar_io_estrito.py \
  --checkpoint /caminho/B1_historica.pt \
  --core-source core_historico.py \
  --output-dir /caminho/novo_recibo_io
```

Dependência opcional: Python 3.10+ e PyTorch com suporte a `weights_only=True`. Foi testado PyTorch 2.7.1+cpu. Não é necessário instalar os módulos históricos nem importar NumPy, OpenCV, SAM, Hydra ou runners para esse script. O script seleciona apenas as classes a partir da cópia literal `core_historico.py` (SHA-256 fixado). Para usar a cópia derivada como nova fonte de I/O, informe também `--expected-source-sha256 db0b493a8b78575411001e75e2e14aef80451139928849cc5c543b6758ddd900`. Essa repetição é uma operação nova e deve receber novo recibo.

## Arquitetura e entradas realmente localizadas

Fonte primária `experimento_integrado/fechamento_cientifico_v2/src/core.py:39–50`. B1 usa três canais: intensidade central, distância a prompt positivo, distância a prompt negativo. B2 usa sete: intensidades t−2,t−1,t,t+1,t+2 e os dois mapas de prompts. A intensidade é `I/127.5−1`; cada mapa é distância euclidiana mínima em pixels nativos, dividida por 64 e saturada em 1. Sem prompts negativos, esse canal é todo 1. A validade editorial não é canal da rede.

Cada `Block` aplica duas convoluções 3×3 com padding 1, cada qual seguida de `GroupNorm(4, canais)` e ReLU. Encoder: C→16→32→64→128, com max-pool 2 após os três primeiros blocos. Para contexto 488×488, as escalas são 488,244,122,61. Decoder: interpolação bilinear ao tamanho do skip, `align_corners=False`; convolução 3×3 reduz canais; concatenação com skip; bloco de duas convoluções. Escalas 61→122→244→488, canais de saída 64,32,16. Cabeça `Conv2d(16,1,1)` retorna logits. Não existe sigmoid na cabeça. Esses tamanhos descrevem o código e registros congelados; não foram obtidos por novo forward.

B2 combina frames como canais de convoluções 2D; inclui futuro t+1/t+2 e portanto é retrospectiva. Isso não fornece, sozinho, identidade persistente nem transporte. Não há recorrência ou camada 3D nessa implementação.

O limiar nominal e didático é `z>=0` (equivale a sigmoid≥0,5). O `raw` aplica esse limiar e validade. `selected` retém o componente conexo de 8 vizinhos que contém o prompt positivo; se o prompt não cai em pixel previsto, o resultado é vazio. No código didático, a seleção de componente ocorre antes da interseção final com validade. O SAM por imagem usa `logit>0`, outro detalhe a preservar. O helper antigo `shared.selected` contém `z>0`; ele não substitui o limiar dos runners nominais, F/C/S ou didático efetivamente apresentados. O acompanhamento por sobreposição de componentes em código histórico é outra operação e não demonstra identidade física.

## Fórmula real da perda

Fonte primária `core.py:29–37`; a fonte selada F/C/S tem as mesmas ASTs para `Block`, `Model` e `balanced_loss` (conferido, sem import).

Para uma unidade u, K={p:y_p≥0}, Kc={p:y_p=c}, C={c∈{0,1}:|Kc|>0}, s=sigmoid(z), ε=10⁻⁶:

```text
B_u = (1/|C|) Σ[c∈C] (1/|Kc|) Σ[p∈Kc] BCEWithLogits(z_p,y_p)
BCEWithLogits(z,y) = max(z,0) − z*y + log(1+exp(−|z|))
softDice_u = (2 Σ[p∈K] s_p*y_p + ε)/(Σ[p∈K] s_p + Σ[p∈K] y_p + ε)
L_u = B_u + 1 − softDice_u
```

Cada BCE usa `reduction='mean'` implícita, dentro da classe. A média seguinte usa somente classes presentes. Se houver só positivos, sua BCE tem peso integral, sem dividir por dois. Se houver só negativos, o Dice fica `ε/(Σs+ε)`. Sem conhecidos a função recusa com `ValueError`. O preparador já converte inválido para −1. O loss não recebe validade separada; unknown nunca entra nas seleções booleanas. Não há ponderação pelo número total de pixels, `pos_weight`, termo de borda ou clipping de sigmoid na expressão. A regularização desacoplada do AdamW não é um termo L2 adicionado a esta fórmula.

`nominal.py:22–28` dá peso `1/(n_grupos*n_identidades_no_grupo*n_unidades_da_identidade)` a cada unidade. O motor acumula os backwards ponderados antes de um único passo. TRAIN nominal tem oito pesos 0,1 e um 0,2; VAL tem dois pesos 1/3 e dois 1/6. Isso é média entre grupos, identidades e unidades, não média global entre pixels. A função `grouped_loss` descreve essa hierarquia; o motor usa diretamente `sample_weights`.

No F/C/S, a mesma perda por unidade tem outro objetivo por atualização: nove unidades-base pesam oito vezes 0,05 e uma vez 0,1 (metade do objetivo), e quatro apresentações adicionais pesam 0,125 cada (outra metade). Em C essas quatro são repetições da base; em S são referências de intervenção. São 13 forwards/backwards ponderados para um passo por braço, 20 passos por braço. O braço F permanece congelado. Não misturar esses contadores com o ajuste didático.

O ajuste didático usa somente P01/65 como exemplo de treino e para a inspeção antes/depois. Congela `enc.*`: 294.480 elementos preservados; decoder/up/head: 242.721 treináveis. O histórico registra dez atualizações. `loss_before_update` é calculada antes do respectivo `opt.step`; `loss_after_update10` é uma nova perda calculada sobre logits congelados depois do último passo. Não são o mesmo instante nem validação independente.

O exemplo sintético em `EVIDENCIAS_MODELO_PERDA.json` usa rótulos [1,0,−1] e probabilidades fixas [0,8;0,2;0,999]. BCE positiva e negativa são 0,2231435513, Dice suave ≈0,8000001 e perda ≈0,4231434513. A terceira probabilidade é omitida. O exemplo foi calculado com matemática escalar, sem rede ou gradiente. Perda não é acurácia; Dice suave nessa perda usa suporte dirigido e probabilidades, enquanto Dice de avaliação usa conjuntos previstos e referência elegível.

## O que os checkpoints históricos guardam

- `best.pt` nominal: state_dict de pesos, com metadados de proveniência `SELECTED_BEST`, fingerprint e digest semântico. Selecionado pela perda VAL agrupada. O adaptador em `segmentation.py:102–130` acrescenta metadados e vínculo ao melhor, sem trocar o motor de treino.
- `last.pt` nominal: pesos, otimizador, estado/cursor/curva/contadores, fingerprint, RNG torch/NumPy/Python e hash do melhor selecionado. O carregamento histórico de retomada usa `weights_only=False` em `nominal.py:132`; esse trecho é mostrado como fato histórico e não foi executado nesta missão. O script novo exige a carga restrita.
- Final F/C/S: pesos, otimizador, atualização 20, regra final fixa, digest inicial/final, pins e RNG; estado NumPy/Python salvo como repr. A presença de campos não estabelece retomada completa sem código correspondente.
- Ajuste didático: pesos, otimizador, número do passo, regra `FIXED_UPDATE_10_ONLY`, hash do pai e RNG torch. Configuração e seed estão no JSON externo fixado; não há RNG NumPy/Python nem configuração integral dentro do `torch.save` didático. Não alegar salvaguarda de tudo em um único arquivo.
- Cópia derivada desta entrega: somente pesos e metadados do state_dict original; não inventa otimizador ou etapa de treinamento. Não houve treinamento retomável novo.

As afirmações sobre campos históricos vêm dos trechos literais de salvamento. Os checkpoints de retomada e didáticos não foram desserializados nesta tarefa. O checkpoint de origem original também não foi desserializado: a única fonte carregada é a cópia B1_historica cuja igualdade de hash foi verificada.

## Arquivos de auditoria

`EVIDENCIAS_MODELO_PERDA.json` contém 25 trechos literais, linhas, hashes de 11 fontes diretamente inspecionadas, cadeia do checkpoint, comparação AST, parâmetros do recibo didático e exemplo numérico sintético. `extrair_evidencias.py` reproduz essa extração com biblioteca padrão; depende dos caminhos históricos no repositório e serve à auditoria, não à execução portátil padrão. `core_historico.py` é cópia literal preservada para a verificação opcional. A infraestrutura histórica completa não é necessária para reapresentar os trechos e o recibo.
