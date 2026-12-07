# Relatórios de focos de calor

O notebook [Tema 4](tema4.ipynb) transforma os CSV mensais do Programa Queimadas do INPE em relatórios municipais ou estaduais. Cada relatório contém uma interpretação do pico observado, contagem total, média diária, dias com detecção, figura e tabela diária. Os exemplos de setembro de 2024 estão em [Jacareí](exemplos/3524402/relatorio.html) e [São José dos Campos](exemplos/3549904/relatorio.html). Abra o HTML localmente, mantendo o PNG e o CSV na mesma pasta.

## Reproduzir no Windows

Execute no PowerShell, na raiz deste projeto, com Python 3.12. A primeira execução precisa de internet e de aproximadamente 409 MB livres para o CSV da demonstração, além do ambiente Python.

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe executar.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe verificar_demo.py
~~~

O executor salva o notebook com as saídas em `outputs/tema4.ipynb` e os relatórios em `outputs/INICIO_FIM/CODIGO/`. Para uso interativo, rode `.\.venv\Scripts\python.exe -m notebook tema4.ipynb` e execute todas as células com o kernel do ambiente. O último comando de conferência acima é específico da configuração de demonstração.

## Configurar outro recorte

Edite apenas [config.json](config.json). Use datas inclusivas no formato AAAA-MM-DD. Em `regioes`, informe uma ou mais entradas com o código territorial como texto (sete dígitos para município, dois para estado) e um nome para exibição. Por exemplo, `{"codigo":"35","nome":"Estado de São Paulo"}`. O filtro usa o código. Confira a correspondência com o nome no arquivo oficial. Use meses encerrados disponíveis em CSV e datas dentro da cobertura desse produto. Arquivos locais em `data/` são reutilizados.

## Fonte e limites

Os boletins usam todos os satélites presentes nos CSV mensais nacionais. A distribuição diária ajuda a selecionar datas para consulta aos registros de campo. Passagens de sensores, nuvens e observações repetidas do mesmo evento afetam as contagens. Um dia sem detecção não comprova ausência de fogo. A série não mede área queimada, causas ou exposição a poluentes. [Portal do Programa Queimadas](https://data.inpe.br/queimadas/) · [Catálogo de dados abertos](https://data.inpe.br/queimadas/dados-abertos/index.html)

Consulte [decisões metodológicas](docs/DECISOES.md), [evidências e esquema](docs/EVIDENCIAS.md) e [roteiro de demonstração](docs/ROTEIRO.md). O desenvolvimento de código, testes e documentação teve assistência de IA (OpenAI Codex). Os resultados publicados foram calculados do arquivo oficial.
