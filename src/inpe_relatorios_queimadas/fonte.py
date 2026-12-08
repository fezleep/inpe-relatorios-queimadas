"""Aquisição e validação dos CSV mensais nacionais do Programa Queimadas."""
import csv
import hashlib
from http.client import HTTPException
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

from .analise import arquivos, intervalo

BASE = "https://dataserver-coids.inpe.br/queimadas/queimadas/focos/csv/mensal/Brasil/"
HASH_DEMO = "3c3afc9c18f6384eb09b1fb1fd4c6b19d003f23de1624971eb9a111a38f3ab9d"


def verificar(caminho, nome, esperado=None):
    with caminho.open("rb") as arquivo:
        resumo = hashlib.file_digest(arquivo, "sha256").hexdigest()
    if nome == "focos_mensal_br_202409.csv":
        esperado = HASH_DEMO
    if esperado is not None:
        if resumo != esperado:
            raise ValueError(f"Falha de integridade em {nome}.")
        return resumo
    with caminho.open(encoding="utf-8-sig", newline="") as arquivo:
        linhas = csv.reader(arquivo, strict=True)
        colunas = next(linhas, [])
        obrigatorias = {"estado_id", "municipio_id", "id", "data_hora_gmt"}
        if not obrigatorias.issubset(colunas) or len(set(colunas)) != len(colunas):
            raise ValueError(f"Colunas inválidas em {nome}.")
        if any(len(linha) != len(colunas) for linha in linhas):
            raise ValueError(f"Linha incompleta em {nome}.")
    return resumo


def baixar(url, destino, progresso):
    tempora = None
    try:
        progresso("baixando", destino.name)
        with urlopen(url, timeout=90) as resposta, NamedTemporaryFile(
                dir=destino.parent, delete=False) as saida:
            tempora = Path(saida.name)
            tamanho = resposta.headers.get("Content-Length")
            total = int(tamanho) if tamanho and tamanho.isdigit() else None
            while bloco := resposta.read(1024 * 1024):
                saida.write(bloco)
                progresso("baixando", destino.name, recebidos=saida.tell(), total=total)
            if total is not None and saida.tell() != total:
                raise ValueError("O download terminou antes do tamanho informado. Tente novamente.")
        progresso("verificando", destino.name)
        resumo = verificar(tempora, destino.name)
        tempora.replace(destino)
        return resumo
    except HTTPError as erro:
        if erro.code in (404, 410):
            raise ValueError(f"O INPE não disponibilizou {destino.name}.") from erro
        raise OSError(f"O INPE respondeu com erro HTTP {erro.code}. Tente novamente.") from erro
    except (URLError, ConnectionError, TimeoutError, HTTPException) as erro:
        raise OSError("Falha de conexão com o INPE. Verifique a internet e tente novamente.") from erro
    finally:
        if tempora:
            tempora.unlink(missing_ok=True)


def preparar(pasta, inicio, fim, progresso=lambda *args, **kwargs: None):
    dias = intervalo(inicio, fim)
    pasta.mkdir(parents=True, exist_ok=True)
    fontes = []
    for caminho in arquivos(pasta, dias):
        url = BASE + caminho.name
        progresso("verificando", caminho.name)
        registro = caminho.with_suffix(".sha256")
        resumo = None
        if caminho.is_file():
            try:
                esperado = registro.read_text().strip() if registro.exists() else None
                resumo = verificar(caminho, caminho.name, esperado)
            except (ValueError, csv.Error):
                pass
        if resumo is None:
            resumo = baixar(url, caminho, progresso)
        if not registro.exists() or registro.read_text().strip() != resumo:
            registro.write_text(resumo, encoding="ascii")
        fontes.append({"url": url, "sha256": resumo})
    return fontes
