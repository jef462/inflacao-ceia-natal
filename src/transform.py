import os
import pandas as pd

RAW_DIR = os.path.join("data", "raw")
PROCESSED_DIR = os.path.join("data", "processed")
os.makedirs(PROCESSED_DIR, exist_ok=True)


def transformar_dados():
    print("1/3 - Carregando dados brutos...")
    df_ipca = pd.read_csv(os.path.join(RAW_DIR, "ipca_ceia_raw.csv"), parse_dates=["data"])
    df_sm = pd.read_csv(os.path.join(RAW_DIR, "salario_minimo_raw.csv"), parse_dates=["data"])

    # Ordena por data, remove nulos e elimina duplicados do IBGE
    df_ipca = df_ipca.dropna(subset=["variacao_mensal"]).sort_values(["item_nome", "item_codigo", "data"])
    df_ipca = df_ipca.drop_duplicates(subset=["data", "item_nome"], keep="first")

    print("2/3 - Calculando inflação acumulada (Base 100 em Jan/2021)...")
    df_ipca["fator"] = 1 + (df_ipca["variacao_mensal"] / 100.0)
    df_ipca["indice_base100"] = df_ipca.groupby("item_nome")["fator"].cumprod() * 100

    pivot_indices = df_ipca.pivot(index="data", columns="item_nome", values="indice_base100")

    colunas_ceia = [c for c in pivot_indices.columns if c != "Índice geral"]

    df_comparativo = pd.DataFrame(index=pivot_indices.index)
    df_comparativo["ipca_geral"] = pivot_indices["Índice geral"]
    df_comparativo["indice_ceia"] = pivot_indices[colunas_ceia].mean(axis=1)

    df_sm = df_sm.sort_values("data").set_index("data")
    df_comparativo = df_comparativo.join(df_sm[["valor"]].rename(columns={"valor": "salario_minimo"}), how="left")
    df_comparativo["salario_minimo"] = df_comparativo["salario_minimo"].ffill()

    sm_inicial = df_comparativo["salario_minimo"].iloc[0]
    df_comparativo["indice_salario_minimo"] = (df_comparativo["salario_minimo"] / sm_inicial) * 100

    df_comparativo["poder_compra_ceia"] = (
        df_comparativo["indice_salario_minimo"] / df_comparativo["indice_ceia"]
    ) * 100

    ultimo_mes = pivot_indices.index.max()
    ranking = (pivot_indices.loc[ultimo_mes] - 100).sort_values(ascending=False).reset_index()
    ranking.columns = ["item", "inflacao_acumulada_pct"]

    print("3/3 - Salvando bases tratadas em data/processed/...")
    caminho_serie = os.path.join(PROCESSED_DIR, "serie_base100.csv")
    caminho_ranking = os.path.join(PROCESSED_DIR, "ranking_itens.csv")

    df_comparativo.reset_index().to_csv(caminho_serie, index=False, encoding="utf-8-sig")
    ranking.to_csv(caminho_ranking, index=False, encoding="utf-8-sig")

    ult = df_comparativo.iloc[-1]
    print("\n" + "=" * 55)
    print(f"RESUMO EXECUTIVO (Jan/2021 até {ultimo_mes.strftime('%m/%Y')})")
    print("=" * 55)
    print(f"IPCA Geral acumulado:        +{ult['ipca_geral'] - 100:.2f}%")
    print(f"Índice Ceia acumulado:       +{ult['indice_ceia'] - 100:.2f}%")
    print(f"Salário Mínimo (13º):        +{ult['indice_salario_minimo'] - 100:.2f}%")
    print(f"Poder de compra da Ceia:      {ult['poder_compra_ceia'] - 100:+.2f}%")
    print("-" * 55)
    print("TOP 5 VILÕES DA CEIA:")
    for _, row in ranking[ranking["item"] != "Índice geral"].head(5).iterrows():
        print(f"  • {row['item']:<28} {row['inflacao_acumulada_pct']:+.2f}%")
    print("=" * 55)


if __name__ == "__main__":
    transformar_dados()