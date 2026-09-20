def relatorio_por_carro(df):
    print("\n===== RELATÓRIO POR CARRO =====")

    agrupado = df.groupby("carro").agg({
        "quantidade": "sum",
        "valor_total": "sum"
    })

    for carro, dados in agrupado.iterrows():
        print(f"\nCarro: {carro}")
        print(f"Passageiros: {int(dados['quantidade'])}")
        print(f"Receita: R$ {dados['valor_total']:.2f}")


def relatorio_por_tipo(df):
    print("\n===== RELATÓRIO POR TIPO DE PASSAGEM =====")

    agrupado = df.groupby("tipo").agg({
        "quantidade": "sum",
        "valor_total": "sum"
    })

    for tipo, dados in agrupado.iterrows():
        print(f"\nTipo: {tipo}")
        print(f"Quantidade: {int(dados['quantidade'])}")
        print(f"Receita: R$ {dados['valor_total']:.2f}")


def relatorio_por_linha(df):
    print("\n===== RELATÓRIO POR LINHA =====")

    agrupado = df.groupby("linha").agg({
        "quantidade": "sum",
        "valor_total": "sum"
    })

    for linha, dados in agrupado.iterrows():
        # Remove o código numérico inicial (ex: 248 - )
        linha_formatada = linha.split(" - ", 1)[1] if " - " in linha else linha

        print(f"\nLinha: {linha_formatada}")
        print(f"Passageiros: {int(dados['quantidade'])}")
        print(f"Receita: R$ {dados['valor_total']:.2f}")


def relatorio_geral(df):
    total_pass = int(df["quantidade"].sum())
    total_valor = df["valor_total"].sum()

    print("\n===== RELATÓRIO GERAL =====")
    print(f"Total Passageiros: {total_pass}")
    print(f"Receita Total: R$ {total_valor:.2f}")


def ranking_linhas(df):
    print("\n===== RANKING DE LINHAS (POR RECEITA) =====")

    agrupado = df.groupby("linha").agg({
        "quantidade": "sum",
        "valor_total": "sum"
    }).reset_index()

    # Ordena pela receita (do maior para o menor)
    ranking = agrupado.sort_values(by="valor_total", ascending=False)

    for i, row in ranking.iterrows():
        posicao = ranking.index.get_loc(i) + 1

        print(f"\n{posicao}º - {row['linha']}")
        print(f"Passageiros: {int(row['quantidade'])}")
        print(f"Receita: R$ {row['valor_total']:.2f}")

def ranking_motoristas(df):
    print("\n===== RANKING DE MOTORISTAS =====")

    agrupado = df.groupby("motorista").agg({
        "quantidade": "sum",
        "valor_total": "sum"
    }).reset_index()

    ranking = agrupado.sort_values(by="valor_total", ascending=False)

    for i, row in ranking.iterrows():
        posicao = ranking.index.get_loc(i) + 1

        print(f"\n{posicao}º - {row['motorista']}")
        print(f"Passageiros: {int(row['quantidade'])}")
        print(f"Receita: R$ {row['valor_total']:.2f}")

def ranking_carros(df):
    print("\n===== RANKING DE CARROS =====")

    agrupado = df.groupby("carro").agg({
        "quantidade": "sum",
        "valor_total": "sum"
    }).reset_index()

    ranking = agrupado.sort_values(by="valor_total", ascending=False)

    for i, row in ranking.iterrows():
        posicao = ranking.index.get_loc(i) + 1

        print(f"\n{posicao}º - Carro {row['carro']}")
        print(f"Passageiros: {int(row['quantidade'])}")
        print(f"Receita: R$ {row['valor_total']:.2f}")

def mostrar_grafico(df):
    import matplotlib.pyplot as plt

    if df is None:
        print("Importe um PDF primeiro!")
        return

    agrupado = df.groupby("linha").agg({
        "quantidade": "sum",
        "valor_total": "sum"
    }).reset_index()

    top5 = agrupado.sort_values(by="valor_total", ascending=True).tail(5)

    plt.figure(figsize=(10, 6))

    bars = plt.barh(top5["linha"], top5["valor_total"])

    plt.title("TOP 5 LINHAS POR RECEITA", fontsize=14, fontweight="bold")
    plt.xlabel("Receita (R$)")
    plt.ylabel("Linhas")

    plt.gca().spines['top'].set_visible(False)
    plt.gca().spines['right'].set_visible(False)

    plt.grid(axis='x', linestyle='--', alpha=0.5)

    for bar in bars:
        valor = bar.get_width()
        plt.text(valor, bar.get_y() + bar.get_height()/2,
                 f'R$ {valor:.2f}',
                 va='center')

    plt.tight_layout()
    plt.show()


def grafico_pizza(df):
    import matplotlib.pyplot as plt

    if df is None:
        print("Importe um PDF primeiro!")
        return

    agrupado = df.groupby("tipo")["valor_total"].sum()

    plt.figure(figsize=(8, 8))

    plt.pie(
        agrupado,
        labels=agrupado.index,
        autopct='%1.1f%%',
        startangle=140,
        wedgeprops={'edgecolor': 'black'}
    )

    plt.title("DISTRIBUIÇÃO DE RECEITA POR TIPO", fontsize=14, fontweight="bold")

    plt.tight_layout()
    plt.show()