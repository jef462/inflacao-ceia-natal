import os
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

PROCESSED_DIR = os.path.join("data", "processed")
REPORTS_DIR = "reports"
os.makedirs(REPORTS_DIR, exist_ok=True)

# Estilo visual limpo
plt.rcParams["font.sans-serif"] = "DejaVu Sans"
plt.rcParams["axes.edgecolor"] = "#CCCCCC"
plt.rcParams["axes.linewidth"] = 0.8


def gerar_grafico_evolucao(df):
    fig, ax = plt.subplots(figsize=(11, 6), dpi=300)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")

    # Linhas principais
    ax.plot(df["data"], df["indice_salario_minimo"], label="Salário Mínimo (13º)", color="#1B9E77", linewidth=2.8)
    ax.plot(df["data"], df["indice_ceia"], label="Índice Ceia de Natal", color="#D95F02", linewidth=2.8)
    ax.plot(df["data"], df["ipca_geral"], label="IPCA Geral (Inflação Oficial)", color="#666666", linewidth=2.0, linestyle="--")

    # Anotações nos valores finais
    ult = df.iloc[-1]
    data_fim = ult["data"]

    ax.annotate(
        f"+{ult['indice_salario_minimo'] - 100:.1f}%",
        xy=(data_fim, ult["indice_salario_minimo"]),
        xytext=(8, 0), textcoords="offset points",
        color="#1B9E77", fontweight="bold", fontsize=10, va="center"
    )
    ax.annotate(
        f"+{ult['indice_ceia'] - 100:.1f}%",
        xy=(data_fim, ult["indice_ceia"]),
        xytext=(8, 4), textcoords="offset points",
        color="#D95F02", fontweight="bold", fontsize=10, va="center"
    )
    ax.annotate(
        f"+{ult['ipca_geral'] - 100:.1f}%",
        xy=(data_fim, ult["ipca_geral"]),
        xytext=(8, -8), textcoords="offset points",
        color="#666666", fontweight="bold", fontsize=9.5, va="center"
    )

    # Títulos e eixos
    ax.set_title(
        "Poder de Compra do 13º vs. Inflação da Ceia de Natal (2021–2026)",
        fontsize=14, fontweight="bold", loc="left", pad=22, color="#222222"
    )
    ax.text(
        0, 1.02,
        "Evolução acumulada em Base 100 (Jan/2021 = 100) | Fonte: IBGE (IPCA/SIDRA) e Banco Central (SGS)",
        transform=ax.transAxes, fontsize=9.5, color="#555555"
    )

    ax.set_ylabel("Índice (Jan/2021 = 100)", fontsize=10, color="#333333")
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.grid(axis="y", linestyle=":", alpha=0.6)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    # Margem à direita para os rótulos não ficarem cortados
    ax.set_xlim(df["data"].min(), data_fim + pd.Timedelta(days=180))
    ax.legend(frameon=False, loc="upper left", fontsize=10)

    plt.tight_layout()
    caminho = os.path.join(REPORTS_DIR, "01_evolucao_ceia_vs_13.png")
    plt.savefig(caminho, dpi=300)
    plt.close()
    print(f"Gráfico salvo em: {caminho}")


def gerar_grafico_ranking(df_ranking, ipca_acum, sm_acum):
    df_itens = df_ranking[df_ranking["item"] != "Índice geral"].sort_values("inflacao_acumulada_pct", ascending=True)

    fig, ax = plt.subplots(figsize=(11, 7), dpi=300)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")

    # Destaque a vermelho para itens acima do Salário Mínimo, laranja acima do IPCA, azul abaixo
    cores = []
    for val in df_itens["inflacao_acumulada_pct"]:
        if val > sm_acum:
            cores.append("#C0392B")  # Acima do 13º (perda real)
        elif val > ipca_acum:
            cores.append("#E67E22")  # Acima do IPCA
        else:
            cores.append("#34495E")  # Abaixo do IPCA

    barras = ax.barh(df_itens["item"], df_itens["inflacao_acumulada_pct"], color=cores, height=0.68)

    # Linhas verticais de referência
    ax.axvline(ipca_acum, color="#666666", linestyle="--", linewidth=1.4, label=f"IPCA Geral (+{ipca_acum:.1f}%)")
    ax.axvline(sm_acum, color="#1B9E77", linestyle="--", linewidth=1.6, label=f"Salário Mínimo (+{sm_acum:.1f}%)")

    # Valores na ponta de cada barra
    for barra in barras:
        largura = barra.get_width()
        desloc = 1.2 if largura >= 0 else -1.2
        alinh = "left" if largura >= 0 else "right"
        ax.text(
            largura + desloc,
            barra.get_y() + barra.get_height() / 2,
            f"{largura:+.1f}%",
            va="center", ha=alinh, fontsize=9.5, fontweight="bold", color="#222222"
        )

    ax.set_title(
        "Os Vilões da Ceia de Natal: Inflação Acumulada por Item (2021–2026)",
        fontsize=14, fontweight="bold", loc="left", pad=22, color="#222222"
    )
    ax.text(
        0, 1.02,
        "Vermelho: itens que subiram mais do que o Salário Mínimo | Fonte: IBGE (IPCA/SIDRA) e Banco Central",
        transform=ax.transAxes, fontsize=9.5, color="#555555"
    )

    ax.set_xlabel("Inflação Acumulada (%)", fontsize=10, color="#333333")
    ax.grid(axis="x", linestyle=":", alpha=0.5)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    max_val = df_itens["inflacao_acumulada_pct"].max()
    ax.set_xlim(min(0, df_itens["inflacao_acumulada_pct"].min() - 10), max_val + 14)
    ax.legend(frameon=False, loc="lower right", fontsize=10)

    plt.tight_layout()
    caminho = os.path.join(REPORTS_DIR, "02_ranking_viloes_ceia.png")
    plt.savefig(caminho, dpi=300)
    plt.close()
    print(f"Gráfico salvo em: {caminho}")


if __name__ == "__main__":
    df_serie = pd.read_csv(os.path.join(PROCESSED_DIR, "serie_base100.csv"), parse_dates=["data"])
    df_rank = pd.read_csv(os.path.join(PROCESSED_DIR, "ranking_itens.csv"))

    ult = df_serie.iloc[-1]
    ipca_final = ult["ipca_geral"] - 100
    sm_final = ult["indice_salario_minimo"] - 100

    gerar_grafico_evolucao(df_serie)
    gerar_grafico_ranking(df_rank, ipca_final, sm_final)
    print("Gráficos gerados com sucesso na pasta reports/!")