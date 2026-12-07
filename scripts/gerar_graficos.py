"""Gera os gráficos do relatório a partir dos CSVs/JSONs produzidos pelo simulador Java.
Uso: py scripts/gerar_graficos.py   (executar na raiz do projeto, após `java -cp bin simulador.Main`)
"""
import csv
import json
import os
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

RES = "resultados"
OUT = os.path.join("relatorio", "graficos")
os.makedirs(OUT, exist_ok=True)

ALGS = ["First Fit", "Next Fit", "Best Fit", "Worst Fit"]
CORES = {"First Fit": "#257de0", "Next Fit": "#f47230", "Best Fit": "#00b894", "Worst Fit": "#f2a600"}
TEXTO, TEXTO2, GRADE = "#1f1f1f", "#6b6b6b", "#e6e6e6"

plt.rcParams.update({
    "font.family": "Arial", "font.size": 10, "axes.edgecolor": GRADE, "axes.labelcolor": TEXTO2,
    "xtick.color": TEXTO2, "ytick.color": TEXTO2, "axes.titlecolor": TEXTO, "axes.titlesize": 11,
    "axes.titleweight": "bold", "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRADE, "grid.linewidth": 0.8, "axes.axisbelow": True,
    "figure.dpi": 150, "savefig.bbox": "tight", "legend.frameon": False,
})

# ------------------------------------------------------------------ dados
medias = defaultdict(dict)
with open(os.path.join(RES, "medias.csv"), encoding="utf-8") as f:
    for r in csv.DictReader(f):
        medias[r["algoritmo"]][r["metrica"]] = (float(r["media"]), float(r["desvio_padrao"]))

series = defaultdict(lambda: defaultdict(list))
with open(os.path.join(RES, "series_temporais.csv"), encoding="utf-8") as f:
    for r in csv.DictReader(f):
        for k in ("segundo", "ocupacao", "blocos_livres", "maior_bloco_livre", "descartes_acumulados"):
            series[r["algoritmo"]][k].append(float(r[k]))


def barras(ax, metrica, titulo, fmt="{:.1f}", ylim=None):
    vals = [medias[a][metrica][0] for a in ALGS]
    dps = [medias[a][metrica][1] for a in ALGS]
    xs = range(len(ALGS))
    ax.bar(xs, vals, width=0.6, color=[CORES[a] for a in ALGS], edgecolor="white", linewidth=2,
           yerr=dps, error_kw=dict(ecolor=TEXTO2, elinewidth=1, capsize=3))
    for x, v, d in zip(xs, vals, dps):
        ax.text(x, v + d + (ax.get_ylim()[1] * 0.01), fmt.format(v).replace(".", ","), ha="center",
                va="bottom", fontsize=9, color=TEXTO)
    ax.set_xticks(list(xs), ALGS)
    ax.set_title(titulo, loc="left")
    ax.grid(axis="x", visible=False)
    if ylim:
        ax.set_ylim(*ylim)
    ax.margins(y=0.15)


# 1) painel de métricas (médias ± desvio padrão)
fig, axs = plt.subplots(2, 3, figsize=(13, 7))
barras(axs[0][0], "Taxa de sucesso (%)", "Taxa de sucesso (%)", ylim=(80, 95))
barras(axs[0][1], "Processos descartados", "Processos descartados")
barras(axs[0][2], "Ocupação média (%)", "Ocupação média da memória (%)")
barras(axs[1][0], "Blocos livres (média)", "Quantidade média de blocos livres")
barras(axs[1][1], "Maior bloco livre (média)", "Tamanho médio do maior bloco livre", fmt="{:.0f}")
barras(axs[1][2], "Blocos examinados/tentativa", "Blocos examinados por tentativa")
fig.suptitle("Médias de 100 execuções por algoritmo (barras de erro = desvio padrão)", x=0.01, ha="left",
             fontsize=13, fontweight="bold", color=TEXTO)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "painel_metricas.png"))
plt.close(fig)

# barras individuais (para relatório)
for metrica, nome, titulo, fmt in [
    ("Taxa de sucesso (%)", "taxa_sucesso", "Taxa de sucesso de alocação (%)", "{:.2f}"),
    ("Blocos examinados/tentativa", "blocos_examinados", "Blocos examinados por tentativa de alocação", "{:.1f}"),
    ("Maior bloco livre (média)", "maior_bloco", "Tamanho médio do maior bloco livre (unidades)", "{:.0f}"),
]:
    fig, ax = plt.subplots(figsize=(6.5, 3.6))
    barras(ax, metrica, titulo, fmt=fmt, ylim=(80, 94) if "Taxa" in metrica else None)
    fig.savefig(os.path.join(OUT, f"barra_{nome}.png"))
    plt.close(fig)


# 2) séries temporais
def linhas(chave, titulo, ylabel, arquivo):
    fig, ax = plt.subplots(figsize=(8, 4))
    for a in ALGS:
        s = series[a]
        ax.plot(s["segundo"], s[chave], color=CORES[a], linewidth=2, label=a)
    ax.set_title(titulo, loc="left")
    ax.set_xlabel("Tempo de simulação (s)")
    ax.set_ylabel(ylabel)
    ax.set_xlim(1, 100)
    ax.legend(loc="best", ncol=4)
    fig.savefig(os.path.join(OUT, arquivo))
    plt.close(fig)


linhas("ocupacao", "Ocupação da memória ao longo do tempo (média de 100 execuções)", "Ocupação (%)", "serie_ocupacao.png")
linhas("blocos_livres", "Quantidade de blocos livres ao longo do tempo", "Blocos livres", "serie_blocos_livres.png")
linhas("maior_bloco_livre", "Maior bloco livre ao longo do tempo", "Unidades", "serie_maior_bloco.png")
linhas("descartes_acumulados", "Processos descartados (acumulado)", "Processos", "serie_descartes.png")


# 3) mapa da memória (execução 1, fim do segundo t)
def carregar_trace(alg):
    with open(os.path.join(RES, f"trace_{alg.replace(' ', '').lower()}.json"), encoding="utf-8") as f:
        return json.load(f)


def mapa_memoria(t, arquivo):
    fig, axs = plt.subplots(4, 1, figsize=(12, 4.2))
    for ax, a in zip(axs, ALGS):
        seg = carregar_trace(a)["segundos"][t - 1]
        for ini, tam, pid in seg["mem"]:
            cor = CORES[a] if pid else "#f3f3f3"
            ax.add_patch(Rectangle((ini, 0), tam, 1, facecolor=cor, edgecolor="white", linewidth=1))
            if not pid and tam >= 25:
                ax.text(ini + tam / 2, 0.5, str(tam), ha="center", va="center", fontsize=7, color=TEXTO2)
        ax.set_xlim(0, 1000)
        ax.set_ylim(0, 1)
        ax.set_yticks([])
        ax.grid(False)
        for s in ax.spines.values():
            s.set_visible(False)
        ax.set_ylabel(a, rotation=0, ha="right", va="center", color=TEXTO, fontsize=10)
        ax.text(1005, 0.5, f"ocup. {seg['ocup']:.0f}% | {seg['livres']} buracos | maior {seg['maior']}",
                va="center", fontsize=8, color=TEXTO2)
        if ax is not axs[-1]:
            ax.set_xticks([])
    axs[-1].set_xlabel("Endereço de memória (cinza = bloco livre, número = tamanho do buraco)")
    fig.suptitle(f"Mapa da memória ao final do segundo {t} (execução 1, mesma sequência de processos)",
                 x=0.01, ha="left", fontsize=12, fontweight="bold", color=TEXTO)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, arquivo))
    plt.close(fig)


mapa_memoria(60, "mapa_memoria_t60.png")
mapa_memoria(100, "mapa_memoria_t100.png")
print("Gráficos gerados em", OUT)
