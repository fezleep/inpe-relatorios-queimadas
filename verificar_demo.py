"""Conferência independente com a biblioteca padrão, específica para a demonstração."""
import csv
from collections import Counter
from datetime import date, timedelta
from pathlib import Path


def verificar():
    fonte = Path("data/focos_mensal_br_202409.csv")
    codigos = ("3524402", "3549904")
    contagens = {codigo: Counter() for codigo in codigos}
    vistos = {codigo: set() for codigo in codigos}
    dias = [(date(2024, 9, 1) + timedelta(days=i)).isoformat() for i in range(30)]
    with fonte.open(encoding="utf-8", newline="") as arquivo:
        for linha in csv.DictReader(arquivo):
            codigo = linha["municipio_id"]
            if codigo not in contagens:
                continue
            dia, chave = linha["data_hora_gmt"][:10], linha["id"].strip()
            if dia in dias and chave and chave not in vistos[codigo]:
                contagens[codigo][dia] += 1
                vistos[codigo].add(chave)
    for codigo, contagem in contagens.items():
        pasta = Path("outputs/2024-09-01_2024-09-30") / codigo
        with (pasta / "serie.csv").open() as tabela:
            valores = [(r["dia_utc"], int(r["deteccoes"])) for r in csv.DictReader(tabela)]
        if valores != [(dia, contagem[dia]) for dia in dias]:
            raise ValueError(f"Divergência na série de {codigo}")
        print(codigo, "total", sum(contagem.values()), "dias ativos", len(contagem),
              "pico", contagem.most_common(1), "dias conferidos", len(valores))


if __name__ == "__main__":
    verificar()
