import io
import unittest
from urllib.parse import urlencode
from unittest.mock import patch
from pathlib import Path
from tempfile import TemporaryDirectory

from demo import app, TOKEN


class ConsultaWeb(unittest.TestCase):
    def consultar(self, **campos):
        corpo = urlencode(dict(token=TOKEN, **campos)).encode()
        env = dict(PATH_INFO="/", REQUEST_METHOD="POST", CONTENT_LENGTH=str(len(corpo)))
        env["wsgi.input"] = io.BytesIO(corpo)
        return b"".join(app(env, lambda *_: None)).decode()

    def test_rejeita_codigo_e_periodo(self):
        for codigo, inicio in [("0000000", "2024-09-01"), ("3524402", "2024-10-01")]:
            pagina = self.consultar(codigo=codigo, inicio=inicio, fim="2024-09-30")
            self.assertNotIn("Abrir relatório de", pagina)
            self.assertNotIn("Baixar e gerar", pagina)

    def test_falta_csv(self):
        with TemporaryDirectory() as pasta, patch("demo.DATA", Path(pasta)):
            pagina = self.consultar(codigo="3524402", inicio="2024-09-01", fim="2024-09-01")
            self.assertIn("focos_mensal_br_202409.csv", pagina)
            self.assertIn("Baixar e gerar", pagina)
            self.assertNotIn("Abrir relatório de", pagina)
