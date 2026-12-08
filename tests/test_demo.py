import io
import json
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlencode
from urllib.error import HTTPError, URLError
from unittest.mock import patch

import demo
from src.inpe_relatorios_queimadas import fonte


def requisicao(path="/", **campos):
    corpo = urlencode(dict(token=demo.TOKEN, **campos)).encode()
    env = {"PATH_INFO": path, "REQUEST_METHOD": "POST" if campos else "GET",
           "CONTENT_LENGTH": str(len(corpo)), "wsgi.input": io.BytesIO(corpo)}
    return json.loads(b"".join(demo.app(env, lambda *_: None)))


class ConsultaWeb(unittest.TestCase):
    def setUp(self):
        pasta = Path(self.enterContext(TemporaryDirectory()))
        self.data = pasta / "data"
        self.outputs = pasta / "consultas"
        self.enterContext(patch.object(demo, "DATA", self.data))
        self.enterContext(patch.object(demo, "CONSULTAS", self.outputs))

    def consulta(self):
        pedido = requisicao(codigo="3524402", inicio="2024-10-31", fim="2024-11-01")
        for _ in range(500):
            resultado = requisicao(pedido["status"])
            if resultado["estado"] in ("concluído", "erro"):
                return resultado
            time.sleep(.02)
        self.fail("Consulta não terminou")

    def test_cache_dois_meses_e_consultas_simultaneas(self):
        def abrir(url, timeout):
            dia = "2024-10-31" if "202410" in url else "2024-11-01"
            dados = f"id,data_hora_gmt,municipio_id,estado_id\n{dia},{dia} 12:00:00,3524402,35\n".encode()
            resposta = io.BytesIO(dados)
            resposta.headers = {"Content-Length": str(len(dados))}
            return resposta
        with patch.object(fonte, "urlopen", side_effect=abrir) as rede, ThreadPoolExecutor(2) as pool:
            resultados = list(pool.map(lambda _: self.consulta(), range(2)))
        self.assertEqual(rede.call_count, 2)
        self.assertNotEqual(resultados[0]["url"], resultados[1]["url"])
        for resultado in resultados:
            serie = self.outputs / resultado["url"].split("/")[2] / "serie.csv"
            self.assertEqual(serie.read_text().splitlines()[1:], ["2024-10-31,1", "2024-11-01,1"])

    def test_rede(self):
        with patch.object(fonte, "urlopen", side_effect=URLError("offline")):
            resultado = self.consulta()
        self.assertEqual(resultado["estado"], "erro")
        self.assertIn("conexão", resultado["mensagem"])
        self.assertNotIn("url", resultado)
        self.assertFalse(list(self.data.glob("*.csv")))

    def test_periodo_invertido(self):
        resposta = requisicao(codigo="3524402", inicio="2024-11-02", fim="2024-11-01")
        self.assertEqual(resposta["estado"], "erro")

    def test_mes_indisponivel(self):
        erro = HTTPError("https://inpe", 404, "Not Found", {}, None)
        with patch.object(fonte, "urlopen", side_effect=erro):
            resultado = self.consulta()
        self.assertEqual(resultado["estado"], "erro")
        self.assertIn("202410", resultado["mensagem"])
        self.assertNotIn("url", resultado)

    def test_download_invalido_preserva_cache(self):
        self.data.mkdir()
        antigo = self.data / "focos_mensal_br_202410.csv"
        antigo.write_bytes(b"antigo")
        for dados, tamanho in [(b"incompleto", "100"), (b"<html>erro</html>", "17")]:
            resposta = io.BytesIO(dados)
            resposta.headers = {"Content-Length": tamanho}
            with patch.object(fonte, "urlopen", return_value=resposta):
                resultado = self.consulta()
            self.assertEqual(resultado["estado"], "erro")
            self.assertNotIn("url", resultado)
            self.assertEqual(list(self.data.iterdir()), [antigo])
            self.assertEqual(antigo.read_bytes(), b"antigo")
