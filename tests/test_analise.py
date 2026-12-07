import tempfile
import unittest
from pathlib import Path

from src.inpe_relatorios_queimadas.analise import analisar


class AnaliseTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.pasta = Path(self.temp.name)
        self.csv = self.pasta / "focos_mensal_br_202409.csv"
        self.csv.write_text(
            "id,data_hora_gmt,municipio_id,estado_id\n"
            "a,2024-09-01 23:59:59,3524402,35\n"
            "a,2024-09-01 23:59:59,3524402,35\n"
            "b,2024-09-03 00:00:00,3524402,35\n"
            "c,inválida,3524402,35\n"
            "d,2024-09-02 12:00:00,3549904,35\n"
            ",2024-09-02 14:00:00,3524402,35\n"
            "e,2024-09-04 12:00:00,3524402,35\n", encoding="utf-8")

    def analisar(self, codigo="3524402", fim="2024-09-03"):
        return analisar(self.pasta, codigo, "2024-09-01", fim)

    def test_municipio_limites_duplicatas_e_invalidos(self):
        serie, auditoria = self.analisar()
        self.assertEqual(serie.tolist(), [1, 0, 1])
        self.assertEqual(auditoria, {"invalidos": 2, "duplicados": 1})

    def test_estado(self):
        self.assertEqual(self.analisar("35")[0].tolist(), [1, 1, 1])

    def test_vazio(self):
        self.assertEqual(self.analisar("33")[0].tolist(), [0, 0, 0])

    def test_intervalo_invertido(self):
        with self.assertRaises(ValueError):
            self.analisar(fim="2024-08-31")

    def test_ausente(self):
        self.csv.unlink()
        with self.assertRaises(FileNotFoundError):
            self.analisar()

    def test_esquema_invalido(self):
        self.csv.write_text("id,nome\na,x\n")
        with self.assertRaises(ValueError):
            self.analisar()
