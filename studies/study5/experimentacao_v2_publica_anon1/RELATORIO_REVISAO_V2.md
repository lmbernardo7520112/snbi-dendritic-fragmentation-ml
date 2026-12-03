# Revisão didática e técnica — v2

Entrega aditiva da versão oficial:52 células,30 de código,20 figuras incorporadas. Notebook e ZIP v1, pesos, dados, referências, decisões e conclusões permanecem preservados. O ZIPv1 estava em Downloads e foi autenticado pelo hash oficial e todos187 membros do manifesto; não foi presumido oficial pelo nome ou local, nem recriado.

## Mudanças e localização

- Receitas: célula 19, ID R-tabelas.9 fichas/264 campos com proveniência individual; nominais, F/C/S e didático separados. Betas/eps nominais não explicitados permanecem não localizados, com busca documentada. Há tabelas estreitas, JSON e CSV detalhados.
- Perda: célula 21, E-exemplo. Função histórica literal, fórmula e implementação canônica NumPy. BCE positiva, negativa, média, Dice suave,1−Dice e total separados. Exemplo explicitamente sintético: BCE0,2231435513; Dice0,8000001000; total0,4231434513, com unknown/inválido excluídos. A perda total não aparece sob cabeçalho de BCE.
- Métricas: células 26,28,29, G-nominal/G-contagemvisual/G-substituicoes. Máscara/ref/validade→TP/FP/FN/TN→fórmula→substituição→resultado→interpretação. B1:2745/3094/2012/32185; B2:2678/1335/2079/33944. IoU_B1=2745/(2745+3094+2012)=0,3496369889. A formatação de tabelas é arredondada; JSON conserva precisão. Macro segue ocasiões→identidades→grupos.40036/917440≈4,36% são ocorrências conhecidas/válidas, não pixels únicos ou ensaios.
- Interpretação junto às20 figuras: observação, comparação, conclusão e limite. B2 reduz FP e melhora Dice/IoU sem aumentar recall micro; curvas são compatíveis com sobreajuste sem causa exclusiva; unknown não vira FP comprovado.
- Resultados desfavoráveis preservados: B1/S5674/5674 e B2/S5641/5674 positivos, mas ambos 65/65 negativos; F/C0/65. O critério completo falha nos dois braços; a proteção negativa falha tanto em raw quanto em selected. Didático669/1180→1134/1180, negativos0/65→1/65, unknown7771→147573, mesmo exemplo ajustado. Perdas inicial/final recalculadas:0,9444090609→0,6963581250; final acima da perda registrada imediatamente antes do último passo 0,6671679020.
- Tempos: rótulos textuais e contadores separados para ciência histórica, preparação v2, kernel atual e I/O opcional. Recibos antigos não foram reapresentados como novas execuções.
- I/O: células 38/39. Pacote separado com exatamente um checkpoint, manifesto/origem/hash/instruções. Carga weights_only=True emCPU, strictload, salvamento, recarga, igualdade64 tensores/537201 elementos. Não demonstra equivalência de saídas.
- Currículo: célula 50 e matriz externa distinguem treino histórico real, validação retrospectiva, reserva exposta, próprio exemplo ajustado e teste independente não estabelecido. Texto fornecido não exige expressamente treino novo ou aquisição externa. Sem nota ou atendimento integral automático.

## Validações efetivamente realizadas

Notebook padrão executado em kernel Jupyter novo; pacote extraído em outra pasta e novo kernel também executado. Segundo pacote extraído recebeu apenas o ZIP opcional e executou o modo explicitamente ativado. Ambos:30 células,20 figuras, zero erros.31 testes passaram na origem e em cada modo portátil.162 artefatos congelados conferidos;20 figuras incorporadas correspondem aos PNGs e têm interpretação imediatamente depois. Dez produtos de recontagem/aritmética foram idênticos nos três replays locais.

Modo padrão:zero cargas de checkpoints. Modo opcional:duas cargas seguras documentadas e zero forward/backward/step. A preparação v2 teve sua própria verificação primária de duas cargas/uma cópia, registrada separadamente; são duas verificações delimitadas, não um novo treino. O recibo opcional real foi preservado byte a byte. Extração do ZIP por processo stdlib foi testada com a guarda ativa no kernel principal.

Chrome local isolado inspecionou tabelas a1000px de largura, sem overflow horizontal. Fórmulas/fontes canônicas e a nova figura de contagens foram revistas visualmente. Revisão adversarial encontrou e fechou: generalização indevida de recuperação perfeita paraB2/S, ausência de recálculo da perda inicial e regex que quebrava vírgulas decimais. Os dados científicos não foram ajustados para forçar números.

Ambiente:venv novo lendo distribuições existentes somente para leitura; kernel Jupyter novo, não instalação limpa. **Validado localmente; Colab remoto não verificado.** Nenhuma promessa de equivalência bit a bit entre plataformas. Git continua não operacional; nenhum repositório reconstruído, branch ou commit simulado.

## Preservação e limitações

195 arquivos preservados da v1, incluindo notebook/ZIP/pesos, mantêm hashes. Fonte humana SHA4740ece1… permanece byte a byte, scientific_measurements=null; referência V2 tem 1297 positivos; unknown e validade separados. T67, T68/T69, R_B, resultadoC e intervalos publicados não foram reabertos ou reescritos. Zero treinamento, inferência, novos fluxos, ECC, anotação, CVAT, promoção ou transporte nesta missão.

Avaliação interna não é teste independente e métricas condicionais não avaliam a imagem inteira. A ausência de transporte demonstrado não invalida a experimentação em segmentação. O atendimento curricular depende do alcance admitido para as avaliações internas, sem exigir treino novo por convenção. Direção relativa permanece não resolvida; inclusão de zero não prova imobilidade. DEPENDENCIA_EXPERIMENTAL_EXPLICITA conserva dependências concretas de pertencimento, identidade, ligação/separação, resolução/referência, fronteira/censura e escala/cadência, sem solicitar nova campanha.
