"""Contagem de detecções por dia UTC e código territorial."""
from datetime import date
from pathlib import Path
import re

import pandas as pd


def intervalo(inicio, fim):
    primeiro, ultimo = date.fromisoformat(inicio), date.fromisoformat(fim)
    if ultimo < primeiro:
        raise ValueError("A data final deve ser igual ou posterior à inicial.")
    return pd.date_range(primeiro, ultimo, name="dia_utc")


def arquivos(pasta, dias):
    return [Path(pasta) / f"focos_mensal_br_{mes:%Y%m}.csv"
            for mes in dias.to_period("M").unique()]


def analisar(pasta, codigo, inicio, fim):
    dias = intervalo(inicio, fim)
    if not re.fullmatch(r"[0-9]{2}|[0-9]{7}", codigo):
        raise ValueError("Use o código territorial de 2 ou 7 dígitos.")
    campo = "estado_id" if len(codigo) == 2 else "municipio_id"
    partes = []
    invalidos = 0
    for caminho in arquivos(pasta, dias):
        for bloco in pd.read_csv(caminho, usecols=[campo, "id", "data_hora_gmt"],
                                 dtype="string", chunksize=100_000):
            regional = bloco.loc[bloco[campo].str.strip().eq(codigo)].copy()
            regional["dia"] = pd.to_datetime(regional.data_hora_gmt, errors="coerce",
                                             format="%Y-%m-%d %H:%M:%S").dt.normalize()
            regional["id"] = regional["id"].str.strip().replace("", pd.NA)
            valido = regional.dia.notna() & regional.id.notna()
            invalidos += int((~valido).sum())
            partes.append(regional.loc[valido & regional.dia.between(dias[0], dias[-1]),
                                       ["id", "dia"]])
    registros = pd.concat(partes, ignore_index=True)
    unicos = registros.drop_duplicates("id")
    serie = unicos.groupby("dia").size().reindex(dias, fill_value=0).rename("deteccoes")
    return serie, {"invalidos": invalidos, "duplicados": len(registros) - len(unicos)}
