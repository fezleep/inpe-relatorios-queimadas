# Monitoramento de Focos de Calor

## Demonstração no Windows

Abra `iniciar.bat`, selecione Jacareí/SP ou São José dos Campos/SP, informe as datas inclusivas em UTC e clique em **Gerar relatório**. A página acompanha a consulta e libera o link do novo relatório quando ele está pronto. Os exemplos históricos continuam disponíveis logo abaixo do formulário.

O servidor local atende o navegador enquanto uma fila processa as consultas em segundo plano. Para cada mês do intervalo, ele verifica o cache em `data/` e obtém do INPE os arquivos ausentes ou inválidos. Durante a transferência, a página mostra os bytes recebidos e o tamanho total quando o servidor do INPE o informa. Os resultados ficam em `outputs/consultas/`, em uma pasta exclusiva por consulta. Mantenha o terminal aberto até a conclusão. Em um clone novo, prepare a `.venv` conforme as instruções abaixo.

*Análise temporal e geração automatizada de relatórios com dados do INPE*

O [notebook de análise](tema4.ipynb) lê os arquivos mensais do Programa Queimadas do INPE, seleciona os registros pelo código territorial e conta cada identificador de detecção uma vez. A série usa dias em UTC para comparar o volume de observações ao longo do período escolhido.

## Resultados de setembro de 2024

Os dois relatórios cobrem os mesmos 30 dias, de 1 a 30 de setembro, em UTC. A média diária inclui os dias com zero detecções.

| Município e relatório | Detecções | Dias com detecção | Média diária | Pico diário |
|---|---:|---:|---:|---|
| [Jacareí/SP](exemplos/3524402/relatorio.html) | 63 | 13 | 2,10 | 11 em 13/09 |
| [São José dos Campos/SP](exemplos/3549904/relatorio.html) | 68 | 14 | 2,27 | 20 em 27/09 |

![Detecções diárias em Jacareí em setembro de 2024, com pico de 11 em 13 de setembro](exemplos/3524402/serie.png)

## Funcionalidades

- Gera um relatório HTML por região, com o total, a média diária, os dias com detecção e uma interpretação do pico.
- Exporta a série diária em CSV e o gráfico em PNG. Para consultar o relatório localmente, mantenha os três arquivos na mesma pasta.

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

## Configurar o notebook ou cadastrar outra região

Edite apenas [config.json](config.json). Use datas inclusivas no formato AAAA-MM-DD. Em `regioes`, informe uma ou mais entradas com o código territorial como texto (sete dígitos para município, dois para estado) e um nome para exibição. Por exemplo, `{"codigo":"35","nome":"Estado de São Paulo"}`. O filtro usa o código. Confira a correspondência com o nome no arquivo oficial. Use meses encerrados disponíveis em CSV e datas dentro da cobertura desse produto. Arquivos locais em `data/` são reutilizados.

## Fonte e limites

Os boletins usam todos os satélites presentes nos CSV mensais nacionais. A distribuição diária ajuda a selecionar datas para consulta aos registros de campo. Passagens de sensores, nuvens e observações repetidas do mesmo evento afetam as contagens. Um dia sem detecção não comprova ausência de fogo. A série não mede área queimada, causas ou exposição a poluentes. [Portal do Programa Queimadas](https://data.inpe.br/queimadas/) · [Catálogo de dados abertos](https://data.inpe.br/queimadas/dados-abertos/index.html)

Consulte [decisões metodológicas](docs/DECISOES.md), [evidências e esquema](docs/EVIDENCIAS.md) e [roteiro de demonstração](docs/ROTEIRO.md).

O desenvolvimento do código e dos testes contou com o apoio do OpenAI Codex. Os resultados publicados foram calculados a partir do arquivo oficial.

## Referência bibliográfica

VIRGINIO, Felipe. **Monitoramento de Focos de Calor**: Análise temporal e geração automatizada de relatórios com dados do INPE. Jacareí, SP: GitHub, 2026. Disponível em: <https://github.com/fezleep/inpe-relatorios-queimadas>. Acesso em: 7 dez. 2026.

---

Felipe Virginio\
Análise e Desenvolvimento de Sistemas | Geoprocessamento\
Jacareí – SP · 2026
