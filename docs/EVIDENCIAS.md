# Evidências

## Verificação inicial em 7 de dezembro de 2026

- O interpretador de .venv informou Python 3.12.10. O teste comparou sys.prefix com o caminho absoluto de .venv e confirmou que difere de sys.base_prefix.
- A importação de inpe_relatorios_queimadas com src no caminho de módulos terminou com código 0.
- git check-ignore .venv/pyvenv.cfg retornou o caminho e código 0.

O escopo desta verificação é a preparação do ambiente. Nenhum dado do INPE foi utilizado.
