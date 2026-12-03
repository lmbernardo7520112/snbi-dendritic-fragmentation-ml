# Auditoria temporal para o notebook 2.1.4

Foram inspecionados os documentos e arrays preservados e reproduzidas apenas operações não neurais. O script `auditar_temporal.py` e `AUDITORIA_TEMPORAL.json` documentam recontagens e identificação das fontes. Nenhuma revisão humana foi reaberta. Nenhum campo, ECC, treinamento, inferência, segmentação ou transporte foi executado.

## Dados e denominadores

No manifesto de continuidade há nove instâncias por caso: sete C01/ESM1 (64–70), uma P01/ESM4 (65), uma G01/ESM4 (40). Nesse suporte específico também são nove imagens e nove hashes PNG distintos. Foram abertas e conferidas suas dimensões, tipo uint8, igualdade dos três canais e hashes. C01 tem 1278×1018; P01/G01, 1278×1012. Esses PNGs são derivados editoriais lossless, não intensidades brutas do detector.

O inventário M0 contém 311 linhas, 311 caminhos e 311 chaves aquisição/frame: 151 ESM1 e 160 ESM4. É uma recontagem do manifesto; os 311 PNGs não foram todos abertos nesta auditoria. O catálogo de fontes registra seis suplementos: ESM1/4 são radiografias; ESM2/5 são campo relativo de soluto; ESM3/6 são marcações cumulativas. Os totais históricos de vídeo 294 ESM1 e 395 ESM4 são apenas relatados pelo inventário, sem decodificação nesta preparação. Quantidade global de arquivos, recortes históricos ou apresentações ao treinamento não foi inferida; depende do escopo e do recibo de cada experimento. Frames e pixels correlacionados não equivalem a experimentos independentes.

## Referências, validade e escala

A comparação direta dos arrays confirma 607 positivos originais, 690 acrescentados e 1.297 na sucessora V2, sem remoções, interseção indevida ou mudanças de validade. O exterior permanece desconhecido; há zero negativos anotados nesse suporte C01, de modo que taxas que exijam negativos são não estimáveis. P01/65 tem seu próprio suporte: 1.180 positivos e 65 negativos, sem compartilhar denominadores com C01.

G01 não possui referência científica no array geométrico: apenas `valid` e `inside_native`. Contexto [436,−34,924,454), 488×488: 16.592 pixels fora do nativo, 221.552 na interseção, 976 editorialmente inválidos dentro dela e 220.576 válidos. O nativo tem 1.215.662 válidos e 77.674 inválidos. Reflexão dá contexto computacional sem transformar exterior em observação. A censura pelo topo e pelo recorte não fornece terminação física.

O teste raster documentado foi repetido nas nove imagens: segmento escuro x=[859,1216), y=918, comprimento 357 px. O registro histórico menciona 170 px e barra nominal 500 µm. Essa discrepância permanece: nenhum fator físico foi adotado; usar px, px² e pixels/intervalo. O teste de uma linha não é calibração metrológica.

## Campos e controles

Foram recontados todos os 24 campos científicos primários: 6 pares × 2 métodos × 2 sentidos. Seus arrays têm forma (380,340,2), eixos H,W,(dx,dy), origem nativa (900,520), contexto [900,520,1240,900) e análise [970,580,1190,880), 66.000 pixels. Recontagens de observabilidade, aceitação e p95 do módulo reproduzem os registros. Há ainda oito campos de sensibilidade e 12 baselines zero analíticos, contados separadamente. O arquivo científico `ZERO_METRICS.json` está vazio, mas os 12 NPZ de baseline existem e foram conferidos como zero: não confundir JSON vazio com ausência do baseline.

Os 24 EPE médios forward dos controles artificiais foram reproduzidos contra `synthetic_truth`, restritos a `known` e finitude. Exemplos: translação (2,−1), contraste64: TV-L1 0,0110026px e SEA-RAFT 0,0141763px; identidade: 0 e 0,0035961px; apenas intensidade: 0,3128592 e 0,0028302px. A falha de TV-L1 no controle de brilho apesar da alta cobertura mostra por que os gates não validam movimento físico. Crescimento e sobreposição excluem correspondência desconhecida; backward da sobreposição não tem verdade unívoca. Essas regras não autorizam EPE nas imagens científicas.

EPE real, acurácia física e cobertura do suporte decisivo permanecem null. O piloto vigente terminou tecnicamente com decisão C: evidência insuficiente na receita fixa. Consistência ida/volta e cobertura aproximada de 83% não demonstram acurácia material. A comparação de métodos e os campos quase nulos SEA não demonstram imobilidade.

## Decisões humanas e intervalos finais

A guia A foi explicitamente rejeitada; B foi aceita apenas como localização aproximada no frame65. Guia, máscara e limites de localização têm semânticas distintas. A confirmação não adjudicou todos os pixels da elipse nem propagou uma identidade a outros frames.

T67 está encerrada: região aproximada confirmada, terminação indeterminada. T68/T69 são reconhecimento humano assistido de terminação comparável, com mudança de forma e confusão registrada em69. R_B é uma mancha clara perto da raiz aparente B, comparável e com forma/extensão diferentes no69; a hipótese humana de crescimento não prova causa física. Nem rigidez nem imobilidade de B foram estabelecidas.

A autoridade final é `history[4].response`, ID `e3069d16-a26d-4355-8011-c459feb3260f`, no recebimento humano preservado do complemento intervalar. Limites são inclusivos de centros de pixels nativos, não caixas de recorte half-open. Para 69−68, aplicar [bmin−amax,bmax−amin] por componente; para relativo, ΔT−ΔR_B. A reprodução obtém:

|Feição|Δx (px/intervalo)|Δy (px/intervalo)|
|---|---:|---:|
|T|[−16,+17]|[−25,+10]|
|R_B|[−19,+18]|[−20,+21]|
|Relativa|[−34,+36]|[−46,+30]|

Não foram inventados centros, distribuições, correlações ou novas posições. A inclusão de zero não prova imobilidade; vetores não nulos admissíveis não provam movimento. A verificação aritmética não é observação independente. **Esta tentativa não resolve uma direção relativa na precisão disponível.** Transporte físico não foi demonstrado; encerrar esta tentativa não encerra o projeto.

## Fontes para apresentação

`PACOTE_MINIMO_TEMPORAL.json` lista caminhos relativos, tamanhos e hashes para nove PNGs, versões de referência, validade G01, dois campos científicos representativos, duas saídas de controle e verdade artificial, resposta humana final e figuras preservadas. Figuras recomendadas: `SUCESSORA_E_ACRESCIMOS.png`, diagnóstico espacial G01, `CONTRASTE_E_COBERTURA.png`, `ARMADILHAS_ARTIFICIAIS.png`, comparação65→66, comparação68→69 e intervalos relativos. São fontes para a apresentação; os bytes dos campos científicos completos não são necessários para apenas exibir figuras.

DEPENDENCIA_EXPERIMENTAL_EXPLICITA: pertencimento exige suporte adjudicado adequado; correspondência exige feição e limites defensáveis; movimento relativo exige referência cuja incerteza seja propagada; transporte exige fronteira, contorno, correspondência e censura; escala e tempo físicos exigem calibração reconciliada. Nenhuma dessas dependências é satisfeita por uma guia, por cobertura de fluxo ou por aritmética isolada.
