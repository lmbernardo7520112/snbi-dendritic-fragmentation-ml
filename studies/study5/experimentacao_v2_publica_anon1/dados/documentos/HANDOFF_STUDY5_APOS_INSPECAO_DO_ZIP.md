# Study5 — handoff após inspeção do ZIP e rota de fechamento

**Data:** 21/10/2026, America/Fortaleza.  
**Objeto inspecionado:** Study5_Referencia_Para_Adjudicacao.zip.  
**Estatuto das observações visuais:** análise assistida por IA, com exposição anterior aos resultados do estudo; não é adjudicação humana independente.  
**Conclusão:** a infraestrutura científica anterior pode ser reutilizada, mas o pacote de anotação tem duas incompatibilidades de integração reproduzidas. Depois de corrigi-las, o trabalho restante é receber/adjudicar referências delimitadas, avaliar sua elegibilidade e produzir medidas ou limites no suporte correto. O objetivo quantitativo completo ainda não está demonstrado.

Este documento é um novo marco de continuidade posterior à inspeção dos arquivos reais. Complementa os handoffs e relatórios anteriores. Não reclassifica os resultados de treinamento como novos resultados nem substitui o histórico por uma narrativa de conclusão integral.

## 1. O que agora está verificado

O arquivo recebido tem exatamente **114.005.703 bytes** e SHA-256:

`f57bc51d2df485c2a6dd387b30839c0870a5ee5447b63277b45360db092ad45a`

A identidade coincide com a informada pelo executor. O ZIP passou no CRC, seus caminhos foram verificados antes da extração e os **365 membros listados no manifesto** conferem em tamanho e SHA-256. O próprio MANIFESTO.json é o 366º membro; seu hash é registrado externamente para evitar autorreferência.

| Conteúdo real | Verificação nesta inspeção |
|---|---|
| 117 PNGs nativos | 36 de ESM1, 1278×1018; 81 de ESM4, 1278×1012; metadados e hashes consistentes |
| 236 PNGs de contexto | Todos com 488×488; pixels das regiões válidas iguais aos respectivos crops nativos, em 236/236 comparações |
| 12 arquivos de interface/documentação, além do manifesto | Hashes e tamanhos conferidos |
| Catálogos JSON e JavaScript | Estruturalmente iguais |
| Produção de referência dentro do pacote | Nenhuma resposta de produção preenchida; o pacote conserva pedidos com resposta/geometria nulas |

As faixas de padding fora dos limites dos nativos não foram consideradas imagem observável. Os 117 nativos correspondem a 36 frames de C01 + 46 de P01 + 36 de G01 − 1 frame ESM4/65 compartilhado.

A inspeção de código e os testes específicos descritos abaixo são novos. Não foram reexecutados os 33 testes do relatório de construção, os 48 testes da campanha temporal ou o treinamento. A interface completa não foi percorrida em um navegador nesta auditoria: as incompatibilidades foram reproduzidas no núcleo JavaScript e no receptor Python.

## 2. Dois bloqueadores concretos e um ajuste de continuidade

A integridade dos arquivos está correta. Isso não garante compatibilidade entre o JSON produzido pela interface e o JSON aceito pelo receptor.

### 2.1 Identificador de resposta incompatível — bloqueio alto

`app.js`, linhas 5 e 13, cria `response_id` com `uid('resposta')`, isto é, um identificador como `resposta_<UUIDsemhífens>`. `ui_core.js` aceita esse texto. `receive.py`, linhas 282–286, exige que `uuid.UUID(response_id)` consiga interpretá-lo.

A mesma resposta controlada foi aceita pelo JavaScript e recusada pelo Python:

`ValueError: response_id must be a UUID`

**Consequência:** o caminho normal de criar uma resposta nova no formulário e recebê-la localmente está incompatível. O teste de aceitação da correção precisa usar uma exportação efetiva da interface, não apenas um JSON manual com UUID correto.

### 2.2 Seleção de ROI por uma chave inexistente — bloqueio alto

O catálogo armazena as regiões por identidade concreta, por exemplo:

- `cases.P01.rois.P01_VERTICAL_PORTION`;
- `cases.P01.rois.P01_LEFT_NEIGHBOR`.

Entretanto, `app.js`, linha 30, e `ui_core.js`, linhas 68 e 77, acessam `rois.identity`. Essa chave não existe. O catálogo usado pelo navegador é igual ao JSON; não há uma versão alternativa que resolva a inconsistência.

| Registro controlado | Receptor Python | Núcleo JavaScript |
|---|---|---|
| Movimento P01 65→66, pontos dentro da ROI correta | Aceito | TypeError ao acessar índice 0 de uma região indefinida |
| Pertencimento P01/65, célula dentro da ROI correta | Aceito | TypeError ao acessar índice 1 de uma região indefinida |

**Correção:** consultar a região pela identidade selecionada e verificar a troca de identidade em navegação, marcação e validação. O receptor Python já procura a chave concreta corretamente.

### 2.3 Reexportar uma contribuição alterada — ajuste médio

A interface mantém o mesmo `response_id` ao reabrir e baixar uma resposta modificada. O receptor preserva a imutabilidade dos bytes associados ao identificador e recusa conteúdo novo sob o mesmo ID. A recusa foi reproduzida mesmo quando o novo registro tinha outro `record_id`.

O contrato precisa separar reenvio idêntico, que deve continuar idempotente, de nova revisão do conteúdo, que precisa de novo identificador de resposta. Registros inalterados podem conservar seus IDs; correções precisam de novos IDs. A interface deve realizar isso sem edição manual do JSON.

### 2.4 O que já funciona no receptor

Foram executados **5 casos JavaScript, 19 validações Python diretas e 5 chamadas de recepção com catálogo e resposta sintéticos**, em destino isolado. Esses números não são a suíte de 33 testes relatada anteriormente.

Os casos executados confirmaram preservação de bytes, idempotência do reenvio, rejeição de bindings adulterados, separação entre catálogo sintético e produção, manutenção de `OTHER_DECLARED`, limitação aos quatro pares locais e recorte fracionário O1. Por exemplo, a célula `[491,1022,1023,1]` gera o retângulo conhecido `[1022,491,1022.8,492]` no domínio adequado.

Não há conversão automática de IA para `HUMAN_MANUAL`. A autoria é declarada, não autenticada pelo formulário. A proveniência completa deve ser lida na resposta bruta e no recibo, pois um registro isolado não carrega todo o cabeçalho de contribuição. Recepção bem-sucedida não é adjudicação científica.

O formato geométrico real é **ROW_RUNS_V1**, com linhas `[y,x0,x1,label]`, x1 exclusivo e desconhecidos explícitos/implícitos. O pacote não recebe polígonos arbitrários. Um `OBSERVED` vazio aceito pelo parser não se torna, por isso, uma referência geométrica elegível.

## 3. Cobertura visual realmente examinada

A cobertura é dos casos e regiões definidos, não um censo exaustivo de cada pixel de todas as aquisições. A numeração de uma imagem no inventário não substitui sua inspeção; as pranchas aqui utilizadas foram efetivamente exibidas.

| Caso | Frames examinados | Suporte principal e inspeção adicional |
|---|---|---|
| C01 | Todos os 36, 55–90 | Crop nativo [793,425,1278,1005], contendo as regiões válidas dos três contextos; nativo 65 completo; três contextos de cada frame 64–70; ampliações por repetição de pixels na transição e na região superior 71–78 |
| P01 vertical | Todos os 46, 65–110 | Contexto [683,236,1171,724]; quatro pares locais ampliados em [880,390,1000,530]; nativos 65 e 97 completos |
| P01 vizinho | Todos os 46, 65–110 | Contexto [633,149,1121,637] |
| G01 | Todos os 36, 30–65 | Região válida [436,0,924,454]; continuação inferior [350,400,760,925] em todos os 24 frames 42–65; nativos 41 e 65 completos |

A visualização preservou as intensidades dos pixels. Recortes e ampliações por vizinho mais próximo foram usados para comparação; não houve normalização de contraste, filtragem ou reconstrução aprendida. As marcas de domínio da figura auxiliar são apenas limites geométricos definidos no pedido, não máscaras de sólido.

## 4. Resultados da inspeção científica

### 4.1 C01: mudança aparente observável, origem material não estabelecida

A pergunta focal é se a ponta perto de (1067,740) em 65 corresponde ao traço tênue de 68–70. A sequência permite seguir uma mudança de configuração, mas não fornece uma feição material exclusiva que una esses estados.

| Intervalo | Observação sustentada pela inspeção IA |
|---|---|
| 64–66 | O ramo claro chega à ponta focal e mantém continuidade aparente com o tronco. Não se individualiza uma peça distal com marca exclusiva. |
| 66→67 | Um traço tênue alongado torna-se perceptível acima da ponta. Sua parte inferior se aproxima do ramo, em região de contraste baixo. |
| 67–68 | A junção ou contiguidade é ambígua. Em 68, não se resolve uma ponte luminosa nítida; isso não fixa uma desconexão material. |
| 69–70 | As projeções do traço e do ramo residual ficam mais claramente afastadas. O traço se aproxima/sobrepõe ao conjunto superior de ramos. |
| 71–90 | Persistem feições superiores compatíveis em aparência, já com sobreposição; o ramo residual e o vizinho à direita permanecem reconhecíveis. Não se distinguiu outro evento inequívoco nos contextos examinados. |

O ramo claro e sua ponta permanecem aproximadamente no mesmo lugar depois da mudança. Não há perda inequívoca de comprimento distal que identifique a estrutura posterior como uma peça removida dali. Bordas difusas, mudança de aspecto e sobreposição superior também impedem uma correspondência exclusiva.

**Proposta de registro:** mudança observável de configuração entre 66 e 70; junção ambígua em 67–68; projeções mais claramente afastadas em 69–70; identidade material não estabelecida. O candidato histórico (65,68] permanece histórico e indeterminado; esta leitura não o substitui automaticamente por um evento confirmado ou por uma “ruptura em 69”.

A observação discriminante que falta para a identidade está aproximadamente em **x=1040–1095, y=630–755, frames 65–68**: uma feição reconhecível que atravesse a transição e/ou uma junção resolvida. Um original da mesma sequência só acrescentaria informação se resolvesse isso. Aumentar a mesma imagem ou repetir a anotação de 68 não fornece a informação ausente. A adjudicação humana dos pixels disponíveis pode registrar uma leitura, inclusive indistinção; não deve ser forçada a produzir uma identidade positiva.

Não se demonstrou ruptura 3D, perda de massa, coalescência ou origem causal do traço. Esses enunciados excederiam o que a inspeção projetada estabelece.

### 4.2 P01: correspondência visual local é possível; referência metrológica ainda falta

A porção vertical é visualmente reencontrável nos pares **65→66, 73→74, 82→83 e 91→92**. O eixo estreito aproximadamente em x=925–950, y=410–525 mantém uma configuração reconhecível, enquanto bordas e ramos próximos variam. Essas coordenadas são indicação para navegação, não uma máscara, centroide ou correspondência subpixel.

A inspeção não estabeleceu um deslocamento corporal independente com precisão suficiente para avaliar os saldos de transporte. A extremidade de um ramo pode mudar por alteração de forma/aparência; um ponto muito claro ou escuro no campo não é automaticamente uma marca presa à porção. O pertencimento também é ambíguo em cruzamentos e extremos tênues. O que falta é uma marcação sustentada de feições correspondentes e de regiões conhecidas/desconhecidas, principalmente na faixa que pode cruzar a fronteira, com um modelo de movimento justificável.

Nos 46 frames, a porção vertical continua reconhecível no suporte inspecionado; não se distinguiu uma separação inequívoca que autorize reinterpretar as exclusões do controlador como eventos físicos. No vizinho esquerdo, o eixo dominante e seus ramos maiores também persistem, com alterações graduais e aproximações projetadas de ramos da direita. A região aproximada x=900–1040, y=330–570 merece cuidado com pertencimento; não foi transformada em geometria anotada.

Os quatro pares proporcionam uma avaliação **local**. Eles não observam os 28 pares intermediários restantes e não validam automaticamente a integração 65→97. Para o acumulado inteiro, será preciso suporte de referência ou limites de erro justificáveis em todo o percurso relevante. Uma interpolação sem evidência não resolve essa lacuna.

### 4.3 G01: o recorte e as recusas do modelo não definem eventos

O padrão observado é de alongamento aparente do eixo e desenvolvimento de ramificações, com persistência morfológica. Não foi identificada separação inequívoca do tronco nas regiões examinadas.

- Em **30–37**, o avanço da ponta e mudanças de contorno já são visíveis antes do segmento de aceitação 38–47 informado pelos modelos.
- Entre **41 e 42**, a ponta ultrapassa a borda inferior da ROI original. A inspeção da continuação inferior dos nativos mostra que ela permanece no campo. É censura pelo recorte, não desaparecimento.
- Em **48–51**, a arquitetura e a continuidade aparente permanecem, atravessando a lacuna de aceitação computacional.

Isso acrescenta ao censo observações que não dependem dos candidatos dos modelos. Não invalida automaticamente as razões internas de recusa nem transforma crescimento aparente em área física medida. Os frames não aceitos continuam fora das métricas que exigem uma trajetória válida, com motivo explícito.

### 4.4 O1: a variação do campo não pode ser atribuída apenas à porção vertical

Os nativos 65 e 97 mostram mudanças em vários ramos no domínio, inclusive na região inferior, enquanto a porção vertical ocupa apenas parte do campo. Essa inspeção qualitativa sustenta manter distintas a máscara de pertencimento P01 e a união de todo sólido.

Domínios de P01 vertical:

| Domínio | Retângulo em bordas de células nativas | Área do retângulo |
|---|---|---|
| ORIGINAL_CENTRAL | [683,236,1022.8,724] | 165.822,4 px² |
| DEV | [683,491,1022.8,724] | 79.173,4 px² |

As áreas dos retângulos são cálculos geométricos, não áreas de sólido. DEV está contido em ORIGINAL_CENTRAL. A figura `figuras/P01_dominios_65_97.png` ilustra os dois extremos e suas fronteiras sem segmentação.

O catálogo atual de O1 recebe esses dois domínios verticais. O pedido documental lista também domínios do vizinho, mas o receptor não cobre integralmente as faixas exclusivas desse vizinho. Isso é uma limitação de escopo a declarar, e não uma razão automática para ampliar o software. É legítimo avaliar primeiro O1 vertical; não é legítimo declarar O1 de ambos com suporte de apenas um.

A leitura atual não produziu geometria de união sólida, área de referência ou erro do proxy +4.464,2 px². Esses resultados dependem de uma contribuição geométrica adjudicada, com desconhecidos preservados.

### 4.5 Parte da calibração está nas próprias imagens

Os nativos de P01 mostram uma barra **500 µm** e os tempos abaixo, efetivamente vistos nesta inspeção:

| Par ou extremo | Tempos impressos |
|---|---|
| 65→66 | 42,48→43,66 s |
| 73→74 | 51,92→53,10 s |
| 82→83 | 62,54→63,72 s |
| 91→92 | 73,16→74,34 s |
| 97 | 80,24 s |

A diferença impressa 65→97 é **37,76 s**, e os quatro pares mostram diferenças de 1,18 s. Isso não foi derivado do FPS do contêiner. Não é necessário pedir genericamente “a escala e os tempos” sem antes verificar o que já existe.

A etapa seguinte deve confirmar frame↔tempo, comprimento da barra no raster e transformações da extração. Não foi calculada aqui uma calibração definitiva µm/pixel nem uma velocidade física. Deriva, estabilidade da escala e interpretação dos timestamps continuam aspectos da validação metrológica. A falta dessa validação não impede resultados honestos em pixels, px² e frames.

## 5. Estado quantitativo herdado: o que permanece e o que falta validar

O treinamento nominal já comparou B1 espacial e B2 temporal. As métricas históricas não foram recalculadas nesta inspeção. B2 utiliza vizinhança temporal retrospectiva, incluindo frames futuros; sua aplicação não deve ser descrita como causal ou em tempo real. ESM1/ESM4 são dados historicamente expostos, com uso no treinamento/seleção documentado. A comparação não demonstra generalização externa.

O relatório temporal congelado registra 398 inferências novas, 14 reaproveitadas, 768 ajustes ECC, 48 testes aprovados e replay sem divergências, sem novo treinamento. O presente ZIP é de referência, não contém todos os insumos da campanha; esses resultados continuam ancorados no relatório anterior.

Para P01 vertical/DEV, nos 32 pares de 65→97:

| Grandeza condicional, px² | B1 | B2 |
|---|---:|---:|
| Entrada | 183,823669 | 48,665183 |
| Saída | 81,975143 | 76,607509 |
| Saldo | +101,848526 | −27,942326 |
| Variação do proxy de ocupação | 4.464,2 | 4.464,2 |

A diferença de sinal não é resolvida pela inspeção qualitativa dos originais. Os cenários de movimento anteriores também alteravam o sinal. Os erros físicos sem referência e as métricas de eventos sem censo adjudicado devem continuar não estimáveis; nulo não significa zero erro.

## 6. O que falta para alcançar o objetivo original

### 6.1 Uma referência observacional elegível, com origem verdadeira

O pacote fornece imagens e um mecanismo de resposta; a análise atual fornece propostas de leitura. O objetivo metrológico exige decidir quais dessas observações serão referência, por quem e por qual método. Uma leitura por IA historicamente exposta não pode ser apresentada como anotação humana independente. A contribuição real deve trazer cobertura, autoria, assistência, exposição, desconhecidos e vínculos com os arquivos. Uma adjudicação pode concluir “não distinguível”.

### 6.2 Movimento e pertencimento suficientes para a afirmação de transporte

Identidade de aparência, deslocamento de um ponto, movimento do corpo e transporte de área são afirmações diferentes. Para transporte, falta associar a região à porção correta, definir o movimento admissível e sustentar o pertencimento na faixa de cruzamento da fronteira. Um único ponto não testa uma transformação corporal; o número/configuração de feições precisa corresponder ao modelo de movimento e à incerteza admitida.

A avaliação local deve continuar local. Se a afirmação final envolver os 32 pares, a referência e os limites precisam cobrir o percurso relevante; quatro verificações isoladas não oferecem uma referência independente para os outros 28.

### 6.3 União sólida nos mesmos extremos e no mesmo domínio

Defina A_t(D) como a área da união de todos os sólidos projetados dentro do domínio fixo D. O1 deve fornecer pertencimento positivo, negativo e desconhecido para essa união, não apenas para P01. Geometrias sobrepostas não podem ser somadas como se fossem áreas disjuntas.

Se A_t^- é a área conhecida como sólida e A_t^+ inclui também toda a região desconhecida, então uma faixa conservadora para a variação é:

`ΔA(D) ∈ [A_97^- − A_65^+, A_97^+ − A_65^-]`.

Essa expressão é uma regra de propagação do desconhecido, não um resultado medido. Ela evita subtrair áreas observadas em suportes diferentes como se a variação fosse integralmente conhecida. Se a faixa for larga demais para a decisão, a pendência é reduzir o desconhecido relevante ou limitar a afirmação, sem preencher os pixels com a própria previsão sob avaliação.

### 6.4 Incerteza e tolerância ligadas à pergunta científica

É preciso quantificar ou limitar a sensibilidade a localização, pertencimento, escolha de movimento e dependência temporal. A incerteza do saldo precisa permitir a conclusão que se pretende, por exemplo decidir seu sinal ou sua magnitude com utilidade. A tolerância numérica ainda não foi aprovada no histórico. Ela deve ser proposta com base no uso, mantendo explícita a decisão pendente; não escolhida para fazer o resultado passar.

A falta de aprovação do limiar não impede calcular medidas, limites e curvas de sensibilidade. Impede declarar uma aceitação que não aconteceu.

### 6.5 Uma regra explícita para relacionar transporte parcial à ocupação total

Mesmo com referência para ambas as grandezas, o resíduo `ΔA_união − Φ_P01` não é automaticamente crescimento ou refusão. Inclui outras porções, mudanças de forma/aparência, sobreposições de projeção, suporte desconhecido e erro. A área de uma porção também não é necessariamente uma parcela aditiva da união: duas porções podem ocupar a mesma posição na projeção.

Portanto, a interpretação final deve distinguir comparação quantitativa, atribuição à porção acompanhada e identificação de mecanismo físico. O alcance 2D pode ser demonstrado; causalidade material 3D exige evidência adicional apropriada e não é produzida por um prompt.

## 7. Rota finita para a próxima execução

| Etapa | Trabalho concreto | Condição para concluir |
|---|---|---|
| Correção técnica | Unificar UUID, selecionar ROI por identidade e permitir revisão imutável da resposta | Exportação efetiva da interface recebida corretamente; idempotência e alteração verificadas; referências sintéticas isoladas |
| Consolidação | Guardar propostas IA com origem/exposição e apresentar uma contribuição consolidada de C01/G01/P01/O1 | Retorno real literal quando houver; indistinções preservadas; nenhum retorno fabricado |
| Elegibilidade | Mapear referência, cobertura, identidade, movimento, domínio e desconhecido por item | Cada métrica tem insumo suficiente ou motivo específico de não estimação |
| Avaliação | Reutilizar previsões congeladas e calcular resultados/limites apenas no suporte elegível | Métricas reproduzíveis, incertezas e alcance local/global distinguidos |
| Decisão final | Confrontar todos os requisitos originais com evidência e critérios | Resultado demonstrado, parcial ou não identificável, sem confundir encerramento operacional com sucesso científico integral |

A preparação técnica não depende de inventar nova referência. O executor deve concluir as correções, organizar os registros e fazer todos os cálculos autorizados possíveis antes de solicitar a decisão humana restante. Se houver pendência, ela deve ser uma contribuição concreta que o usuário consiga revisar de uma vez, com as imagens e os itens já preparados.

Uma nova campanha de inferência ou treinamento não é o passo prioritário demonstrado por esta inspeção. Só um defeito científico concreto nos resultados congelados ou evidência nova com finalidade definida justificaria reabrir essas fases.

## 8. Como usar os entregáveis

**PROMPT_STUDY5_REFERENCIA_E_FECHAMENTO_FINAL.txt** é o texto completo para o executor com acesso ao projeto local. Ele contém o contexto mínimo, as correções reproduzidas, a contribuição observacional pendente, o contrato de avaliação, a calibração já visível e a regra de parada.

**PROPOSTA_OBSERVACIONAL_IA.json**, dentro do conjunto de evidências, preserva um resumo estruturado desta inspeção. Usa esquema próprio de proposta e não é uma resposta de produção para o receptor. Não fornece geometria quantitativa nem aprovação humana.

**STUDY5_ANALISE_E_PROMPT_FINAL.zip** reúne este handoff, o prompt, a proposta, as verificações de integridade/contrato e figuras de apoio. O ZIP original de 114 MB não foi duplicado. As figuras são instrumentos de leitura; os PNGs do pacote original continuam sendo a fonte para anotação quantitativa.

## 9. Fontes e rastreabilidade

[S1] Study5_Referencia_Para_Adjudicacao.zip recebido nesta conversa, com a identidade criptográfica acima. Fontes internas efetivamente lidas: CATALOGO.json, MANIFESTO.json, PACOTE_REFERENCIA.json, PEDIDO_UNICO.md, LEIA_ME.txt, FORMATO_RESPOSTA.md, index.html, app.js, ui_core.js e receive.py, além dos PNGs descritos na cobertura.

[S2] Report temporal compartilhado como Markdown colado(20261021-014200).md e PEDIDO_UNICO transcrito pelo usuário. Fonte dos números da campanha e dos saldos B1/B2; não reexecutados nesta inspeção.

[S3] Report de construção compartilhado como Texto colado(20261021-030854).txt. Fonte do tamanho/hash esperado, das declarações de empacotamento e dos 33 testes relatados. A inspeção atual confirma a integridade e acrescenta as incompatibilidades de integração reproduzidas.

[S4] História recuperada nos handoffs anteriores e relatório de treinamento nominal B1/B2. Usada apenas para preservar o estado e as limitações de exposição; a análise atual não reivindica nova auditoria desses checkpoints.

Evidências novas no conjunto: evidencias/INTEGRIDADE_ZIP.json; evidencias/CONTEXTOS_PIXELS.json; evidencias/AUDITORIA_CONTRATOS.json; evidencias/COBERTURA_VISUAL.json. Os testes de software contidos na auditoria são fixtures declaradas, não observações científicas. Nenhuma contribuição humana nova foi recebida ou atribuída ao usuário nesta execução.
