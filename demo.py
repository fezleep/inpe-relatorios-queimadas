"""Interface local de consulta aos produtos do Tema 4."""
import json
import mimetypes
import re
import secrets
import webbrowser
from datetime import date
from pathlib import Path
from urllib.parse import parse_qs
from wsgiref.simple_server import make_server

from jinja2 import Environment, FileSystemLoader, select_autoescape
from src.inpe_relatorios_queimadas.analise import analisar, arquivos, intervalo
from src.inpe_relatorios_queimadas.fonte import preparar
from src.inpe_relatorios_queimadas.relatorio import publicar

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
TOKEN = secrets.token_urlsafe()
template = Environment(loader=FileSystemLoader(ROOT), autoescape=select_autoescape()).get_template("demo.html")


def app(env, responder):
    def resposta(conteudo, status="200 OK", tipo="text/html; charset=utf-8"):
        responder(status, [("Content-Type", tipo), ("Cache-Control", "no-store")])
        return [conteudo.encode() if isinstance(conteudo, str) else conteudo]

    rota = env["PATH_INFO"]
    recurso = re.fullmatch(r"/(exemplos|consultas)/([0-9]{2}|[0-9]{7}|[0-9a-f]{32})/(relatorio\.html|serie\.png|serie\.csv)", rota)
    if recurso:
        base, chave, nome = recurso.groups()
        pasta = ROOT / ("outputs/consultas" if base == "consultas" else base)
        arquivo = pasta / chave / nome
        if arquivo.is_file():
            if nome == "relatorio.html":
                pagina = arquivo.read_text(encoding="utf-8")
                return resposta(pagina.replace("<main>", '<main><a href="/">Nova consulta</a>', 1))
            return resposta(arquivo.read_bytes(), tipo=mimetypes.guess_type(nome)[0])
    if rota != "/":
        return resposta("Arquivo indisponível.", "404 Not Found")

    config = json.loads((ROOT / "config.json").read_text(encoding="utf-8-sig"))
    regioes = {r["codigo"]: r["nome"] for r in config["regioes"]}
    codigo = next(iter(regioes))
    inicio, fim = config["inicio"], config["fim"]
    erro, faltam = "", []
    if env["REQUEST_METHOD"] == "POST":
        campos = parse_qs(env["wsgi.input"].read(min(int(env.get("CONTENT_LENGTH") or 0), 4096)).decode())
        def valor(chave):
            return campos.get(chave, [""])[0]
        if valor("token") != TOKEN:
            return resposta("Reabra a página e tente novamente.", "403 Forbidden")
        codigo, inicio, fim = valor("codigo"), valor("inicio"), valor("fim")
        try:
            if codigo not in regioes or not re.fullmatch(r"[0-9]{2}|[0-9]{7}", codigo):
                raise ValueError("Selecione um território da lista.")
            if not inicio or not fim or date.fromisoformat(fim) > date.today():
                raise ValueError("Informe duas datas até hoje.")
            dias = intervalo(inicio, fim)
            faltam = [p.name for p in arquivos(DATA, dias) if not p.is_file()]
            if not faltam or valor("baixar") == "|".join(faltam):
                fontes = preparar(DATA, inicio, fim)
                serie, auditoria = analisar(DATA, codigo, inicio, fim)
                pasta = ROOT / "outputs/consultas"
                pasta.mkdir(parents=True, exist_ok=True)
                chave = secrets.token_hex(16)
                publicar(pasta / chave, regioes[codigo], codigo, serie, auditoria, fontes)
                responder("303 See Other", [("Location", f"/consultas/{chave}/relatorio.html")])
                return [b""]
        except (OSError, ValueError, OverflowError) as exc:
            erro = str(exc)
            faltam = []

    return resposta(template.render(**dict(regioes=regioes, codigo=codigo, inicio=inicio,
        fim=fim, erro=erro, faltam=faltam, token=TOKEN, hoje=date.today())))


if __name__ == "__main__":
    with make_server("127.0.0.1", 0, app) as servidor:
        url = f"http://127.0.0.1:{servidor.server_port}/"
        print(url, flush=True)
        webbrowser.open(url)
        servidor.serve_forever()
