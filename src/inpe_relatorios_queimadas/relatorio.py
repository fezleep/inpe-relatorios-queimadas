"""Relatório regional em formatos legíveis no navegador e em planilhas."""
from html import escape

import matplotlib.dates as mdates
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator


def desenhar(destino, nome, serie):
    figura = Figure(figsize=(9, 4.2), layout="constrained")
    eixo = figura.subplots()
    eixo.bar(serie.index, serie, color="#126660", width=0.84)
    eixo.set_title(nome, loc="left", fontweight="bold")
    eixo.set_ylabel("Detecções")
    eixo.set_xlabel("Dia (UTC)   ·   INPE / Programa Queimadas   ·   Felipe Virginio")
    datas = mdates.AutoDateLocator(minticks=3, maxticks=9)
    eixo.xaxis.set_major_locator(datas)
    eixo.xaxis.set_major_formatter(mdates.DateFormatter("%d/%m/%y"))
    eixo.yaxis.set_major_locator(MaxNLocator(integer=True))
    eixo.set_ylim(bottom=0, top=max(1, serie.max() * 1.1))
    eixo.set_axisbelow(True)
    eixo.grid(axis="y", alpha=0.22)
    figura.savefig(destino, dpi=135)


def publicar(destino, nome, codigo, serie, auditoria, fontes):
    destino.mkdir(exist_ok=True, parents=True)
    serie.to_csv(destino / "serie.csv")
    desenhar(destino / "serie.png", nome, serie)
    total, pico = int(serie.sum()), int(serie.max())
    ativos = int(serie.gt(0).sum())
    if total:
        datas = ", ".join(serie.index[serie.eq(pico)].strftime("%d/%m/%Y"))
        leitura = (f"O máximo diário foi de {pico} detecções em {datas}. "
                   "Essas datas têm prioridade para cruzamento com registros locais de ocorrência.")
    else:
        leitura = ("Nenhuma detecção corresponde aos filtros. Confira o código territorial "
                   "e a cobertura dos sensores antes de interpretar a ausência de registros.")
    linhas = "".join(f"<tr><th scope='row'>{dia:%d/%m/%Y}</th><td>{n}</td></tr>"
                     for dia, n in serie.items())
    referencias = "".join(f"<li><a href='{item['url']}'>{item['url'].split('/')[-1]}</a> "
                          f"<small>SHA-256 {item['sha256']}</small></li>" for item in fontes)
    pagina = f"""<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Focos de calor | {escape(nome)}</title>
<style>body{{max-width:56rem;margin:auto;padding:2rem;font:1.06rem/1.55 system-ui;color:#182d32}}
h1,h2{{color:#124e4a}}img{{width:100%}}td,th{{padding:.2rem 1rem;text-align:left}}
tr:nth-child(even){{background:#edf4f3}}small{{overflow-wrap:anywhere}}</style>
<main><h1>Focos de calor em {escape(nome)}</h1><p>Código {codigo} ·
{serie.index[0]:%d/%m/%Y} a {serie.index[-1]:%d/%m/%Y} (UTC)</p>
<h2>O que foi observado</h2><p><strong>{total} detecções</strong> em {ativos} dos
{len(serie)} dias analisados. Média de {total / len(serie):.2f} detecções por dia.</p>
<p>{leitura}</p><img src="serie.png" alt="Contagens diárias de detecções, detalhadas na tabela abaixo.">
<p>Um mesmo incêndio pode gerar várias detecções. Nuvens e horários de passagem dos
satélites afetam a observação. Estes dados, isoladamente, não estimam a área queimada.</p>
<h2>Série diária</h2><p><a href="serie.csv">Baixar tabela CSV</a></p><table><thead>
<tr><th>Dia UTC</th><th>Detecções</th></tr></thead><tbody>{linhas}</tbody></table>
<h2>Fonte e método</h2><p>Programa Queimadas do INPE, todos os satélites do arquivo mensal.
Seleção por código territorial e datas inclusivas. Registros regionais com ID ou data
inválida nos arquivos consultados: {auditoria['invalidos']}. IDs repetidos removidos no
intervalo: {auditoria['duplicados']}.</p><ul>{referencias}</ul></main>
<footer><small>Felipe Virginio · Tema 4 · Relatório gerado automaticamente.</small></footer></html>"""
    (destino / "relatorio.html").write_text(pagina, encoding="utf-8")
