from extractor import extrair_dados_pdf
from processor import processar_dados
from reports import *
from utils import menu

dados = None
df = None

while True:
    menu()
    opcao = input("Escolha: ")

    if opcao == "1":
        caminho = input("Digite o caminho do PDF: ")
        dados = extrair_dados_pdf(caminho)
        df, resumo = processar_dados(dados)
        print("PDF importado e processado com sucesso!")

    elif opcao == "2":
        if df is None:
            print("Importe um PDF primeiro!")
            continue
        df.to_excel("saida.xlsx", index=False)
        print("Excel exportado com sucesso!")

    elif opcao == "3":
        if df is None:
            print("Importe um PDF primeiro!")
            continue
        relatorio_geral(df)

    elif opcao == "4":
        if df is None:
            print("Importe um PDF primeiro!")
            continue
        relatorio_por_linha(df)

    elif opcao == "5":
        if df is None:
            print("Importe um PDF primeiro!")
            continue
        mostrar_grafico(df)

    elif opcao == "6":
        if df is None:
            print("Importe um PDF primeiro!")
            continue
        grafico_pizza(df)

    elif opcao == "7":
        if df is None:
            print("Importe um PDF primeiro!")
            continue
        ranking_linhas(df)

    elif opcao == "8":
        if df is None:
            print("Importe um PDF primeiro!")
            continue

        agrupado = df.groupby("motorista").agg({
            "quantidade": "sum",
            "valor_total": "sum"
        }).reset_index()

        ranking = agrupado.sort_values(by="valor_total", ascending=False)

        print("\n===== RANKING MOTORISTAS =====")
        for i, row in ranking.iterrows():
            pos = ranking.index.get_loc(i) + 1
            print(f"\n{pos}º - {row['motorista']}")
            print(f"Passageiros: {int(row['quantidade'])}")
            print(f"Receita: R$ {row['valor_total']:.2f}")

    elif opcao == "9":
        if df is None:
            print("Importe um PDF primeiro!")
            continue

        agrupado = df.groupby("carro").agg({
            "quantidade": "sum",
            "valor_total": "sum"
        }).reset_index()

        ranking = agrupado.sort_values(by="valor_total", ascending=False)

        print("\n===== RANKING CARROS =====")
        for i, row in ranking.iterrows():
            pos = ranking.index.get_loc(i) + 1
            print(f"\n{pos}º - Carro {row['carro']}")
            print(f"Passageiros: {int(row['quantidade'])}")
            print(f"Receita: R$ {row['valor_total']:.2f}")

    elif opcao == "0":
        break