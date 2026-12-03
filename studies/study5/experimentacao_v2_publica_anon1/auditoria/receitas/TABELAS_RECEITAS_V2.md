B1/B2 nominal

| Parâmetro | B1 nominal | B2 nominal |
| --- | --- | --- |
| Entrada | 3 canais;1 frame | 7 canais;5 frames |
| Inicialização | aleatória;seed17 | aleatória;seed17 |
| AdamW lr / wd | 0.0003 /0.0001 | 0.0003 /0.0001 |
| Batch / acumulação | 1 /9 exemplos ponderados | 1 /9 exemplos ponderados |
| Épocas / updates | 21 /21 | 59 /59 |
| Forwards treino / seleção | 189 /84 | 531 /236 |
| Forwards pós-seleção | 13 (9 treino+4 seleção) | 13 (9 treino+4 seleção) |
| Melhor época / parada | 6 /paciência15 | 44 /paciência15 |
| Treino | 9 unidades ESM1 | mesmas9 unidades |
| Seleção e avaliação | 4 unidades ESM4 expostas | mesmas4 unidades |
| Pesos dos exemplos | 8×0.1 +1×0.2 | iguais a B1 |
| Congelamento explícito | não localizado nesse caminho | não localizado nesse caminho |
| Betas/eps explícitos | NR¹ | NR¹ |
| Teste independente | não estabelecido | não estabelecido |

¹ NR = “não localizado nos registros consultados”; o alcance de cada busca está na ficha correspondente do JSON/CSV. Valores com proveniência por parâmetro no JSON/CSV. F registra zero operações novas no ensaio; isso não apaga o treino nominal nem a inferência que produziu o comparador histórico.

F/C/S e demonstração de10updates

| Parâmetro | F | C (por braço) | S (por braço) | Didático |
| --- | --- | --- | --- | --- |
| Pesos iniciais | best nominal | best nominal | best nominal | best B1 |
| Canais | B1:3;B2:7 | B1:3;B2:7 | B1:3;B2:7 | 3 |
| Updates novos | 0 | 20 | 20 | 10 |
| Forwards treino / avaliação | 0 /0 novos | 260 /4 | 260 /4 | 10 /2 |
| Batch / acumulação | não se aplica | 1 /13 slots | 1 /13 slots | 1 /1 |
| AdamW lr / wd | não se aplica | 0.0003 /0.0001 | 0.0003 /0.0001 | 0.0003 /0.0001 |
| Betas / eps | não se aplica | (0.9,0.999) /1e−8 | (0.9,0.999) /1e−8 | (0.9,0.999) /1e−8 |
| Objetivo | comparador histórico | 0.5 base+4 repetições | 0.5 base+4 P01 | P01/65 repetido |
| Peso dos4 extras | não se aplica | 4×0.125 | 4×0.125 | não se aplica |
| Checkpoint | best nominal | update20 fixo | update20 fixo | update10 fixo |
| Congelamento | sem ajuste | nenhum explícito | nenhum explícito | encoder enc. |
| Avaliação | reserva histórica | 65,66,73,74 | 65,66,73,74 | mesmo P01/65 |
| Alcance | reserva exposta | reserva exposta | reserva exposta | ressubstituição |
| Épocas do ensaio | NR¹ | NR¹ | NR¹ | NR¹ |

¹ NR = “não localizado nos registros consultados”; o alcance de cada busca está na ficha correspondente do JSON/CSV. Valores com proveniência por parâmetro no JSON/CSV. F registra zero operações novas no ensaio; isso não apaga o treino nominal nem a inferência que produziu o comparador histórico.
