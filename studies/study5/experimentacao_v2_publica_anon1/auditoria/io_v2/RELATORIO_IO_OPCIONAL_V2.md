# I/O opcional de checkpoint — preparação da v2

Status desta operação delimitada: PASS. Trata-se da **PREPARAÇÃO DA V2**;
não representa a execução atual do notebook nem substitui seu teste opcional.

Foi preparada uma cópia idêntica de `B1_historica.pt`, originária da pasta de
pesos opcionais da entrega oficial `TRILHA3_214_EXPERIMENTACAO_STUDY5_20261202_103507`.
Origem histórica registrada: `SEGMENTATION_SCOPE_1/B1/best.pt`.
O SHA-256 da fonte e da cópia extraída é
`0859b6771f36977e16a60a9f5e63d7c23e702db4d51a187443824be2ac0b237b`.

O ZIP preparado está em `auditoria/io_v2/Study5_214_Pesos_Opcionais_v2.zip`.
SHA-256: `54bdafe714ee5f06d2ead01455a2e0f8e6cfea8a04fac8106365e99de4d6c7a4`.
Ele contém exatamente os três membros:

- `pesos_opcionais/B1_historica.pt` (único checkpoint);
- `pesos_opcionais/MANIFESTO_PESOS_OPCIONAIS_V2.json`;
- `pesos_opcionais/LEIA_ME_PESOS_OPCIONAIS_V2.md`.

Não há cópia derivada, ambiente, credenciais ou outros pesos dentro desse ZIP.
Seu manifesto tem esquema `study5.optional_weights.v2.1`; os campos `checkpoint`,
`source`, `architecture`, `procedure`, `instruction` e `package_policy` declaram
origem, hashes, argumentos e limites. A documentação é apresentada como contrato
de uso; a execução real do notebook deve receber recibos separados.

O pacote foi primeiro montado em pasta temporária, copiado para `pesos_opcionais`
da v2 e compactado com lista fechada de membros. O ZIP passou por CRC e foi
extraído em pasta nova `/tmp/study5_214_pesos_v2_extraido_008_a3f_`.
Os três hashes extraídos coincidiram com os arquivos empacotados. Os caminhos
temporários exatos, a lista de membros, os tamanhos, hashes e comando executado
estão preservados em `RECIBO_EXTRACAO_PREPARACAO.json`.

Foi reutilizado, sem edição, `auditoria/modelo_io/verificar_io_estrito.py`
(SHA-256 `04fa78d6b12f9a5d19d2cc7aa6839c0bb26a766cdea65d29b76b2de94ee83ff6`).
A arquitetura literal foi `auditoria/modelo_io/core_historico.py`
(SHA-256 `f191616d4a0748be80633854b80ff06713e6793170cedd6fe6b81546bf25d369`).
Esses dois arquivos foram copiados para `codigo_de_auditoria` da pasta temporária
como auxiliares externos ao ZIP de pesos; nenhuma importação do módulo histórico
completo ocorreu. O verificador extrai apenas as classes `Block` e `Model` por AST.

O processo foi Python local novo em ambiente existente:
`experimento_integrado/ambiente/venv/bin/python`, Python 3.12.3, PyTorch 2.7.1+cpu,
CPU. Não houve instalação limpa, download, kernel Jupyter ou execução remota.
A chamada foi envolvida por `executar_io_com_guarda.py`, que observou as operações,
rejeitou cargas sem `weights_only=True`/CPU/`strict=True` e bloqueou chamadas de
módulos, backward e construção de otimizador. Os contadores observados foram:

| Operação observada | Quantidade |
|---|---:|
| `torch.load(weights_only=True, map_location='cpu')` | 2 |
| `load_state_dict(strict=True)` | 2 |
| Salvaguarda de cópia derivada | 1 |
| Tentativa de chamada neural | 0 |
| Tentativa de backward | 0 |
| Tentativa de construção de otimizador | 0 |

O recibo estrito registra **64 tensores, 537.201 elementos**, com nomes, ordem,
formas, dtypes e valores iguais; os metadados de `state_dict` também coincidiram.
A comparação foi entre fonte, cópia salva/recarregada e estado da segunda
instância estritamente carregada. O checkpoint fonte manteve seu hash.
Houve zero forward, zero backward, zero `optimizer.step` e nenhum treinamento
ou inferência. Não houve fallback inseguro ou allowlisting.

A cópia derivada está somente em
`execucao_preparacao/B1_copia_derivada.pt`, SHA-256
`db0b493a8b78575411001e75e2e14aef80451139928849cc5c543b6758ddd900`.
Este hash coincidir com uma cópia histórica não transforma o recibo histórico
em evidência nova: o recibo desta preparação tem UTC e caminhos próprios.
**Igualdade de state_dict não prova equivalência de saídas; nenhuma saída neural
foi calculada.**

Evidências preservadas:

- `execucao_preparacao/RECIBO_IO_ESTRITO.json`: comparação individual dos 64 tensores;
- `RECIBO_CONTADORES_OBSERVADOS.json`: contadores reais do processo instrumentado;
- `RECIBO_EXTRACAO_PREPARACAO.json`: extração, origem, comando e preservação de hashes;
- `EXECUCAO_PREPARACAO.stdout.log` e `.stderr.log`: saídas exatas do subprocesso;
- `MANIFESTO_AUDITORIA_IO_V2.json`: inventário de hashes sem autorreferência;
- `preparar_validar_pacote_opcional.py`: procedimento aditivo usado nesta preparação.

O procedimento de preparação recusa sobrescrever o pacote final ou recibos
existentes. Repeti-lo exige nova pasta de entrega/auditoria. Para demonstrar I/O
portátil em nova execução, usar os argumentos documentados no manifesto e um
novo diretório de saída. A validação opcional do notebook é uma etapa separada.

Os arquivos fonte da v1 e os auxiliares canônicos foram apenas lidos/copiados;
seus hashes foram comparados antes e depois. Nenhum script da v1 foi executado
para modificar a entrega histórica. Esta tarefa escreveu somente
`pesos_opcionais` e `auditoria/io_v2` da v2, além das pastas temporárias registradas.
