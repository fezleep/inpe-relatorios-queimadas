# Evidências

## Verificação inicial em 7 de dezembro de 2026

- O interpretador de .venv informou Python 3.12.10. O teste comparou sys.prefix com o caminho absoluto de .venv e confirmou que difere de sys.base_prefix.
- A importação de inpe_relatorios_queimadas com src no caminho de módulos terminou com código 0.
- git check-ignore .venv/pyvenv.cfg retornou o caminho e código 0.

O escopo desta verificação é a preparação do ambiente. Nenhum dado do INPE foi utilizado.

## Demonstração realizada em 07/12/2026

Fonte acessada em 07/12/2026: [CSV mensal nacional de setembro de 2024](https://dataserver-coids.inpe.br/queimadas/queimadas/focos/csv/mensal/Brasil/focos_mensal_br_202409.csv). Tamanho observado de 408041015 bytes. SHA-256: 3c3afc9c18f6384eb09b1fb1fd4c6b19d003f23de1624971eb9a111a38f3ab9d.

Cabeçalho observado, em ordem: id, lat, lon, data_hora_gmt, satelite, municipio, estado, pais, municipio_id, estado_id, pais_id, numero_dias_sem_chuva, precipitacao, risco_fogo, bioma, frp. CSV UTF-8 separado por vírgulas. IDs territoriais e de detecção são lidos como texto. A data tem formato AAAA-MM-DD HH:MM:SS.

| Município | Período UTC | Detecções | Dias com detecção | Pico diário |
|---|---|---:|---:|---|
| Jacareí/SP (3524402) | 01 a 30/09/2024 | 63 | 13 | 11 em 13/09 |
| São José dos Campos/SP (3549904) | 01 a 30/09/2024 | 68 | 14 | 20 em 27/09 |

- O comando executar.py executou o notebook integralmente com Python 3.12.10 e terminou com código 0. O mesmo laço gerou as duas séries, figuras e relatórios.
- verificar_demo.py leu o CSV original com csv.DictReader da biblioteca padrão. As datas e contagens coincidiram com as 30 linhas de cada série exportada.
- python -m unittest discover -s tests -v passou nos seis testes de município, estado, duplicatas, valores inválidos, limites inclusivos, intervalo invertido, série vazia, arquivo ausente e esquema incompatível.
- python -m pip check informou que as dependências estavam consistentes.

## Consulta web com o cache oficial

A consulta web para Jacareí/SP, de 01 a 30/09/2024, reutilizou o CSV local de 408.041.015 bytes. A chamada de rede foi bloqueada durante a verificação. Uma segunda leitura com `csv.DictReader` agrupou os identificadores por dia e conferiu cada uma das 30 linhas do CSV gerado. Foram 63 detecções e o máximo diário foi 11.

Os testes web usam respostas HTTP simuladas para outubro e novembro. Duas consultas simultâneas de 31/10 a 01/11 produziram séries independentes com uma detecção em cada dia e duas transferências ao todo. Os testes também cobrem conexão indisponível, resposta 404, tamanho divergente, conteúdo inválido e preservação do cache anterior após falha. Execute com `.\.venv\Scripts\python.exe -m unittest discover -s tests -v`.
