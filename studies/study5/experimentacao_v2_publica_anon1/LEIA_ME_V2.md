> EDIÇÃO PÚBLICA DERIVADA anon1. Para uso desta cópia, leia LEIA_ME_PUBLICO.md. Caminhos de proveniência foram anonimizados; as instruções abaixo descrevem a edição histórica original.

# Study5 · Experimentação 2.1.4 · revisão v2

Abra **Study5_Experimentacao_Trilha3_2_1_4_v2.ipynb**. A v2 preserva a trajetória científica e melhora receitas, perda, métricas e interpretação junto às figuras. O mapa está em registros/MAPA_CELULAS_V2.json; os IDs permanecem estáveis.

## Abrir e executar o padrão

Para ler/apresentar, basta abrir o notebook com suas saídas incorporadas. Para Colab: faça upload do notebook, selecione Executar tudo e envie Study5_214_Pacote_Portatil_v2.zip quando solicitado. Para Jupyter local: extraia o pacote em pasta nova e abra o notebook ali. Dependências mínimas em requirements_reapresentacao_v2.txt; automação em requirements_validacao_v2.txt. Não são necessários pesos nem PyTorch para o padrão.

O padrão lê artefatos preservados, recalcula métricas/figuras e mantém REPETIR_IO_ESTRITO=False. Imports neurais e abertura direta de checkpoints estão bloqueados no kernel. Ausência/corrupção interrompe com erro claro, sem treinamento, inferência ou resultados artificiais de reserva. Não use scripts históricos para reexecutar ciência.

## I/O opcional explícito

Study5_214_Pesos_Opcionais_v2.zip contém exatamente um checkpoint seguro necessário, manifesto de origem/hash e instruções. Extraia-o ao lado do pacote principal, preservando pesos_opcionais/. Em Colab, envie esse ZIP separadamente e extraia-o somente se quiser repetir a demonstração. Disponha de PyTorch com weights_only=True (localmente validado com 2.7.1+cpu); nada é instalado ou baixado automaticamente.

No Colab, após enviar o ZIP opcional, faça a extração por um processo separado de biblioteca padrão (o kernel principal bloqueia abertura direta de arquivos de checkpoint):

```python
from pathlib import Path
import subprocess, sys, hashlib
zip_pesos = Path.cwd() / "Study5_214_Pesos_Opcionais_v2.zip"
assert hashlib.sha256(zip_pesos.read_bytes()).hexdigest() == "54bdafe714ee5f06d2ead01455a2e0f8e6cfea8a04fac8106365e99de4d6c7a4"
subprocess.run([sys.executable, "-m", "zipfile", "-e", str(zip_pesos), str(RAIZ)], check=True)
```

A extração não importa PyTorch nem executa modelos. A pasta de destino é RAIZ, identificada na primeira célula do notebook; não desative as guardas.

Mude REPETIR_IO_ESTRITO para True apenas na célula I-opcional. O procedimento usa CPU, carga segura e estrita, salvamento em diretório novo, recarga e comparação de nomes/formas/dtypes/valores. Não há forward/backward/optimizer.step ou fallback weights_only=False. O kernel principal continua sem torch: o I/O ocorre em processo separado. As duas cargas do processo filho e o recibo ficam em resultados/io_opcional_<id>/. Igualdade de state_dict não é equivalência das saídas.

O verificador reconhece ambos os modos: `python verificar_entrega_v2.py --mode standard` e `python verificar_entrega_v2.py --mode optional-io`. O segundo só passa com ativação explícita e recibo real correspondente. Para automação em kernel próprio: `python executar_notebook_v2.py --kernel <kernel disponível> --mode standard`. A opção --mode optional-io é destinada a uma cópia de validação em pasta nova; o notebook principal da entrega permanece no padrão False.

## O que mudou

Receitas efetivamente executadas com proveniência por campo; perda em seis termos corretamente rotulados; uma definição canônica de métricas/perda; TP/FP/FN/TN reais e substituições; macro histórico preservado; interpretação após cada figura; rótulos de tempos de execução; matriz curricular incorporada; pacote opcional com um checkpoint e dois modos verificáveis.

As contagens continuam B1:2745/3094/2012/32185 e B2:2678/1335/2079/33944 (TP/FP/FN/TN), no suporte dirigido.40036/917440 são ocorrências conhecidas/válidas, cerca de 4,36%, não pixels únicos ou ensaios independentes. V1/V2 de referência e desconhecidos permanecem intactos. Resultados F/C/S desfavoráveis e o ajuste no próprio P01/65 não foram suavizados.

Treino e inferências são históricos. Nesta preparação houve somente auditorias/recontagens/figuras/aritmética já publicada e I/O delimitado, com recibo v2 próprio. A sessão atual e a operação opcional têm contadores separados; recibos da v1 não viraram novas execuções.

## Validação e limites

Validação local em kernel Jupyter novo e pacote extraído em outra pasta. Ambiente novo reutiliza distribuições existentes somente para leitura; não é instalação limpa. **Colab remoto não verificado.** Não se promete equivalência bit a bit entre plataformas. Executar a suíte: `python -m unittest discover -s tests -v`.

Não há teste independente estabelecido, direção relativa resolvida ou transporte físico demonstrado. O texto curricular não exige expressamente novo treino ou aquisição externa; há treino histórico real e avaliações internas com alcances distintos. O atendimento depende do alcance admitido para essas avaliações, sem nota ou atendimento integral automático. A ausência de transporte não invalida a experimentação em segmentação.

Fontes: RECEITAS_EXPERIMENTAIS_V2.json/CSV, MATRIZ_ATENDIMENTO_214_V2.md/CSV, ROTEIRO_APRESENTACAO_V2.md, RELATORIO_REVISAO_V2.md e manifestos. Notebook, ZIP, pesos e resultados v1 foram preservados; o ZIPv1 está em Downloads e foi autenticado pelo hash oficial e todos os membros, não presumido oficial por localização.
