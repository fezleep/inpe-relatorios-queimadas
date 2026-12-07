# Decisões

- Manter um repositório Git e um ambiente .venv exclusivos deste tema para permitir evolução independente.
- Usar Python 3.12 e a biblioteca padrão nesta etapa. Adicionar dependências e notebooks quando houver uma necessidade concreta.
- Reservar src/ para o pacote Python e docs/ para decisões e evidências.
- Manter dados e saídas locais em data/ e outputs/, ignorados pelo Git. Registrar origem e versão dos dados ao iniciar a implementação.

## Método da demonstração

- Selecionamos setembro de 2024, mês encerrado com detecções nos dois municípios preferidos. Usamos o CSV nacional mensal e os códigos territoriais da própria fonte para evitar ambiguidades de grafia.
- A unidade é a detecção identificada por ID. Consideramos todos os satélites para descrever o volume de observações disponível. Análises de tendência entre anos exigiriam controle de cobertura e sensor.
- Usamos o dia GMT/UTC da coluna data_hora_gmt para preservar a referência temporal do arquivo. O intervalo inclui os dois extremos e os dias sem registros entram na média com zero.
- Excluímos ID vazio ou data ilegível e contamos essas exclusões no recorte territorial dos arquivos mensais. Para o período válido, conservamos a primeira ocorrência de cada ID. Erros em campos meteorológicos ou FRP não afetam essa contagem.
- Pandas lê apenas colunas necessárias, em blocos de 100 mil registros. Matplotlib produz a figura. Jupyter e nbclient permitem a execução interativa e em lote do mesmo documento. requirements.txt fixa o ambiente Windows validado.
- O hash identifica a versão usada. O arquivo grande e saídas intermediárias ficam fora do Git. Os exemplos contêm apenas resultados agregados.
- SISAM ficou fora desta entrega. Não foi validada uma série de poluente compatível para a mesma escala temporal e territorial.
