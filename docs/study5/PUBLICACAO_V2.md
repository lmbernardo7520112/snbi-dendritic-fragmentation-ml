# Publicação da derivação V2 pública anon1

O autor aprovou a integração e publicação do Study5 e, após o bloqueio do envio original pela revisão automática de aprovação, escolheu: “preparar uma derivação anonimizada, preservando os originais”. Esta publicação contém somente a derivação. O commit bloqueado continua apenas local e não é ancestral da nova branch.

A branch `docs/study5-v2-publica-anon1` deriva da main `5a158443fe00ace9b20f403f61f4a1aad21b285a`. O repositório é `lmbernardo7520112/snbi-dendritic-fragmentation-ml`; a [versão pública identificada](https://github.com/lmbernardo7520112/snbi-dendritic-fragmentation-ml/releases/tag/study5-214-v2-publica-anon1-20261202) distribui somente os assets derivados. Merge não é automático nem autorizado nesta operação.

## Transformação editorial

Dezessete registros da origem continham caminhos locais identificadores. Eles foram substituídos por tokens opacos e estáveis, preservando distinções entre referências. O mapa de reversão e a chave de geração permanecem privados, fora do Git e dos assets. A transformação não remove autoria científica; ela anonimiza os caminhos locais.

As dependências de integridade foram atualizadas em campos e manifestos públicos próprios. Hashes históricos continuam identificando os originais; `original_sha256` e `public_sha256` distinguem cópias quando necessário. O [manifesto de derivação](../../studies/study5/experimentacao_v2_publica_anon1/MANIFESTO_DERIVACAO_PUBLICA.json) registra os arquivos alterados e a preservação dos demais. O [manifesto da origem](../../studies/study5/experimentacao_v2_publica_anon1/MANIFESTO_ORIGEM_V2.json) continua byte a byte igual ao original, sem expor caminhos absolutos.

Não se apresentam os textos anonimizados como byte-idênticos à origem. Vinte e seis arquivos originais tiveram alterações editoriais/de integridade, incluindo os dois arquivos de manifesto; três documentos foram acrescentados. Os 60 PNGs/NPZs, respostas humanas e resultados em `resultados/reapresentacao/` permanecem byte a byte iguais. Todas as saídas, contadores de execução e 20 figuras incorporadas do notebook foram mantidos. Mudaram somente o aviso na primeira célula, a identidade do pacote/edição e o hash de manifesto na célula `preparar`, além dos metadados editoriais.

Os originais, inclusive notebook e ZIP, permanecem locais e inalterados. O ZIP da origem tem SHA-256 `0d96ca4b59200aea725e5fb3e7f1c26ae1b334af3345068550fe703bb1114fb4`. O ZIP público anon1 tem SHA-256 `32faf45bcb2a30714df8f1308ed3d3fe33a1bbc5be672bd187584f611d42c2f9`. Não são arquivos intercambiáveis.

## Distribuição e conferência

O Git recebe 196 arquivos textuais da derivação sob `studies/study5/experimentacao_v2_publica_anon1/`, mais documentação, manifesto e verificadores de publicação. Notebook e binários permanecem fora do índice, respeitando a guarda histórica. O pacote completo contém 257 membros regulares; o notebook também é distribuído individualmente, com nome público próprio. São os mesmos bytes derivados no asset avulso e no membro interno.

Os assets da versão são notebook público, ZIP público, manifesto público e seu hash, manifesto de derivação, instruções públicas e `SHA256SUMS_PUBLICACAO.txt`. Pesos opcionais, ambientes, perfis, caches, mapa reverso e originais privados não são publicados. Esta é uma integração delimitada, não um backup integral do Study5.

Verificação em checkout Linux/POSIX:

```bash
python3 -B studies/study5/verificar_publicacao.py
python3 -B -m unittest discover -s studies/study5/tests -v
python3 -B studies/study5/verificar_publicacao.py --package /caminho/Study5_214_Pacote_Portatil_v2_publica_anon1.zip
```

O verificador exige o conjunto exato de blobs e hashes públicos, sem seguir symlinks. Confere a cópia de trabalho e o pacote, inclusive a ausência de caminhos pessoais nos textos JSON, notebook, logs e fontes. A verificação estática pública apenas imprime seu relatório e não reescreve recibos históricos. A seleção do pacote confere o ID público, preservando pastas originais coexistentes. O SHA-256 fixado protege a identidade do contêiner completo. Não extrai o ZIP nem executa seu conteúdo.

A verificação estática da edição completa continua em `verificar_entrega_v2.py --mode standard`. `--verify-originals` é recusado explicitamente na derivação, pois tokens não são caminhos físicos e os originais privados não estão distribuídos. Os 31 testes seguros da edição permanecem disponíveis. A demonstração opcional de checkpoints não foi executada nem validada novamente.

## Preservação e interpretação

Guarda de dados, README, autoridades, escopos, checksums, código e workflows históricos do repositório permanecem intactos. O novo workflow verifica somente a custódia da publicação com biblioteca padrão e dados sintéticos.

A fonte humana mantém SHA-256 `4740ece1b2da43664b5d862cf524de443fe098747b9e167ac337b46517be3e36` e `scientific_measurements=null`. A referência V2 mantém 1.297 positivos, com unknown e validade separados. T67 segue encerrado; T68/T69 e R_B não são reabertos. Resultado C e intervalos publicados permanecem preservados. Reconhecimento, localização, diferença aparente e interpretação física continuam distintos.

Não houve treinamento, inferência, novo fluxo, ECC, transporte ou escrita no CVAT. Não se estabeleceu teste independente, nova correspondência material, desprendimento ou transporte. Colab remoto permanece não validado. Os recibos e resultados históricos não são novas execuções desta publicação.
