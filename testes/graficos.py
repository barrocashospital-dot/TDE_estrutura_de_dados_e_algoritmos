"""Gera os gráficos de crescimento do tempo a partir de resultados.csv.

Uso (a partir da raiz do projeto, depois do benchmark):
    python testes/graficos.py

Requer matplotlib (pip install matplotlib), usado só para desenhar;
nenhuma estrutura ou algoritmo do ERP depende dele.
Saídas em testes/graficos/:
  - crescimento_tempo.png : seis operações principais (figura do relatório);
  - todas_operacoes.png   : todos os cenários medidos.
"""
import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

RAIZ = os.path.dirname(os.path.abspath(__file__))
PASTA = os.path.join(RAIZ, "graficos")

# Preto e branco: as séries se distinguem pelo marcador (círculo cheio x
# quadrado vazado) e pelo traço (contínuo x tracejado).
ESTILO = {
    "base": dict(color="black", marker="o", linestyle="-",
                 markerfacecolor="black", label="Parte 1 (listas)"),
    "otimizada": dict(color="black", marker="s", linestyle="--",
                      markerfacecolor="white",
                      label="Parte 2 (AVL / Merge Sort)"),
}
TINTA = "black"
GRADE = "#cccccc"

PRINCIPAIS = [
    "Busca inexistente (1.000 consultas)",
    "Listagem por potência - aleatória",
    "Listagem por potência - já ordenada",
    "Atender todas as ordens",
    "Cadastro de ordens",
    "Remoção de todos os carregadores",
]


def ler():
    dados = {}
    with open(os.path.join(RAIZ, "resultados.csv"), encoding="utf-8") as f:
        for linha in csv.DictReader(f):
            serie = dados.setdefault(linha["operacao"],
                                     {"n": [], "base": [], "otimizada": []})
            serie["n"].append(int(linha["registros"]))
            serie["base"].append(float(linha["base_ms"]))
            serie["otimizada"].append(float(linha["otimizada_ms"]))
    return dados


def formatar_ms(valor, _):
    if valor >= 1:
        return f"{valor:,.0f}".replace(",", ".")
    return f"{valor:g}".replace(".", ",")


def painel(ax, titulo, serie):
    for versao in ("base", "otimizada"):
        ax.plot(serie["n"], serie[versao], linewidth=1.5, markersize=7,
                markeredgecolor="black", markeredgewidth=1.2,
                **ESTILO[versao])
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xticks(serie["n"])
    ax.set_xticklabels([f"{n:,}".replace(",", ".") for n in serie["n"]])
    ax.yaxis.set_major_formatter(FuncFormatter(formatar_ms))
    ax.set_title(titulo, fontsize=10, color=TINTA, loc="left")
    ax.set_xlabel("Registros (escala log)", fontsize=8, color=TINTA)
    ax.set_ylabel("Tempo (ms, escala log)", fontsize=8, color=TINTA)
    ax.grid(True, which="major", color=GRADE, linewidth=0.6)
    ax.minorticks_off()
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    for lado in ("left", "bottom"):
        ax.spines[lado].set_color(GRADE)
    ax.tick_params(colors=TINTA, labelsize=8)


def figura(dados, operacoes, colunas, arquivo):
    linhas = (len(operacoes) + colunas - 1) // colunas
    fig, eixos = plt.subplots(linhas, colunas,
                              figsize=(4.0 * colunas, 3.1 * linhas))
    eixos = eixos.flatten()
    for ax, nome in zip(eixos, operacoes):
        painel(ax, nome.replace(" (1.000 consultas)", "\n(1.000 consultas)")
               .replace(" - ", "\n"), dados[nome])
    for ax in eixos[len(operacoes):]:
        ax.axis("off")
    alca, rotulos = eixos[0].get_legend_handles_labels()
    fig.legend(alca, rotulos, loc="upper center", ncol=2, frameon=False,
               fontsize=9, labelcolor=TINTA)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    caminho = os.path.join(PASTA, arquivo)
    fig.savefig(caminho, dpi=200, facecolor="white")
    plt.close(fig)
    print(f"Gráfico salvo em {os.path.relpath(caminho)}")


def main():
    os.makedirs(PASTA, exist_ok=True)
    dados = ler()
    figura(dados, PRINCIPAIS, 3, "crescimento_tempo.png")
    figura(dados, list(dados), 4, "todas_operacoes.png")


if __name__ == "__main__":
    main()
