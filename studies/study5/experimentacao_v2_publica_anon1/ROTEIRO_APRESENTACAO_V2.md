# Roteiro principal — 40 minutos

| Bloco | Tempo | Apoio e interpretação |
|---|---:|---|
| A | 3 min | Pergunta e panorama C01/P01/G01; tarefas distintas. |
| B | 3 min | Canais iguais, inteiros com sinal, geometria/validade/censura. |
| C | 3 min | Referência 607+690=1297; unknown e negativos não se confundem. |
| D | 3 min | Entradas e arquitetura reais; raw/selected; protocolos SAM diferentes. |
| Receitas | 2 min | Nominais e F/C/S/didático separados; fonte por parâmetro. |
| E | 4 min | Logits/sigmoid; seis termos de perda; pesos entre pixels e exemplos. |
| F | 3 min | Treino/seleção/avaliação e curvas reais; sobreajuste compatível. |
| G | 5 min | TP/FP/FN/TN, agregação, falha F/C/S por braço e produto, didático. |
| H | 5 min | Fórmulas/substituições; precisão/acurácia secundárias; V1/V2 posterior. |
| I | 2 min | Recibo atual de I/O; diferença entre igualdade de pesos e saídas. |
| J | 5 min | História humana, controles versus fluxo real, limites aparentes. |
| K | 2 min | Matriz curricular e dependências físicas explícitas. |

A cada figura, ler o parágrafo de interpretação: observação, comparação válida, conclusão e limitação. Não depender só da fala ou da cor. Não gastar o percurso principal lendo hashes; as fichas de receitas e os apêndices conservam as fontes.

Síntese de 10 min: pergunta/casos1; referências/canais2; receita/perda/métricas2; F/C/S e didático2; intervalos/limites2; conclusão1.

Notas: B2 nominal melhora Dice/IoU principalmente ao reduzir inclusões negativas, mas não aumenta a recuperação positiva micro. S não é promovido:65/65 negativos incluídos nos dois braços; B1/S5674/5674 e B2/S5641/5674 positivos. No didático, perda final menor que inicial não impede o aumento no último passo, e o próprio exemplo foi ajustado. Mesma previsão versus referência posterior não melhora rede. EPE artificial não é erro real. Zero incluído não prova imobilidade. A rubrica não exige expressamente novo treino ou aquisição externa; avaliação interna continua limitada.
