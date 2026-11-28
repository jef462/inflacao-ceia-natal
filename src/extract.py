import os
import requests
import pandas as pd

RAW_DIR = os.path.join("data", "raw")
os.makedirs(RAW_DIR, exist_ok=True)

HEADERS = {"User-Agent": "Mozilla/5.0"}

# Itens típicos da ceia de Natal + Índice Geral (nomes oficiais do IPCA/IBGE)
ITENS_CEIA = [
    "Índice geral",
    "Azeite de oliva",
    "Frango inteiro",
    "Carne suína",
    "Bacalhau",
    "Arroz",
    "Vinho",
    "Cerveja",
    "Refrigerante e água mineral",
    "Bolo",
    "Chocolate em barra e bombom",
    "Maçã",
    "Uva",
    "Pêssego",
]


def extrair_ipca_ceia():
    print("1/2 - Buscando catálogo de subitens do IPCA (IBGE SIDRA - Tabela 7060)...")
    url_catalogo = "https://apisidra.ibge.gov.br/values/t/7060/n1/all/v/63/p/last%201/c315/all"
    resp = requests.get(url_catalogo, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    dados_cat = resp.json()[1:]  # Pula o cabeçalho do SIDRA

    codigos_encontrados = {}
    for row in dados_cat:
        nome_completo = row["D4N"]
        # Remove numeração inicial (ex: "1101002.Arroz" -> "Arroz")
        nome_limpo = nome_completo.split(".", 1)[-1].strip()
        if nome_limpo in ITENS_CEIA:
            codigos_encontrados[row["D4C"]] = nome_limpo

    print(f"   -> {len(codigos_encontrados)} itens encontrados: {list(codigos_encontrados.values())}")

    lista_codigos = ",".join(codigos_encontrados.keys())
    url_serie = f"https://apisidra.ibge.gov.br/values/t/7060/n1/all/v/63/p/all/c315/{lista_codigos}"

    print("   -> Baixando série histórica mensal do IPCA...")
    resp_serie = requests.get(url_serie, headers=HEADERS, timeout=60)
    resp_serie.raise_for_status()
    dados_serie = resp_serie.json()[1:]

    df = pd.DataFrame(dados_serie)[["D3C", "D4C", "D4N", "V"]]
    df.columns = ["mes_codigo", "item_codigo", "item_nome", "variacao_mensal"]

    # Filtra a partir de janeiro de 2021 e limpa nomes/números
    df = df[df["mes_codigo"] >= "202101"].copy()
    df["item_nome"] = df["item_nome"].apply(lambda x: x.split(".", 1)[-1].strip())
    df["variacao_mensal"] = pd.to_numeric(df["variacao_mensal"], errors="coerce")
    df["data"] = pd.to_datetime(df["mes_codigo"], format="%Y%m")

    caminho_ipca = os.path.join(RAW_DIR, "ipca_ceia_raw.csv")
    df.to_csv(caminho_ipca, index=False, encoding="utf-8-sig")
    print(f"   -> Salvo em {caminho_ipca} ({len(df)} linhas)\n")


def extrair_salario_minimo():
    print("2/2 - Buscando histórico do Salário Mínimo (Banco Central - Série 1619)...")
    url_bcb = (
        "https://api.bcb.gov.br/dados/serie/bcdata.sgs.1619/dados"
        "?formato=json&dataInicial=01/01/2021&dataFinal=31/12/2026"
    )
    resp = requests.get(url_bcb, headers=HEADERS, timeout=30)
    resp.raise_for_status()

    df_sm = pd.DataFrame(resp.json())
    df_sm["data"] = pd.to_datetime(df_sm["data"], format="%d/%m/%Y")
    df_sm["valor"] = pd.to_numeric(df_sm["valor"], errors="coerce")

    caminho_sm = os.path.join(RAW_DIR, "salario_minimo_raw.csv")
    df_sm.to_csv(caminho_sm, index=False, encoding="utf-8-sig")
    print(f"   -> Salvo em {caminho_sm} ({len(df_sm)} linhas)\n")


if __name__ == "__main__":
    extrair_ipca_ceia()
    extrair_salario_minimo()
    print("Extração concluída com sucesso!")