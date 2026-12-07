"""Aquisição dos CSV mensais nacionais, com cache e identificação da versão."""
import hashlib
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen
import shutil

from .analise import arquivos, intervalo

BASE = "https://dataserver-coids.inpe.br/queimadas/queimadas/focos/csv/mensal/Brasil/"
HASH_DEMO = "3c3afc9c18f6384eb09b1fb1fd4c6b19d003f23de1624971eb9a111a38f3ab9d"


def baixar(url, destino):
    tempora = None
    try:
        with urlopen(url, timeout=90) as resposta, NamedTemporaryFile(
                dir=destino.parent, delete=False) as saida:
            tempora = Path(saida.name)
            shutil.copyfileobj(resposta, saida)
            tamanho = resposta.headers.get("Content-Length")
            if tamanho and saida.tell() != int(tamanho):
                raise OSError("Download incompleto.")
        verificar(tempora, destino.name)
        tempora.replace(destino)
    except OSError as erro:
        raise OSError(f"Falha ao obter {url}. Confira a rede e o mês no catálogo.") from erro
    finally:
        if tempora:
            tempora.unlink(missing_ok=True)


def verificar(caminho, nome):
    with caminho.open("rb") as arquivo:
        resumo = hashlib.file_digest(arquivo, "sha256").hexdigest()
    if nome == "focos_mensal_br_202409.csv" and resumo != HASH_DEMO:
        raise ValueError("O CSV difere da versão usada na demonstração. Confira sua origem.")
    return resumo


def preparar(pasta, inicio, fim):
    dias = intervalo(inicio, fim)
    pasta.mkdir(parents=True, exist_ok=True)
    fontes = []
    for caminho in arquivos(pasta, dias):
        url = BASE + caminho.name
        if not caminho.exists():
            baixar(url, caminho)
        fontes.append({"url": url, "sha256": verificar(caminho, caminho.name)})
    return fontes
