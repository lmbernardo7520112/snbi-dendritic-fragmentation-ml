# Revisão adversarial v2

Revisão estática e leitura de saídas existentes em 02/12/2026. Escopo: denominadores, agregações, exposição, receitas, perda, afirmações junto às figuras, separação das execuções e I/O opcional. Nenhum treino, inferência, fluxo, carga neural ou recálculo científico foi executado nesta revisão. Somente este relatório foi escrito. A execução integral, a extração portátil e a validação final do verificador ficam a cargo da validação principal.

## Achados importantes

1. **A interpretação da figura F/C/S atribui recuperação perfeita aos dois braços.** Em `dados/INTERPRETACOES_FIGURAS_V2.json:44`, “S recupera todos os positivos da reserva” contradiz `resultados/reapresentacao/FCS_POR_BRACO_PRODUTO_V2.json:83`: B2/S recupera **5.641/5.674**, tanto em raw quanto em selected; B1/S recupera **5.674/5.674**. A falha negativa de 65/65 e o critério completo reprovado estão corretos. Correção mínima: explicitar os dois numeradores no parágrafo e incorporar novamente a saída correspondente no notebook. Não alterar arrays, critérios ou resultados históricos.

2. **A perda inicial do ajuste didático não é recalculada dos logits preservados.** A célula estável `G-didatico-resultados`, gerada em `construir_notebook_v2.py:380`, recalcula somente `post_loss` (`:386`) e registra somente esse termo (`:394`). A inicial 0,944409 é lida do recibo histórico e mostrada na curva. A missão 7D pede recontagem dos valores, e `antes_logits`, labels e validade já estão disponíveis no mesmo artefato. Correção mínima: calcular também a perda inicial com a implementação canônica e validade explícita, reconciliar com `loss_before_each_update[0]`, registrar e mostrar as duas perdas. Os valores intermediários continuam identificados como históricos, pois não há logits intermediários no pacote.

## Achado editorial menor

3. **O ajuste de espaçamento divide números com vírgula decimal.** `revisao_didatica_v2.py:262` insere espaço após qualquer vírgula seguida por dígito; o notebook resultante contém “0, 5” em `G-fcs`, “45, 18%” e “0, 667168” em `G-didatico`. Correção mínima: preservar vírgulas entre dígitos e regenerar o notebook. É legibilidade numérica; não há alteração dos valores calculados.

## Contratos conferidos sem achado importante

- `apoio/dominio.py:34` exclui unknown/invalidade das quatro contagens e conserva previsão em unknown separada. As fórmulas de recuperação, inclusão negativa, Dice, IoU, precisão e acurácia usam os denominadores declarados. Ausência de negativos retorna não estimável.
- `apoio/dominio.py:66` preserva ocasião → identidade → grupo. O nominal apresentado conserva B1=2745/3094/2012/32185 e B2=2678/1335/2079/33944; 40.036/917.440 é explicitamente descrito como ocorrências, aproximadamente 4,36%, sem independência ou unicidade presumida.
- `apoio/dominio.py:75` reproduz BCE média entre classes presentes + 1−Dice suave; o exemplo sintético decompõe a perda total e exclui unknown/invalidade. O código literal histórico corresponde à fórmula.
- Foram confrontados **28 arquivos-fonte** de receitas com as cópias portáteis e seus SHA256, sem divergência. Os **264 campos** possuem proveniência; ausências conservam alcance de busca. A leitura de nominal.py, segmentation.py, core.py, numeric.py, contract.py, backend.py e do ajuste original sustenta acumulações, ponderações, seleção, parada e contadores separados. Betas/epsilon nominais não foram inventados.
- O F/C/S conserva tabelas por braço/produto, 65/65 negativos em S, 0/65 em F/C e falha do critério completo. O didático conserva expansão em unknown, uso do próprio exemplo e aumento da perda no último passo. C01 607→1297 é mudança de referência com as mesmas previsões.
- A matriz curricular interna distingue treino histórico real, avaliações expostas e ausência de teste independente, sem inventar obrigação de novo treino. Os recibos v1, preparação v2, replay atual e I/O opcional são separados.
- A opção de I/O permanece `False`, usa processo filho, CPU, `weights_only=True`, carga estrita, diretório novo e comparação tensorial, sem anunciar equivalência de saídas. A leitura estática não encontrou forward/backward/step nessa rotina.
- As figuras 11 e 18 foram inspecionadas visualmente. As interpretações individuais preservam controles artificiais versus dados reais, ROIs distintas, intervalos aceitos e ausência de transporte demonstrado.

Não foi encontrado achado crítico. Os dois achados importantes acima devem ser reconciliados antes da declaração final de prontidão.

## Fechamento após correções

Inspeção direcionada de código, notebook reconstruído e saídas incorporadas; sem repetir a auditoria ou executar ciência:

- **Achado 1 encerrado.** `revisao_didatica_v2.py:157` fornece numeradores reais à interpretação; `apoio/apresentacao.py:112` interpola os valores. A saída incorporada de `G-fcs-recontagem` informa separadamente **B1 5674/5674** e **B2 5641/5674**, conservando 65/65 negativos e falha do critério completo.
- **Achado 2 encerrado.** `G-didatico-resultados` calcula `before_loss` e `post_loss` com `loss_breakdown(logits, labels, valid)`, confere ambos ao recibo histórico e registra `initial_loss_numpy`. O resultado preservado mostra **0,9444090608599417 → 0,6963581249662323**. A interpretação incorporada distingue as duas perdas recalculadas da perda histórica imediatamente anterior ao último passo.
- **Achado 3 encerrado.** `revisao_didatica_v2.py:268` restringe o espaçamento à pontuação seguida por letra. O notebook reconstruído conserva **0,5**, **45,18%** e **0,667168**.

Os três achados desta revisão estão encerrados. A prontidão operacional final — execução padrão, modo opcional, portabilidade e verificador final — continua dependendo das verificações próprias da execução principal; este fechamento não substitui esses recibos.
