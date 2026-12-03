# Atendimento curricular 2.1.4 — v2

A matriz compacta está incorporada no notebook. Esta versão amplia sua leitura e vincula os IDs ao mapa de células da v2.

## Carregamento/tratamento

- Evidência: B-codigo (6); B-validade (8).
- Tipo: RECÁLCULO NESTA EXECUÇÃO.
- Alcance/lacuna: dados reais; pixel/validade; escala física não reconciliada.

## Divisão e papéis

- Evidência: F-papeis (23); R-tabelas (19).
- Tipo: EXPERIMENTO HISTÓRICO + conferência.
- Alcance/lacuna: treino e seleção próprios; reserva interna exposta.

## Treinamento base/ajuste

- Evidência: F-curvas (24); G-didatico-resultados (34).
- Tipo: EXPERIMENTO HISTÓRICO.
- Alcance/lacuna: treino real não repetido ao abrir; didático no próprio exemplo.

## Validação e teste

- Evidência: G-nominal (26); G-substituicoes (29).
- Tipo: histórico + RECÁLCULO NESTA EXECUÇÃO.
- Alcance/lacuna: validação retrospectiva; teste independente não estabelecido.

## Perda e métricas

- Evidência: E-exemplo (21); G-substituicoes (29).
- Tipo: RECÁLCULO NESTA EXECUÇÃO.
- Alcance/lacuna: perda sintética; contagens reais; suporte conhecido dirigido.

## Benchmarking/análise

- Evidência: G-fcs-recontagem (31); H-versoes (36).
- Tipo: RECÁLCULO NESTA EXECUÇÃO.
- Alcance/lacuna: recontagem/reapresentação de benchmark histórico; sem novas redes.

## Salvaguarda/recarga

- Evidência: I-recibo (38); I-opcional (39).
- Tipo: preparação v2 + DEMONSTRAÇÃO OPCIONAL.
- Alcance/lacuna: I/O seguro/estrito; sem forward; saídas não comparadas.

## Teste independente/objetivo físico

- Evidência: K-conclusao (48).
- Tipo: ETAPA NÃO REALIZADA.
- Alcance/lacuna: sem teste independente ou transporte demonstrado; sem inventar partição.

O requisito também contempla carregamento de modelo pré-treinado ou não inicializado. A arquitetura e inicialização nominais estão nas receitas e no código histórico; a carga estrita de um checkpoint B1 foi executada na preparação v2. Não houve novo forward nesta missão.

Não falta treinamento porque ele não é repetido ao abrir: há execuções históricas reais documentadas. As avaliações são distintas: validação retrospectiva para seleção, reserva interna exposta no F/C/S e próprio exemplo ajustado no didático. Teste independente não foi estabelecido. O texto fornecido não impõe expressamente treino novo ou aquisição externa. O atendimento depende do alcance admitido para avaliação interna, sem chamá-la independente e sem nota ou atendimento integral automático. A ausência de transporte demonstrado não invalida a entrega sobre experimentação em segmentação.
