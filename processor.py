import pandas as pd

def processar_dados(dados):
    df = pd.DataFrame(dados)

    resumo = df.groupby(["carro", "linha", "tipo"]).agg({
        "quantidade": "sum",
        "valor_total": "sum"
    }).reset_index()

    return df, resumo