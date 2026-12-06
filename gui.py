# Bibliotecas padrão do Python
import json
import os
import sys
import tkinter as tk
from datetime import datetime
from tkinter import PhotoImage, filedialog, messagebox, ttk

# Bibliotecas externas
import matplotlib.pyplot as plt
import pandas as pd

# Módulos do próprio SIAOF
from extractor import extrair_dados_pdf, normalizar_linha
from processor import processar_dados
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from reports import *

df_bilhetagem = None
df_km = None
df_viagens = None
correcoes_km = []
correcoes_bilhetagem = []
correcoes_troca_veiculo = []
tema_escuro = False
nome_arquivo_pdf = ""
janela_relatorio_veiculo_diario = None
janela_relatorio_empresa_diario = None
janela_relatorio_linha_diario = None


def formatar_numero(valor):

    return (
        f"{valor:,.0f}"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )


def formatar_decimal(valor):

    return (
        f"{valor:,.2f}"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )


def resource_path(caminho_relativo):
    base_path = getattr(
        sys,
        "_MEIPASS",
        os.path.abspath(".")
    )

    return os.path.join(base_path, caminho_relativo)

def caminho_json():
    if getattr(sys, "frozen", False):
        pasta = os.path.dirname(sys.executable)
    else:
        pasta = os.path.dirname(os.path.abspath(__file__))

    return os.path.join(pasta, "correcoes_km.json")


def caminho_json_bilhetagem():
    if getattr(sys, "frozen", False):
        pasta = os.path.dirname(sys.executable)
    else:
        pasta = os.path.dirname(os.path.abspath(__file__))

    return os.path.join(pasta, "correcoes_bilhetagem.json")


def caminho_json_troca_veiculo():

    if getattr(sys, "frozen", False):
        pasta = os.path.dirname(sys.executable)
    else:
        pasta = os.path.dirname(os.path.abspath(__file__))

    return os.path.join(
        pasta,
        "correcoes_troca_veiculo.json"
    )


def centralizar_janela(janela, largura, altura):

    janela.update_idletasks()

    largura_tela = janela.winfo_screenwidth()
    altura_tela = janela.winfo_screenheight()

    x = (largura_tela // 2) - (largura // 2)
    y = (altura_tela // 2) - (altura // 2)

    janela.geometry(f"{largura}x{altura}+{x}+{y}")


def salvar_correcoes():

    with open(
        caminho_json(),
        "w",
        encoding="utf-8"
    ) as arquivo:

        json.dump(
            correcoes_km,
            arquivo,
            indent=4,
            ensure_ascii=False
        )


def salvar_correcoes_bilhetagem():

    with open(
        caminho_json_bilhetagem(),
        "w",
        encoding="utf-8"
    ) as arquivo:

        json.dump(
            correcoes_bilhetagem,
            arquivo,
            indent=4,
            ensure_ascii=False
        )


def carregar_correcoes():

    global correcoes_km

    if not os.path.exists(caminho_json()):
        with open(
            caminho_json(),
            "w",
            encoding="utf-8"
        ) as arquivo:
            json.dump([], arquivo, indent=4, ensure_ascii=False)

    with open(
        caminho_json(),
        "r",
        encoding="utf-8"
    ) as arquivo:

        correcoes_km = json.load(arquivo)


def carregar_correcoes_bilhetagem():

    global correcoes_bilhetagem

    if not os.path.exists(caminho_json_bilhetagem()):
        with open(
            caminho_json_bilhetagem(),
            "w",
            encoding="utf-8"
        ) as arquivo:
            json.dump([], arquivo, indent=4, ensure_ascii=False)

    with open(
        caminho_json_bilhetagem(),
        "r",
        encoding="utf-8"
    ) as arquivo:

        correcoes_bilhetagem = json.load(arquivo)


def salvar_correcoes_troca_veiculo():

    with open(
        caminho_json_troca_veiculo(),
        "w",
        encoding="utf-8"
    ) as arquivo:

        json.dump(
            correcoes_troca_veiculo,
            arquivo,
            indent=4,
            ensure_ascii=False
        )


def carregar_correcoes_troca_veiculo():

    global correcoes_troca_veiculo

    if not os.path.exists(
        caminho_json_troca_veiculo()
    ):

        with open(
            caminho_json_troca_veiculo(),
            "w",
            encoding="utf-8"
        ) as arquivo:

            json.dump(
                [],
                arquivo,
                indent=4,
                ensure_ascii=False
            )

    with open(
        caminho_json_troca_veiculo(),
        "r",
        encoding="utf-8"
    ) as arquivo:

        correcoes_troca_veiculo = json.load(
            arquivo
        )



def aplicar_correcoes_bilhetagem():


    if df_bilhetagem is None:
        return

    if not correcoes_bilhetagem:
        return

    for correcao in correcoes_bilhetagem:

        if correcao["tipo"] == "veiculo":

            filtro = (
                (df_bilhetagem["data"] == correcao["data"]) &
                (df_bilhetagem["carro"].astype(str) == str(correcao["carro_antigo"])) &
                (df_bilhetagem["Linha_Limpa"] == correcao["linha"])
            )

            print("\n===== DIAGNÓSTICO CORREÇÃO DE VEÍCULO =====")
            print("Data:", correcao["data"])
            print("Veículo antigo:", correcao["carro_antigo"])
            print("Linha:", correcao["linha"])
            print("Veículo novo:", correcao["carro_novo"])
            print("Registros encontrados:", filtro.sum())

            df_bilhetagem.loc[filtro, "carro"] = correcao["carro_novo"]

        elif correcao["tipo"] == "linha":

            filtro = (
                (df_bilhetagem["data"] == correcao["data"]) &
                (df_bilhetagem["carro"].astype(str) == str(correcao["carro"])) &
                (df_bilhetagem["Linha_Limpa"] == correcao["linha_antiga"])
            )

            print("\n===== DIAGNÓSTICO CORREÇÃO DE LINHA =====")
            print("Data:", correcao["data"])
            print("Carro:", correcao["carro"])
            print("Linha antiga:", correcao["linha_antiga"])
            print("Linha nova:", correcao["linha_nova"])
            print("Registros encontrados:", filtro.sum())

            df_bilhetagem.loc[filtro, "Linha_Limpa"] = correcao["linha_nova"]

            nova = str(correcao["linha_nova"])

            comparacao = nova

            if nova.startswith("U") and len(nova) == 5:
                comparacao = "A" + nova[1:4]

            df_bilhetagem.loc[filtro, "Linha_Comparacao"] = comparacao

        elif correcao["tipo"] == "empresa":

            filtro = (
                (df_bilhetagem["data"] == correcao["data"]) &
                (df_bilhetagem["carro"].astype(str) == str(correcao["carro"])) &
                (df_bilhetagem["Linha_Limpa"] == correcao["linha"]) &
                (df_bilhetagem["empresa"] == correcao["empresa_antiga"])
            )

            print("\n===== DIAGNÓSTICO CORREÇÃO DE EMPRESA =====")
            print("Data:", correcao["data"])
            print("Carro:", correcao["carro"])
            print("Linha:", correcao["linha"])
            print("Empresa antiga:", correcao["empresa_antiga"])
            print("Empresa nova:", correcao["empresa_nova"])
            print("Registros encontrados:", filtro.sum())

            df_bilhetagem.loc[filtro, "empresa"] = correcao["empresa_nova"]


        elif correcao["tipo"] == "data":

            filtro = (
                (df_bilhetagem["data"].astype(str) == str(correcao["data"])) &
                (df_bilhetagem["carro"].astype(str).str.strip() == str(correcao["carro"])) &
                (df_bilhetagem["cartao_motorista"].astype(str).str.strip() == str(correcao["cartao_motorista"])) &
                (df_bilhetagem["inicio_sessao"].astype(str) == str(correcao["inicio_sessao"])) &
                (df_bilhetagem["fim_sessao"].astype(str) == str(correcao["fim_sessao"])) &
                (df_bilhetagem["Linha_Limpa"].astype(str) == str(correcao["linha"]))
            )

            print("\n===== DIAGNÓSTICO CORREÇÃO DE DATA =====")
            print("Data original:", correcao["data"])
            print("Data nova:", correcao["data_nova"])
            print("Veículo:", correcao["carro"])
            print("Cartão:", correcao["cartao_motorista"])
            print("Início:", correcao["inicio_sessao"])
            print("Fim:", correcao["fim_sessao"])
            print("Linha:", correcao["linha"])
            print("Registros encontrados:", filtro.sum())

            if filtro.any():

                if "data_original" not in df_bilhetagem.columns:
                    df_bilhetagem["data_original"] = df_bilhetagem["data"]

                df_bilhetagem.loc[filtro, "data"] = correcao["data_nova"]


def mostrar_texto_scroll(titulo, texto):

    global janela_relatorio_veiculo_diario
    global janela_relatorio_empresa_diario
    global janela_relatorio_linha_diario

    janela_texto = tk.Toplevel()
    janela_texto.title(titulo)

    if titulo in (
        "Relatório por Veículo",
        "Relatório Veículo Diário"
    ):
        janela_relatorio_veiculo_diario = janela_texto

    elif titulo == "Relatório Empresa Diário":
        janela_relatorio_empresa_diario = janela_texto

    elif titulo == "Relatório Linha Diário":
        janela_relatorio_linha_diario = janela_texto


    largura = 800
    altura = 500

    screen_width = janela.winfo_screenwidth()
    screen_height = janela.winfo_screenheight()

    x = (screen_width // 2) - (largura // 2)
    y = (screen_height // 2) - (altura // 2)

    janela_texto.geometry(f"{largura}x{altura}+{x}+{y}")
    janela_texto.configure(bg="#f4f6f8")

    frame = tk.Frame(janela_texto)
    frame.pack(fill="both", expand=True)

    scrollbar = tk.Scrollbar(frame)
    scrollbar.pack(side="right", fill="y")

    text_area = tk.Text(
        frame,
        wrap="word",
        yscrollcommand=scrollbar.set,
        font=("Arial", 10)
    )
    text_area.pack(side="left", fill="both", expand=True)

    scrollbar.config(command=text_area.yview)

    text_area.insert("1.0", texto)
    text_area.config(state="disabled")


def importar_bilhetagem():
    global df_bilhetagem, nome_arquivo_pdf

    caminho = filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf")])

    if not caminho:
        return

    import os
    nome_arquivo_pdf = os.path.basename(caminho)

    dados = extrair_dados_pdf(caminho)
    df, _ = processar_dados(dados)

    df_bilhetagem = df

    df_bilhetagem["Linha_Limpa"] = (
        df_bilhetagem["linha"]
        .apply(normalizar_linha)
    )

    df_bilhetagem["Linha_Comparacao"] = (
        df_bilhetagem["Linha_Limpa"]
        .apply(normalizar_linha)
    )

    aplicar_correcoes_bilhetagem()
    atualizar_sistema()
    habilitar_botoes()

    total_registros = len(df)
    receita_total = df["valor_total"].sum()
    total_carros = df["carro"].nunique()
    total_linhas = df["linha"].nunique()

    registros_formatados = f"{total_registros:,}".replace(",", ".")

    receita_formatada = f"{receita_total:,.2f}"
    receita_formatada = receita_formatada.replace(",", "X")
    receita_formatada = receita_formatada.replace(".", ",")
    receita_formatada = receita_formatada.replace("X", ".")

    info_var.set(
        f"📊 Registros: {registros_formatados} | 🚌 Carros: {total_carros}\n"
        f"💰 Receita: R$ {receita_formatada} | 🛣️ Linhas: {total_linhas}"
    )

    habilitar_botoes()

    messagebox.showinfo("Sucesso", "PDF importado com sucesso!")


def importar_km():
    global df_km

    caminhos = filedialog.askopenfilenames(
        title="Selecione os arquivos KM Urbano e Semiurbano",
        filetypes=[("Arquivos CSV", "*.csv")]
    )

    if not caminhos:
        return

    try:
        lista_dfs = []

        for caminho in caminhos:

            novo_df = pd.read_csv(
                caminho,
                sep=";",
                encoding="utf-8-sig"
            )

            # Remove espaços e possíveis caracteres extras
            novo_df.columns = (
                novo_df.columns.astype(str).str.strip()
            )

            # Reconhece os cabeçalhos dos relatórios antigos
            # e também os novos relatórios de novembro
            mapa_colunas = {
                "Veículo": "Veiculo",
                "Distância Percorrida": "Distancia",
                "Km Consolidado": "KM Viagens",
                "Km Ocioso": "KM Ociosa"
            }

            novo_df = novo_df.rename(columns=mapa_colunas)

            colunas_obrigatorias = [
                "Data",
                "Empresa",
                "Veiculo",
                "Distancia",
                "KM Viagens",
                "KM Ociosa"
            ]

            faltantes = [
                coluna for coluna in colunas_obrigatorias
                if coluna not in novo_df.columns
            ]

            if faltantes:
                raise ValueError(
                    f"Arquivo {os.path.basename(caminho)} "
                    f"sem as colunas: {faltantes}"
                )

            lista_dfs.append(novo_df)

        # Junta os arquivos urbano e semiurbano
        km_novos = pd.concat(
            lista_dfs,
            ignore_index=True
        )

        # Normaliza as datas
        km_novos["Data"] = pd.to_datetime(
            km_novos["Data"],
            dayfirst=True,
            errors="coerce"
        ).dt.strftime("%d/%m/%Y")

        if km_novos["Data"].isna().any():
            raise ValueError(
                "Existem datas inválidas nos arquivos de KM."
            )

        # Normaliza os códigos dos veículos
        km_novos["Veiculo_Limpo"] = (
            km_novos["Veiculo"]
            .astype(str)
            .str.extract(r'(\d+)')[0]
        )

        if km_novos["Veiculo_Limpo"].isna().any():
            raise ValueError(
                "Existem veículos sem identificação válida."
            )

        # Converte os campos de quilometragem
        for coluna in ["Distancia", "KM Viagens", "KM Ociosa"]:

            km_novos[coluna] = (
                km_novos[coluna]
                .astype(str)
                .str.strip()
            )

            # NPC significa KM Ociosa igual a zero
            if coluna == "KM Ociosa":
                km_novos[coluna] = (
                    km_novos[coluna]
                    .str.upper()
                    .replace("NPC", "0")
                )

            km_novos[coluna] = pd.to_numeric(
                km_novos[coluna],
                errors="coerce"
            )

            if km_novos[coluna].isna().any():
                raise ValueError(
                    f"Existem valores inválidos na coluna {coluna}."
                )

        # Verifica duplicidade por data e veículo
        duplicados = km_novos.duplicated(
            subset=["Data", "Veiculo_Limpo"],
            keep=False
        )

        if duplicados.any():
            detalhes = km_novos.loc[
                duplicados,
                ["Data", "Veiculo", "Empresa"]
            ]

            raise ValueError(
                "Foram encontrados veículos duplicados "
                "na mesma data entre os arquivos:\n\n"
                + detalhes.to_string(index=False)
            )

        # Preserva períodos anteriores e substitui
        # somente as datas presentes nos novos arquivos
        datas_novas = km_novos["Data"].unique()

        if df_km is not None and not df_km.empty:

            datas_antigas = pd.to_datetime(
                df_km["Data"],
                dayfirst=True,
                errors="coerce"
            ).dt.strftime("%d/%m/%Y")

            df_km = df_km.loc[
                ~datas_antigas.isin(datas_novas)
            ].copy()

            df_km = pd.concat(
                [df_km, km_novos],
                ignore_index=True
            )

        else:
            df_km = km_novos.copy()

        df_km = df_km.reset_index(drop=True)

        total_registros = len(df_km)
        total_carros = df_km["Veiculo_Limpo"].nunique()
        total_datas = df_km["Data"].nunique()

        messagebox.showinfo(
            "Sucesso",
            "Arquivos de KM importados!\n\n"
            f"Arquivos selecionados: {len(caminhos)}\n"
            f"Datas atualizadas: {len(datas_novas)}\n"
            f"Total de registros: {total_registros}\n"
            f"Veículos únicos: {total_carros}\n"
            f"Datas na base: {total_datas}"
        )

    except Exception as erro:
        messagebox.showerror(
            "Erro na importação de KM",
            str(erro)
        )


def criar_base_bilhetagem():


    if df_bilhetagem is None:
        return None

    dados = df_bilhetagem.copy()

    # ==========================================
    # PASSAGEIRO EQUIVALENTE
    # ==========================================
    #
    # Regras:
    # - Somente aplicações com valor > 0 entram
    # - ESTUDANTES = quantidade / 2
    # - ESTUDANTIL TDV = não entra
    # - Demais aplicações com valor > 0 = quantidade
    # - Aplicações com valor = 0 = não entram
    #

    dados["Passageiros_Equivalentes"] = 0.0

    filtro_valor = dados["valor_total"] > 0

    filtro_estudantes = (
        dados["tipo"]
        .astype(str)
        .str.upper()
        .str.strip()
        == "ESTUDANTES"
    )

    filtro_estudantil_tdv = (
        dados["tipo"]
        .astype(str)
        .str.upper()
        .str.strip()
        == "ESTUDANTIL TDV"
    )

    # ESTUDANTES → meia passagem
    dados.loc[
        filtro_valor
        & filtro_estudantes
        & ~filtro_estudantil_tdv,
        "Passageiros_Equivalentes"
    ] = (
        dados.loc[
            filtro_valor
            & filtro_estudantes
            & ~filtro_estudantil_tdv,
            "quantidade"
        ] / 2
    )

    # Demais aplicações pagantes
    dados.loc[
        filtro_valor
        & ~filtro_estudantes
        & ~filtro_estudantil_tdv,
        "Passageiros_Equivalentes"
    ] = dados.loc[
        filtro_valor
        & ~filtro_estudantes
        & ~filtro_estudantil_tdv,
        "quantidade"
    ]

    # ==========================================
    # CONSOLIDAÇÃO
    # ==========================================

    base = (
        dados
        .groupby(
            [
                "empresa",
                "data",
                "carro",
                "Linha_Limpa",
                "Linha_Comparacao"
            ],
            as_index=False
        )
        .agg({
            "quantidade": "sum",
            "valor_total": "sum",
            "Passageiros_Equivalentes": "sum"
        })
    )

    return base


def aplicar_trocas_veiculo_viagens(base):

    if base is None:
        return base

    if not correcoes_troca_veiculo:
        return base

    base = base.copy()

    for correcao in correcoes_troca_veiculo:

        data = str(correcao["data"])
        veiculo_1 = str(correcao["veiculo_1"])
        veiculo_2 = str(correcao["veiculo_2"])

        filtro_data = (
            base["Data"].astype(str) == data
        )

        filtro_1 = (
            filtro_data
            & (
                base["Veiculo_Limpo"].astype(str)
                == veiculo_1
            )
        )

        filtro_2 = (
            filtro_data
            & (
                base["Veiculo_Limpo"].astype(str)
                == veiculo_2
            )
        )

        # Usa um valor temporário para evitar
        # que uma troca sobrescreva a outra.

        base.loc[
            filtro_1,
            "Veiculo_Limpo"
        ] = "__TROCA_TEMP__"

        base.loc[
            filtro_2,
            "Veiculo_Limpo"
        ] = veiculo_1

        base.loc[
            base["Veiculo_Limpo"].astype(str)
            == "__TROCA_TEMP__",
            "Veiculo_Limpo"
        ] = veiculo_2

    return base


def criar_base_viagens():


    if df_viagens is None:
        return None

    base = df_viagens.copy()

    # ==========================================
    # APLICA TROCAS DE VEÍCULO
    # ==========================================

    base = aplicar_trocas_veiculo_viagens(base)


    # ==========================================
    # APLICA AS MESMAS TROCAS AO RELATÓRIO KM
    # ==========================================

    km_corrigido = aplicar_trocas_veiculo_viagens(
        df_km
    )


    # ==========================================
    # VERIFICA DUPLICIDADE DE VEÍCULO POR DATA
    # ==========================================

    duplicados_km = km_corrigido.duplicated(
        subset=["Data", "Veiculo_Limpo"],
        keep=False
    )

    if duplicados_km.any():

        detalhes = km_corrigido.loc[
            duplicados_km,
            [
                "Data",
                "Veiculo",
                "Veiculo_Limpo",
                "Distancia",
                "KM Ociosa"
            ]
        ]

        raise ValueError(
            "Foram encontrados veículos duplicados "
            "na mesma data após aplicar as trocas.\n\n"
            "O cruzamento entre KM e viagens foi interrompido "
            "para evitar duplicação dos resultados.\n\n"
            f"{detalhes.to_string(index=False)}"
        )


    # Junta a distância usando os veículos corrigidos
    base = base.merge(
        km_corrigido[
            [
                "Data",
                "Veiculo_Limpo",
                "Distancia",
                "KM Ociosa"
            ]
        ],
        on=[
            "Data",
            "Veiculo_Limpo"
        ],
        how="left"
    )

    # Converte KM Ociosa para número
    base["KM Ociosa"] = (
        base["KM Ociosa"]
        .replace("NPC", 0)
    )

    base["KM Ociosa"] = pd.to_numeric(
        base["KM Ociosa"],
        errors="coerce"
    ).fillna(0)

    # Soma do KM Executado por veículo
    base["Km_Executado_Total"] = (
        base
        .groupby(
            ["Data", "Veiculo_Limpo"]
        )["Total Km Executados"]
        .transform("sum")
    )

    # Percentual que cada linha representa no total do veículo
    base["Percentual"] = (
        base["Total Km Executados"] /
        base["Km_Executado_Total"]
    )

    # Quantas linhas diferentes o veículo operou no dia
    base["Qtd_Linhas"] = (
        base
        .groupby(
            ["Data", "Veiculo_Limpo"]
        )["Linha"]
        .transform("nunique")
    )

    # Distância definitiva
    base["Distancia_Final"] = base["Distancia"]

    # Veículos com mais de uma linha
    mask = base["Qtd_Linhas"] > 1

    base.loc[mask, "Distancia_Final"] = (
        base.loc[mask, "Total Km Executados"] +
        (
            base.loc[mask, "KM Ociosa"] *
            base.loc[mask, "Percentual"]
        )
    )

    # Cria uma coluna para comparação
    base["Linha_Comparacao"] = (
        base["Linha"]
        .apply(normalizar_linha)
    )

    print("\n===== TESTE TROCA DE VEÍCULOS =====")

    for data in ["01/10/2026", "02/10/2026"]:

        teste = base[
            (base["Data"].astype(str) == data)
            &
            (
                base["Veiculo_Limpo"].astype(str)
                .isin(["300255", "300268"])
            )
        ]

        print(f"\nDATA: {data}")

        print(
            teste[
                [
                    "Data",
                    "Veiculo_Limpo",
                    "Linha",
                    "Total Viagens",
                    "Total Km Executados",
                    "Distancia",
                    "KM Ociosa",
                    "Distancia_Final"
                ]
            ].to_string(index=False)
        )



    # ==========================================
    # DIAGNÓSTICO TEMPORÁRIO - TROCA DE VEÍCULOS
    # ==========================================

    datas_teste = ["01/10/2026", "02/10/2026"]
    veiculos_teste = ["300255", "300268"]

    print("\n========== DIAGNÓSTICO TROCA DE VEÍCULOS ==========")

    for data_teste in datas_teste:

        print(f"\nDATA: {data_teste}")

        # 1. Viagens originais, antes da troca
        filtro_viagens = (
            df_viagens["Data"].astype(str).eq(data_teste)
            & df_viagens["Veiculo_Limpo"].astype(str).isin(veiculos_teste)
        )

        print("\n--- VIAGENS ORIGINAIS (ANTES DA TROCA) ---")

        print(
            df_viagens.loc[
                filtro_viagens,
                [
                    "Data",
                    "Veículo",
                    "Veiculo_Limpo",
                    "Linha",
                    "Total Viagens",
                    "Total Km Executados"
                ]
            ].to_string(index=False)
        )

        # 2. KM original, antes de qualquer associação
        filtro_km = (
            df_km["Data"].astype(str).eq(data_teste)
            & df_km["Veiculo_Limpo"].astype(str).isin(veiculos_teste)
        )

        print("\n--- KM ORIGINAL ---")

        print(
            df_km.loc[
                filtro_km,
                [
                    "Data",
                    "Veiculo",
                    "Veiculo_Limpo",
                    "Distancia",
                    "KM Ociosa"
                ]
            ].to_string(index=False)
        )

        # 3. Base já processada, com a troca aplicada
        filtro_final = (
            base["Data"].astype(str).eq(data_teste)
            & base["Veiculo_Limpo"].astype(str).isin(veiculos_teste)
        )

        print("\n--- BASE APÓS A TROCA E A JUNÇÃO ---")

        print(
            base.loc[
                filtro_final,
                [
                    "Data",
                    "Veiculo_Limpo",
                    "Linha",
                    "Total Viagens",
                    "Total Km Executados",
                    "Distancia",
                    "KM Ociosa",
                    "Distancia_Final"
                ]
            ].to_string(index=False)
        )

    print("\n========== FIM DO DIAGNÓSTICO ==========\n")



    return base


def conferencia_bilhetagem_viagens():

    base_bil = criar_base_bilhetagem()
    base_via = criar_base_viagens()

    if base_bil is None or base_via is None:
        return

    bil_chaves = set(
        zip(
            base_bil["data"].astype(str),
            base_bil["carro"].astype(str),
            base_bil["Linha_Comparacao"].astype(str)        )
    )

    via_chaves = set(
        zip(
            base_via["Data"].astype(str),
            base_via["Veiculo_Limpo"].astype(str),
            base_via["Linha_Comparacao"].astype(str)
        )
    )

    # Adiciona viagens corrigidas manualmente

    for correcao in correcoes_km:

        data = str(correcao["data"])
        carro = str(correcao["carro"])

        linha = correcao.get("linha", None)

        linhas_encontradas = base_bil[
            (base_bil["data"].astype(str) == data)
            &
            (base_bil["carro"].astype(str) == carro)
        ]

        if linha is not None:
            linhas_encontradas = linhas_encontradas[
                linhas_encontradas["Linha_Limpa"] == linha
            ]

        for _, linha_bil in linhas_encontradas.iterrows():

            via_chaves.add(
                (
                    data,
                    carro,
                    str(linha_bil["Linha_Limpa"])
                )
            )

    conciliados = bil_chaves.intersection(via_chaves)

    somente_bilhetagem = bil_chaves - via_chaves

    somente_viagens = via_chaves - bil_chaves

    # ==========================================
    # DETALHAMENTO FINANCEIRO
    # ==========================================

    registros_somente_bilhetagem = base_bil[
        base_bil.apply(
            lambda linha: (
                str(linha["data"]),
                str(linha["carro"]),
                str(linha["Linha_Comparacao"])
            ) in somente_bilhetagem,
            axis=1
        )
    ].copy()

    receita_nao_conciliada = (
        registros_somente_bilhetagem["valor_total"].sum()
    )


    km_chaves = set(
        zip(
            df_km["Data"].astype(str),
            df_km["Veiculo_Limpo"].astype(str)
        )
    )

    somente_bilhetagem_com_km = []

    for data, carro, linha in somente_bilhetagem:

        if (data, carro) in km_chaves:
            somente_bilhetagem_com_km.append(
                (data, carro, linha)
            )

    somente_bilhetagem_sem_km = []

    for data, carro, linha in somente_bilhetagem:

        if (data, carro) not in km_chaves:
            somente_bilhetagem_sem_km.append(
                (data, carro, linha)
            )


    texto = ""
    texto += "RELATÓRIO BILHETAGEM X VIAGENS\n\n"

    texto += "RESUMO\n"
    texto += "--------------------------------\n"

    texto += (
        f"Registros Bilhetagem: "
        f"{len(bil_chaves)}\n"
    )

    texto += (
        f"Registros Viagens: "
        f"{len(via_chaves)}\n"
    )

    texto += (
        f"Conciliados: "
        f"{len(conciliados)}\n"
    )

    texto += (
        f"Somente Bilhetagem: "
        f"{len(somente_bilhetagem)}\n"
    )

    texto += (
        f"Somente Viagens: "
        f"{len(somente_viagens)}\n"
    )


    texto += "\n"
    texto += "FINANCEIRO DOS REGISTROS NÃO CONCILIADOS\n"
    texto += "--------------------------------\n"

    texto += (
        f"Receita somente Bilhetagem: "
        f"R$ {formatar_decimal(receita_nao_conciliada)}\n"
    )


    texto += "\n"
    texto += "DETALHAMENTO DOS REGISTROS\n"
    texto += "--------------------------------\n"

    for _, registro in registros_somente_bilhetagem.sort_values(
        ["data", "carro", "Linha_Comparacao"]
    ).iterrows():

        texto += (
            f"{registro['data']} - "
            f"Carro: {registro['carro']} - "
            f"Linha: {registro['Linha_Comparacao']} - "
            f"Receita: R$ {formatar_decimal(registro['valor_total'])}\n"
        )

    texto += (
        f"\nTotal financeiro: "
        f"R$ {formatar_decimal(receita_nao_conciliada)}\n"
    )


    texto += "\nSOMENTE BILHETAGEM COM KM\n"
    texto += "--------------------------------\n"

    for data, carro, linha in sorted(
        somente_bilhetagem_com_km
    ):
        texto += (
            f"{data} - "
            f"{carro} - "
            f"{linha}\n"
        )

    texto += (
        f"\nTotal: "
        f"{len(somente_bilhetagem_com_km)}\n"
    )

    texto += "\nSOMENTE BILHETAGEM SEM KM\n"
    texto += "--------------------------------\n"

    for data, carro, linha in sorted(
        somente_bilhetagem_sem_km
    ):
        texto += (
            f"{data} - "
            f"{carro} - "
            f"{linha}\n"
        )

    texto += (
        f"\nTotal: "
        f"{len(somente_bilhetagem_sem_km)}\n"
    )


    texto += "\nSOMENTE BILHETAGEM\n"
    texto += "--------------------------------\n"

    for data, carro, linha in sorted(somente_bilhetagem):
        texto += f"{data} - {carro} - {linha}\n"

    texto += f"\nTotal: {len(somente_bilhetagem)}\n"


    texto += "\nSOMENTE VIAGENS\n"
    texto += "--------------------------------\n"

    for data, carro, linha in sorted(somente_viagens):
        texto += f"{data} - {carro} - {linha}\n"

    texto += f"\nTotal: {len(somente_viagens)}\n"

    mostrar_texto_scroll(
        "Bilhetagem x Viagens",
        texto
    )


def criar_base_operacional():

    base_bil = criar_base_bilhetagem()
    base_via = criar_base_viagens()

    if base_bil is None or base_via is None:
        return None

    print(f"Receita Bilhetagem: {base_bil['valor_total'].sum():.2f}")

    comparacao = pd.merge(
        base_bil,
        base_via,
        left_on=[
            "data",
            "carro",
            "Linha_Comparacao"
        ],
        right_on=[
            "Data",
            "Veiculo_Limpo",
            "Linha_Comparacao"
        ],
        how="left",
        indicator=True
    )

    nao_encontrados = comparacao[
        comparacao["_merge"] == "left_only"
    ]

    df_base_operacional = pd.merge(
        base_bil,
        base_via,
        left_on=[
            "data",
            "carro",
            "Linha_Comparacao"
        ],
        right_on=[
            "Data",
            "Veiculo_Limpo",
            "Linha_Comparacao"
        ],
        how="inner"
    )

    print("\n===== DIAGNÓSTICO BASE OPERACIONAL =====")
    print("Base Bilhetagem:", len(base_bil))
    print("Base Viagens:", len(base_via))
    print("Após INNER MERGE:", len(df_base_operacional))

    print("\nReceita Bilhetagem:",
        base_bil["valor_total"].sum())

    print("Receita após MERGE:",
        df_base_operacional["valor_total"].sum())

    print("Diferença:",
        base_bil["valor_total"].sum()
        - df_base_operacional["valor_total"].sum())


    print("\n===== CHAVES DA BILHETAGEM QUE NÃO ENTRARAM =====")

    chaves_bil = set(
        zip(
            base_bil["data"].astype(str),
            base_bil["carro"].astype(str),
            base_bil["Linha_Comparacao"].astype(str)
        )
    )

    chaves_base = set(
        zip(
            df_base_operacional["data"].astype(str),
            df_base_operacional["carro"].astype(str),
            df_base_operacional["Linha_Comparacao"].astype(str)
        )
    )

    faltantes = chaves_bil - chaves_base

    for chave in sorted(faltantes):
        print(chave)

    print("TOTAL FALTANTES:", len(faltantes))


    print("\n===== VALORES DOS REGISTROS FALTANTES =====")

    total_faltante = 0

    for data, carro, linha in sorted(faltantes):

        registros = base_bil[
            (base_bil["data"].astype(str) == data)
            & (base_bil["carro"].astype(str) == carro)
            & (base_bil["Linha_Comparacao"].astype(str) == linha)
        ]

        for _, registro in registros.iterrows():

            valor = float(registro["valor_total"])
            total_faltante += valor

            print(
                f"{data} | {carro} | {linha} | "
                f"R$ {valor:.2f}"
            )

    print(
        f"\nTOTAL DOS FALTANTES: R$ {total_faltante:.2f}"
    )


    # ==========================================
    # APLICA CORREÇÕES MANUAIS DE KM/VIAGENS
    # ==========================================

    # 1. Primeiro, aplica as correções nos registros
    # que JÁ estão na Base Operacional
    for correcao in correcoes_km:

        filtro = (
            (df_base_operacional["data"].astype(str) == str(correcao["data"]))
            &
            (df_base_operacional["carro"].astype(str) == str(correcao["carro"]))
            &
            (
                df_base_operacional["Linha_Comparacao"].astype(str).str.upper()
                == str(correcao.get("linha", "")).upper()
            )
        )

        df_base_operacional.loc[filtro, "Total Viagens"] = correcao["viagens"]
        df_base_operacional.loc[filtro, "Distancia_Final"] = correcao["km"]


    # 2. Agora identifica os registros da Bilhetagem
    # que NÃO entraram no INNER MERGE
    nao_encontrados = comparacao[
        comparacao["_merge"] == "left_only"
    ]


    # 3. Para esses registros que ficaram fora,
    # verifica se existe uma correção manual
    for _, registro in nao_encontrados.iterrows():

        for correcao in correcoes_km:

            if (
                str(registro["data"]) == str(correcao["data"])
                and str(registro["carro"]) == str(correcao["carro"])
                and str(registro["Linha_Comparacao"]).upper()
                    == str(correcao.get("linha", "")).upper()
            ):

                novo = registro.to_dict()

                novo["Total Viagens"] = correcao["viagens"]
                novo["Distancia_Final"] = correcao["km"]

                df_base_operacional = pd.concat(
                    [
                        df_base_operacional,
                        pd.DataFrame([novo])
                    ],
                    ignore_index=True
                )

                break


    df_base_operacional = df_base_operacional[
        [
            "empresa",
            "data",
            "carro",
            "Linha_Limpa",
            "quantidade",
            "Passageiros_Equivalentes",
            "valor_total",
            "Total Viagens",
            "Distancia_Final"
        ]
    ]

    df_base_operacional.columns = [
        "Empresa",
        "Data",
        "Carro",
        "Linha",
        "Passageiros",
        "Passageiro_Equivalente",
        "Receita",
        "Viagens",
        "Distancia"
    ]

    km = (
        df_km
        .groupby("Veiculo_Limpo", as_index=False)
        .agg({"Distancia": "sum"})
    )

    base = (
        df_base_operacional
        .groupby("Carro", as_index=False)
        .agg({"Distancia": "sum"})
    )

    comparacao = km.merge(
        base,
        left_on="Veiculo_Limpo",
        right_on="Carro",
        how="left",
        suffixes=("_KM", "_BASE")
    )

    print(f"Base Operacional: {len(df_base_operacional)} registros")
    print(f"Receita Base Operacional: {df_base_operacional['Receita'].sum():.2f}")

    print("\n===== COLUNAS DA BASE OPERACIONAL =====")
    print(df_base_operacional.columns.tolist())

    print("\n===== AMOSTRA DA BASE OPERACIONAL =====")
    print(df_base_operacional[
        ["Empresa", "Data", "Carro", "Linha", "Viagens", "Distancia"]
    ].head(10).to_string(index=False))


    return df_base_operacional


def atualizar_sistema():

    global janela_relatorio_veiculo_diario
    global janela_relatorio_empresa_diario
    global janela_relatorio_linha_diario

    """
    Recalcula todas as bases do sistema.
    """

    criar_base_bilhetagem()
    criar_base_viagens()
    criar_base_operacional()

    if janela_relatorio_veiculo_diario is not None:
        janela_relatorio_veiculo_diario.destroy()
        janela_relatorio_veiculo_diario = None
        relatorio_veiculo_diario()

    if janela_relatorio_empresa_diario is not None:
        janela_relatorio_empresa_diario.destroy()
        janela_relatorio_empresa_diario = None
        relatorio_empresa_diario()

    if janela_relatorio_linha_diario is not None:
        janela_relatorio_linha_diario.destroy()
        janela_relatorio_linha_diario = None
        relatorio_linha_diario()


def relatorio_veiculo_diario_versao_antiga():

    df = criar_base_operacional()

    if df is None:
        return

    linha_principal = criar_linha_principal()


    relatorio = (
        df
        .groupby(
            ["Data", "Carro"],
            as_index=False
        )
        .agg({
            "Passageiros": "sum",
            "Receita": "sum",
            "Viagens": "sum",
            "Distancia": "sum"
        })
    )

    relatorio = relatorio.merge(
        linha_principal[
            [
                "Data",
                "Carro",
                "Empresa",
                "Linha",
                "Qtd_Linhas"
            ]
        ],
        on=["Data", "Carro"],
        how="left"
    )

    relatorio["IPK"] = (
        relatorio["Passageiros"] /
        relatorio["Distancia"]
    ).round(2)

    relatorio["Pass_Viagem"] = (
        relatorio["Passageiros"] /
        relatorio["Viagens"]
    ).round(2)

    relatorio["Receita_KM"] = (
        relatorio["Receita"] /
        relatorio["Distancia"]
    ).round(2)

    relatorio["Receita_Viagem"] = (
        relatorio["Receita"] /
        relatorio["Viagens"]
    ).round(2)

    relatorio["Km_Viagem"] = (
        relatorio["Distancia"] /
        relatorio["Viagens"]
    ).round(2)


    texto = ""

    texto += "RELATÓRIO POR VEÍCULO\n\n"

    for data in sorted(relatorio["Data"].unique()):

        texto += f"DATA: {data}\n"
        texto += "-" * 120 + "\n\n"

        df_data = relatorio[
            relatorio["Data"] == data
        ]

        texto += df_data.to_string(
            index=False
        )

        total_pass = df_data["Passageiros"].sum()

        total_receita = df_data["Receita"].sum()

        total_viagens = df_data["Viagens"].sum()

        total_km = df_data["Distancia"].sum()

        ipk_medio = round(
            total_pass / total_km,
            2
        )

        receita_km = round(
            total_receita / total_km,
            2
        )

        texto += "\n"

        texto += "TOTAL DO DIA\n"
        texto += "-" * 40 + "\n"

        texto += (
            f"Passageiros: {formatar_numero(total_pass)}\n"
        )
        texto += (
            f"Receita: R$ {formatar_decimal(total_receita)}\n"
        )
        texto += (
            f"Viagens: {formatar_numero(total_viagens)}\n"
        )
        texto += (
            f"Km Executado: {formatar_decimal(total_km)}\n"
        )
        texto += (
            f"IPK Médio: {formatar_decimal(ipk_medio)}\n"
        )

        texto += (
            f"Receita/Km: {formatar_decimal(receita_km)}\n"
        )

        texto += "\n\n"

    total_pass_geral = relatorio["Passageiros"].sum()

    total_receita_geral = relatorio["Receita"].sum()

    total_viagens_geral = relatorio["Viagens"].sum()

    total_km_geral = relatorio["Distancia"].sum()

    ipk_geral = round(
        total_pass_geral / total_km_geral,
        2
    )

    receita_km_geral = round(
        total_receita_geral / total_km_geral,
        2
    )

    texto += "\n"
    texto += "=" * 60 + "\n\n"

    texto += "RESUMO GERAL\n"
    texto += "-" * 40 + "\n"

    texto += (
        f"Passageiros: {formatar_numero(total_pass_geral)}\n"
    )

    texto += (
        f"Receita: R$ {formatar_decimal(total_receita_geral)}\n"
    )

    texto += (
        f"Viagens: {formatar_numero(total_viagens_geral)}\n"
    )

    texto += (
        f"Km Executado: {formatar_decimal(total_km_geral)}\n"
    )

    texto += (
        f"IPK Geral: {formatar_decimal(ipk_geral)}\n"
    )

    texto += (
        f"Receita/Km Geral: {formatar_decimal(receita_km_geral)}\n"
    )

    mostrar_texto_scroll(
        "Relatório por Veículo",
        texto
    )


def gerar_relatorio_linha_mensal():

    df = criar_base_operacional()

    if df is None:
        return None

    relatorio = (
        df
        .groupby(
            ["Linha"],
            as_index=False
        )
        .agg({
            "Passageiros": "sum",
            "Passageiro_Equivalente": "sum",
            "Receita": "sum",
            "Viagens": "sum",
            "Distancia": "sum"
        })
    )

    relatorio["IPK"] = (
        relatorio["Passageiros"] /
        relatorio["Distancia"]
    ).round(2)

    relatorio["Pass_Viagem"] = (
        relatorio["Passageiros"] /
        relatorio["Viagens"]
    ).round(2)

    relatorio["Receita_KM"] = (
        relatorio["Receita"] /
        relatorio["Distancia"]
    ).round(2)

    relatorio["Receita_Viagem"] = (
        relatorio["Receita"] /
        relatorio["Viagens"]
    ).round(2)

    relatorio["Km_Viagem"] = (
        relatorio["Distancia"] /
        relatorio["Viagens"]
    ).round(2)

    relatorio = relatorio.sort_values(
        "Receita_KM",
        ascending=False
    )

    return relatorio


def exportar_pdf_linha_mensal():

    relatorio = gerar_relatorio_linha_mensal()

    if relatorio is None:
        return

    base = criar_base_operacional()

    data_inicial = base["Data"].min()
    data_final = base["Data"].max()

    periodo = (
        f"{data_inicial} até {data_final}"
    )

    data_emissao = datetime.now().strftime(
        "%d/%m/%Y %H:%M"
    )

    total_pass = relatorio["Passageiros"].sum()
    total_pass_equiv = relatorio["Passageiro_Equivalente"].sum()
    total_receita = relatorio["Receita"].sum()
    total_viagens = relatorio["Viagens"].sum()
    total_distancia = relatorio["Distancia"].sum()
    total_linhas = relatorio["Linha"].nunique()

    ipk_geral = round(
        total_pass / total_distancia,
        2
    )

    receita_km_geral = round(
        total_receita / total_distancia,
        2
    )

    caminho = filedialog.asksaveasfilename(
        defaultextension=".pdf",
        filetypes=[("PDF", "*.pdf")]
    )

    if not caminho:
        return

    doc = SimpleDocTemplate(
        caminho,
        pagesize=landscape(A4),
        leftMargin=20,
        rightMargin=20,
        topMargin=120,
        bottomMargin=30
    )

    doc.periodo = periodo
    doc.data_emissao = data_emissao

    elementos = []

    dados = [[
        "Linha",
        "Pass.",
        "Pass. Equiv.",
        "Receita",
        "Viagens",
        "Distância",
        "IPK",
        "Pass/Viag",
        "Rec/Km",
        "Rec/Viag",
        "Km/Viag"
    ]]

    for _, linha in relatorio.iterrows():

        dados.append([
            str(linha["Linha"]),
            formatar_numero(linha["Passageiros"]),
            formatar_decimal(linha["Passageiro_Equivalente"]),
            formatar_decimal(linha["Receita"]),
            formatar_numero(linha["Viagens"]),
            formatar_decimal(linha["Distancia"]),
            formatar_decimal(linha["IPK"]),
            formatar_decimal(linha["Pass_Viagem"]),
            formatar_decimal(linha["Receita_KM"]),
            formatar_decimal(linha["Receita_Viagem"]),
            formatar_decimal(linha["Km_Viagem"])
        ])

    tabela = Table(
        dados,
        colWidths=[
            60,   # Linha
            60,   # Pass
            70,   # Pass. Equiv.
            80,   # Receita
            60,   # Viagens
            80,   # Km
            50,   # IPK
            70,   # Pass/Viag
            60,   # Rec/Km
            80,   # Rec/Viag
            70    # Km/Viag
        ],
        repeatRows=1
    )

    tabela.setStyle(
        TableStyle([
            ("BACKGROUND", (0,0), (-1,0), colors.darkblue),
            ("TEXTCOLOR", (0,0), (-1,0), colors.white),

            ("GRID", (0,0), (-1,-1), 1, colors.black),

            ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),

            ("FONTSIZE", (0,0), (-1,-1), 8),

            ("ROWBACKGROUNDS",
            (0,1),
            (-1,-1),
            [colors.whitesmoke, colors.lightgrey]),

            ("ALIGN", (0,0), (-1,-1), "CENTER")
        ])
    )

    elementos.append(
        Spacer(1, 20)
    )

    elementos.append(tabela)

    elementos.append(PageBreak())

    estilo_titulo = ParagraphStyle(
        "TituloResumo",
        fontName="Helvetica-Bold",
        fontSize=14,
        alignment=1
    )

    estilo_texto = ParagraphStyle(
        "TextoResumo",
        fontName="Helvetica",
        fontSize=11,
        alignment=1,
        leading=18
    )

    elementos.append(
        Spacer(1, 120)
    )

    elementos.append(
        Paragraph(
            "RESUMO GERAL",
            estilo_titulo
        )
    )

    elementos.append(
        Spacer(1, 20)
    )

    texto_resumo = f"""
    Linhas Operadas: {formatar_numero(total_linhas)}<br/>
    Passageiros: {formatar_numero(total_pass)}<br/>
    Passageiro Equivalente: {formatar_decimal(total_pass_equiv)}<br/>
    Receita: R$ {formatar_decimal(total_receita)}<br/>
    Viagens: {formatar_numero(total_viagens)}<br/>
    Distância: {formatar_decimal(total_distancia)}<br/>
    IPK Geral: {formatar_decimal(ipk_geral)}<br/>
    Receita/Km Geral: {formatar_decimal(receita_km_geral)}
    """

    elementos.append(
        Paragraph(
            texto_resumo,
            estilo_texto
        )
    )

    doc.build(
        elementos,
        onFirstPage=cabecalho_pdf_linha_mensal,
        onLaterPages=cabecalho_pdf_linha_mensal
    )


def relatorio_linha_mensal():

    relatorio = gerar_relatorio_linha_mensal()

    if relatorio is None:
        return


    total_pass = relatorio["Passageiros"].sum()

    total_pass_equiv = relatorio["Passageiro_Equivalente"].sum()

    total_receita = relatorio["Receita"].sum()

    total_viagens = relatorio["Viagens"].sum()

    total_distancia = relatorio["Distancia"].sum()

    ipk_geral = round(
        total_pass / total_distancia,
        2
    )

    receita_km_geral = round(
        total_receita / total_distancia,
        2
    )

    relatorio_exibicao = relatorio.copy()

    relatorio_exibicao.rename(
        columns={
            "Distancia": "Distância"
        },
        inplace=True
    )

    relatorio_exibicao["Passageiros"] = (
        relatorio_exibicao["Passageiros"]
        .apply(formatar_numero)
    )

    relatorio_exibicao["Passageiro_Equivalente"] = (
        relatorio_exibicao["Passageiro_Equivalente"]
        .apply(formatar_decimal)
    )

    relatorio_exibicao["Receita"] = (
        relatorio_exibicao["Receita"]
        .apply(formatar_decimal)
    )

    relatorio_exibicao["Viagens"] = (
        relatorio_exibicao["Viagens"]
        .apply(formatar_numero)
    )

    relatorio_exibicao["Distância"] = (
        relatorio_exibicao["Distância"]
        .apply(formatar_decimal)
    )

    relatorio_exibicao["IPK"] = (
        relatorio_exibicao["IPK"]
        .apply(formatar_decimal)
    )

    relatorio_exibicao["Pass_Viagem"] = (
        relatorio_exibicao["Pass_Viagem"]
        .apply(formatar_decimal)
    )

    relatorio_exibicao["Receita_KM"] = (
        relatorio_exibicao["Receita_KM"]
        .apply(formatar_decimal)
    )

    relatorio_exibicao["Receita_Viagem"] = (
        relatorio_exibicao["Receita_Viagem"]
        .apply(formatar_decimal)
    )

    relatorio_exibicao["Km_Viagem"] = (
        relatorio_exibicao["Km_Viagem"]
        .apply(formatar_decimal)
    )



    texto = ""

    texto += "RELATÓRIO LINHA MENSAL\n\n"

    texto += relatorio_exibicao.to_string(
        index=False
    )

    texto += "\n\n"

    texto += "=" * 50 + "\n\n"

    texto += "RESUMO GERAL\n\n"

    texto += (
        f"Passageiros: "
        f"{formatar_numero(total_pass)}\n"
    )

    texto += (
        f"Passageiro Equivalente: "
        f"{formatar_decimal(total_pass_equiv)}\n"
    )

    texto += (
        f"Receita: R$ "
        f"{formatar_decimal(total_receita)}\n"
    )

    texto += (
        f"Viagens: "
        f"{formatar_numero(total_viagens)}\n"
    )


    texto += (
        f"IPK Geral: "
        f"{formatar_decimal(ipk_geral)}\n"
    )

    texto += (
        f"Receita/Km Geral: "
        f"{formatar_decimal(receita_km_geral)}\n"
    )

    mostrar_texto_scroll(
        "Relatório Linha Mensal",
        texto
    )


def gerar_relatorio_empresa_mensal():

    df = criar_base_operacional()

    if df is None:
        return None

    relatorio = (
        df
        .groupby(
            ["Empresa"],
            as_index=False
        )
        .agg({
            "Passageiros": "sum",
            "Passageiro_Equivalente": "sum",
            "Receita": "sum",
            "Viagens": "sum",
            "Distancia": "sum"
        })
    )

    relatorio["IPK"] = (
        relatorio["Passageiros"] /
        relatorio["Distancia"]
    ).round(2)

    relatorio["Pass_Viagem"] = (
        relatorio["Passageiros"] /
        relatorio["Viagens"]
    ).round(2)

    relatorio["Receita_KM"] = (
        relatorio["Receita"] /
        relatorio["Distancia"]
    ).round(2)

    relatorio["Receita_Viagem"] = (
        relatorio["Receita"] /
        relatorio["Viagens"]
    ).round(2)

    relatorio["Km_Viagem"] = (
        relatorio["Distancia"] /
        relatorio["Viagens"]
    ).round(2)

    relatorio["Empresa"] = (
        relatorio["Empresa"]
        .replace({
            "302 - VIPER TRANSP E TUR LTDA": "VIPER URB",
            "12 - VIPER (SU)": "VIPER SU",
            "24 - VIAÇÃO PERICUMÃ LTDA (SU)": "PERICUMA SU"
        })
    )

    relatorio = relatorio.sort_values(
        "Passageiros",
        ascending=False
    )

    return relatorio


def relatorio_empresa_mensal():

    relatorio = gerar_relatorio_empresa_mensal()

    if relatorio is None:
        return


    total_pass = relatorio["Passageiros"].sum()

    total_pass_equiv = relatorio["Passageiro_Equivalente"].sum()

    total_receita = relatorio["Receita"].sum()

    total_viagens = relatorio["Viagens"].sum()

    total_distancia = relatorio["Distancia"].sum()

    total_empresas = relatorio["Empresa"].nunique()

    ipk_geral = round(
        total_pass / total_distancia,
        2
    )

    receita_km_geral = round(
        total_receita / total_distancia,
        2
    )

    relatorio.rename(
        columns={
            "Distancia": "Distância"
        },
        inplace=True
    )

    relatorio["Passageiros"] = relatorio["Passageiros"].apply(
        formatar_numero
    )

    relatorio["Passageiro_Equivalente"] = relatorio["Passageiro_Equivalente"].apply(
        formatar_decimal
    )

    relatorio["Receita"] = relatorio["Receita"].apply(
        formatar_decimal
    )

    relatorio["Viagens"] = relatorio["Viagens"].apply(
        formatar_numero
    )

    relatorio["Distância"] = relatorio["Distância"].apply(
        formatar_decimal
    )

    relatorio["IPK"] = relatorio["IPK"].apply(
        formatar_decimal
    )

    relatorio["Pass_Viagem"] = relatorio["Pass_Viagem"].apply(
        formatar_decimal
    )

    relatorio["Receita_KM"] = relatorio["Receita_KM"].apply(
        formatar_decimal
    )

    relatorio["Receita_Viagem"] = relatorio["Receita_Viagem"].apply(
        formatar_decimal
    )

    relatorio["Km_Viagem"] = relatorio["Km_Viagem"].apply(
        formatar_decimal
    )

    texto = ""

    texto += "RELATÓRIO EMPRESA MENSAL\n\n"

    texto += relatorio.to_string(
        index=False
    )

    texto += "\n\n"

    texto += "=" * 50 + "\n\n"

    texto += "RESUMO GERAL\n\n"

    texto += (
        f"Empresas Operadas: "
        f"{formatar_numero(total_empresas)}\n"
    )

    texto += (
        f"Passageiros: "
        f"{formatar_numero(total_pass)}\n"
    )

    texto += (
        f"Passageiro Equivalente: "
        f"{formatar_decimal(total_pass_equiv)}\n"
    )

    texto += (
        f"Receita: R$ "
        f"{formatar_decimal(total_receita)}\n"
    )

    texto += (
        f"Viagens: "
        f"{formatar_numero(total_viagens)}\n"
    )

    texto += (
        f"Distância: "
        f"{formatar_decimal(total_distancia)}\n"
    )

    texto += (
        f"IPK Geral: "
        f"{formatar_decimal(ipk_geral)}\n"
    )

    texto += (
        f"Receita/Km Geral: "
        f"{formatar_decimal(receita_km_geral)}\n"
    )

    mostrar_texto_scroll(
        "Relatório Empresa Mensal",
        texto
    )


def gerar_relatorio_empresa_diario():

    df = criar_base_operacional()

    if df is None:
        return None

    relatorio = (
        df
        .groupby(
            ["Data", "Empresa"],
            as_index=False
        )
        .agg({
            "Passageiros": "sum",
            "Passageiro_Equivalente": "sum",
            "Receita": "sum",
            "Viagens": "sum",
            "Distancia": "sum"
        })
    )

    relatorio["IPK"] = (
        relatorio["Passageiros"] /
        relatorio["Distancia"]
    ).round(2)

    relatorio["Pass_Viagem"] = (
        relatorio["Passageiros"] /
        relatorio["Viagens"]
    ).round(2)

    relatorio["Receita_KM"] = (
        relatorio["Receita"] /
        relatorio["Distancia"]
    ).round(2)

    relatorio["Receita_Viagem"] = (
        relatorio["Receita"] /
        relatorio["Viagens"]
    ).round(2)

    relatorio["Km_Viagem"] = (
        relatorio["Distancia"] /
        relatorio["Viagens"]
    ).round(2)

    relatorio["Empresa"] = (
        relatorio["Empresa"]
        .replace({
            "302 - VIPER TRANSP E TUR LTDA": "VIPER URB",
            "12 - VIPER (SU)": "VIPER SU",
            "24 - VIAÇÃO PERICUMÃ LTDA (SU)": "PERICUMA SU"
        })
    )

    return relatorio


def exportar_pdf_empresa_diario():

    relatorio = gerar_relatorio_empresa_diario()

    if relatorio is None:
        return

    base = criar_base_operacional()

    data_inicial = base["Data"].min()
    data_final = base["Data"].max()

    periodo = (
        f"{data_inicial} até {data_final}"
    )

    data_emissao = datetime.now().strftime(
        "%d/%m/%Y %H:%M"
    )

    total_pass = relatorio["Passageiros"].sum()
    total_pass_equiv = relatorio["Passageiro_Equivalente"].sum()
    total_receita = relatorio["Receita"].sum()
    total_viagens = relatorio["Viagens"].sum()
    total_distancia = relatorio["Distancia"].sum()
    total_empresas = relatorio["Empresa"].nunique()

    ipk_geral = round(
        total_pass / total_distancia,
        2
    )

    receita_km_geral = round(
        total_receita / total_distancia,
        2
    )

    caminho = filedialog.asksaveasfilename(
        defaultextension=".pdf",
        filetypes=[("PDF", "*.pdf")]
    )

    if not caminho:
        return

    doc = SimpleDocTemplate(
        caminho,
        pagesize=landscape(A4),
        leftMargin=20,
        rightMargin=20,
        topMargin=120,
        bottomMargin=30
    )

    doc.periodo = periodo
    doc.data_emissao = data_emissao

    elementos = []

    dados = [[
        "Data",
        "Empresa",
        "Pass.",
        "Pass. Equiv.",
        "Receita",
        "Viagens",
        "Distância",
        "IPK",
        "Pass/Viag",
        "Rec/Km",
        "Rec/Viag",
        "Km/Viag"
    ]]

    for _, linha in relatorio.iterrows():

        dados.append([
            str(linha["Data"]),
            str(linha["Empresa"]),
            formatar_numero(linha["Passageiros"]),
            formatar_decimal(linha["Passageiro_Equivalente"]),
            formatar_decimal(linha["Receita"]),
            formatar_numero(linha["Viagens"]),
            formatar_decimal(linha["Distancia"]),
            formatar_decimal(linha["IPK"]),
            formatar_decimal(linha["Pass_Viagem"]),
            formatar_decimal(linha["Receita_KM"]),
            formatar_decimal(linha["Receita_Viagem"]),
            formatar_decimal(linha["Km_Viagem"])
        ])

    tabela = Table(
        dados,
        colWidths=[
            65,   # Data
            130,  # Empresa
            50,   # Pass
            70,   # Pass. Equiv.
            70,   # Receita
            55,   # Viagens
            70,   # Distância
            40,   # IPK
            60,   # Pass/Viag
            55,   # Rec/Km
            65,   # Rec/Viag
            55    # Km/Viag
        ],
        repeatRows=1
    )

    tabela.setStyle(
        TableStyle([
            ("BACKGROUND", (0,0), (-1,0), colors.darkblue),
            ("TEXTCOLOR", (0,0), (-1,0), colors.white),
            ("GRID", (0,0), (-1,-1), 1, colors.black),
            ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
            ("FONTSIZE", (0,0), (-1,-1), 8),
            ("ROWBACKGROUNDS",
             (0,1),
             (-1,-1),
             [colors.whitesmoke, colors.lightgrey]),
            ("ALIGN", (0,0), (-1,-1), "CENTER")
        ])
    )

    elementos.append(
        Spacer(1, 20)
    )

    elementos.append(tabela)

    elementos.append(
        PageBreak()
    )

    estilo_titulo = ParagraphStyle(
        "TituloResumo",
        fontName="Helvetica-Bold",
        fontSize=14,
        alignment=1
    )

    estilo_texto = ParagraphStyle(
        "TextoResumo",
        fontName="Helvetica",
        fontSize=11,
        alignment=1,
        leading=14
    )

    elementos.append(
        Spacer(1, 120)
    )

    elementos.append(
        Paragraph(
            "RESUMO GERAL",
            estilo_titulo
        )
    )

    elementos.append(
        Spacer(1, 15)
    )

    texto_resumo = f"""
    Empresas Operadas: {formatar_numero(total_empresas)}<br/>
    Passageiros: {formatar_numero(total_pass)}<br/>
    Passageiro Equivalente: {formatar_decimal(total_pass_equiv)}<br/>
    Receita: R$ {formatar_decimal(total_receita)}<br/>
    Viagens: {formatar_numero(total_viagens)}<br/>
    Distância: {formatar_decimal(total_distancia)}<br/>
    IPK Geral: {formatar_decimal(ipk_geral)}<br/>
    Receita/Km Geral: {formatar_decimal(receita_km_geral)}
    """

    elementos.append(
        Paragraph(
            texto_resumo,
            estilo_texto
        )
    )

    doc.build(
        elementos,
        onFirstPage=cabecalho_pdf_empresa_diario,
        onLaterPages=cabecalho_pdf_empresa_diario
    )


def relatorio_empresa_diario():

    relatorio = gerar_relatorio_empresa_diario()

    if relatorio is None:
        return

    texto = ""

    texto += "RELATÓRIO EMPRESA DIÁRIO\n\n"

    for data in sorted(relatorio["Data"].unique()):

        texto += f"DATA: {data}\n"
        texto += "-" * 80 + "\n\n"

        df_data = relatorio[
            relatorio["Data"] == data
        ].copy()

        total_pass = df_data["Passageiros"].sum()

        total_pass_equiv = df_data["Passageiro_Equivalente"].sum()

        total_receita = df_data["Receita"].sum()

        total_viagens = df_data["Viagens"].sum()

        total_distancia = df_data["Distancia"].sum()

        df_data.rename(
            columns={
                "Distancia": "Distância"
            },
            inplace=True
        )

        ipk_dia = round(
            total_pass / total_distancia,
            2
        )

        receita_km_dia = round(
            total_receita / total_distancia,
            2
        )

        df_data["Passageiros"] = df_data["Passageiros"].apply(
            formatar_numero
        )

        df_data["Passageiro_Equivalente"] = df_data["Passageiro_Equivalente"].apply(
            formatar_decimal
        )

        df_data["Receita"] = df_data["Receita"].apply(
            formatar_decimal
        )

        df_data["Viagens"] = df_data["Viagens"].apply(
            formatar_numero
        )

        df_data["Distância"] = df_data["Distância"].apply(
            formatar_decimal
        )

        df_data["IPK"] = df_data["IPK"].apply(
            formatar_decimal
        )

        df_data["Pass_Viagem"] = df_data["Pass_Viagem"].apply(
            formatar_decimal
        )

        df_data["Receita_KM"] = df_data["Receita_KM"].apply(
            formatar_decimal
        )

        df_data["Receita_Viagem"] = df_data["Receita_Viagem"].apply(
            formatar_decimal
        )

        df_data["Km_Viagem"] = df_data["Km_Viagem"].apply(
            formatar_decimal
        )

        df_data = df_data[
            [
                "Empresa",
                "Passageiros",
                "Passageiro_Equivalente",
                "Receita",
                "Viagens",
                "Distância",
                "IPK",
                "Pass_Viagem",
                "Receita_KM",
                "Receita_Viagem",
                "Km_Viagem"
            ]
        ]

        texto += df_data.to_string(
            index=False,
            col_space=12
        )


        texto += "\n\n"

        texto += "TOTAL DO DIA\n"
        texto += "-" * 40 + "\n"

        texto += (
            f"Passageiros: "
            f"{formatar_numero(total_pass)}\n"
        )

        texto += (
            f"Passageiro Equivalente: "
            f"{formatar_decimal(total_pass_equiv)}\n"
        )

        texto += (
            f"Receita: R$ "
            f"{formatar_decimal(total_receita)}\n"
        )

        texto += (
            f"Viagens: "
            f"{formatar_numero(total_viagens)}\n"
        )

        texto += (
            f"Distância: "
            f"{formatar_decimal(total_distancia)}\n"
        )

        texto += (
            f"IPK Médio: "
            f"{formatar_decimal(ipk_dia)}\n"
        )

        texto += (
            f"Receita/Km: "
            f"{formatar_decimal(receita_km_dia)}\n"
        )

        texto += "\n\n"

    mostrar_texto_scroll(
        "Relatório Empresa Diário",
        texto
    )


def gerar_relatorio_veiculo_diario():

    df = criar_base_operacional()

    if df is None:
        return None

    linha_principal = criar_linha_principal()

    relatorio = (
        df
        .groupby(
            ["Data", "Carro"],
            as_index=False
        )
        .agg({
            "Passageiros": "sum",
            "Passageiro_Equivalente": "sum",
            "Receita": "sum",
            "Viagens": "sum",
            "Distancia": "sum"
        })
    )

    relatorio = relatorio.merge(
        linha_principal[
            [
                "Data",
                "Carro",
                "Empresa",
                "Linha",
                "Qtd_Linhas"
            ]
        ],
        on=["Data", "Carro"],
        how="left"
    )

    relatorio["IPK"] = (
        relatorio["Passageiros"] /
        relatorio["Distancia"]
    ).round(2)

    relatorio["Pass_Viagem"] = (
        relatorio["Passageiros"] /
        relatorio["Viagens"]
    ).round(2)

    relatorio["Receita_KM"] = (
        relatorio["Receita"] /
        relatorio["Distancia"]
    ).round(2)

    relatorio["Receita_Viagem"] = (
        relatorio["Receita"] /
        relatorio["Viagens"]
    ).round(2)

    relatorio["Km_Viagem"] = (
        relatorio["Distancia"] /
        relatorio["Viagens"]
    ).round(2)

    relatorio["Empresa"] = (
        relatorio["Empresa"]
        .replace({
            "302 - VIPER TRANSP E TUR LTDA": "VIPER URB",
            "12 - VIPER (SU)": "VIPER SU",
            "24 - VIAÇÃO PERICUMÃ LTDA (SU)": "PERICUMA SU"
        })
    )

    relatorio.rename(
        columns={
            "Qtd_Linhas": "Linhas"
        },
        inplace=True
    )

    relatorio = relatorio.sort_values(
        ["Data", "Linha", "Receita_KM"],
        ascending=[True, True, False]
    )

    return relatorio


def exportar_pdf_veiculo_diario():

    relatorio = gerar_relatorio_veiculo_diario()

    if relatorio is None:
        return

    base = criar_base_operacional()

    data_inicial = base["Data"].min()

    data_final = base["Data"].max()

    periodo = (
        f"{data_inicial} até {data_final}"
    )

    data_emissao = datetime.now().strftime(
        "%d/%m/%Y %H:%M"
    )

    total_pass = relatorio["Passageiros"].sum()

    total_pass_equiv = relatorio["Passageiro_Equivalente"].sum()

    total_receita = relatorio["Receita"].sum()

    total_viagens = relatorio["Viagens"].sum()

    total_distancia = relatorio["Distancia"].sum()

    total_veiculos = relatorio["Carro"].nunique()

    ipk_geral = round(
        total_pass / total_distancia,
        2
    )

    receita_km_geral = round(
        total_receita / total_distancia,
        2
    )

    caminho = filedialog.asksaveasfilename(
        defaultextension=".pdf",
        filetypes=[("PDF", "*.pdf")]
    )

    if not caminho:
        return

    doc = SimpleDocTemplate(
        caminho,
        pagesize=landscape(A4),
        leftMargin=20,
        rightMargin=20,
        topMargin=120,
        bottomMargin=30
    )

    doc.periodo = periodo
    doc.data_emissao = data_emissao

    elementos = []

    dados = [[
        "Data",
        "Empresa",
        "Carro",
        "Linha",
        "Linhas",
        "Pass.",
        "Pass. Equiv.",
        "Receita",
        "Viagens",
        "Distância",
        "IPK",
        "Pass/Viag",
        "Rec/Km",
        "Rec/Viag",
        "Km/Viag"
    ]]

    for _, linha in relatorio.iterrows():

        dados.append([
            str(linha["Data"]),
            str(linha["Empresa"]),
            str(linha["Carro"]),
            str(linha["Linha"]),
            formatar_numero(linha["Linhas"]),
            formatar_numero(linha["Passageiros"]),
            formatar_decimal(linha["Passageiro_Equivalente"]),
            formatar_decimal(linha["Receita"]),
            formatar_numero(linha["Viagens"]),
            formatar_decimal(linha["Distancia"]),
            formatar_decimal(linha["IPK"]),
            formatar_decimal(linha["Pass_Viagem"]),
            formatar_decimal(linha["Receita_KM"]),
            formatar_decimal(linha["Receita_Viagem"]),
            formatar_decimal(linha["Km_Viagem"])
        ])

    tabela = Table(
        dados,
        colWidths=[
            55,   # Data
            120,   # Empresa
            45,   # Carro
            45,   # Linha
            35,   # Linhas
            45,   # Pass
            60,   # Pass. Equiv.
            60,   # Receita
            45,   # Viagens
            60,   # Km
            35,   # IPK
            50,   # Pass/Viag
            50,   # Rec/Km
            60,   # Rec/Viag
            50    # Km/Viag
        ],
        repeatRows=1
    )

    tabela.setStyle(
        TableStyle([
            ("BACKGROUND", (0,0), (-1,0), colors.darkblue),
            ("TEXTCOLOR", (0,0), (-1,0), colors.white),

            ("GRID", (0,0), (-1,-1), 1, colors.black),

            ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),

            ("FONTSIZE", (0,0), (-1,-1), 7),

            ("ROWBACKGROUNDS",
            (0,1),
            (-1,-1),
            [colors.whitesmoke, colors.lightgrey]),

            ("ALIGN", (0,0), (-1,-1), "CENTER")
        ])
    )

    elementos.append(
        Spacer(1, 20)
    )

    elementos.append(tabela)

    elementos.append(PageBreak())

    estilo_titulo = ParagraphStyle(
        "TituloResumo",
        fontName="Helvetica-Bold",
        fontSize=14,
        alignment=1
    )

    estilo_texto = ParagraphStyle(
        "TextoResumo",
        fontName="Helvetica",
        fontSize=11,
        alignment=1,
        leading=18
    )

    elementos.append(
        Spacer(1, 120)
    )

    elementos.append(
        Paragraph(
            "RESUMO GERAL",
            estilo_titulo
        )
    )

    elementos.append(
        Spacer(1, 20)
    )

    texto_resumo = f"""
    Veículos Operados: {formatar_numero(total_veiculos)}<br/>
    Passageiros: {formatar_numero(total_pass)}<br/>
    Passageiro Equivalente: {formatar_decimal(total_pass_equiv)}<br/>
    Receita: R$ {formatar_decimal(total_receita)}<br/>
    Viagens: {formatar_numero(total_viagens)}<br/>
    Distância: {formatar_decimal(total_distancia)}<br/>
    IPK Geral: {formatar_decimal(ipk_geral)}<br/>
    Receita/Km Geral: {formatar_decimal(receita_km_geral)}
    """

    elementos.append(
        Paragraph(
            texto_resumo,
            estilo_texto
        )
    )

    doc.build(
        elementos,
        onFirstPage=cabecalho_pdf_veiculo_diario,
        onLaterPages=cabecalho_pdf_veiculo_diario
    )


def relatorio_veiculo_diario():

    relatorio = gerar_relatorio_veiculo_diario()

    if relatorio is None:
        return

    texto = ""

    texto += "RELATÓRIO VEÍCULO DIÁRIO\n\n"

    for data in sorted(relatorio["Data"].unique()):

        texto += f"DATA: {data}\n"
        texto += "-" * 100 + "\n\n"

        df_data = relatorio[
            relatorio["Data"] == data
        ].copy()

        df_data = df_data[
            [
                "Empresa",
                "Carro",
                "Linha",
                "Linhas",
                "Passageiros",
                "Passageiro_Equivalente",
                "Receita",
                "Viagens",
                "Distancia",
                "IPK",
                "Pass_Viagem",
                "Receita_KM",
                "Receita_Viagem",
                "Km_Viagem"
            ]
        ]

        total_pass = df_data["Passageiros"].sum()
        total_receita = df_data["Receita"].sum()
        total_pass_equiv = df_data["Passageiro_Equivalente"].sum()
        total_viagens = df_data["Viagens"].sum()
        total_distancia = df_data["Distancia"].sum()

        total_carros = df_data["Carro"].nunique()

        ipk_dia = round(
            total_pass / total_distancia,
            2
        )

        receita_km_dia = round(
            total_receita / total_distancia,
            2
        )

        df_data.rename(
            columns={
                "Distancia": "Distância"
            },
            inplace=True
        )

        df_data["Passageiros"] = df_data["Passageiros"].apply(formatar_numero)
        df_data["Passageiro_Equivalente"] = (df_data["Passageiro_Equivalente"].apply(formatar_decimal))
        df_data["Receita"] = df_data["Receita"].apply(formatar_decimal)
        df_data["Viagens"] = df_data["Viagens"].apply(formatar_numero)
        df_data["Distância"] = df_data["Distância"].apply(formatar_decimal)

        df_data["IPK"] = df_data["IPK"].apply(formatar_decimal)
        df_data["Pass_Viagem"] = df_data["Pass_Viagem"].apply(formatar_decimal)
        df_data["Receita_KM"] = df_data["Receita_KM"].apply(formatar_decimal)
        df_data["Receita_Viagem"] = df_data["Receita_Viagem"].apply(formatar_decimal)
        df_data["Km_Viagem"] = df_data["Km_Viagem"].apply(formatar_decimal)

        for empresa in df_data["Empresa"].unique():

            texto += f"EMPRESA: {empresa}\n"
            texto += "=" * 80 + "\n"

            df_empresa = df_data[
                df_data["Empresa"] == empresa
            ]

            texto += df_empresa.to_string(
                index=False,
                col_space=14
            )

            texto += "\n\n"

        texto += "TOTAL DO DIA\n"
        texto += "-" * 40 + "\n"

        texto += (
            f"Veículos Operados: "
            f"{formatar_numero(total_carros)}\n"
        )

        texto += (
            f"Passageiros: "
            f"{formatar_numero(total_pass)}\n"
        )

        texto += (
            f"Passageiro Equivalente: "
            f"{formatar_decimal(total_pass_equiv)}\n"
        )

        texto += (
            f"Receita: R$ "
            f"{formatar_decimal(total_receita)}\n"
        )

        texto += (
            f"Viagens: "
            f"{formatar_numero(total_viagens)}\n"
        )

        texto += (
            f"Distância: "
            f"{formatar_decimal(total_distancia)}\n"
        )

        texto += (
            f"IPK Médio: "
            f"{formatar_decimal(ipk_dia)}\n"
        )

        texto += (
            f"Receita/Km: "
            f"{formatar_decimal(receita_km_dia)}\n"
        )

        texto += "\n\n"

    mostrar_texto_scroll(
        "Relatório Veículo Diário",
        texto
    )


def gerar_relatorio_linha_diario():

    df = criar_base_operacional()

    if df is None:
        return None

    relatorio = (
        df
        .groupby(
            ["Data", "Linha"],
            as_index=False
        )
        .agg({
            "Passageiros": "sum",
            "Passageiro_Equivalente": "sum",
            "Receita": "sum",
            "Viagens": "sum",
            "Distancia": "sum"
        })
    )

    relatorio["IPK"] = (
        relatorio["Passageiros"] /
        relatorio["Distancia"]
    ).round(2)

    relatorio["Pass_Viagem"] = (
        relatorio["Passageiros"] /
        relatorio["Viagens"]
    ).round(2)

    relatorio["Receita_KM"] = (
        relatorio["Receita"] /
        relatorio["Distancia"]
    ).round(2)

    relatorio["Receita_Viagem"] = (
        relatorio["Receita"] /
        relatorio["Viagens"]
    ).round(2)

    relatorio["Km_Viagem"] = (
        relatorio["Distancia"] /
        relatorio["Viagens"]
    ).round(2)

    relatorio = relatorio.sort_values(
        ["Data", "Receita_KM"],
        ascending=[True, False]
    )

    return relatorio


def exportar_pdf_linha_diario():

    relatorio = gerar_relatorio_linha_diario()

    if relatorio is None:
        return

    base = criar_base_operacional()

    data_inicial = base["Data"].min()
    data_final = base["Data"].max()

    periodo = (
        f"{data_inicial} até {data_final}"
    )

    data_emissao = datetime.now().strftime(
        "%d/%m/%Y %H:%M"
    )

    total_pass = relatorio["Passageiros"].sum()
    total_pass_equiv = relatorio["Passageiro_Equivalente"].sum()
    total_receita = relatorio["Receita"].sum()
    total_viagens = relatorio["Viagens"].sum()
    total_distancia = relatorio["Distancia"].sum()
    total_linhas = relatorio["Linha"].nunique()

    ipk_geral = round(
        total_pass / total_distancia,
        2
    )

    receita_km_geral = round(
        total_receita / total_distancia,
        2
    )

    caminho = filedialog.asksaveasfilename(
        defaultextension=".pdf",
        filetypes=[("PDF", "*.pdf")]
    )

    if not caminho:
        return

    doc = SimpleDocTemplate(
        caminho,
        pagesize=landscape(A4),
        leftMargin=20,
        rightMargin=20,
        topMargin=120,
        bottomMargin=30
    )

    doc.periodo = periodo
    doc.data_emissao = data_emissao

    elementos = []

    dados = [[
        "Data",
        "Linha",
        "Pass.",
        "Pass. Equiv.",
        "Receita",
        "Viagens",
        "Distância",
        "IPK",
        "Pass/Viag",
        "Rec/Km",
        "Rec/Viag",
        "Km/Viag"
    ]]

    for _, linha in relatorio.iterrows():

        dados.append([
            str(linha["Data"]),
            str(linha["Linha"]),
            formatar_numero(linha["Passageiros"]),
            formatar_decimal(linha["Passageiro_Equivalente"]),
            formatar_decimal(linha["Receita"]),
            formatar_numero(linha["Viagens"]),
            formatar_decimal(linha["Distancia"]),
            formatar_decimal(linha["IPK"]),
            formatar_decimal(linha["Pass_Viagem"]),
            formatar_decimal(linha["Receita_KM"]),
            formatar_decimal(linha["Receita_Viagem"]),
            formatar_decimal(linha["Km_Viagem"])
        ])

    tabela = Table(
        dados,
        colWidths=[
            60,   # Data
            50,   # Linha
            60,   # Pass
            70,   # Pass. Equiv.
            80,   # Receita
            60,   # Viagens
            80,   # Km
            50,   # IPK
            70,   # Pass/Viag
            60,   # Rec/Km
            80,   # Rec/Viag
            70    # Km/Viag
        ],
        repeatRows=1
    )

    tabela.setStyle(
        TableStyle([
            ("BACKGROUND", (0,0), (-1,0), colors.darkblue),
            ("TEXTCOLOR", (0,0), (-1,0), colors.white),

            ("GRID", (0,0), (-1,-1), 1, colors.black),

            ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),

            ("FONTSIZE", (0,0), (-1,-1), 8),

            ("ROWBACKGROUNDS",
            (0,1),
            (-1,-1),
            [colors.whitesmoke, colors.lightgrey]),

            ("ALIGN", (0,0), (-1,-1), "CENTER")
        ])
    )

    elementos.append(
        Spacer(1, 20)
    )

    elementos.append(tabela)

    elementos.append(PageBreak())

    estilo_titulo = ParagraphStyle(
        "TituloResumo",
        fontName="Helvetica-Bold",
        fontSize=14,
        alignment=1
    )

    estilo_texto = ParagraphStyle(
        "TextoResumo",
        fontName="Helvetica",
        fontSize=11,
        alignment=1,
        leading=18
    )

    elementos.append(
        Spacer(1, 120)
    )

    elementos.append(
        Paragraph(
            "RESUMO GERAL",
            estilo_titulo
        )
    )

    elementos.append(
        Spacer(1, 20)
    )

    texto_resumo = f"""
    Linhas Operadas: {formatar_numero(total_linhas)}<br/>
    Passageiros: {formatar_numero(total_pass)}<br/>
    Passageiro Equivalente: {formatar_decimal(total_pass_equiv)}<br/>
    Receita: R$ {formatar_decimal(total_receita)}<br/>
    Viagens: {formatar_numero(total_viagens)}<br/>
    Distância: {formatar_decimal(total_distancia)}<br/>
    IPK Geral: {formatar_decimal(ipk_geral)}<br/>
    Receita/Km Geral: {formatar_decimal(receita_km_geral)}
    """

    elementos.append(
        Paragraph(
            texto_resumo,
            estilo_texto
        )
    )

    doc.build(
        elementos,
        onFirstPage=cabecalho_pdf_linha_diario,
        onLaterPages=cabecalho_pdf_linha_diario
    )


def relatorio_linha_diario():

    relatorio = gerar_relatorio_linha_diario()

    if relatorio is None:
        return


    texto = ""

    texto += "RELATÓRIO LINHA DIÁRIO\n\n"

    for data in sorted(relatorio["Data"].unique()):

        texto += f"DATA: {data}\n"
        texto += "-" * 80 + "\n\n"

        df_data = relatorio[
            relatorio["Data"] == data
        ].copy()

        total_pass = df_data["Passageiros"].sum()

        total_pass_equiv = df_data["Passageiro_Equivalente"].sum()

        total_receita = df_data["Receita"].sum()

        total_viagens = df_data["Viagens"].sum()

        total_distancia = df_data["Distancia"].sum()

        df_data.rename(
            columns={
                "Distancia": "Distância"
            },
            inplace=True
        )

        ipk_dia = round(
            total_pass / total_distancia,
            2
        )

        receita_km_dia = round(
            total_receita / total_distancia,
            2
        )

        df_data["Passageiros"] = (
            df_data["Passageiros"]
            .apply(formatar_numero)
        )

        df_data["Passageiro_Equivalente"] = (
            df_data["Passageiro_Equivalente"]
            .apply(formatar_decimal)
        )

        df_data["Receita"] = (
            df_data["Receita"]
            .apply(formatar_decimal)
        )

        df_data["Viagens"] = (
            df_data["Viagens"]
            .apply(formatar_numero)
        )

        df_data["Distância"] = (
            df_data["Distância"]
            .apply(formatar_decimal)
        )

        df_data["IPK"] = (
            df_data["IPK"]
            .apply(formatar_decimal)
        )

        df_data["Pass_Viagem"] = (
            df_data["Pass_Viagem"]
            .apply(formatar_decimal)
        )

        df_data["Receita_KM"] = (
            df_data["Receita_KM"]
            .apply(formatar_decimal)
        )

        df_data["Receita_Viagem"] = (
            df_data["Receita_Viagem"]
            .apply(formatar_decimal)
        )

        df_data["Km_Viagem"] = (
            df_data["Km_Viagem"]
            .apply(formatar_decimal)
        )

        df_data = df_data[
            [
                "Linha",
                "Passageiros",
                "Passageiro_Equivalente",
                "Receita",
                "Viagens",
                "Distância",
                "IPK",
                "Pass_Viagem",
                "Receita_KM",
                "Receita_Viagem",
                "Km_Viagem"
            ]
        ]

        texto += df_data.to_string(
            index=False,
            col_space=12
        )

        texto += "\n\n"

        texto += "TOTAL DO DIA\n"
        texto += "-" * 40 + "\n"

        texto += (
            f"Passageiros: "
            f"{formatar_numero(total_pass)}\n"
        )

        texto += (
            f"Passageiro Equivalente: "
            f"{formatar_decimal(total_pass_equiv)}\n"
        )

        texto += (
            f"Receita: R$ "
            f"{formatar_decimal(total_receita)}\n"
        )

        texto += (
            f"Viagens: "
            f"{formatar_numero(total_viagens)}\n"
        )

        texto += (
            f"Distância: "
            f"{formatar_decimal(total_distancia)}\n"
        )

        texto += (
            f"IPK Médio: "
            f"{formatar_decimal(ipk_dia)}\n"
        )

        texto += (
            f"Receita/Km: "
            f"{formatar_decimal(receita_km_dia)}\n"
        )

        texto += "\n\n"

    mostrar_texto_scroll(
        "Relatório Linha Diário",
        texto
    )


def gerar_relatorio_veiculo_mensal():

    df = criar_base_operacional()

    if df is None:
        return None

    linha_principal = criar_linha_principal()

    relatorio = (
        df
        .groupby(
            ["Carro"],
            as_index=False
        )
        .agg({
            "Passageiros": "sum",
            "Passageiro_Equivalente": "sum",
            "Receita": "sum",
            "Viagens": "sum",
            "Distancia": "sum"
        })
        )

    linha_principal_mensal = (
        linha_principal
        .sort_values(
            "Passageiros",
            ascending=False
        )
        .groupby(
            ["Carro"],
            as_index=False
        )
        .first()
    )

    relatorio = relatorio.merge(
        linha_principal_mensal[
            [
                "Carro",
                "Empresa",
                "Linha",
                "Qtd_Linhas"
            ]
        ],
        on="Carro",
        how="left"
    )

    relatorio["IPK"] = (
        relatorio["Passageiros"] /
        relatorio["Distancia"]
    ).round(2)

    relatorio["Pass_Viagem"] = (
        relatorio["Passageiros"] /
        relatorio["Viagens"]
    ).round(2)

    relatorio["Receita_KM"] = (
        relatorio["Receita"] /
        relatorio["Distancia"]
    ).round(2)

    relatorio["Receita_Viagem"] = (
        relatorio["Receita"] /
        relatorio["Viagens"]
    ).round(2)

    relatorio["Km_Viagem"] = (
        relatorio["Distancia"] /
        relatorio["Viagens"]
    ).round(2)

    relatorio = relatorio.sort_values(
        ["Linha", "Receita_KM"],
        ascending=[True, False]
    )

    relatorio = relatorio[
        [
            "Empresa",
            "Carro",
            "Linha",
            "Qtd_Linhas",
            "Passageiros",
            "Passageiro_Equivalente",
            "Receita",
            "Viagens",
            "Distancia",
            "IPK",
            "Pass_Viagem",
            "Receita_KM",
            "Receita_Viagem",
            "Km_Viagem"
        ]
    ]

    relatorio["Empresa"] = (
        relatorio["Empresa"]
        .replace({
            "302 - VIPER TRANSP E TUR LTDA": "VIPER URB",
            "12 - VIPER (SU)": "VIPER SU",
            "24 - VIAÇÃO PERICUMÃ LTDA (SU)": "PERICUMA SU"
        })
    )

    relatorio.rename(
        columns={
            "Qtd_Linhas": "Linhas",
            "Distancia": "Distância"
        },
        inplace=True
    )

    return relatorio


def relatorio_veiculo_mensal():

    relatorio = gerar_relatorio_veiculo_mensal()

    if relatorio is None:
        return

    total_pass = relatorio["Passageiros"].sum()

    total_pass_equiv = relatorio["Passageiro_Equivalente"].sum()

    total_receita = relatorio["Receita"].sum()

    total_viagens = relatorio["Viagens"].sum()

    total_distancia = relatorio["Distância"].sum()

    total_veiculos = relatorio["Carro"].nunique()

    ipk_geral = round(
        total_pass / total_distancia,
        2
    )

    receita_km_geral = round(
        total_receita / total_distancia,
        2
    )

    relatorio_exibicao = relatorio.copy()

    relatorio_exibicao["Passageiros"] = (
        relatorio_exibicao["Passageiros"]
        .apply(formatar_numero)
    )

    relatorio_exibicao["Passageiro_Equivalente"] = (
        relatorio_exibicao["Passageiro_Equivalente"]
        .apply(formatar_decimal)
    )

    relatorio_exibicao["Receita"] = (
        relatorio_exibicao["Receita"]
        .apply(formatar_decimal)
    )

    relatorio_exibicao["Viagens"] = (
        relatorio_exibicao["Viagens"]
        .apply(formatar_numero)
    )

    relatorio_exibicao["Distância"] = (
        relatorio_exibicao["Distância"]
        .apply(formatar_decimal)
    )

    relatorio_exibicao["IPK"] = (
        relatorio_exibicao["IPK"]
        .apply(formatar_decimal)
    )

    relatorio_exibicao["Pass_Viagem"] = (
        relatorio_exibicao["Pass_Viagem"]
        .apply(formatar_decimal)
    )

    relatorio_exibicao["Receita_KM"] = (
        relatorio_exibicao["Receita_KM"]
        .apply(formatar_decimal)
    )

    relatorio_exibicao["Receita_Viagem"] = (
        relatorio_exibicao["Receita_Viagem"]
        .apply(formatar_decimal)
    )

    relatorio_exibicao["Km_Viagem"] = (
        relatorio_exibicao["Km_Viagem"]
        .apply(formatar_decimal)
    )

    texto = ""

    texto += "RELATÓRIO VEÍCULO MENSAL\n\n"

    texto += relatorio_exibicao.to_string(
        index=False
    )

    texto += "\n\n"

    texto += "=" * 50 + "\n\n"

    texto += "RESUMO GERAL\n\n"

    texto += (
        f"Veículos Operados: "
        f"{formatar_numero(total_veiculos)}\n"
    )

    texto += (
        f"Passageiros: "
        f"{formatar_numero(total_pass)}\n"
    )

    texto += (
        f"Passageiro Equivalente: "
        f"{formatar_decimal(total_pass_equiv)}\n"
    )

    texto += (
        f"Receita: R$ "
        f"{formatar_decimal(total_receita)}\n"
    )

    texto += (
        f"Viagens: "
        f"{formatar_numero(total_viagens)}\n"
    )

    texto += (
        f"Distância: "
        f"{formatar_decimal(total_distancia)}\n"
    )

    texto += (
        f"IPK Geral: "
        f"{formatar_decimal(ipk_geral)}\n"
    )

    texto += (
        f"Receita/Km Geral: "
        f"{formatar_decimal(receita_km_geral)}\n"
    )

    mostrar_texto_scroll(
        "Relatório Veículo Mensal",
        texto
    )


def exportar_pdf_empresa_mensal():

    relatorio = gerar_relatorio_empresa_mensal()

    if relatorio is None:
        return

    base = criar_base_operacional()

    data_inicial = base["Data"].min()
    data_final = base["Data"].max()

    periodo = (
        f"{data_inicial} até {data_final}"
    )

    data_emissao = datetime.now().strftime(
        "%d/%m/%Y %H:%M"
    )

    total_pass = relatorio["Passageiros"].sum()
    total_pass_equiv = relatorio["Passageiro_Equivalente"].sum()
    total_receita = relatorio["Receita"].sum()
    total_viagens = relatorio["Viagens"].sum()
    total_distancia = relatorio["Distancia"].sum()
    total_empresas = relatorio["Empresa"].nunique()

    ipk_geral = round(
        total_pass / total_distancia,
        2
    )

    receita_km_geral = round(
        total_receita / total_distancia,
        2
    )

    caminho = filedialog.asksaveasfilename(
        defaultextension=".pdf",
        filetypes=[("PDF", "*.pdf")]
    )

    if not caminho:
        return

    doc = SimpleDocTemplate(
        caminho,
        pagesize=landscape(A4),
        leftMargin=20,
        rightMargin=20,
        topMargin=120,
        bottomMargin=30
    )

    doc.periodo = periodo
    doc.data_emissao = data_emissao

    elementos = []

    dados = [[
        "Empresa",
        "Pass.",
        "Pass. Equiv.",
        "Receita",
        "Viagens",
        "Distância",
        "IPK",
        "Pass/Viag",
        "Rec/Km",
        "Rec/Viag",
        "Km/Viag"
    ]]

    for _, linha in relatorio.iterrows():

        dados.append([
            str(linha["Empresa"]),
            formatar_numero(linha["Passageiros"]),
            formatar_decimal(linha["Passageiro_Equivalente"]),
            formatar_decimal(linha["Receita"]),
            formatar_numero(linha["Viagens"]),
            formatar_decimal(linha["Distancia"]),
            formatar_decimal(linha["IPK"]),
            formatar_decimal(linha["Pass_Viagem"]),
            formatar_decimal(linha["Receita_KM"]),
            formatar_decimal(linha["Receita_Viagem"]),
            formatar_decimal(linha["Km_Viagem"])
        ])

    tabela = Table(
        dados,
        colWidths=[
            130,  # Empresa
            60,   # Pass.
            75,   # Pass. Equiv.
            80,   # Receita
            60,   # Viagens
            80,   # Distância
            50,   # IPK
            70,   # Pass/Viag
            60,   # Rec/Km
            80,   # Rec/Viag
            70    # Km/Viag
        ],
        repeatRows=1
    )

    tabela.setStyle(
        TableStyle([
            ("BACKGROUND", (0,0), (-1,0), colors.darkblue),
            ("TEXTCOLOR", (0,0), (-1,0), colors.white),
            ("GRID", (0,0), (-1,-1), 1, colors.black),
            ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
            ("FONTSIZE", (0,0), (-1,-1), 8),
            ("ROWBACKGROUNDS",
             (0,1),
             (-1,-1),
             [colors.whitesmoke, colors.lightgrey]),
            ("ALIGN", (0,0), (-1,-1), "CENTER")
        ])
    )

    elementos.append(
        Spacer(1, 20)
    )

    elementos.append(tabela)

    elementos.append(
        PageBreak()
    )

    estilo_titulo = ParagraphStyle(
        "TituloResumoEmpresaMensal",
        fontName="Helvetica-Bold",
        fontSize=14,
        alignment=1
    )

    estilo_texto = ParagraphStyle(
        "TextoResumoEmpresaMensal",
        fontName="Helvetica",
        fontSize=11,
        alignment=1,
        leading=15
    )

    elementos.append(
        Spacer(1, 120)
    )

    elementos.append(
        Paragraph(
            "RESUMO GERAL",
            estilo_titulo
        )
    )

    elementos.append(
        Spacer(1, 15)
    )

    texto_resumo = f"""
    Empresas Operadas: {formatar_numero(total_empresas)}<br/>
    Passageiros: {formatar_numero(total_pass)}<br/>
    Passageiro Equivalente: {formatar_decimal(total_pass_equiv)}<br/>
    Receita: R$ {formatar_decimal(total_receita)}<br/>
    Viagens: {formatar_numero(total_viagens)}<br/>
    Distância: {formatar_decimal(total_distancia)}<br/>
    IPK Geral: {formatar_decimal(ipk_geral)}<br/>
    Receita/Km Geral: {formatar_decimal(receita_km_geral)}
    """

    elementos.append(
        Paragraph(
            texto_resumo,
            estilo_texto
        )
    )

    doc.build(
        elementos,
        onFirstPage=cabecalho_pdf_empresa_mensal,
        onLaterPages=cabecalho_pdf_empresa_mensal
    )


def cabecalho_pdf(canvas, doc):

    periodo = doc.periodo
    data_emissao = doc.data_emissao


    canvas.saveState()

    # faixa azul
    canvas.setFillColorRGB(
        0.0,
        0.15,
        0.50
    )

    canvas.rect(
        0,
        560,
        842,
        35,
        fill=1,
        stroke=0
    )

    # SIAOF
    canvas.setFillColorRGB(
        1,
        1,
        1
    )

    canvas.setFont(
        "Helvetica-Bold",
        18
    )

    canvas.drawCentredString(
        420,
        570,
        "SIAOF"
    )

    canvas.setFont(
        "Helvetica-Bold",
        16
    )

    canvas.setFillColorRGB(
        0,
        0,
        0
    )

    canvas.setFont(
        "Helvetica-Bold",
        16
    )

    canvas.drawCentredString(
        420,
        535,
        "RELATÓRIO VEÍCULO MENSAL"
    )

    canvas.setFont(
        "Helvetica",
        9
    )

    canvas.drawCentredString(
        420,
        520,
        f"Período Operacional: {periodo}"
    )

    canvas.setFont(
        "Helvetica",
        8
    )

    canvas.drawCentredString(
        420,
        505,
        f"Emitido em: {data_emissao}"
    )

    canvas.setFillColorRGB(
        0,
        0,
        0
    )

    canvas.setFont(
        "Helvetica",
        8
    )

    canvas.drawRightString(
        810,
        20,
        f"Página {canvas.getPageNumber()}"
    )

    canvas.restoreState()


def cabecalho_pdf_empresa_mensal(canvas, doc):

    periodo = doc.periodo
    data_emissao = doc.data_emissao

    canvas.saveState()

    # Faixa azul
    canvas.setFillColorRGB(
        0.0,
        0.15,
        0.50
    )

    canvas.rect(
        0,
        560,
        842,
        35,
        fill=1,
        stroke=0
    )

    # SIAOF
    canvas.setFillColorRGB(
        1,
        1,
        1
    )

    canvas.setFont(
        "Helvetica-Bold",
        18
    )

    canvas.drawCentredString(
        420,
        570,
        "SIAOF"
    )

    # Título
    canvas.setFillColorRGB(
        0,
        0,
        0
    )

    canvas.setFont(
        "Helvetica-Bold",
        16
    )

    canvas.drawCentredString(
        420,
        535,
        "RELATÓRIO EMPRESA MENSAL"
    )

    # Período
    canvas.setFont(
        "Helvetica",
        9
    )

    canvas.drawCentredString(
        420,
        520,
        f"Período Operacional: {periodo}"
    )

    # Data de emissão
    canvas.setFont(
        "Helvetica",
        8
    )

    canvas.drawCentredString(
        420,
        505,
        f"Emitido em: {data_emissao}"
    )

    # Número da página
    canvas.setFont(
        "Helvetica",
        8
    )

    canvas.drawRightString(
        810,
        20,
        f"Página {canvas.getPageNumber()}"
    )

    canvas.restoreState()


def cabecalho_pdf_linha_mensal(canvas, doc):

    periodo = doc.periodo
    data_emissao = doc.data_emissao

    canvas.saveState()

    # faixa azul
    canvas.setFillColorRGB(
        0.0,
        0.15,
        0.50
    )

    canvas.rect(
        0,
        560,
        842,
        35,
        fill=1,
        stroke=0
    )

    # SIAOF
    canvas.setFillColorRGB(
        1,
        1,
        1
    )

    canvas.setFont(
        "Helvetica-Bold",
        18
    )

    canvas.drawCentredString(
        420,
        570,
        "SIAOF"
    )

    canvas.setFillColorRGB(
        0,
        0,
        0
    )

    canvas.setFont(
        "Helvetica-Bold",
        16
    )

    canvas.drawCentredString(
        420,
        520,
        "RELATÓRIO LINHA MENSAL"
    )

    canvas.setFont(
        "Helvetica",
        9
    )

    canvas.drawCentredString(
        420,
        505,
        f"Período Operacional: {periodo}"
    )

    canvas.setFont(
        "Helvetica",
        8
    )

    canvas.drawCentredString(
        420,
        490,
        f"Emitido em: {data_emissao}"
    )

    canvas.setFillColorRGB(
        0,
        0,
        0
    )

    canvas.setFont(
        "Helvetica",
        8
    )

    canvas.drawRightString(
        810,
        20,
        f"Página {canvas.getPageNumber()}"
    )

    canvas.restoreState()


def cabecalho_pdf_veiculo_diario(canvas, doc):

    periodo = doc.periodo
    data_emissao = doc.data_emissao

    canvas.saveState()

    # faixa azul
    canvas.setFillColorRGB(
        0.0,
        0.15,
        0.50
    )

    canvas.rect(
        0,
        560,
        842,
        35,
        fill=1,
        stroke=0
    )

    # SIAOF
    canvas.setFillColorRGB(
        1,
        1,
        1
    )

    canvas.setFont(
        "Helvetica-Bold",
        18
    )

    canvas.drawCentredString(
        420,
        570,
        "SIAOF"
    )

    canvas.setFillColorRGB(
        0,
        0,
        0
    )

    canvas.setFont(
        "Helvetica-Bold",
        16
    )

    canvas.drawCentredString(
        420,
        520,
        "RELATÓRIO VEÍCULO DIÁRIO"
    )

    canvas.setFont(
        "Helvetica",
        9
    )

    canvas.drawCentredString(
        420,
        505,
        f"Período Operacional: {periodo}"
    )

    canvas.setFont(
        "Helvetica",
        8
    )

    canvas.drawCentredString(
        420,
        490,
        f"Emitido em: {data_emissao}"
    )

    canvas.drawRightString(
        810,
        20,
        f"Página {canvas.getPageNumber()}"
    )

    canvas.restoreState()


def cabecalho_pdf_linha_diario(canvas, doc):

    periodo = doc.periodo
    data_emissao = doc.data_emissao

    canvas.saveState()

    # faixa azul
    canvas.setFillColorRGB(
        0.0,
        0.15,
        0.50
    )

    canvas.rect(
        0,
        560,
        842,
        35,
        fill=1,
        stroke=0
    )

    # SIAOF
    canvas.setFillColorRGB(
        1,
        1,
        1
    )

    canvas.setFont(
        "Helvetica-Bold",
        18
    )

    canvas.drawCentredString(
        420,
        570,
        "SIAOF"
    )

    canvas.setFillColorRGB(
        0,
        0,
        0
    )

    canvas.setFont(
        "Helvetica-Bold",
        16
    )

    canvas.drawCentredString(
        420,
        520,
        "RELATÓRIO LINHA DIÁRIO"
    )

    canvas.setFont(
        "Helvetica",
        9
    )

    canvas.drawCentredString(
        420,
        505,
        f"Período Operacional: {periodo}"
    )

    canvas.setFont(
        "Helvetica",
        8
    )

    canvas.drawCentredString(
        420,
        490,
        f"Emitido em: {data_emissao}"
    )

    canvas.drawRightString(
        810,
        20,
        f"Página {canvas.getPageNumber()}"
    )

    canvas.restoreState()


def cabecalho_pdf_empresa_diario(canvas, doc):

    periodo = doc.periodo
    data_emissao = doc.data_emissao

    canvas.saveState()

    # faixa azul
    canvas.setFillColorRGB(
        0.0,
        0.15,
        0.50
    )

    canvas.rect(
        0,
        560,
        842,
        35,
        fill=1,
        stroke=0
    )

    # SIAOF
    canvas.setFillColorRGB(
        1,
        1,
        1
    )

    canvas.setFont(
        "Helvetica-Bold",
        18
    )

    canvas.drawCentredString(
        420,
        570,
        "SIAOF"
    )

    canvas.setFillColorRGB(
        0,
        0,
        0
    )

    canvas.setFont(
        "Helvetica-Bold",
        16
    )

    canvas.drawCentredString(
        420,
        520,
        "RELATÓRIO EMPRESA DIÁRIO"
    )

    canvas.setFont(
        "Helvetica",
        9
    )

    canvas.drawCentredString(
        420,
        505,
        f"Período Operacional: {periodo}"
    )

    canvas.setFont(
        "Helvetica",
        8
    )

    canvas.drawCentredString(
        420,
        490,
        f"Emitido em: {data_emissao}"
    )

    canvas.drawRightString(
        810,
        20,
        f"Página {canvas.getPageNumber()}"
    )

    canvas.restoreState()


def exportar_pdf_veiculo_mensal():

    relatorio = gerar_relatorio_veiculo_mensal()

    if relatorio is None:
        return

    base = criar_base_operacional()

    total_pass = relatorio["Passageiros"].sum()
    total_pass_equiv = relatorio["Passageiro_Equivalente"].sum()
    total_receita = relatorio["Receita"].sum()
    total_viagens = relatorio["Viagens"].sum()
    total_distancia = relatorio["Distância"].sum()
    total_veiculos = relatorio["Carro"].nunique()

    ipk_geral = round(
        total_pass / total_distancia,
        2
    )

    receita_km_geral = round(
        total_receita / total_distancia,
        2
    )

    data_inicial = base["Data"].min()
    data_final = base["Data"].max()

    periodo = (
        f"{data_inicial} até {data_final}"
    )

    data_emissao = datetime.now().strftime(
        "%d/%m/%Y %H:%M"
    )

    caminho = filedialog.asksaveasfilename(
        defaultextension=".pdf",
        filetypes=[("PDF", "*.pdf")]
    )

    if not caminho:
        return

    doc = SimpleDocTemplate(
        caminho,
        pagesize=landscape(A4),
        leftMargin=20,
        rightMargin=20,
        topMargin=120,
        bottomMargin=30
    )

    doc.periodo = periodo
    doc.data_emissao = data_emissao

    elementos = []

    estilo_resumo = ParagraphStyle(
        "ResumoVeiculoMensal",
        fontName="Helvetica",
        fontSize=11,
        alignment=1,
        leading=16
    )

    texto_resumo = f"""
    <b>RESUMO GERAL</b><br/><br/>
    Veículos Operados: {formatar_numero(total_veiculos)}<br/>
    Passageiros: {formatar_numero(total_pass)}<br/>
    Passageiro Equivalente: {formatar_decimal(total_pass_equiv)}<br/>
    Receita: R$ {formatar_decimal(total_receita)}<br/>
    Viagens: {formatar_numero(total_viagens)}<br/>
    Distância: {formatar_decimal(total_distancia)}<br/>
    IPK Geral: {formatar_decimal(ipk_geral)}<br/>
    Receita/Km Geral: {formatar_decimal(receita_km_geral)}
    """

    resumo = Paragraph(
        texto_resumo,
        estilo_resumo
    )

    dados = [[
        "Empresa",
        "Carro",
        "Linha",
        "Linhas",
        "Pass.",
        "Pass. Equiv.",
        "Receita",
        "Viagens",
        "Distância",
        "IPK",
        "Pass/Viag",
        "Rec/Km",
        "Rec/Viag",
        "Km/Viag"
    ]]

    for _, linha in relatorio.iterrows():

        dados.append([
            str(linha["Empresa"]),
            str(linha["Carro"]),
            str(linha["Linha"]),
            formatar_numero(linha["Linhas"]),
            formatar_numero(linha["Passageiros"]),
            formatar_decimal(
                linha["Passageiro_Equivalente"]
            ),
            formatar_decimal(linha["Receita"]),
            formatar_numero(linha["Viagens"]),
            formatar_decimal(linha["Distância"]),
            formatar_decimal(linha["IPK"]),
            formatar_decimal(linha["Pass_Viagem"]),
            formatar_decimal(linha["Receita_KM"]),
            formatar_decimal(linha["Receita_Viagem"]),
            formatar_decimal(linha["Km_Viagem"])
        ])

    tabela = Table(
        dados,
        colWidths=[
            145,   # Empresa
            45,    # Carro
            45,    # Linha
            35,    # Linhas
            45,    # Pass.
            65,    # Pass. Equiv.
            60,    # Receita
            45,    # Viagens
            60,    # Distância
            35,    # IPK
            50,    # Pass/Viag
            50,    # Rec/Km
            60,    # Rec/Viag
            50     # Km/Viag
        ],
        repeatRows=1
    )

    tabela.setStyle(
        TableStyle([
            ("BACKGROUND", (0,0), (-1,0), colors.darkblue),
            ("TEXTCOLOR", (0,0), (-1,0), colors.white),
            ("GRID", (0,0), (-1,-1), 1, colors.black),
            ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
            ("FONTSIZE", (0,0), (-1,-1), 7),
            ("ROWBACKGROUNDS",
             (0,1),
             (-1,-1),
             [colors.whitesmoke, colors.lightgrey]),
            ("ALIGN", (0,0), (-1,-1), "CENTER")
        ])
    )

    elementos.append(
        Spacer(1, 10)
    )

    elementos.append(tabela)

    elementos.append(
        PageBreak()
    )

    elementos.append(
        Spacer(1, 60)
    )

    elementos.append(resumo)

    doc.build(
        elementos,
        onFirstPage=cabecalho_pdf,
        onLaterPages=cabecalho_pdf
    )


def criar_linha_principal():

    df = criar_base_operacional()

    if df is None:
        return None

    linha_principal = (
        df
        .sort_values(
            "Passageiros",
            ascending=False
        )
        .groupby(
            ["Data", "Carro"],
            as_index=False
        )
        .first()
    )


    qtd_linhas = (
        df
        .groupby(
            ["Data", "Carro"]
        )["Linha"]
        .nunique()
        .reset_index()
    )

    qtd_linhas.rename(
        columns={
            "Linha": "Qtd_Linhas"
        },
        inplace=True
    )

    linha_principal = linha_principal.merge(
        qtd_linhas,
        on=["Data", "Carro"],
        how="left"
    )


    return linha_principal


def importar_viagens():

    global df_viagens

    caminho = filedialog.askopenfilename(
        title="Selecione o relatório de viagens",
        filetypes=[("Arquivos CSV", "*.csv")]
    )

    if not caminho:
        return

    try:

        df_viagens = pd.read_csv(
            caminho,
            sep=";",
            encoding="latin1"
        )

        # remove linhas consolidadas do período
        df_viagens = df_viagens[
            ~df_viagens["Data"].astype(str).str.contains("-")
        ].copy()

        # converte KM para número
        df_viagens["Total Km Executados"] = (
            df_viagens["Total Km Executados"]
            .astype(str)
            .str.replace(",", ".", regex=False)
        )

        df_viagens["Total Km Executados"] = pd.to_numeric(
            df_viagens["Total Km Executados"],
            errors="coerce"
        )

        # consolida por Data + Veículo + Linha
        df_viagens = (
            df_viagens
            .groupby(
                ["Data", "Veículo", "Linha"],
                as_index=False
            )
            .agg({
                "Total Viagens": "max",
                "Total Km Executados": "sum"
            })
        )

        df_viagens["Veiculo_Limpo"] = (
            df_viagens["Veículo"]
            .astype(str)
            .str.extract(r'(\d+)')
        )

        if df_km is not None:

            km_chaves = set(
                zip(
                    df_km["Data"].astype(str),
                    df_km["Veiculo_Limpo"].astype(str)
                )
            )

            viagens_chaves = set(
                zip(
                    df_viagens["Data"].astype(str),
                    df_viagens["Veiculo_Limpo"].astype(str)
                )
            )

            sem_km = viagens_chaves - km_chaves
            print("Viagens sem registro de KM:", len(sem_km))
            sem_viagens = km_chaves - viagens_chaves


            if df_bilhetagem is not None:

                bilhetagem_chaves = set(
                    zip(
                        df_bilhetagem["data"].astype(str),
                        df_bilhetagem["carro"].astype(str)
                    )
                )

                sem_viagens_com_bilhetagem = (
                    sem_viagens.intersection(
                        bilhetagem_chaves
                    )
                )
                print(
                    "Veículos com KM e bilhetagem, mas sem viagens:",
                    len(sem_viagens_com_bilhetagem)
                )

        criar_base_viagens()
        criar_base_operacional()
        criar_linha_principal()

        messagebox.showinfo(
            "Sucesso",
            f"Relatório de viagens importado.\n\n"
            f"Registros: {len(df_viagens)}\n"
            f"Carros: {df_viagens['Veículo'].nunique()}\n"
            f"Linhas: {df_viagens['Linha'].nunique()}\n"
            f"Datas: {df_viagens['Data'].nunique()}"
        )

    except Exception as e:  # noqa: BLE001

        messagebox.showerror(
            "Erro",
            str(e)
        )


def conferencia_bilhetagem_km():

    if df_bilhetagem is None:
        messagebox.showwarning("Aviso", "Importe a bilhetagem primeiro!")
        return

    if df_km is None:
        messagebox.showwarning("Aviso", "Importe os arquivos KM primeiro!")
        return


    bilhetagem_chaves = set(
        zip(
            df_bilhetagem["data"].astype(str),
            df_bilhetagem["carro"].astype(str)
        )
    )

    km_chaves = set(
        zip(
            df_km["Data"].astype(str),
            df_km["Veiculo_Limpo"].astype(str)
        )
    )

    viagens_chaves = set(
        zip(
            df_viagens["Data"].astype(str),
            df_viagens["Veiculo_Limpo"].astype(str)
        )
    )

    comuns = bilhetagem_chaves.intersection(km_chaves)
    sem_km = bilhetagem_chaves - km_chaves
    sem_bilhetagem = (km_chaves.intersection(viagens_chaves) - bilhetagem_chaves)

    correcoes_chaves = {
        (
            str(c["data"]),
            str(c["carro"])
        )
        for c in correcoes_km
        if "data" in c
    }

    corrigidos_validos = correcoes_chaves.intersection(sem_km)
    sem_km = sem_km - corrigidos_validos
    total_conciliado = len(comuns) + len(corrigidos_validos)


    texto = ""
    texto += "RELATÓRIO DE CONFERÊNCIA BILHETAGEM X KM\n\n"

    texto += "RESUMO\n"
    texto += "--------------------------------\n"
    texto += f"Registros Bilhetagem (Data + Carro): {len(bilhetagem_chaves)}\n"
    texto += f"Registros GPS (Data + Carro): {len(km_chaves)}\n"
    texto += f"Conciliados GPS: {len(comuns)}\n"
    texto += f"Conciliados Manualmente: {len(corrigidos_validos)}\n"
    texto += f"Veículos conciliados: {total_conciliado}\n\n"

    texto += "GPS NÃO COMUNICOU\n"
    texto += "--------------------------------\n"

    for data, carro in sorted(
        sem_km,
        key=lambda x: (str(x[0]), str(x[1]))
    ):
        texto += f"{data} - {carro}\n"

    texto += f"\nTotal: {len(sem_km)}\n\n"

    texto += "DESLOCAMENTO INTERNO\n"
    texto += "--------------------------------\n"

    qtd_deslocamento = 0
    qtd_verificar = 0

    verificar_texto = ""

    for data, carro in sorted(
        sem_km,
        key=lambda x: (str(x[0]), str(x[1]))
    ):

        dados_carro = df_km[
            (df_km["Veiculo_Limpo"].astype(str) == str(carro))
            &
            (df_km["Data"].astype(str) == str(data))
        ]

        distancia = pd.to_numeric(
            dados_carro["Distancia"],
            errors="coerce"
        ).sum()

        if distancia <= 2:
            texto += f"{data} - {carro} - {distancia:.2f} km\n"
            qtd_deslocamento += 1

        else:
            verificar_texto += f"{data} - {carro} - {distancia:.2f} km\n"
            qtd_verificar += 1

    texto += f"\nTotal: {qtd_deslocamento}\n\n"

    texto += "VERIFICAR\n"
    texto += "--------------------------------\n"

    if verificar_texto:
        texto += verificar_texto
    else:
        texto += "Nenhum veículo\n"

    texto += f"\nTotal: {qtd_verificar}\n"

    texto += "\nVEÍCULOS OPERANDO SEM BILHETAGEM\n"
    texto += "--------------------------------\n"

    if sem_bilhetagem:

        for data, carro in sorted(
            sem_bilhetagem,
            key=lambda x: (str(x[0]), str(x[1]))
        ):
            texto += f"{data} - {carro}\n"

    else:
        texto += "Nenhum veículo\n"

    texto += f"\nTotal: {len(sem_bilhetagem)}\n"

    texto += "\nCORREÇÕES MANUAIS APLICADAS\n"
    texto += "--------------------------------\n"

    if not correcoes_km:
        texto += "Nenhuma correção cadastrada\n"
    else:

        from datetime import datetime

        correcoes_ordenadas = sorted(
            correcoes_km,
            key=lambda x: (
                datetime.strptime(
                    str(x["data"]),
                    "%d/%m/%Y"
                ),
                str(x["carro"])
            )
        )

        for correcao in correcoes_ordenadas:
            texto += (
                f"{correcao['data']} - "
                f"{correcao['carro']} - "
                f"{correcao['km']} km - "
                f"{correcao['viagens']} viagens\n"
            )

    texto += f"\nTotal: {len(correcoes_km)}\n"

    mostrar_texto_scroll(
        "Conferência Bilhetagem x KM",
        texto
    )


def conferencia_km_viagens():


    if df_km is None:
        messagebox.showwarning(
            "Aviso",
            "Importe o KM primeiro!"
        )
        return

    if df_viagens is None:
        messagebox.showwarning(
            "Aviso",
            "Importe as viagens primeiro!"
        )
        return

    km_chaves = set(
        zip(
            df_km["Data"].astype(str),
            df_km["Veiculo_Limpo"].astype(str)
        )
    )

    viagens_chaves = set(
        zip(
            df_viagens["Data"].astype(str),
            df_viagens["Veiculo_Limpo"].astype(str)
        )
    )

    comuns = km_chaves.intersection(viagens_chaves)

    sem_km = viagens_chaves - km_chaves
    sem_viagens = km_chaves - viagens_chaves

    correcoes_chaves = {
        (
            str(c["data"]),
            str(c["carro"])
        )
        for c in correcoes_km
        if "data" in c
    }

    corrigidos_validos = (
        correcoes_chaves.intersection(
            sem_viagens
        )
    )

    sem_viagens = (
        sem_viagens -
        corrigidos_validos
    )

    comuns = (
        comuns |
        corrigidos_validos
    )

    texto = ""
    texto += "RELATÓRIO KM X VIAGENS\n\n"

    texto += "RESUMO\n"
    texto += "--------------------------------\n"

    texto += (
        f"Registros KM (Data + Veículo): "
        f"{len(km_chaves)}\n"
    )

    texto += (
        f"Registros Viagens (Data + Veículo): "
        f"{len(viagens_chaves)}\n"
    )

    texto += (
        f"Conciliados: "
        f"{len(comuns)}\n"
    )

    texto += (
        f"Sem KM: "
        f"{len(sem_km)}\n"
    )

    texto += (
        f"Sem Viagens: "
        f"{len(sem_viagens)}\n"
    )

    texto += "\nSEM VIAGENS\n"
    texto += "--------------------------------\n"

    for data, carro in sorted(
        sem_viagens,
        key=lambda x: (str(x[0]), str(x[1]))
    ):
        texto += f"{data} - {carro}\n"

    texto += f"\nTotal: {len(sem_viagens)}\n"

    texto += "\nALERTA OPERACIONAL\n"
    texto += "--------------------------------\n"

    alerta_operacional = set()

    if df_bilhetagem is not None:

        bilhetagem_chaves = set(
            zip(
                df_bilhetagem["data"].astype(str),
                df_bilhetagem["carro"].astype(str)
            )
        )

        alerta_operacional = (
            sem_viagens.intersection(
                bilhetagem_chaves
            )
        )

        for data, carro in sorted(
            alerta_operacional,
            key=lambda x: (str(x[0]), str(x[1]))
        ):
            texto += f"{data} - {carro}\n"

    if not alerta_operacional:
        texto += "Nenhum veículo\n"

    texto += f"\nTotal: {len(alerta_operacional)}\n"


    mostrar_texto_scroll(
        "Conferência KM x Viagens",
        texto
    )


def correcao_manual_km():

    janela_correcao = tk.Toplevel()
    janela_correcao.title("Correção Manual KM")

    centralizar_janela(
    janela_correcao,
        450,
        500
    )

    tk.Label(
        janela_correcao,
        text="Data:"
    ).pack(pady=5)

    entry_data = tk.Entry(janela_correcao)
    entry_data.pack()

    def formatar_data(event=None):

        texto = entry_data.get().replace("/", "")

        if len(texto) > 8:
            texto = texto[:8]

        if len(texto) >= 5:
            novo = f"{texto[:2]}/{texto[2:4]}/{texto[4:]}"
        elif len(texto) >= 3:
            novo = f"{texto[:2]}/{texto[2:]}"
        else:
            novo = texto

        entry_data.delete(0, tk.END)
        entry_data.insert(0, novo)

    entry_data.bind("<KeyRelease>", formatar_data)

    tk.Label(
        janela_correcao,
        text="Carro:"
    ).pack(pady=5)

    entry_carro = tk.Entry(janela_correcao)
    entry_carro.pack()

    tk.Label(
        janela_correcao,
        text="Linha:"
    ).pack(pady=5)

    entry_linha = ttk.Combobox(
        janela_correcao,
        state="readonly",
        width=18
    )

    entry_linha.pack()

    def carregar_correcao(event=None):

        data = entry_data.get().strip()
        carro = entry_carro.get().strip()
        linha = entry_linha.get().strip().upper()

        # Limpa os campos
        entry_km.config(state="normal")
        entry_viagens.config(state="normal")

        entry_km.delete(0, tk.END)
        entry_viagens.delete(0, tk.END)

        label_status.config(
            text="",
            fg="blue"
        )

        botao_salvar.config(
            state="normal",
            bg="#2c3e50",
            fg="#ecf0f1"
        )

        # Procura uma correção já cadastrada
        for correcao in correcoes_km:

            if (
                correcao["data"] == data
                and correcao["carro"] == carro
                and correcao.get("linha", "").upper() == linha
            ):

                entry_km.insert(
                    0,
                    str(correcao["km"])
                )

                entry_viagens.insert(
                    0,
                    str(correcao["viagens"])
                )

                label_status.config(
                    text="✏️ Correção existente. Você pode alterá-la e salvar.",
                    fg="blue"
                )

                botao_salvar.config(
                    state="normal",
                    bg="#2c3e50",
                    fg="#ecf0f1"
                )

                return

        label_status.config(
            text="Nova correção.",
            fg="orange"
        )

    entry_linha.bind(
        "<<ComboboxSelected>>",
        carregar_correcao
    )

    def buscar_dados():

        data = entry_data.get().strip()
        carro = entry_carro.get().strip()


        viagens_encontradas = df_viagens[
            (df_viagens["Data"].astype(str) == data)
            &
            (df_viagens["Veiculo_Limpo"].astype(str) == carro)
        ]

        # Primeiro procura as linhas na Bilhetagem
        linhas = []

        if df_bilhetagem is not None:

            linhas = sorted(
                df_bilhetagem[
                    (df_bilhetagem["data"].astype(str) == data)
                    &
                    (df_bilhetagem["carro"].astype(str) == carro)
                ]["Linha_Limpa"]
                .dropna()
                .drop_duplicates()
                .tolist()
            )

        # Se não encontrou na Bilhetagem, procura nas Viagens
        if not linhas:

            linhas = sorted(
                viagens_encontradas["Linha"]
                .dropna()
                .drop_duplicates()
                .tolist()
            )

        entry_linha["values"] = linhas

        if len(linhas) == 1:

            entry_linha.current(0)

        elif len(linhas) > 1:

            entry_linha.set("")

            messagebox.showinfo(
                "Veículo com várias linhas",
                "Selecione a linha que deseja corrigir."
            )



    tk.Button(
        janela_correcao,
        text="Buscar",
        command=buscar_dados
    ).pack(pady=5)

    tk.Label(
        janela_correcao,
        text="KM:"
    ).pack(pady=5)

    entry_km = tk.Entry(janela_correcao)
    entry_km.pack()

    tk.Label(
        janela_correcao,
        text="Viagens:"
    ).pack(pady=5)

    entry_viagens = tk.Entry(janela_correcao)
    entry_viagens.pack()

    label_status = tk.Label(
        janela_correcao,
        text="",
        fg="blue"
    )
    label_status.pack(pady=5)

    def limpar_campos():

        entry_km.config(state="normal")
        entry_viagens.config(state="normal")

        entry_data.delete(0, tk.END)

        entry_carro.delete(0, tk.END)

        entry_linha.set("")
        entry_linha["values"] = []

        entry_km.config(state="normal")
        entry_km.delete(0, tk.END)

        entry_viagens.config(state="normal")
        entry_viagens.delete(0, tk.END)

        label_status.config(text="")

        botao_salvar.config(
            state="normal",
            bg="#2c3e50",
            fg="#ecf0f1"
        )

        entry_data.focus()

    def salvar():

        data = entry_data.get().strip()
        carro = entry_carro.get().strip()
        linha = entry_linha.get().strip().upper()
        km = entry_km.get().strip()
        viagens = entry_viagens.get().strip()

        if not carro or not km or not viagens:
            messagebox.showwarning(
                "Aviso",
                "Preencha todos os campos."
            )
            return

        registro_encontrado = None

        for correcao in correcoes_km:

            if (
                correcao["data"] == data
                and correcao["carro"] == carro
                and correcao.get("linha", "").upper() == linha
            ):

                registro_encontrado = correcao
                break

        if registro_encontrado:

            registro_encontrado["km"] = float(km.replace(",", "."))
            registro_encontrado["viagens"] = int(viagens)

        else:

            correcoes_km.append({
                "data": data,
                "carro": carro,
                "linha": linha,
                "km": float(km.replace(",", ".")),
                "viagens": int(viagens)
            })

        salvar_correcoes()

        atualizar_sistema()

        messagebox.showinfo(
            "Sucesso",
            "Correção salva!"
        )

        janela_correcao.destroy()

    botao_salvar = tk.Button(
        janela_correcao,
        text="Salvar",
        command=salvar
    )

    botao_salvar.pack(pady=15)

    tk.Button(
        janela_correcao,
        text="🔄 Limpar",
        command=limpar_campos,
        bg="#3498db",
        fg="white"
    ).pack(pady=5)


def gerenciar_correcoes_km():

    janela_lista = tk.Toplevel()
    janela_lista.title("Gerenciar Correções KM")

    centralizar_janela(
        janela_lista,
        750,
        550
    )

    contador_label = tk.Label(
        janela_lista,
        text=f"Total de Correções: {len(correcoes_km)}",
        font=("Arial", 10, "bold")
    )

    contador_label.pack(pady=5)

    def atualizar_contador():
        contador_label.config(
            text=f"Total de Correções: {len(correcoes_km)}"
        )

    lista = tk.Listbox(
        janela_lista,
        width=90,
        height=15
    )

    lista.pack(pady=10)

    def atualizar_lista():

        lista.delete(0, tk.END)

        correcoes_ordenadas = sorted(
            correcoes_km,
            key=lambda x: (
                datetime.strptime(
                    str(x["data"]),
                    "%d/%m/%Y"
                ),
                str(x["carro"]),
                str(x.get("linha", ""))
            )
        )

        for correcao in correcoes_ordenadas:

            lista.insert(
                tk.END,
                f"Data: {correcao['data']} | "
                f"Carro: {correcao['carro']} | "
                f"Linha: {correcao.get('linha','-')} | "
                f"KM: {correcao['km']} | "
                f"Viagens: {correcao['viagens']}"
            )

    from datetime import datetime


    atualizar_lista()

    def adicionar():

        janela_add = tk.Toplevel()
        janela_add.title("Nova Correção")

        centralizar_janela(
            janela_add,
            350,
            250
        )

        tk.Label(
            janela_add,
            text="Data"
        ).pack()

        datas_disponiveis = sorted(
            df_bilhetagem["data"].dropna().unique().tolist()
        )

        combo_data = ttk.Combobox(
            janela_add,
            values=datas_disponiveis,
            state="readonly",
            width=20
        )

        combo_data.pack()

        if datas_disponiveis:
            combo_data.current(0)

        tk.Label(
            janela_add,
            text="Carro"
        ).pack()

        entry_carro = tk.Entry(janela_add)
        entry_carro.pack()
        entry_carro.focus()

        tk.Label(
            janela_add,
            text="KM"
        ).pack()

        entry_km = tk.Entry(janela_add)
        entry_km.pack()

        tk.Label(
            janela_add,
            text="Viagens"
        ).pack()

        entry_viagens = tk.Entry(janela_add)
        entry_viagens.pack()

        def salvar_nova():

            try:

                data_atual = combo_data.get()
                carro_atual = entry_carro.get()

                # EVITA DUPLICIDADE
                for c in correcoes_km:

                    if (
                        str(c.get("data")) == str(data_atual)
                        and str(c.get("carro")) == str(carro_atual)
                    ):

                        messagebox.showwarning(
                            "Aviso",
                            f"Já existe uma correção para o carro "
                            f"{carro_atual} na data {data_atual}."
                        )
                        return

                nova = {
                    "data": data_atual,
                    "carro": carro_atual,
                    "km": float(entry_km.get()),
                    "viagens": int(entry_viagens.get())
                }


                correcoes_km.append(nova)

                try:
                    salvar_correcoes()

                except (OSError, TypeError, ValueError) as erro:

                    # Desfaz a inclusão na memória
                    correcoes_km.pop()

                    messagebox.showerror(
                        "Erro ao salvar",
                        f"Não foi possível salvar a correção:\n\n{erro}",
                        parent=janela_add
                    )

                    return

                atualizar_sistema()
                atualizar_lista()
                atualizar_contador()


                messagebox.showinfo(
                    "Sucesso",
                    "Correção adicionada."
                )

                janela_add.destroy()

            except (ValueError, TypeError):
                messagebox.showerror(
                    "Erro",
                    "Valores inválidos."
                )

        btn_salvar = tk.Button(
            janela_add,
            text="Salvar",
            command=salvar_nova
        )

        btn_salvar.pack(pady=10)

        btn_salvar.bind(
            "<Return>",
            lambda event: salvar_nova()
        )


    def limpar_todas():

        resposta = messagebox.askyesno(
            "Confirmar",
            "Deseja remover TODAS as correções?"
        )

        if not resposta:
            return

        # Guarda todas as correções anteriores
        correcoes_anteriores = correcoes_km.copy()

        # Limpa a lista em memória
        correcoes_km.clear()

        try:
            salvar_correcoes()

        except (OSError, TypeError, ValueError) as erro:

            # Restaura todas as correções se falhar
            correcoes_km[:] = correcoes_anteriores

            messagebox.showerror(
                "Erro ao limpar",
                f"Não foi possível salvar a exclusão:\n\n{erro}",
                parent=janela_lista
            )

            return

        # Atualiza somente após salvar corretamente
        atualizar_sistema()
        lista.delete(0, tk.END)
        atualizar_contador()

        messagebox.showinfo(
            "Sucesso",
            "Todas as correções foram removidas.",
            parent=janela_lista
        )


    def excluir():

        selecionado = lista.curselection()

        if not selecionado:
            messagebox.showwarning(
                "Aviso",
                "Selecione uma correção."
            )
            return

        indice = selecionado[0]

        correcoes_ordenadas = sorted(
            correcoes_km,
            key=lambda x: (
                datetime.strptime(
                    str(x["data"]),
                    "%d/%m/%Y"
                ),
                str(x["carro"])
            )
        )

        correcao = correcoes_ordenadas[indice]

        # Guarda a posição original da correção
        indice_original = next(
            i for i, item in enumerate(correcoes_km)
            if item is correcao
        )

        # Remove da memória
        removida = correcoes_km.pop(indice_original)

        try:
            salvar_correcoes()

        except (OSError, TypeError, ValueError) as erro:

            # Restaura a correção se não conseguir salvar
            correcoes_km.insert(indice_original, removida)

            messagebox.showerror(
                "Erro ao excluir",
                f"Não foi possível salvar a exclusão:\n\n{erro}",
                parent=janela_lista
            )

            return

        # Atualiza somente após salvar corretamente
        atualizar_sistema()
        atualizar_lista()
        atualizar_contador()

        messagebox.showinfo(
            "Sucesso",
            "Correção removida.",
            parent=janela_lista
        )



    def editar():

        selecionado = lista.curselection()

        if not selecionado:
            messagebox.showwarning(
                "Aviso",
                "Selecione uma correção."
            )
            return

        indice = selecionado[0]

        correcoes_ordenadas = sorted(
            correcoes_km,
            key=lambda x: (
                datetime.strptime(
                    str(x["data"]),
                    "%d/%m/%Y"
                ),
                str(x["carro"])
            )
        )

        correcao = correcoes_ordenadas[indice]

        janela_editar = tk.Toplevel()
        janela_editar.title("Editar Correção")

        centralizar_janela(
            janela_editar,
            350,
            250
        )

        tk.Label(
            janela_editar,
            text=f"Carro: {correcao['carro']}"
        ).pack(pady=5)

        tk.Label(
            janela_editar,
            text="KM"
        ).pack()

        entry_km = tk.Entry(janela_editar)
        entry_km.pack()
        entry_km.insert(0, correcao["km"])
        entry_km.focus()

        tk.Label(
            janela_editar,
            text="Viagens"
        ).pack()

        entry_viagens = tk.Entry(janela_editar)
        entry_viagens.pack()
        entry_viagens.insert(0, correcao["viagens"])


        def salvar_edicao():

            try:
                # Guarda os valores anteriores
                km_anterior = correcao["km"]
                viagens_anterior = correcao["viagens"]

                # Obtém os novos valores
                novo_km = float(entry_km.get())
                novas_viagens = int(entry_viagens.get())

                # Aplica as alterações
                correcao["km"] = novo_km
                correcao["viagens"] = novas_viagens

                try:
                    salvar_correcoes()

                except (OSError, TypeError, ValueError) as erro:

                    # Restaura os valores anteriores
                    correcao["km"] = km_anterior
                    correcao["viagens"] = viagens_anterior

                    messagebox.showerror(
                        "Erro ao salvar",
                        f"Não foi possível salvar a correção:\n\n{erro}",
                        parent=janela_editar
                    )

                    return

                atualizar_sistema()
                atualizar_lista()
                atualizar_contador()

                messagebox.showinfo(
                    "Sucesso",
                    "Correção atualizada.",
                    parent=janela_editar
                )

                janela_editar.destroy()

            except (ValueError, TypeError):
                messagebox.showerror(
                    "Erro",
                    "Valores inválidos.",
                    parent=janela_editar
                )


        btn_salvar = tk.Button(
            janela_editar,
            text="Salvar",
            command=salvar_edicao
        )

        btn_salvar.pack(pady=10)

        btn_salvar.bind(
            "<Return>",
            lambda event: salvar_edicao()
        )

    frame_botoes = tk.Frame(janela_lista)
    frame_botoes.pack(pady=10)

    tk.Button(
        frame_botoes,
        text="Adicionar",
        command=adicionar
    ).pack(side=tk.LEFT, padx=5)

    tk.Button(
        frame_botoes,
        text="Editar",
        command=editar
    ).pack(side=tk.LEFT, padx=5)

    tk.Button(
        frame_botoes,
        text="Excluir",
        command=excluir
    ).pack(side=tk.LEFT, padx=5)

    tk.Button(
        frame_botoes,
        text="Limpar Todas",
        command=limpar_todas
    ).pack(side=tk.LEFT, padx=5)


def gerenciar_correcoes_bilhetagem():

    janela_lista = tk.Toplevel()

    janela_lista.title("Gerenciar Correções da Bilhetagem")

    centralizar_janela(
        janela_lista,
        850,
        600
    )

    janela_lista.bind(
        "<Escape>",
        lambda e: janela_lista.destroy()
    )

    contador_label = tk.Label(
        janela_lista,
        text=f"Total de Correções: {len(correcoes_bilhetagem)}",
        font=("Arial", 10, "bold")
    )

    contador_label.pack(pady=5)

    lista = tk.Listbox(
        janela_lista,
        width=130,
        height=18
    )

    lista.pack(pady=10)

    lista.bind(
        "<Double-Button-1>",
        lambda e: editar()
    )

    lista.bind(
        "<Delete>",
        lambda e: excluir()
    )

    lista.bind(
        "<Return>",
        lambda e: editar()
    )

    def atualizar_lista(indice_selecionado=0):

        lista.delete(0, tk.END)

        for correcao in correcoes_bilhetagem:


            if correcao["tipo"] == "veiculo":

                texto = (
                    f"{correcao['data']} | "
                    f"VEÍCULO | "
                    f"{correcao['carro_antigo']} → {correcao['carro_novo']} | "
                    f"Linha: {correcao['linha']}"
                )

            elif correcao["tipo"] == "linha":

                texto = (
                    f"{correcao['data']} | "
                    f"LINHA | "
                    f"Carro: {correcao['carro']} | "
                    f"{correcao['linha_antiga']} → {correcao['linha_nova']}"
                )

            elif correcao["tipo"] == "empresa":

                texto = (
                    f"{correcao['data']} | "
                    f"EMPRESA | "
                    f"Carro: {correcao['carro']} | "
                    f"Linha: {correcao['linha']} | "
                    f"{correcao['empresa_antiga']} → {correcao['empresa_nova']}"
                )

            elif correcao["tipo"] == "data":

                texto = (
                    f"{correcao['data']} → {correcao['data_nova']} | "
                    f"DATA | "
                    f"Carro: {correcao['carro']} | "
                    f"Motorista: {correcao['cartao_motorista']} | "
                    f"Linha: {correcao['linha']} | "
                    f"Início: {correcao['inicio_sessao']} | "
                    f"Fim: {correcao['fim_sessao']}"
                )

            lista.insert(tk.END, texto)

        if lista.size() > 0:

            if indice_selecionado >= lista.size():
                indice_selecionado = lista.size() - 1

            lista.selection_clear(0, tk.END)
            lista.selection_set(indice_selecionado)
            lista.activate(indice_selecionado)
            lista.see(indice_selecionado)

    atualizar_lista()

    def adicionar(correcao=None, indice=None):

        janela_add = tk.Toplevel()

        janela_add.bind(
            "<Escape>",
            lambda e: janela_add.destroy()
        )

        if correcao:

            janela_add.title(
                "Editar Correção da Bilhetagem"
            )

        else:

            janela_add.title(
                "Nova Correção da Bilhetagem"
            )

        centralizar_janela(
            janela_add,
            850,
            560
        )

        tk.Label(
            janela_add,
            text="Data"
        ).pack(pady=5)

        datas_disponiveis = sorted(
            df_bilhetagem["data"]
            .dropna()
            .unique()
            .tolist()
        )

        combo_data = ttk.Combobox(
            janela_add,
            values=datas_disponiveis,
            state="readonly",
            width=20
        )

        combo_data.pack()

        if datas_disponiveis:
            combo_data.current(0)

        tk.Label(
            janela_add,
            text="Tipo de Correção"
        ).pack(pady=5)

        combo_tipo = ttk.Combobox(
            janela_add,
            values=[
                "Veículo",
                "Linha",
                "Empresa",
                "Data"
            ],
            state="readonly",
            width=20
        )

        combo_tipo.pack()

        combo_tipo.current(0)

        tk.Label(
            janela_add,
            text="Carro"
        ).pack(pady=5)

        combo_carro = ttk.Combobox(
            janela_add,
            state="readonly",
            width=20
        )

        combo_carro.pack()

        tk.Label(
            janela_add,
            text="Linha Atual"
        ).pack(pady=5)

        combo_linha = ttk.Combobox(
            janela_add,
            state="readonly",
            width=20
        )

        combo_linha.pack()

        label_novo_carro = tk.Label(
            janela_add,
            text="Novo Veículo"
        )

        label_novo_carro.pack(pady=5)

        combo_novo_carro = ttk.Combobox(
            janela_add,
            state="normal",
            width=20
        )

        combo_novo_carro.pack()

        label_nova_linha = tk.Label(
            janela_add,
            text="Nova Linha"
        )

        label_nova_linha.pack(pady=5)

        combo_nova_linha = ttk.Combobox(
            janela_add,
            state="normal",
            width=20
        )

        combo_nova_linha.pack()


        label_empresa = tk.Label(
            janela_add,
            text="Empresa Atual"
        )

        combo_empresa = ttk.Combobox(
            janela_add,
            state="readonly",
            width=35
        )

        label_nova_empresa = tk.Label(
            janela_add,
            text="Nova Empresa"
        )

        combo_nova_empresa = ttk.Combobox(
            janela_add,
            state="readonly",
            width=35
        )


        # CAMPOS EXCLUSIVOS DA CORREÇÃO DE DATA

        label_sessao = tk.Label(
            janela_add,
            text="Sessão do Motorista"
        )

        combo_sessao = ttk.Combobox(
            janela_add,
            state="readonly",
            width=105
        )

        label_nova_data = tk.Label(
            janela_add,
            text="Corrigir Data Para"
        )

        combo_nova_data = ttk.Combobox(
            janela_add,
            state="readonly",
            width=20
        )

        sessoes_disponiveis = {}


        def atualizar_carros(event=None):

            data = combo_data.get()

            if not data:
                return

            df_data = df_bilhetagem[
                df_bilhetagem["data"] == data
            ]

            carros = sorted(
                df_data["carro"]
                .dropna()
                .astype(str)
                .unique()
                .tolist()
            )

            print("\n===== CONFERÊNCIA DA LISTA DE CARROS =====")
            print("Data selecionada:", data)
            print("Carros encontrados:", carros)
            print("12089 está na lista?", "12089" in carros)

            combo_carro["values"] = carros

            if carros:
                combo_carro.current(0)

                atualizar_linhas()
                atualizar_novos_carros()
                atualizar_empresas()

        def atualizar_linhas(event=None):

            data = combo_data.get()
            carro = combo_carro.get()

            if not data or not carro:
                combo_linha["values"] = []
                combo_empresa["values"] = []
                combo_nova_empresa["values"] = []
                return

            df_filtrado = df_bilhetagem[
                (df_bilhetagem["data"] == data) &
                (df_bilhetagem["carro"].astype(str) == carro)
            ]

            print("\n===== DIAGNÓSTICO ATUALIZAR LINHAS =====")
            print("Data selecionada:", data)
            print("Carro selecionado:", carro)
            print("Registros encontrados:", len(df_filtrado))
            print(
                "Linhas encontradas:",
                sorted(df_filtrado["Linha_Limpa"].dropna().unique().tolist())
            )

            linhas = sorted(
                df_filtrado["Linha_Limpa"]
                .dropna()
                .unique()
                .tolist()
            )

            combo_linha["values"] = linhas

            if linhas:
                combo_linha.current(0)
                atualizar_novas_linhas()
                atualizar_empresas()
                atualizar_sessoes()
            else:
                combo_linha.set("")
                combo_empresa["values"] = []
                combo_nova_empresa["values"] = []
                combo_sessao["values"] = []
                combo_sessao.set("")
                sessoes_disponiveis.clear()

        def atualizar_novos_carros(event=None):

            data = combo_data.get()

            if not data:
                return

            df_data = df_bilhetagem[
                df_bilhetagem["data"] == data
            ]

            carros = sorted(
                df_data["carro"]
                .dropna()
                .astype(str)
                .unique()
                .tolist()
            )

            carro_atual = combo_carro.get()

            if carro_atual:
                carros = [c for c in carros if c != carro_atual]

            combo_novo_carro["values"] = carros

            if carros:
                combo_novo_carro.current(0)

            atualizar_linhas()

        def atualizar_novas_linhas(event=None):

            data = combo_data.get()

            if not data:
                combo_nova_linha["values"] = []
                return

            linhas = sorted(
                df_bilhetagem.loc[
                    df_bilhetagem["data"] == data,
                    "Linha_Limpa"
                ].dropna().unique()
            )

            linha_atual = combo_linha.get()

            if linha_atual:
                linhas = [l for l in linhas if l != linha_atual]

            combo_nova_linha["values"] = linhas

            if linhas:
                combo_nova_linha.current(0)


        def atualizar_empresas(event=None):

            data = combo_data.get()
            carro = combo_carro.get()
            linha = combo_linha.get()

            if not data or not carro or not linha:
                combo_empresa["values"] = []
                combo_nova_empresa["values"] = []
                return

            df_filtrado = df_bilhetagem[
                (df_bilhetagem["data"] == data) &
                (df_bilhetagem["carro"].astype(str) == carro) &
                (df_bilhetagem["Linha_Limpa"] == linha)
            ]

            print("\nCONTAGEM POR EMPRESA:")
            print(df_filtrado["empresa"].value_counts().to_string())

            empresas = sorted(
                df_filtrado["empresa"]
                .dropna()
                .astype(str)
                .unique()
                .tolist()
            )

            print("\n===== CONFERÊNCIA DE EMPRESAS =====")
            print("Data:", data)
            print("Carro:", carro)
            print("Linha:", linha)
            print("Quantidade de registros:", len(df_filtrado))
            print("Empresas encontradas:", empresas)

            combo_empresa["values"] = empresas

            if empresas:
                combo_empresa.current(0)

            todas_empresas = sorted(
                df_bilhetagem["empresa"]
                .dropna()
                .astype(str)
                .unique()
                .tolist()
            )

            empresa_atual = combo_empresa.get()

            novas_empresas = [
                empresa for empresa in todas_empresas
                if empresa != empresa_atual
            ]

            combo_nova_empresa["values"] = novas_empresas

            if novas_empresas:
                combo_nova_empresa.current(0)

        def atualizar_novas_empresas(event=None):

            empresa_atual = combo_empresa.get()

            if not empresa_atual:
                combo_nova_empresa["values"] = []
                combo_nova_empresa.set("")
                return

            todas_empresas = sorted(
                df_bilhetagem["empresa"]
                .dropna()
                .astype(str)
                .unique()
                .tolist()
            )

            novas_empresas = [
                empresa for empresa in todas_empresas
                if empresa != empresa_atual
            ]

            combo_nova_empresa["values"] = novas_empresas

            if novas_empresas:
                combo_nova_empresa.current(0)
            else:
                combo_nova_empresa.set("")


        def atualizar_sessoes(event=None):

            sessoes_disponiveis.clear()
            combo_sessao["values"] = []

            data = combo_data.get()
            carro = combo_carro.get()
            linha = combo_linha.get()

            if not data or not carro or not linha:
                return

            df_sessoes = df_bilhetagem[
                (df_bilhetagem["data"].astype(str) == str(data)) &
                (df_bilhetagem["carro"].astype(str) == str(carro)) &
                (df_bilhetagem["Linha_Limpa"].astype(str) == str(linha))
            ].copy()

            colunas_sessao = [
                "cartao_motorista",
                "motorista",
                "inicio_sessao",
                "fim_sessao"
            ]

            df_sessoes = df_sessoes.dropna(
                subset=["inicio_sessao", "fim_sessao"]
            )

            df_sessoes = df_sessoes.drop_duplicates(
                subset=colunas_sessao
            )

            for _, registro in df_sessoes.iterrows():

                identificacao = (
                    f"{registro['motorista']} | "
                    f"Cartão: {registro['cartao_motorista']} | "
                    f"{registro['inicio_sessao']} até "
                    f"{registro['fim_sessao']}"
                )

                sessoes_disponiveis[identificacao] = {
                    "cartao_motorista": str(registro["cartao_motorista"]).strip(),
                    "inicio_sessao": str(registro["inicio_sessao"]).strip(),
                    "fim_sessao": str(registro["fim_sessao"]).strip()
                }

            opcoes = list(sessoes_disponiveis.keys())

            combo_sessao["values"] = opcoes

            if opcoes:
                combo_sessao.current(0)



        def atualizar_tipo(event=None):

            tipo = combo_tipo.get()

            # Esconde todos os campos de destino
            label_novo_carro.pack_forget()
            combo_novo_carro.pack_forget()

            label_nova_linha.pack_forget()
            combo_nova_linha.pack_forget()

            label_empresa.pack_forget()
            combo_empresa.pack_forget()

            label_nova_empresa.pack_forget()
            combo_nova_empresa.pack_forget()

            # Esconde os campos da correção de data
            label_sessao.pack_forget()
            combo_sessao.pack_forget()

            label_nova_data.pack_forget()
            combo_nova_data.pack_forget()

            if tipo == "Veículo":

                label_novo_carro.pack(pady=5)
                combo_novo_carro.pack()

            elif tipo == "Linha":

                label_nova_linha.pack(pady=5)
                combo_nova_linha.pack()

            elif tipo == "Empresa":

                label_empresa.pack(pady=5)
                combo_empresa.pack()

                label_nova_empresa.pack(pady=5)
                combo_nova_empresa.pack()

            elif tipo == "Data":

                label_sessao.pack(pady=5)
                combo_sessao.pack()

                label_nova_data.pack(pady=5)
                combo_nova_data.pack()

        combo_nova_data["values"] = datas_disponiveis

        combo_data.bind(
            "<<ComboboxSelected>>",
            atualizar_carros,
            add="+"
        )

        combo_carro.bind(
            "<<ComboboxSelected>>",
            atualizar_linhas,
            add="+"
        )

        combo_linha.bind(
            "<<ComboboxSelected>>",
            atualizar_empresas,
            add="+"
        )

        combo_linha.bind(
            "<<ComboboxSelected>>",
            atualizar_sessoes,
            add="+"
        )

        combo_empresa.bind(
            "<<ComboboxSelected>>",
            atualizar_novas_empresas
        )

        combo_tipo.bind(
            "<<ComboboxSelected>>",
            atualizar_tipo
        )

        atualizar_carros()
        atualizar_linhas()
        atualizar_novos_carros()
        atualizar_novas_linhas()
        atualizar_empresas()
        atualizar_novas_empresas()
        atualizar_tipo()

        if correcao:

            combo_data.set(
                correcao["data"]
            )

            atualizar_carros()

            if correcao["tipo"] == "veiculo":

                combo_tipo.set("Veículo")

            elif correcao["tipo"] == "linha":

                combo_tipo.set("Linha")

            elif correcao["tipo"] == "empresa":

                combo_tipo.set("Empresa")

            elif correcao["tipo"] == "data":

                combo_tipo.set("Data")

            atualizar_tipo()

            if correcao["tipo"] == "veiculo":

                combo_carro.set(
                    correcao["carro_antigo"]
                )

            else:

                combo_carro.set(
                    correcao["carro"]
                )

            atualizar_linhas()
            atualizar_novos_carros()

            if correcao["tipo"] == "veiculo":

                combo_linha.set(
                    correcao["linha"]
                )

            elif correcao["tipo"] == "linha":

                combo_linha.set(
                    correcao["linha_antiga"]
                )

            elif correcao["tipo"] == "empresa":

                combo_linha.set(
                    correcao["linha"]
                )

            elif correcao["tipo"] == "data":

                combo_linha.set(
                    correcao["linha"]
                )

            atualizar_novas_linhas()

            if correcao["tipo"] == "data":

                atualizar_sessoes()

                sessao_encontrada = None

                for identificacao, sessao in sessoes_disponiveis.items():

                    if (
                        sessao["cartao_motorista"] == str(correcao["cartao_motorista"]) and
                        sessao["inicio_sessao"] == str(correcao["inicio_sessao"]) and
                        sessao["fim_sessao"] == str(correcao["fim_sessao"])
                    ):
                        sessao_encontrada = identificacao
                        break

                if sessao_encontrada:
                    combo_sessao.set(sessao_encontrada)

                combo_nova_data.set(correcao["data_nova"])

            if correcao["tipo"] == "veiculo":

                combo_novo_carro.set(
                    correcao["carro_novo"]
                )

            elif correcao["tipo"] == "linha":

                combo_nova_linha.set(
                    correcao["linha_nova"]
                )

            elif correcao["tipo"] == "empresa":

                atualizar_empresas()

                combo_empresa.set(
                    correcao["empresa_antiga"]
                )

                todas_empresas = sorted(
                    df_bilhetagem["empresa"]
                    .dropna()
                    .astype(str)
                    .unique()
                    .tolist()
                )

                novas_empresas = [
                    empresa for empresa in todas_empresas
                    if empresa != correcao["empresa_antiga"]
                ]

                combo_nova_empresa["values"] = novas_empresas

                combo_nova_empresa.set(
                    correcao["empresa_nova"]
                )

            combo_tipo.focus_set()

        else:

            combo_data.focus_set()


        def salvar():

            if not combo_data.get():

                messagebox.showwarning(
                    "Atenção",
                    "Selecione a data.",
                    parent=janela_add
                )

                return

            if not combo_carro.get():

                messagebox.showwarning(
                    "Atenção",
                    "Selecione o carro.",
                    parent=janela_add
                )

                return

            if not combo_linha.get():

                messagebox.showwarning(
                    "Atenção",
                    "Selecione a linha.",
                    parent=janela_add
                )

                return

            tipo = combo_tipo.get()

            if tipo == "Data":

                if not combo_sessao.get():

                    messagebox.showwarning(
                        "Atenção",
                        "Selecione a sessão do motorista.",
                        parent=janela_add
                    )

                    return

                if not combo_nova_data.get():

                    messagebox.showwarning(
                        "Atenção",
                        "Selecione a nova data.",
                        parent=janela_add
                    )

                    return

                if combo_nova_data.get() == combo_data.get():

                    messagebox.showwarning(
                        "Atenção",
                        "A nova data deve ser diferente da data original.",
                        parent=janela_add
                    )

                    return

            if tipo == "Empresa":

                if not combo_empresa.get():

                    messagebox.showwarning(
                        "Atenção",
                        "Selecione a empresa atual.",
                        parent=janela_add
                    )

                    return

                if not combo_nova_empresa.get():

                    messagebox.showwarning(
                        "Atenção",
                        "Selecione a nova empresa.",
                        parent=janela_add
                    )

                    return

            if tipo == "Veículo":

                correcao = {
                    "tipo": "veiculo",
                    "data": combo_data.get(),
                    "carro_antigo": combo_carro.get(),
                    "linha": combo_linha.get(),
                    "carro_novo": combo_novo_carro.get()
                }

            elif tipo == "Linha":

                correcao = {
                    "tipo": "linha",
                    "data": combo_data.get(),
                    "carro": combo_carro.get(),
                    "linha_antiga": combo_linha.get(),
                    "linha_nova": combo_nova_linha.get()
                }

            elif tipo == "Empresa":

                correcao = {
                    "tipo": "empresa",
                    "data": combo_data.get(),
                    "carro": combo_carro.get(),
                    "linha": combo_linha.get(),
                    "empresa_antiga": combo_empresa.get(),
                    "empresa_nova": combo_nova_empresa.get()
                }


            elif tipo == "Data":

                sessao = sessoes_disponiveis.get(combo_sessao.get())

                if not sessao:

                    messagebox.showwarning(
                        "Atenção",
                        "Não foi possível identificar a sessão selecionada.",
                        parent=janela_add
                    )

                    return

                correcao = {
                    "tipo": "data",
                    "data": combo_data.get(),
                    "data_nova": combo_nova_data.get(),
                    "carro": combo_carro.get(),
                    "cartao_motorista": sessao["cartao_motorista"],
                    "inicio_sessao": sessao["inicio_sessao"],
                    "fim_sessao": sessao["fim_sessao"],
                    "linha": combo_linha.get()
                }


            for c in correcoes_bilhetagem:

                if c == correcao:

                    messagebox.showwarning(
                        "Correção já cadastrada",
                        "Esta correção já existe.",
                        parent=janela_add
                    )

                    return

            if indice is None:

                correcoes_bilhetagem.append(correcao)

                mensagem = "Correção salva com sucesso!"

            else:

                correcoes_bilhetagem[indice] = correcao

                mensagem = "Correção atualizada com sucesso!"

            salvar_correcoes_bilhetagem()
            atualizar_sistema()


            messagebox.showinfo(
                "Sucesso",
                mensagem,
                parent=janela_add
            )

            janela_add.destroy()

            atualizar_lista()

        texto_botao = "💾 Atualizar" if correcao else "💾 Salvar"

        tk.Button(
            janela_add,
            text=texto_botao,
            width=20,
            command=salvar
        ).pack(
            pady=15
        )

    def editar():

        selecionado = lista.curselection()

        if not selecionado:

            messagebox.showwarning(
                "Atenção",
                "Selecione uma correção para editar."
            )

            return

        indice = selecionado[0]

        correcao = correcoes_bilhetagem[indice]

        adicionar(
            correcao,
            indice
        )

    frame_botoes = tk.Frame(
        janela_lista
    )

    frame_botoes.pack(
        pady=10
    )

    def excluir():

        selecionado = lista.curselection()

        if not selecionado:

            messagebox.showwarning(
                "Atenção",
                "Selecione uma correção para excluir.",
                parent=janela_lista
            )

            return

        indice = selecionado[0]

        correcao = correcoes_bilhetagem[indice]

        if correcao["tipo"] == "veiculo":

            texto = (
                f"Data: {correcao['data']}\n\n"
                f"Veículo: {correcao['carro_antigo']} → {correcao['carro_novo']}\n"
                f"Linha: {correcao['linha']}"
            )

        elif correcao["tipo"] == "linha":

            texto = (
                f"Data: {correcao['data']}\n\n"
                f"Carro: {correcao['carro']}\n"
                f"Linha: {correcao['linha_antiga']} → {correcao['linha_nova']}"
            )

        elif correcao["tipo"] == "empresa":

            texto = (
                f"Data: {correcao['data']}\n\n"
                f"Carro: {correcao['carro']}\n"
                f"Linha: {correcao['linha']}\n"
                f"Empresa: {correcao['empresa_antiga']} → {correcao['empresa_nova']}"
            )

        elif correcao["tipo"] == "data":

            texto = (
                f"Data original: {correcao['data']}\n"
                f"Nova data: {correcao['data_nova']}\n\n"
                f"Veículo: {correcao['carro']}\n"
                f"Cartão do motorista: {correcao['cartao_motorista']}\n"
                f"Linha: {correcao['linha']}\n"
                f"Início da sessão: {correcao['inicio_sessao']}\n"
                f"Fim da sessão: {correcao['fim_sessao']}"
            )

        resposta = messagebox.askyesno(
            "Confirmar Exclusão",
            f"Deseja realmente excluir esta correção?\n\n{texto}",
            parent=janela_lista
        )

        if not resposta:

            return

        del correcoes_bilhetagem[indice]

        salvar_correcoes_bilhetagem()
        atualizar_sistema()
        atualizar_lista(indice)

        messagebox.showinfo(
            "Sucesso",
            "Correção excluída com sucesso.",
            parent=janela_lista
        )

    def limpar_todas():

        resposta = messagebox.askyesno(
            "Confirmar",
            "Deseja realmente remover TODAS as correções da bilhetagem?",
            parent=janela_lista
        )

        if not resposta:
            return

        correcoes_bilhetagem.clear()

        salvar_correcoes_bilhetagem()
        atualizar_sistema()
        atualizar_lista()

        contador_label.config(
            text=f"Total de Correções: {len(correcoes_bilhetagem)}"
        )

        messagebox.showinfo(
            "Sucesso",
            "Todas as correções da bilhetagem foram removidas.",
            parent=janela_lista
        )

    tk.Button(
        frame_botoes,
        text="➕ Adicionar",
        width=15,
        command=adicionar
    ).pack(side="left", padx=5)

    tk.Button(
        frame_botoes,
        text="✏️ Editar",
        width=15,
        command=editar
    ).pack(side="left", padx=5)

    tk.Button(
        frame_botoes,
        text="🗑️ Excluir",
        width=15,
        command=excluir
    ).pack(side="left", padx=5)

    tk.Button(
        frame_botoes,
        text="🧹 Limpar todas",
        width=15,
        command=limpar_todas
    ).pack(side="left", padx=5)


def exportar_excel():
    if df_bilhetagem is None:
        messagebox.showwarning("Erro", "Importe um PDF primeiro!")
        return

    caminho = filedialog.asksaveasfilename(defaultextension=".xlsx")

    if not caminho:
        return

    df_bilhetagem.to_excel(caminho, index=False)

    messagebox.showinfo("Sucesso", "Excel exportado com sucesso!")


def exportar_pdf_executivo():

    if df_bilhetagem is None:
        messagebox.showwarning(
            "Aviso",
            "Importe um PDF primeiro!"
        )
        return


    caminho = filedialog.asksaveasfilename(
        defaultextension=".pdf",
        filetypes=[("PDF", "*.pdf")]
    )

    if not caminho:
        return

    # PAGANTES

    pagantes = df_bilhetagem[
        df_bilhetagem["unidade"] > 0
    ]

    # INTEGRAÇÕES

    integracoes = df_bilhetagem[
        (df_bilhetagem["unidade"] == 0)
        &
        (
            df_bilhetagem["tipo"].isin([
                "ESTUDANTES",
                "PASSE FACIL",
                "VALE-TRANSPORTE"
            ])
        )
    ]

    # GRATUIDADES

    gratuidade = df_bilhetagem[
        df_bilhetagem["tipo"].isin([
            "IDOSO",
            "PCD",
            "FUNCIONAL"
        ])
    ]

    pdf = canvas.Canvas(caminho, pagesize=A4)

    # ==========================
    # TÍTULO
    # ==========================

    # Faixa superior
    pdf.setFillColorRGB(0.12, 0.18, 0.31)
    pdf.rect(0, 770, 600, 80, fill=True)

    # Título
    pdf.setFillColorRGB(1, 1, 1)
    pdf.setFont("Helvetica-Bold", 24)
    pdf.drawString(50, 810, "SIAOF")

    # Subtítulo
    pdf.setFont("Helvetica", 11)
    pdf.drawString(
        50,
        790,
        "Sistema Integrado de Análise Operacional e Financeiro"
    )

    # Volta para preto
    pdf.setFillColorRGB(0, 0, 0)

    # ==========================
    # INFORMAÇÕES DO RELATÓRIO
    # ==========================

    from datetime import datetime

    data_geracao = datetime.now().strftime("%d/%m/%Y %H:%M")

    pdf.setFont("Helvetica", 10)

    pdf.drawString(
        50,
        755,
        f"Arquivo analisado: {nome_arquivo_pdf}"
    )

    pdf.drawString(
        50,
        742,
        f"Gerado em: {data_geracao}"
    )

    # ==========================
    # DADOS GERAIS
    # ==========================

    total_registros = len(df_bilhetagem)
    receita_total = df_bilhetagem["valor_total"].sum()
    total_carros = df_bilhetagem["carro"].nunique()
    total_linhas = df_bilhetagem["linha"].nunique()

    registros_formatados = f"{total_registros:,}".replace(",", ".")

    receita_formatada = f"{receita_total:,.2f}"
    receita_formatada = receita_formatada.replace(",", "X")
    receita_formatada = receita_formatada.replace(".", ",")
    receita_formatada = receita_formatada.replace("X", ".")

    # ==========================
    # RESUMO EXECUTIVO
    # ==========================

    pdf.setFillColorRGB(0.12, 0.18, 0.31)
    pdf.rect(40, 690, 220, 25, fill=True)

    pdf.setFillColorRGB(1, 1, 1)
    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(50, 697, "Resumo Executivo")

    pdf.setFillColorRGB(0, 0, 0)

    pdf.setFont("Helvetica", 12)

    # Caixa dos indicadores

    pdf.setFillColorRGB(0.95, 0.95, 0.95)
    pdf.rect(50, 570, 300, 110, fill=True)

    pdf.setFillColorRGB(0, 0, 0)

    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(65, 655, "REGISTROS")
    pdf.drawString(220, 655, registros_formatados)

    pdf.drawString(65, 630, "CARROS")
    pdf.drawString(220, 630, str(total_carros))

    pdf.drawString(65, 605, "LINHAS")
    pdf.drawString(220, 605, str(total_linhas))

    pdf.drawString(65, 580, "RECEITA")
    pdf.drawString(220, 580, f"R$ {receita_formatada}")

    # ==========================
    # RODAPÉ
    # ==========================

    pdf.setFont("Helvetica-Oblique", 9)
    pdf.drawString(
        50,
        40,
        "Relatório gerado automaticamente pelo SIAOF"
    )

    # ==========================
    # PÁGINA 2
    # ==========================

    pdf.showPage()

    # Faixa superior

    pdf.setFillColorRGB(0.12, 0.18, 0.31)
    pdf.rect(0, 770, 600, 80, fill=True)

    pdf.setFillColorRGB(1, 1, 1)

    pdf.setFont("Helvetica-Bold", 22)
    pdf.drawString(50, 810, "SIAOF")

    pdf.setFont("Helvetica", 11)
    pdf.drawString(
        50,
        790,
        "Ranking das Linhas por Receita"
    )

    pdf.setFillColorRGB(0, 0, 0)

    ranking_linhas = (
    df_bilhetagem.groupby("linha")["valor_total"]
    .sum()
    .sort_values(ascending=False)
    .reset_index()
    )

    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(50, 740, "TOP 10 LINHAS POR RECEITA")

    # Cabeçalho da tabela

    pdf.setFillColorRGB(0.12, 0.18, 0.31)
    pdf.rect(50, 705, 500, 22, fill=True)
    pdf.setFillColorRGB(1, 1, 1)
    pdf.setFont("Helvetica-Bold", 10)
    pdf.drawString(60, 712, "POS.")
    pdf.drawString(110, 712, "LINHA")
    pdf.drawString(460, 712, "RECEITA")
    pdf.setFillColorRGB(0, 0, 0)

    y = 685

    pdf.setFont("Helvetica", 11)

    for i, (_, linha) in enumerate(ranking_linhas.head(10).iterrows(), start=1):

        valor = f"{linha['valor_total']:,.2f}"
        valor = valor.replace(",", "X")
        valor = valor.replace(".", ",")
        valor = valor.replace("X", ".")

        pdf.drawString(
            60,
            y,
            f"{i}º"
        )

        pdf.drawString(
            110,
            y,
            str(linha["linha"])[:45]
        )

        pdf.drawString(
            460,
            y,
            f"R$ {valor}"
        )
        pdf.line(50, y - 5, 550, y - 5)

        y -= 25


    # ==========================
    # PÁGINA 3 - RANKING DOS CARROS
    # ==========================

    pdf.showPage()

    # Cabeçalho

    pdf.setFillColorRGB(0.12, 0.18, 0.31)
    pdf.rect(0, 770, 600, 80, fill=True)

    pdf.setFillColorRGB(1, 1, 1)

    pdf.setFont("Helvetica-Bold", 24)
    pdf.drawString(50, 810, "SIAOF")

    pdf.setFont("Helvetica", 11)
    pdf.drawString(
        50,
        790,
        "Ranking dos Carros por Receita"
    )

    pdf.setFillColorRGB(0, 0, 0)

    # Ranking

    ranking_carros = (
        df_bilhetagem.groupby("carro")["valor_total"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )

    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(
        50,
        740,
        "TOP 10 CARROS POR RECEITA"
    )

    # Cabeçalho da tabela

    pdf.setFillColorRGB(0.12, 0.18, 0.31)

    pdf.rect(
        50,
        705,
        500,
        22,
        fill=True
    )

    pdf.setFillColorRGB(1, 1, 1)

    pdf.setFont("Helvetica-Bold", 10)

    pdf.drawString(
        60,
        712,
        "POS."
    )

    pdf.drawString(
        110,
        712,
        "CARRO"
    )

    pdf.drawString(
        460,
        712,
        "RECEITA"
    )

    pdf.setFillColorRGB(0, 0, 0)

    # Dados

    y = 685

    pdf.setFont("Helvetica", 11)

    for i, (_, carro) in enumerate(ranking_carros.head(10).iterrows(), start=1):

        valor = f"{carro['valor_total']:,.2f}"

        valor = valor.replace(",", "X")
        valor = valor.replace(".", ",")
        valor = valor.replace("X", ".")

        pdf.drawString(
            60,
            y,
            f"{i}º"
        )

        pdf.drawString(
            110,
            y,
            str(carro["carro"])
        )

        pdf.drawString(
            460,
            y,
            f"R$ {valor}"
        )

        pdf.line(
            50,
            y - 5,
            550,
            y - 5
        )

        y -= 25

    # Rodapé

    pdf.setFont("Helvetica-Oblique", 9)

    pdf.drawString(
        50,
        40,
        "Relatório gerado automaticamente pelo SIAOF"
    )



    # =====================================================
    # PÁGINA 4 - TOP 10 MOTORISTAS POR RECEITA
    # =====================================================

    pdf.showPage()

    # Cabeçalho
    pdf.setFillColorRGB(0.12, 0.18, 0.31)
    pdf.rect(0, 770, 600, 80, fill=True)

    pdf.setFillColorRGB(1, 1, 1)

    pdf.setFont("Helvetica-Bold", 24)
    pdf.drawString(50, 810, "SIAOF")

    pdf.setFont("Helvetica", 11)
    pdf.drawString(
        50,
        790,
        "Ranking dos Motoristas por Receita"
    )

    pdf.setFillColorRGB(0, 0, 0)

    # Título
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(
        50,
        740,
        "TOP 10 MOTORISTAS POR RECEITA"
    )

    # Ranking

    ranking_motoristas = (
        df_bilhetagem.groupby(["motorista", "cartao_motorista"])["valor_total"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )

    # Cabeçalho da tabela
    pdf.setFillColorRGB(0.12, 0.18, 0.31)
    pdf.rect(50, 700, 450, 20, fill=True)

    pdf.setFillColorRGB(1, 1, 1)

    pdf.setFont("Helvetica-Bold", 10)

    pdf.drawString(60, 707, "POS.")
    pdf.drawString(110, 707, "MOTORISTA")
    pdf.drawString(420, 707, "RECEITA")

    pdf.setFillColorRGB(0, 0, 0)

    # Dados
    y = 680

    pdf.setFont("Helvetica", 10)

    for i, (_, motorista) in enumerate(ranking_motoristas.head(10).iterrows(),start=1):

        valor = f"{motorista['valor_total']:,.2f}"
        valor = valor.replace(",", "X")
        valor = valor.replace(".", ",")
        valor = valor.replace("X", ".")

        pdf.drawString(
            60,
            y,
            f"{i}º"
        )

        nome_motorista = (
        f"{motorista['motorista']} "
        f"({motorista['cartao_motorista']})"
        )

        pdf.drawString(
            110,
            y,
            nome_motorista[:45]
        )

        pdf.drawString(
            420,
            y,
            f"R$ {valor}"
        )

        pdf.line(
            50,
            y - 8,
            500,
            y - 8
        )

        y -= 25

    # Rodapé
    pdf.setFont("Helvetica-Oblique", 9)

    pdf.drawString(
        50,
        40,
        "Relatório gerado automaticamente pelo SIAOF"
    )

    pdf.drawRightString(
        550,
        40,
        "Página 4"
    )


    # =====================================
    # PÁGINA 5 - TIPOS DE PASSAGEM
    # =====================================

    pdf.showPage()

    # CABEÇALHO

    pdf.setFillColorRGB(0.12, 0.18, 0.31)
    pdf.rect(0, 770, 600, 80, fill=True)

    pdf.setFillColorRGB(1, 1, 1)

    pdf.setFont("Helvetica-Bold", 24)
    pdf.drawString(50, 810, "SIAOF")

    pdf.setFont("Helvetica", 11)
    pdf.drawString(
        50,
        790,
        "Ranking dos Tipos de Passagem por Receita"
    )

    pdf.setFillColorRGB(0, 0, 0)

    # TÍTULO

    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(
        50,
        740,
        "TOP 10 TIPOS DE PASSAGEM"
    )

    # AGRUPAMENTO

    ranking_tipos = (
        df_bilhetagem.groupby("tipo")
        .agg({
            "quantidade": "sum",
            "valor_total": "sum"
        })
        .sort_values(
            "valor_total",
            ascending=False
        )
    .reset_index()
    )

    # CABEÇALHO DA TABELA

    pdf.setFillColorRGB(0.12, 0.18, 0.31)

    pdf.rect(
        50,
        710,
        500,
        20,
        fill=True
    )

    pdf.setFillColorRGB(1, 1, 1)

    pdf.setFont("Helvetica-Bold", 10)

    pdf.drawString(60, 716, "POS.")
    pdf.drawString(110, 716, "TIPO")
    pdf.drawString(320, 716, "QTD")
    pdf.drawString(430, 716, "RECEITA")

    pdf.setFillColorRGB(0, 0, 0)

    # LINHAS

    y = 680

    pdf.setFont("Helvetica", 11)

    for i, (_, tipo) in enumerate(
        ranking_tipos.head(10).iterrows(),
        start=1
    ):

        valor = f"{tipo['valor_total']:,.2f}"
        valor = valor.replace(",", "X")
        valor = valor.replace(".", ",")
        valor = valor.replace("X", ".")

        pdf.drawString(
            60,
            y,
            f"{i}º"
        )

        pdf.drawString(
            110,
            y,
            str(tipo["tipo"])
        )

        qtd = f"{int(tipo['quantidade']):,}".replace(",", ".")

        pdf.drawString(
            320,
            y,
            qtd
        )

        pdf.drawString(
            430,
            y,
            f"R$ {valor}"
        )

        pdf.line(
            50,
            y - 8,
            550,
            y - 8
        )

        y -= 25

    # RODAPÉ

    pdf.setFont("Helvetica-Oblique", 9)

    pdf.drawString(
        50,
        40,
        "Página 5"
    )

    # =====================================
    # PÁGINA 6 - INTEGRAÇÕES
    # =====================================

    pdf.showPage()

    # CABEÇALHO

    pdf.setFillColorRGB(0.12, 0.18, 0.31)
    pdf.rect(0, 770, 600, 80, fill=True)

    pdf.setFillColorRGB(1, 1, 1)

    pdf.setFont("Helvetica-Bold", 24)
    pdf.drawString(50, 810, "SIAOF")

    pdf.setFont("Helvetica", 11)
    pdf.drawString(50, 790, "Relatório de Integrações")

    pdf.setFillColorRGB(0, 0, 0)

    # TÍTULO

    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(50, 740, "INTEGRAÇÕES POR TIPO DE PASSAGEM")

    # DADOS

    integracoes = df_bilhetagem[
        (df_bilhetagem["unidade"] == 0)
        &
        (df_bilhetagem["tipo"].isin([
            "ESTUDANTES",
            "PASSE FACIL",
            "VALE-TRANSPORTE"
            ])
        )
    ]

    ranking_integracoes = (integracoes.groupby("tipo")["quantidade"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )

    # CABEÇALHO DA TABELA

    pdf.setFillColorRGB(0.12, 0.18, 0.31)

    pdf.rect(
        50,
        705,
        500,
        22,
        fill=True
    )

    pdf.setFillColorRGB(1, 1, 1)

    pdf.setFont("Helvetica-Bold", 10)

    pdf.drawString(60, 712, "POS.")
    pdf.drawString(120, 712, "TIPO")
    pdf.drawString(430, 712, "QUANTIDADE")

    pdf.setFillColorRGB(0, 0, 0)

    # LINHAS

    y = 680

    for i, (_, registro) in enumerate(
        ranking_integracoes.iterrows(),
        start=1
    ):

        qtd = f"{int(registro['quantidade']):,}".replace(",", ".")

        pdf.drawString(60, y, f"{i}º")

        pdf.drawString(120, y, str(registro["tipo"]))

        pdf.drawString(430, y, qtd)

        pdf.line(50, y - 8, 550, y - 8)

        y -= 25


    # TOTAL GERAL

    total_integracoes = ranking_integracoes["quantidade"].sum()

    pdf.setFont("Helvetica-Bold", 12)

    pdf.drawString(
        50,
        y - 20,
        f"TOTAL DE INTEGRAÇÕES: {total_integracoes:,}".replace(",", ".")
    )

    # RODAPÉ

    pdf.setFont("Helvetica-Oblique", 9)

    pdf.drawString(
        50,
        40,
        "Página 6"
    )

    # RODAPÉ

    pdf.setFont("Helvetica-Oblique", 9)

    pdf.drawString(
        50,
        40,
        "Página 6"
    )

    # =====================================
    # PÁGINA 7 - EMPRESAS
    # =====================================

    pdf.showPage()

    pdf.setFillColorRGB(0.12, 0.18, 0.31)
    pdf.rect(0, 770, 600, 80, fill=True)

    pdf.setFillColorRGB(1, 1, 1)

    pdf.setFont("Helvetica-Bold", 24)
    pdf.drawString(50, 810, "SIAOF")

    pdf.setFont("Helvetica", 11)
    pdf.drawString(
        50,
        790,
        "Resumo Consolidado por Empresa"
    )

    pdf.setFillColorRGB(0, 0, 0)

    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(
        50,
        740,
        "RECEITA POR EMPRESA"
    )

    ranking_empresas = (
        df_bilhetagem.groupby("empresa")
        .agg({
            "quantidade": "sum",
            "valor_total": "sum"
        })
        .reset_index()
        .sort_values(
            by="valor_total",
            ascending=False
        )
    )

    # CABEÇALHO DA TABELA

    pdf.setFillColorRGB(0.12, 0.18, 0.31)

    pdf.rect(
        50,
        705,
        500,
        22,
        fill=True
    )

    pdf.setFillColorRGB(1, 1, 1)

    pdf.setFont("Helvetica-Bold", 10)

    pdf.drawString(60, 712, "EMPRESA")
    pdf.drawString(360, 712, "QTD")
    pdf.drawString(450, 712, "RECEITA")

    pdf.setFillColorRGB(0, 0, 0)

    y = 680

    for _, empresa in ranking_empresas.iterrows():

        qtd = f"{int(empresa['quantidade']):,}"
        qtd = qtd.replace(",", ".")

        valor = f"{empresa['valor_total']:,.2f}"
        valor = valor.replace(",", "X")
        valor = valor.replace(".", ",")
        valor = valor.replace("X", ".")

        pdf.drawString(
            60,
            y,
            str(empresa["empresa"])[:40]
        )

        pdf.drawString(
            360,
            y,
            qtd
        )

        pdf.drawString(
            450,
            y,
            f"R$ {valor}"
        )

        pdf.line(
            50,
            y - 8,
            550,
            y - 8
        )

        y -= 25

    # PARTICIPAÇÃO

    y -= 30

    pdf.setFont("Helvetica-Bold", 14)

    pdf.drawString(
        50,
        y,
        "PARTICIPAÇÃO NA RECEITA TOTAL"
    )

    y -= 30

    receita_total_empresas = ranking_empresas["valor_total"].sum()

    pdf.setFont("Helvetica", 11)

    for _, empresa in ranking_empresas.iterrows():

        percentual = (
            empresa["valor_total"]
            / receita_total_empresas
        ) * 100

        pdf.drawString(
            60,
            y,
            str(empresa["empresa"])[:40]
        )

        pdf.drawString(
            450,
            y,
            f"{percentual:.2f}%"
        )

        y -= 20

    # RODAPÉ

    pdf.setFont("Helvetica-Oblique", 9)

    pdf.drawString(
        50,
        40,
        "Página 7"
    )


    pdf.showPage()

    # =====================================
    # PÁGINA 8 - EMPRESA X PASSAGEM
    # =====================================

    pdf.setFillColorRGB(0.12, 0.18, 0.31)
    pdf.rect(0, 770, 600, 80, fill=True)

    pdf.setFillColorRGB(1, 1, 1)

    pdf.setFont("Helvetica-Bold", 24)
    pdf.drawString(50, 810, "SIAOF")

    pdf.setFont("Helvetica", 11)
    pdf.drawString(
        50,
        790,
        "Detalhamento por Empresa"
    )

    pdf.setFillColorRGB(0, 0, 0)

    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(
        50,
        740,
        "EMPRESA X TIPO DE PASSAGEM"
    )

    y = 710

    for empresa in df_bilhetagem["empresa"].unique():

        dados_empresa = df_bilhetagem[
            df_bilhetagem["empresa"] == empresa
        ]

        ranking_empresa = (
            dados_empresa
            .groupby("tipo")
            .agg({
                "quantidade": "sum",
                "valor_total": "sum"
            })
            .reset_index()
            .sort_values(
                by="quantidade",
                ascending=False
            )
        )

        # NOME DA EMPRESA

        pdf.setFont("Helvetica-Bold", 12)

        pdf.drawString(
            50,
            y,
            empresa
        )

        y -= 20

        # CABEÇALHO

        pdf.setFillColorRGB(0.12, 0.18, 0.31)

        pdf.rect(
            50,
            y,
            500,
            18,
            fill=True
        )

        pdf.setFillColorRGB(1, 1, 1)

        pdf.setFont("Helvetica-Bold", 9)

        pdf.drawString(60, y + 5, "TIPO")
        pdf.drawString(320, y + 5, "QTD")
        pdf.drawString(420, y + 5, "RECEITA")

        pdf.setFillColorRGB(0, 0, 0)

        y -= 25

        for _, linha in ranking_empresa.iterrows():

            qtd = f"{int(linha['quantidade']):,}"
            qtd = qtd.replace(",", ".")

            valor = f"{linha['valor_total']:,.2f}"
            valor = valor.replace(",", "X")
            valor = valor.replace(".", ",")
            valor = valor.replace("X", ".")

            pdf.drawString(
                60,
                y,
                str(linha["tipo"])
            )

            pdf.drawString(
                320,
                y,
                qtd
            )

            pdf.drawString(
                420,
                y,
                f"R$ {valor}"
            )

            y -= 18

        y -= 25

    pdf.setFont("Helvetica-Oblique", 9)

    pdf.drawString(
        50,
        40,
        "Página 8"
    )

    # =====================================
    # PÁGINA 9 - GRATUIDADES
    # =====================================

    pdf.showPage()

    # CABEÇALHO

    pdf.setFillColorRGB(0.12, 0.18, 0.31)
    pdf.rect(0, 770, 600, 80, fill=True)

    pdf.setFillColorRGB(1, 1, 1)

    pdf.setFont("Helvetica-Bold", 24)
    pdf.drawString(50, 810, "SIAOF")

    pdf.setFont("Helvetica", 11)
    pdf.drawString(50, 790, "Relatório de Gratuidades")

    pdf.setFillColorRGB(0, 0, 0)

    # TÍTULO

    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(50, 740, "GRATUIDADES POR TIPO DE PASSAGEM")

    # DADOS

    gratuidades = df_bilhetagem[
        df_bilhetagem["tipo"].isin([
            "IDOSO",
            "PCD",
            "FUNCIONAL"
        ])
    ]

    ranking_gratuidades = (
        gratuidades.groupby("tipo")["quantidade"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )

    # CABEÇALHO DA TABELA

    pdf.setFillColorRGB(0.12, 0.18, 0.31)

    pdf.rect(
        50,
        705,
        500,
        22,
        fill=True
    )

    pdf.setFillColorRGB(1, 1, 1)

    pdf.setFont("Helvetica-Bold", 10)

    pdf.drawString(60, 712, "POS.")
    pdf.drawString(120, 712, "TIPO")
    pdf.drawString(430, 712, "QUANTIDADE")

    pdf.setFillColorRGB(0, 0, 0)

    # LINHAS

    y = 680

    for i, (_, registro) in enumerate(
        ranking_gratuidades.iterrows(),
        start=1
    ):

        qtd = f"{int(registro['quantidade']):,}".replace(",", ".")

        pdf.drawString(60, y, f"{i}º")
        pdf.drawString(120, y, str(registro["tipo"]))
        pdf.drawString(430, y, qtd)

        pdf.line(
            50,
            y - 8,
            550,
            y - 8
        )

        y -= 25

    # TOTAL

    total_gratuidades = ranking_gratuidades["quantidade"].sum()

    pdf.setFont("Helvetica-Bold", 12)

    pdf.drawString(
        50,
        y - 20,
        f"TOTAL DE GRATUIDADES: {total_gratuidades:,}".replace(",", ".")
    )

    # PARTICIPAÇÃO

    y -= 70

    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(
        50,
        y,
        "PARTICIPAÇÃO NAS GRATUIDADES"
    )

    y -= 30

    pdf.setFont("Helvetica", 11)

    for _, registro in ranking_gratuidades.iterrows():

        percentual = (
            registro["quantidade"]
            / total_gratuidades
            * 100
        )

        pdf.drawString(
            60,
            y,
            str(registro["tipo"])
        )

        pdf.drawRightString(
            500,
            y,
            f"{percentual:.2f}%"
        )

        y -= 22

    # RODAPÉ

    pdf.setFont("Helvetica-Oblique", 9)

    pdf.drawString(
        50,
        40,
        "Página 9"
    )

    # =====================================
    # INDICADORES GERAIS
    # =====================================

    receita_total = df_bilhetagem["valor_total"].sum()

    passageiros_total = df_bilhetagem["quantidade"].sum()

    carros_operados = df_bilhetagem["carro"].nunique()

    linhas_operadas = df_bilhetagem["linha"].nunique()

    motoristas_operados = (
        df_bilhetagem["motorista"] +
        " (" +
        df_bilhetagem["cartao_motorista"] +
        ")"
    ).nunique()

    # PAGANTES

    pagantes = df_bilhetagem[df_bilhetagem["unidade"] > 0]

    passageiros_pagantes = pagantes["quantidade"].sum()

    receita_pagantes = pagantes["valor_total"].sum()

    # INTEGRAÇÕES

    integracoes = df_bilhetagem[
        (df_bilhetagem["unidade"] == 0)
        &
        (
            df_bilhetagem["tipo"].isin([
                "ESTUDANTES",
                "PASSE FACIL",
                "VALE-TRANSPORTE"
            ])
        )
    ]

    total_integracoes = integracoes["quantidade"].sum()

    # GRATUIDADES

    gratuidade = df_bilhetagem[
        df_bilhetagem["tipo"].isin([
            "IDOSO",
            "PCD",
            "FUNCIONAL"
        ])
    ]

    total_gratuidade = gratuidade["quantidade"].sum()

    # PASSAGEIRO EQUIVALENTE

    peq = 0

    for _, row in pagantes.iterrows():

        tipo = str(row["tipo"]).upper()

        qtd = row["quantidade"]

        if tipo == "ESTUDANTES":
            peq += qtd * 0.5

        elif tipo == "ESTUDANTIL TDV":
            pass

        else:
            peq += qtd

    # TICKET MÉDIO

    if peq > 0:
        ticket_medio = receita_pagantes / peq
        perc_pagantes = (passageiros_pagantes / passageiros_total) * 100
        perc_integracoes = (total_integracoes / passageiros_total) * 100
        perc_gratuidade = (total_gratuidade / passageiros_total) * 100
    else:
        ticket_medio = 0


    # =====================================
    # PÁGINA 10 - DASHBOARD EXECUTIVO
    # =====================================

    pdf.showPage()

    # CABEÇALHO

    pdf.setFillColorRGB(0.12, 0.18, 0.31)
    pdf.rect(0, 770, 600, 80, fill=True)

    pdf.setFillColorRGB(1, 1, 1)

    pdf.setFont("Helvetica-Bold", 24)
    pdf.drawString(50, 810, "SIAOF")

    pdf.setFont("Helvetica", 11)
    pdf.drawString(50, 790, "Dashboard Executivo")

    pdf.setFillColorRGB(0, 0, 0)

    # TÍTULO

    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(50, 735, "INDICADORES GERAIS DO DIA")

    # INDICADORES

    pdf.setFont("Helvetica-Bold", 12)

    y = 690

    pdf.drawString(60, y, "Receita Total:")
    pdf.drawString(300, y, f"R$ {receita_total:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))

    y -= 30

    pdf.drawString(60, y, "Passageiros Totais:")
    pdf.drawString(300, y, f"{passageiros_total:,}".replace(",", "."))

    y -= 25

    pdf.drawString(60, y, "Passageiros Pagantes:")
    pdf.drawString(300, y, f"{passageiros_pagantes:,}".replace(",", "."))

    y -= 25

    pdf.drawString(60, y, "Passageiros Equivalentes:")
    pdf.drawString(300, y, f"{peq:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))

    y -= 25

    pdf.drawString(60, y, "Integrações:")
    pdf.drawString(300, y, f"{total_integracoes:,}".replace(",", "."))

    y -= 25

    pdf.drawString(60, y, "Gratuidades:")
    pdf.drawString(300, y, f"{total_gratuidade:,}".replace(",", "."))

    y -= 25

    pdf.drawString(60, y, "Ticket Médio:")
    pdf.drawString(300, y, f"R$ {ticket_medio:.2f}".replace(".", ","))

    y -= 40

    pdf.drawString(60, y, "Carros Operados:")
    pdf.drawString(300, y, str(carros_operados))

    y -= 25

    pdf.drawString(60, y, "Linhas Operadas:")
    pdf.drawString(300, y, str(linhas_operadas))

    y -= 25

    pdf.drawString(60, y, "Motoristas Operados:")
    pdf.drawString(300, y, str(motoristas_operados))

    # PARTICIPAÇÃO

    y -= 70

    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(50, y, "PARTICIPAÇÃO DOS PASSAGEIROS")

    y -= 40

    pdf.setFont("Helvetica", 12)

    pdf.drawString(60, y, "Pagantes")
    pdf.drawRightString(500, y, f"{perc_pagantes:.2f}%")

    y -= 25

    pdf.drawString(60, y, "Integrações")
    pdf.drawRightString(500, y, f"{perc_integracoes:.2f}%")

    y -= 25

    pdf.drawString(60, y, "Gratuidades")
    pdf.drawRightString(500, y, f"{perc_gratuidade:.2f}%")

    # RODAPÉ

    pdf.setFont("Helvetica-Oblique", 9)
    pdf.drawString(50, 40, "Página 10")


    # ==========================
    # FINALIZA PDF
    # ==========================

    pdf.save()

    messagebox.showinfo(
        "Sucesso",
        "PDF gerado com sucesso!"
    )


def mostrar_grafico():
    if df_bilhetagem is None:
        messagebox.showwarning("Erro", "Importe um PDF primeiro!")
        return

    agrupado = df_bilhetagem.groupby("linha").agg({
        "quantidade": "sum",
        "valor_total": "sum"
    }).reset_index()

    top5 = agrupado.sort_values(by="valor_total", ascending=True).tail(5)

    plt.figure(figsize=(10, 6))

    bars = plt.barh(top5["linha"], top5["valor_total"])

    plt.title("TOP 5 LINHAS POR RECEITA", fontsize=14, fontweight="bold")
    plt.xlabel("Receita (R$)")
    plt.ylabel("Linhas")

    # Remover bordas feias
    plt.gca().spines['top'].set_visible(False)
    plt.gca().spines['right'].set_visible(False)

    # Grid leve
    plt.grid(axis='x', linestyle='--', alpha=0.5)

    # Valores nas barras
    for bar in bars:
        valor = bar.get_width()
        plt.text(valor, bar.get_y() + bar.get_height()/2,
                 f'R$ {valor:.2f}',
                 va='center')

    plt.tight_layout()
    plt.show()


def grafico_pizza():
    if df_bilhetagem is None:
        messagebox.showwarning("Erro", "Importe um PDF primeiro!")
        return

    agrupado = df_bilhetagem.groupby("tipo")["valor_total"].sum()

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


def relatorio_geral_gui():
    if df_bilhetagem is None:
        messagebox.showwarning("Erro", "Importe um PDF primeiro!")
        return

    total_pass = int(df_bilhetagem["quantidade"].sum())
    total_valor = df_bilhetagem["valor_total"].sum()

    mensagem = f"Total Passageiros: {total_pass}\nReceita: R$ {total_valor:.2f}"
    messagebox.showinfo("Relatório Geral", mensagem)


def ranking_linhas_gui():
    if df_bilhetagem is None:
        messagebox.showwarning("Erro", "Importe um PDF primeiro!")
        return

    agrupado = df_bilhetagem.groupby("linha").agg({
        "quantidade": "sum",
        "valor_total": "sum"
    }).reset_index()

    ranking = agrupado.sort_values(by="valor_total", ascending=False)

    texto = "===== RANKING DE RECEITA POR LINHAS =====\n"

    for i, row in ranking.iterrows():
        posicao = ranking.index.get_loc(i) + 1

        texto += f"\n{posicao}º - {row['linha']}\n"
        texto += f"Passageiros: {int(row['quantidade'])}\n"
        texto += f"Receita: R$ {row['valor_total']:.2f}\n"

    mostrar_texto_scroll("Ranking das Linhas", texto)


def relatorio_geral_linhas_gui():
    if df_bilhetagem is None:
        messagebox.showwarning("Erro", "Importe um PDF primeiro!")
        return

    agrupado = df_bilhetagem.groupby("linha").agg({
        "quantidade": "sum",
        "valor_total": "sum"
    })

    texto = "===== RELATÓRIO GERAL POR LINHA =====\n"

    total_pass = 0
    total_valor = 0

    for linha, dados in agrupado.iterrows():
        texto += f"\nLinha: {linha}\n"
        texto += f"Passageiros: {int(dados['quantidade'])}\n"
        texto += f"Receita: R$ {dados['valor_total']:.2f}\n"

        total_pass += int(dados['quantidade'])
        total_valor += dados['valor_total']

    texto += "\n===== TOTAL GERAL =====\n"
    texto += f"Total Passageiros: {total_pass}\n"
    texto += f"Receita Total: R$ {total_valor:.2f}"

    mostrar_texto_scroll("Relatório Geral por Linha", texto)


def ranking_motoristas_gui():
    if df_bilhetagem is None:
        messagebox.showwarning("Erro", "Importe um PDF primeiro!")
        return

    agrupado = df_bilhetagem.groupby("motorista").agg({
        "quantidade": "sum",
        "valor_total": "sum"
    }).reset_index()

    ranking = agrupado.sort_values(by="valor_total", ascending=False)

    texto = "===== RANKING DE RECEITA POR MOTORISTAS =====\n"

    for i, row in ranking.iterrows():
        posicao = ranking.index.get_loc(i) + 1

        texto += f"\n{posicao}º - {row['motorista']}\n"
        texto += f"Passageiros: {int(row['quantidade'])}\n"
        texto += f"Receita: R$ {row['valor_total']:.2f}\n"

    mostrar_texto_scroll("Ranking de Motoristas", texto)


def ranking_carros_gui():
    if df_bilhetagem is None:
        messagebox.showwarning("Erro", "Importe um PDF primeiro!")
        return

    agrupado = df_bilhetagem.groupby("carro").agg({
        "quantidade": "sum",
        "valor_total": "sum"
    }).reset_index()

    ranking = agrupado.sort_values(by="valor_total", ascending=False)

    texto = "===== RANKING DE RECEITA POR CARROS =====\n"

    for i, row in ranking.iterrows():
        posicao = ranking.index.get_loc(i) + 1

        texto += f"\n{posicao}º - Carro {row['carro']}\n"
        texto += f"Passageiros: {int(row['quantidade'])}\n"
        texto += f"Receita: R$ {row['valor_total']:.2f}\n"

    mostrar_texto_scroll("Ranking de Carros", texto)


# Interface
janela = tk.Tk()

try:
    icone = PhotoImage(file=resource_path("siaof.png"))
    janela.iconphoto(True, icone)
except (tk.TclError, OSError) as erro:
    print(f"Ícone não carregado: {erro}")

janela.title("SIAOF - Sistema Integrado de Análise Operacional e Financeiro")

largura = 700
altura = 970

largura_tela = janela.winfo_screenwidth()
altura_tela = janela.winfo_screenheight()

x = int((largura_tela - largura) / 2)
y = int((altura_tela - altura) / 6)

janela.geometry(f"{largura}x{altura}+{x}+{y}")
janela.resizable(False, False)

tk.Label(
    janela,
    text="SIAOF",
    font=("Arial", 28, "bold"),
    bg="#f4f6f8",
    fg="#2c3e50"
).pack(pady=(20, 5))

tk.Label(
    janela,
    text="Sistema Integrado de Análise Operacional e Financeiro",
    font=("Arial", 10),
    bg="#f4f6f8",
    fg="#7f8c8d"
).pack(pady=(0, 20))

info_var = tk.StringVar()
info_var.set("Nenhum PDF carregado")

frame_info = tk.Frame(
    janela,
    bg="white",
    bd=1,
    relief="solid"
)

frame_info = tk.Frame(
    janela,
    bg="#ffffff",
    bd=2,
    relief="groove"
)

frame_info.pack(
    fill="x",
    padx=40,
    pady=(0,8)
)

lbl_info = tk.Label(
    frame_info,
    textvariable=info_var,
    font=("Segoe UI", 11, "bold"),
    bg="#ffffff",
    fg="#1f2d3d",
    justify="center",
    pady=8
)

lbl_info.pack(
    fill="x",
    padx=20,
    pady=5
)


def on_enter(e):
    e.widget['bg'] = '#1abc9c'  # verde moderno


def on_leave(e):
    e.widget['bg'] = '#3498db'  # azul original


botoes_sistema = []


def alternar_tema():

    global tema_escuro

    if not tema_escuro:

        janela.config(bg="#1e1e1e")

        frame_info.config(bg="#2d2d2d")

        lbl_info.config(
            bg="#2d2d2d",
            fg="white"
        )

        tema_escuro = True

    else:

        janela.config(bg="#f0f0f0")

        frame_info.config(bg="#ffffff")

        lbl_info.config(
            bg="#ffffff",
            fg="#1f2d3d"
        )

        tema_escuro = False


def menu_relatorios_diarios():

    janela_rel = tk.Toplevel(janela)

    janela_rel.title("Relatórios Diários")
    janela_rel.geometry("350x220")
    janela_rel.resizable(False, False)

    tk.Label(
        janela_rel,
        text="RELATÓRIOS DIÁRIOS",
        font=("Segoe UI", 12, "bold")
    ).pack(pady=10)

    tk.Button(
        janela_rel,
        text="Linha Diário",
        command=relatorio_linha_diario,
        width=25
    ).pack(pady=5)

    tk.Button(
        janela_rel,
        text="Veículo Diário",
        command=relatorio_veiculo_diario,
        width=25
    ).pack(pady=5)

    tk.Button(
        janela_rel,
        text="Empresa Diário",
        command=relatorio_empresa_diario,
        width=25
    ).pack(pady=5)


def menu_relatorios_mensais():

    janela_rel = tk.Toplevel(janela)

    janela_rel.title("Relatórios Mensais")
    janela_rel.geometry("350x220")
    janela_rel.resizable(False, False)

    tk.Label(
        janela_rel,
        text="RELATÓRIOS MENSAIS",
        font=("Segoe UI", 12, "bold")
    ).pack(pady=10)

    tk.Button(
        janela_rel,
        text="Linha Mensal",
        command=relatorio_linha_mensal,
        width=25
    ).pack(pady=5)

    tk.Button(
        janela_rel,
        text="Veículo Mensal",
        command=relatorio_veiculo_mensal,
        width=25
    ).pack(pady=5)

    tk.Button(
        janela_rel,
        text="Empresa Mensal",
        command=relatorio_empresa_mensal,
        width=25
    ).pack(pady=5)


def menu_relatorios_pdf():

    janela_pdf = tk.Toplevel()

    janela_pdf.title(
        "Relatórios PDF"
    )

    janela_pdf.geometry(
        "300x300"
    )

    criar_botao(
        "🏢 Empresa Diário PDF",
        exportar_pdf_empresa_diario,
        parent=janela_pdf
    ).pack(pady=3)

    criar_botao(
        "📋 Linha Diário PDF",
        exportar_pdf_linha_diario,
        parent=janela_pdf
    ).pack(pady=3)

    criar_botao(
        "🚌 Veículo Diário PDF",
        exportar_pdf_veiculo_diario,
        parent=janela_pdf
    ).pack(pady=3)

    criar_botao(
        "🏢 Empresa Mensal PDF",
        exportar_pdf_empresa_mensal,
        parent=janela_pdf
    ).pack(pady=3)

    criar_botao(
        "📋 Linha Mensal PDF",
        exportar_pdf_linha_mensal,
        parent=janela_pdf
    ).pack(pady=3)

    criar_botao(
        "🚌 Veículo Mensal PDF",
        exportar_pdf_veiculo_mensal,
        parent=janela_pdf
    ).pack(pady=3)

    criar_botao(
        "📄 PDF Executivo",
        exportar_pdf_executivo,
        parent=janela_pdf
    ).pack(pady=3)


def troca_veiculo_manual():

    # ==========================================
    # VERIFICAÇÕES
    # ==========================================

    if df_viagens is None:

        messagebox.showwarning(
            "Aviso",
            "Importe o relatório de viagens primeiro."
        )

        return

    if df_viagens.empty:

        messagebox.showwarning(
            "Aviso",
            "Não existem dados de viagens carregados."
        )

        return

    # ==========================================
    # JANELA
    # ==========================================

    janela_troca = tk.Toplevel()

    janela_troca.title(
        "Troca de Veículo"
    )

    centralizar_janela(
        janela_troca,
        450,
        400
    )

    janela_troca.bind(
        "<Escape>",
        lambda e: janela_troca.destroy()
    )

    # ==========================================
    # TÍTULO
    # ==========================================

    tk.Label(
        janela_troca,
        text="TROCA DE VEÍCULO",
        font=("Arial", 14, "bold")
    ).pack(pady=15)

    tk.Label(
        janela_troca,
        text=(
            "Use esta função quando dois veículos "
            "estiverem trocados no relatório de viagens."
        ),
        wraplength=380,
        justify="center"
    ).pack(pady=5)

    # ==========================================
    # DATA
    # ==========================================

    tk.Label(
        janela_troca,
        text="Data:"
    ).pack(pady=(15, 5))

    datas_disponiveis = sorted(
        df_viagens["Data"]
        .astype(str)
        .dropna()
        .unique()
        .tolist()
    )

    combo_data = ttk.Combobox(
        janela_troca,
        values=datas_disponiveis,
        state="readonly",
        width=25
    )

    combo_data.pack()

    if datas_disponiveis:
        combo_data.current(0)

    # ==========================================
    # VEÍCULO 1
    # ==========================================

    tk.Label(
        janela_troca,
        text="Veículo 1:"
    ).pack(pady=(15, 5))

    combo_veiculo_1 = ttk.Combobox(
        janela_troca,
        state="readonly",
        width=25
    )

    combo_veiculo_1.pack()

    # ==========================================
    # VEÍCULO 2
    # ==========================================

    tk.Label(
        janela_troca,
        text="Veículo 2:"
    ).pack(pady=(15, 5))

    combo_veiculo_2 = ttk.Combobox(
        janela_troca,
        state="readonly",
        width=25
    )

    combo_veiculo_2.pack()

    # ==========================================
    # CARREGAR VEÍCULOS DA DATA
    # ==========================================

    def carregar_veiculos(event=None):

        data = combo_data.get().strip()

        if not data:
            return

        filtro = (
            df_viagens["Data"]
            .astype(str)
            == data
        )

        veiculos = sorted(
            df_viagens.loc[
                filtro,
                "Veiculo_Limpo"
            ]
            .astype(str)
            .dropna()
            .unique()
            .tolist()
        )

        combo_veiculo_1["values"] = veiculos
        combo_veiculo_2["values"] = veiculos

        combo_veiculo_1.set("")
        combo_veiculo_2.set("")

    combo_data.bind(
        "<<ComboboxSelected>>",
        carregar_veiculos
    )

    # Carrega os veículos da primeira data
    carregar_veiculos()

    # ==========================================
    # STATUS
    # ==========================================

    label_status = tk.Label(
        janela_troca,
        text="",
        font=("Arial", 9)
    )

    label_status.pack(pady=10)

    # ==========================================
    # TROCAR
    # ==========================================

    def trocar():

        data = combo_data.get().strip()

        veiculo_1 = (
            combo_veiculo_1
            .get()
            .strip()
        )

        veiculo_2 = (
            combo_veiculo_2
            .get()
            .strip()
        )

        # --------------------------------------
        # VALIDAÇÕES
        # --------------------------------------

        if not data:

            messagebox.showwarning(
                "Atenção",
                "Selecione a data.",
                parent=janela_troca
            )

            return

        if not veiculo_1:

            messagebox.showwarning(
                "Atenção",
                "Selecione o Veículo 1.",
                parent=janela_troca
            )

            return

        if not veiculo_2:

            messagebox.showwarning(
                "Atenção",
                "Selecione o Veículo 2.",
                parent=janela_troca
            )

            return

        if veiculo_1 == veiculo_2:

            messagebox.showwarning(
                "Atenção",
                "Os dois veículos precisam ser diferentes.",
                parent=janela_troca
            )

            return

        # --------------------------------------
        # VERIFICA SE JÁ EXISTE
        # --------------------------------------

        for correcao in correcoes_troca_veiculo:

            mesma_data = (
                str(correcao["data"])
                == str(data)
            )

            mesma_troca = (
                (
                    str(correcao["veiculo_1"])
                    == str(veiculo_1)
                    and
                    str(correcao["veiculo_2"])
                    == str(veiculo_2)
                )
                or
                (
                    str(correcao["veiculo_1"])
                    == str(veiculo_2)
                    and
                    str(correcao["veiculo_2"])
                    == str(veiculo_1)
                )
            )

            if mesma_data and mesma_troca:

                messagebox.showwarning(
                    "Troca já cadastrada",
                    (
                        f"Já existe uma troca para esta data:\n\n"
                        f"{veiculo_1} ↔ {veiculo_2}"
                    ),
                    parent=janela_troca
                )

                return

        # --------------------------------------
        # CONFIRMAÇÃO
        # --------------------------------------

        resposta = messagebox.askyesno(
            "Confirmar Troca",
            (
                f"Data: {data}\n\n"
                f"Veículo 1: {veiculo_1}\n"
                f"Veículo 2: {veiculo_2}\n\n"
                f"Os dados desses dois veículos serão trocados "
                f"somente nesta data.\n\n"
                f"Deseja continuar?"
            ),
            parent=janela_troca
        )

        if not resposta:
            return


        # --------------------------------------
        # SALVA A TROCA
        # --------------------------------------

        nova_correcao = {
            "data": data,
            "veiculo_1": veiculo_1,
            "veiculo_2": veiculo_2
        }

        correcoes_troca_veiculo.append(nova_correcao)

        try:
            salvar_correcoes_troca_veiculo()

        except (OSError, TypeError, ValueError) as erro:

            # Remove a nova correção da memória
            correcoes_troca_veiculo.pop()

            messagebox.showerror(
                "Erro ao salvar",
                f"Não foi possível salvar a troca:\n\n{erro}",
                parent=janela_troca
            )

            return

        # --------------------------------------
        # RECALCULA O SISTEMA
        # --------------------------------------

        atualizar_sistema()


        # --------------------------------------
        # MENSAGEM
        # --------------------------------------

        label_status.config(
            text=(
                f"Troca realizada: "
                f"{veiculo_1} ↔ {veiculo_2}"
            ),
            fg="green"
        )

        messagebox.showinfo(
            "Sucesso",
            (
                f"Troca cadastrada com sucesso!\n\n"
                f"Data: {data}\n"
                f"{veiculo_1} ↔ {veiculo_2}"
            ),
            parent=janela_troca
        )

        janela_troca.destroy()

    # ==========================================
    # BOTÃO
    # ==========================================

    tk.Button(
        janela_troca,
        text="🔄 TROCAR",
        width=20,
        height=2,
        bg="#2c3e50",
        fg="#ecf0f1",
        font=("Arial", 11, "bold"),
        command=trocar
    ).pack(pady=10)



def gerenciar_trocas_veiculos():


    janela_lista = tk.Toplevel()
    janela_lista.title("Gerenciar Trocas de Veículos")

    centralizar_janela(janela_lista, 750, 450)

    tk.Label(
        janela_lista,
        text="GERENCIAR TROCAS DE VEÍCULOS",
        font=("Arial", 14, "bold")
    ).pack(pady=10)

    tk.Label(
        janela_lista,
        text="Selecione uma troca para editar ou excluir."
    ).pack(pady=5)

    lista = tk.Listbox(
        janela_lista,
        width=75,
        height=14,
        font=("Consolas", 10)
    )
    lista.pack(padx=15, pady=10, fill="both", expand=True)

    contador = tk.Label(
        janela_lista,
        text=""
    )
    contador.pack()

    def atualizar_lista():

        lista.delete(0, tk.END)

        for correcao in correcoes_troca_veiculo:

            lista.insert(
                tk.END,
                f"Data: {correcao['data']} | "
                f"{correcao['veiculo_1']} <-> "
                f"{correcao['veiculo_2']}"
            )

        contador.config(
            text=f"Total de trocas cadastradas: "
                 f"{len(correcoes_troca_veiculo)}"
        )

    def obter_selecao():

        selecionado = lista.curselection()

        if not selecionado:
            messagebox.showwarning(
                "Atenção",
                "Selecione uma troca na lista.",
                parent=janela_lista
            )
            return None

        return selecionado[0]

    def editar():

        indice = obter_selecao()

        if indice is None:
            return

        correcao = correcoes_troca_veiculo[indice]

        janela_edicao = tk.Toplevel(janela_lista)
        janela_edicao.title("Editar Troca de Veículos")

        centralizar_janela(janela_edicao, 400, 320)

        tk.Label(
            janela_edicao,
            text="Data:"
        ).pack(pady=(15, 5))

        datas = []

        if df_viagens is not None and not df_viagens.empty:
            datas = sorted(
                df_viagens["Data"]
                .dropna()
                .astype(str)
                .unique()
                .tolist()
            )

        if correcao["data"] not in datas:
            datas.append(correcao["data"])

        combo_data = ttk.Combobox(
            janela_edicao,
            values=datas,
            width=25
        )
        combo_data.pack()
        combo_data.set(correcao["data"])

        tk.Label(
            janela_edicao,
            text="Veículo 1:"
        ).pack(pady=(10, 5))

        campo_1 = ttk.Entry(
            janela_edicao,
            width=28
        )
        campo_1.pack()
        campo_1.insert(0, str(correcao["veiculo_1"]))

        tk.Label(
            janela_edicao,
            text="Veículo 2:"
        ).pack(pady=(10, 5))

        campo_2 = ttk.Entry(
            janela_edicao,
            width=28
        )
        campo_2.pack()
        campo_2.insert(0, str(correcao["veiculo_2"]))

        def salvar_edicao():

            data = combo_data.get().strip()
            veiculo_1 = campo_1.get().strip()
            veiculo_2 = campo_2.get().strip()

            if not data or not veiculo_1 or not veiculo_2:
                messagebox.showwarning(
                    "Atenção",
                    "Preencha a data e os dois veículos.",
                    parent=janela_edicao
                )
                return

            if veiculo_1 == veiculo_2:
                messagebox.showwarning(
                    "Atenção",
                    "Os veículos precisam ser diferentes.",
                    parent=janela_edicao
                )
                return

            for i, outra in enumerate(correcoes_troca_veiculo):

                if i == indice:
                    continue

                mesma_data = str(outra["data"]) == data

                mesma_troca = (
                    {
                        str(outra["veiculo_1"]),
                        str(outra["veiculo_2"])
                    }
                    == {veiculo_1, veiculo_2}
                )

                if mesma_data and mesma_troca:
                    messagebox.showwarning(
                        "Atenção",
                        "Essa troca já está cadastrada.",
                        parent=janela_edicao
                    )
                    return

            confirmar = messagebox.askyesno(
                "Confirmar alteração",
                f"Data: {data}\n"
                f"Veículos: {veiculo_1} <-> {veiculo_2}\n\n"
                "Deseja salvar essa alteração?",
                parent=janela_edicao
            )

            if not confirmar:
                return


            # Guarda os dados anteriores antes de alterar
            correcao_anterior = correcoes_troca_veiculo[indice].copy()

            # Aplica a nova correção
            correcoes_troca_veiculo[indice] = {
                "data": data,
                "veiculo_1": veiculo_1,
                "veiculo_2": veiculo_2
            }

            try:
                salvar_correcoes_troca_veiculo()

            except (OSError, TypeError, ValueError) as erro:

                # Restaura os dados anteriores na memória
                correcoes_troca_veiculo[indice] = correcao_anterior

                messagebox.showerror(
                    "Erro ao salvar",
                    str(erro),
                    parent=janela_edicao
                )

                return

            atualizar_lista()
            janela_edicao.destroy()
            atualizar_sistema()

            messagebox.showinfo(
                "Sucesso",
                "Troca atualizada com sucesso!",
                parent=janela_lista
            )


        tk.Button(
            janela_edicao,
            text="Salvar Alterações",
            width=22,
            command=salvar_edicao
        ).pack(pady=15)

    def excluir():

        indice = obter_selecao()

        if indice is None:
            return

        correcao = correcoes_troca_veiculo[indice]

        confirmar = messagebox.askyesno(
            "Confirmar exclusão",
            f"Excluir a troca de {correcao['data']}?\n\n"
            f"{correcao['veiculo_1']} <-> "
            f"{correcao['veiculo_2']}\n\n"
            "O sistema será recalculado após a exclusão.",
            parent=janela_lista
        )

        if not confirmar:
            return

        removida = correcoes_troca_veiculo.pop(indice)

        try:
            salvar_correcoes_troca_veiculo()
        except (OSError, TypeError, ValueError) as erro:
            correcoes_troca_veiculo.insert(indice, removida)

            messagebox.showerror(
                "Erro ao salvar",
                str(erro),
                parent=janela_lista
            )
            return

        atualizar_lista()
        atualizar_sistema()

        messagebox.showinfo(
            "Sucesso",
            "Troca excluída com sucesso!",
            parent=janela_lista
        )

    frame_botoes = tk.Frame(janela_lista)
    frame_botoes.pack(pady=10)

    tk.Button(
        frame_botoes,
        text="Editar Troca",
        width=18,
        command=editar
    ).pack(side="left", padx=5)

    tk.Button(
        frame_botoes,
        text="Excluir Troca",
        width=18,
        command=excluir
    ).pack(side="left", padx=5)

    tk.Button(
        frame_botoes,
        text="Fechar",
        width=12,
        command=janela_lista.destroy
    ).pack(side="left", padx=5)

    atualizar_lista()



def menu_conferencias():

    janela_conf = tk.Toplevel()

    janela_conf.title(
        "Conferências"
    )

    janela_conf.geometry(
        "350x430"
    )

    criar_botao(
        "🔍 Conferência Bilhetagem x KM",
        conferencia_bilhetagem_km,
        parent=janela_conf
    ).pack(pady=3)

    criar_botao(
        "🧾 Conferência KM x Viagens",
        conferencia_km_viagens,
        parent=janela_conf
    ).pack(pady=3)

    criar_botao(
        "📊 Bilhetagem x Viagens",
        conferencia_bilhetagem_viagens,
        parent=janela_conf
    ).pack(pady=3)

    criar_botao(
        "🛠 Correção Manual KM",
        correcao_manual_km,
        parent=janela_conf
    ).pack(pady=3)

    criar_botao(
        "🔄 Troca de Veículo",
        troca_veiculo_manual,
        parent=janela_conf
    ).pack(pady=3)

    criar_botao(
        "📋 Gerenciar Trocas de Veículos",
        gerenciar_trocas_veiculos,
        parent=janela_conf
    ).pack(pady=3)

    criar_botao(
        "📋 Gerenciar Correções KM",
        gerenciar_correcoes_km,
        parent=janela_conf
    ).pack(pady=3)

    criar_botao(
        "🚌 Gerenciar Correções Bilhetagem",
        gerenciar_correcoes_bilhetagem,
        parent=janela_conf
    ).pack(pady=3)



def analise_aplicacoes_gui():


    # ==========================================
    # VERIFICAR SE EXISTEM DADOS
    # ==========================================

    if df_bilhetagem is None or df_bilhetagem.empty:

        messagebox.showwarning(
            "Atenção",
            "Importe o arquivo de bilhetagem primeiro."
        )

        return

    colunas_obrigatorias = [
        "data",
        "carro",
        "linha",
        "motorista",
        "cartao_motorista",
        "tipo",
        "quantidade",
        "valor_total",
        "unidade",
        "empresa"
    ]

    colunas_faltantes = [
        coluna
        for coluna in colunas_obrigatorias
        if coluna not in df_bilhetagem.columns
    ]

    if colunas_faltantes:

        messagebox.showerror(
            "Erro na estrutura dos dados",
            "Estão faltando as seguintes colunas:\n\n"
            + ", ".join(colunas_faltantes)
        )

        return

    # ==========================================
    # PREPARAR DADOS
    # ==========================================

    df = df_bilhetagem.copy()

    # Padronizar empresa 302 como empresa 300
    df["empresa"] = (
        df["empresa"]
        .fillna("")
        .astype(str)
        .str.replace(
            r"^\s*302(?=\s*-|\s*$)",
            "300",
            regex=True
        )
    )

    df["quantidade"] = pd.to_numeric(
        df["quantidade"],
        errors="coerce"
    ).fillna(0)

    df["valor_total"] = pd.to_numeric(
        df["valor_total"],
        errors="coerce"
    ).fillna(0)

    df["cartao_motorista"] = (
        df["cartao_motorista"]
        .fillna("")
        .astype(str)
        .str.strip()
    )

    df["motorista"] = (
        df["motorista"]
        .fillna("NÃO IDENTIFICADO")
        .astype(str)
        .str.strip()
    )

    # ==========================================
    # IDENTIFICAR MOTORISTAS PELO CARTÃO
    # ==========================================

    motoristas = df[
        df["cartao_motorista"] != ""
    ]["cartao_motorista"].nunique()

    total_registros = len(df)

    total_validacoes = df["quantidade"].sum()

    total_receita = df["valor_total"].sum()

    # ==========================================
    # CRIAR JANELA
    # ==========================================

    janela = tk.Toplevel()

    janela.title(
        "Análise de Aplicações da Bilhetagem"
    )

    centralizar_janela(
        janela,
        1100,
        650
    )

    janela.bind(
        "<Escape>",
        lambda e: janela.destroy()
    )

    # ==========================================
    # TÍTULO
    # ==========================================

    tk.Label(
        janela,
        text="ANÁLISE DE APLICAÇÕES",
        font=("Arial", 18, "bold")
    ).pack(pady=15)

    tk.Label(
        janela,
        text=(
            "Análise baseada exclusivamente nos dados "
            "de bilhetagem importados."
        ),
        font=("Arial", 10)
    ).pack(pady=5)

    # ==========================================
    # RESUMO DA BASE
    # ==========================================

    frame_resumo = tk.LabelFrame(
        janela,
        text="Resumo da Base Importada",
        padx=20,
        pady=15
    )

    frame_resumo.pack(
        fill="x",
        padx=20,
        pady=15
    )

    informacoes = [
        ("Registros:", formatar_numero(total_registros)),
        ("Validações:", formatar_numero(total_validacoes)),
        ("Receita:", f"R$ {formatar_decimal(total_receita)}"),
        ("Cartões identificados:", formatar_numero(motoristas))
    ]

    for titulo, valor in informacoes:

        tk.Label(
            frame_resumo,
            text=titulo,
            font=("Arial", 11, "bold")
        ).pack(anchor="w", pady=3)

        tk.Label(
            frame_resumo,
            text=valor,
            font=("Arial", 11)
        ).pack(anchor="w", pady=3)


    # ==========================================
    # CLASSIFICAR APLICAÇÕES
    # ==========================================

    import unicodedata

    def normalizar_tipo(valor):

        texto = str(valor).upper().strip()

        texto = unicodedata.normalize(
            "NFKD",
            texto
        )

        texto = texto.replace("-", " ")

        texto = "".join(
            caractere
            for caractere in texto
            if not unicodedata.combining(caractere)
        )

        return " ".join(texto.split())

    df["tipo_normalizado"] = (
        df["tipo"].apply(normalizar_tipo)
    )

    df["unidade"] = pd.to_numeric(
        df["unidade"],
        errors="coerce"
    ).fillna(0)

    integracoes = [
        "ESTUDANTES",
        "PASSE FACIL",
        "VALE TRANSPORTE"
    ]

    gratuidades = [
        "IDOSO",
        "PCD",
        "FUNCIONAL"
    ]

    def classificar_aplicacao(linha):

        tipo = linha["tipo_normalizado"]
        unidade = linha["unidade"]

        if tipo in gratuidades:
            return "GRATUIDADE"

        if unidade == 0 and tipo in integracoes:
            return "INTEGRACAO"

        if unidade > 0:
            return "PAGANTE"

        return "NAO IDENTIFICADO"

    df["classificacao"] = df.apply(
        classificar_aplicacao,
        axis=1
    )

    # ==========================================
    # AGRUPAR APLICAÇÕES
    # ==========================================

    resumo = (
        df.groupby(
            [
                "tipo_normalizado",
                "unidade",
                "classificacao"
            ],
            dropna=False
        )
        .agg(
            quantidade=("quantidade", "sum"),
            receita=("valor_total", "sum")
        )
        .reset_index()
    )

    resumo["percentual"] = (
        resumo["quantidade"]
        / total_validacoes
        * 100
        if total_validacoes > 0
        else 0
    )

    resumo["media"] = (
        resumo["receita"]
        / resumo["quantidade"].replace(0, pd.NA)
    ).fillna(0)

    resumo = resumo.sort_values(
        ["classificacao", "tipo_normalizado", "unidade"]
    )

    # ==========================================
    # TABELA DE APLICAÇÕES
    # ==========================================

    frame_tabela = tk.LabelFrame(
        janela,
        text="Aplicações por Tipo e Tarifa",
        padx=10,
        pady=10
    )

    frame_tabela.pack(
        fill="both",
        expand=True,
        padx=20,
        pady=10
    )

    colunas = (
        "tipo",
        "classificacao",
        "unidade",
        "quantidade",
        "percentual",
        "receita",
        "media"
    )

    tabela = ttk.Treeview(
        frame_tabela,
        columns=colunas,
        show="headings",
        height=12
    )

    cabecalhos = {
        "tipo": "APLICAÇÃO",
        "classificacao": "CLASSIFICAÇÃO",
        "unidade": "TARIFA",
        "quantidade": "VALIDAÇÕES",
        "percentual": "%",
        "receita": "RECEITA",
        "media": "MÉDIA"
    }

    larguras = {
        "tipo": 190,
        "classificacao": 150,
        "unidade": 100,
        "quantidade": 110,
        "percentual": 90,
        "receita": 130,
        "media": 110
    }

    for coluna in colunas:

        tabela.heading(
            coluna,
            text=cabecalhos[coluna]
        )

        tabela.column(
            coluna,
            width=larguras[coluna],
            anchor="center"
        )

    tabela.pack(
        side="left",
        fill="both",
        expand=True
    )

    barra = ttk.Scrollbar(
        frame_tabela,
        orient="vertical",
        command=tabela.yview
    )

    barra.pack(
        side="right",
        fill="y"
    )

    tabela.configure(
        yscrollcommand=barra.set
    )

    # ==========================================
    # PREENCHER TABELA
    # ==========================================

    for _, registro in resumo.iterrows():

        tabela.insert(
            "",
            "end",
            values=(
                registro["tipo_normalizado"],
                registro["classificacao"],
                f"R$ {formatar_decimal(registro['unidade'])}",
                formatar_numero(registro["quantidade"]),
                f"{registro['percentual']:.2f}%".replace(".", ","),
                f"R$ {formatar_decimal(registro['receita'])}",
                f"R$ {formatar_decimal(registro['media'])}"
            )
        )


    # ==========================================
    # ANÁLISE INDIVIDUAL DOS MOTORISTAS
    # ==========================================

    def abrir_analise_motoristas():

        # Considerar somente cartões identificados
        base_motoristas = df[
            df["cartao_motorista"].astype(str).str.strip() != ""
        ].copy()

        if base_motoristas.empty:

            messagebox.showwarning(
                "Atenção",
                "Não existem cartões de motoristas identificados.",
                parent=janela
            )

            return

        # Criar janela
        janela_motoristas = tk.Toplevel(janela)

        janela_motoristas.title(
            "Análise Individual dos Motoristas"
        )

        centralizar_janela(
            janela_motoristas,
            1250,
            800
        )

        # Título
        tk.Label(
            janela_motoristas,
            text="ANÁLISE INDIVIDUAL DOS MOTORISTAS",
            font=("Arial", 16, "bold")
        ).pack(pady=12)

        tk.Label(
            janela_motoristas,
            text=(
                "Selecione um cartão para visualizar "
                "as aplicações realizadas pelo motorista."
            )
        ).pack(pady=5)

        # ======================================
        # FILTROS DA ANÁLISE
        # ======================================


        # ======================================
        # MÁSCARA AUTOMÁTICA DE DATA
        # ======================================

        def mascara_data(event):

            campo = event.widget

            # Posição anterior do cursor
            posicao = campo.index(tk.INSERT)

            texto_anterior = campo.get()

            # Contar os números antes do cursor
            numeros_antes = sum(
                caractere.isdigit()
                for caractere in texto_anterior[:posicao]
            )

            # Manter somente números, no máximo 8
            numeros = "".join(
                caractere
                for caractere in texto_anterior
                if caractere in "0123456789"
            )[:8]

            # Inserir barras automaticamente
            if len(numeros) > 4:
                texto = (
                    numeros[:2] + "/" +
                    numeros[2:4] + "/" +
                    numeros[4:]
                )
            elif len(numeros) > 2:
                texto = numeros[:2] + "/" + numeros[2:]
            else:
                texto = numeros

            # Atualizar somente quando necessário
            if campo.get() != texto:
                campo.delete(0, tk.END)
                campo.insert(0, texto)

            # Reposicionar cursor
            nova_posicao = numeros_antes

            if numeros_antes > 2:
                nova_posicao += 1

            if numeros_antes > 4:
                nova_posicao += 1

            campo.icursor(
                min(nova_posicao, len(texto))
            )


        frame_filtros = tk.LabelFrame(
            janela_motoristas,
            text="Filtros da Análise",
            padx=10,
            pady=8
        )

        frame_filtros.pack(
            fill="x",
            padx=15,
            pady=8
        )

        # Empresa
        tk.Label(
            frame_filtros,
            text="Empresa:"
        ).grid(row=0, column=0, padx=5, pady=5)

        empresa_var = tk.StringVar(
            value="TODAS"
        )

        combo_empresa = ttk.Combobox(
            frame_filtros,
            textvariable=empresa_var,
            values=[
                "TODAS",
                "12",
                "24",
                "300"
            ],
            state="readonly",
            width=15
        )

        combo_empresa.grid(
            row=0,
            column=1,
            padx=5,
            pady=5
        )

        # Data inicial
        tk.Label(
            frame_filtros,
            text="Data inicial:"
        ).grid(row=0, column=2, padx=5, pady=5)

        data_inicial_var = tk.StringVar()

        entrada_data_inicial = tk.Entry(
            frame_filtros,
            textvariable=data_inicial_var,
            width=13
        )

        entrada_data_inicial.grid(
            row=0,
            column=3,
            padx=5,
            pady=5
        )

        entrada_data_inicial.bind(
            "<KeyRelease>",
            mascara_data
        )

        # Data final
        tk.Label(
            frame_filtros,
            text="Data final:"
        ).grid(row=0, column=4, padx=5, pady=5)

        data_final_var = tk.StringVar()

        entrada_data_final = tk.Entry(
            frame_filtros,
            textvariable=data_final_var,
            width=13
        )

        entrada_data_final.grid(
            row=0,
            column=5,
            padx=5,
            pady=5
        )

        entrada_data_final.bind(
            "<KeyRelease>",
            mascara_data
        )

        # ======================================
        # TABELA DE MOTORISTAS
        # ======================================

        frame_lista = tk.LabelFrame(
            janela_motoristas,
            text="Motoristas por Código de Cartão",
            padx=10,
            pady=10
        )

        frame_lista.pack(
            fill="both",
            expand=False,
            padx=15,
            pady=5
        )

        colunas_motoristas = (
            "cartao",
            "motorista",
            "validacoes",
            "receita",
            "linhas",
            "veiculos"
        )

        lista = ttk.Treeview(
            frame_lista,
            columns=colunas_motoristas,
            show="headings",
            height=9
        )

        cabecalhos_motoristas = {
            "cartao": "CÓDIGO DO CARTÃO",
            "motorista": "MOTORISTA",
            "validacoes": "VALIDAÇÕES",
            "receita": "RECEITA",
            "linhas": "LINHAS",
            "veiculos": "VEÍCULOS"
        }

        larguras_motoristas = {
            "cartao": 150,
            "motorista": 300,
            "validacoes": 130,
            "receita": 150,
            "linhas": 100,
            "veiculos": 100
        }

        for coluna in colunas_motoristas:

            lista.heading(
                coluna,
                text=cabecalhos_motoristas[coluna]
            )

            lista.column(
                coluna,
                width=larguras_motoristas[coluna],
                anchor="center"
            )

        lista.pack(
            side="left",
            fill="both",
            expand=True
        )

        barra_lista = ttk.Scrollbar(
            frame_lista,
            orient="vertical",
            command=lista.yview
        )

        barra_lista.pack(
            side="right",
            fill="y"
        )

        lista.configure(
            yscrollcommand=barra_lista.set
        )


        # ======================================
        # APLICAR FILTROS DA ANÁLISE
        # ======================================

        base_motoristas_completa = base_motoristas.copy()

        def aplicar_filtros():

            nonlocal base_motoristas

            dados_filtrados = base_motoristas_completa.copy()

            # Normalizar códigos das empresas
            codigos_empresa = (
                dados_filtrados["empresa"]
                .astype(str)
                .str.extract(r"^\s*(\d+)")[0]
                .replace({"302": "300"})
            )

            dados_filtrados["empresa"] = (
                dados_filtrados["empresa"]
                .astype(str)
                .str.replace(
                    r"^\s*302(?=\s*-|\s*$)",
                    "300",
                    regex=True
                )
            )

            empresa_selecionada = empresa_var.get()

            if empresa_selecionada != "TODAS":

                dados_filtrados = dados_filtrados[
                    codigos_empresa == empresa_selecionada
                ].copy()

            # Filtrar período
            data_inicial = data_inicial_var.get().strip()
            data_final = data_final_var.get().strip()

            if data_inicial:
                inicio = pd.to_datetime(
                    data_inicial,
                    format="%d/%m/%Y",
                    errors="coerce"
                )

                if pd.isna(inicio):
                    messagebox.showwarning(
                        "Data inválida",
                        "Informe a data inicial no formato dd/mm/aaaa.",
                        parent=janela_motoristas
                    )
                    return

            else:
                inicio = None

            if data_final:
                fim = pd.to_datetime(
                    data_final,
                    format="%d/%m/%Y",
                    errors="coerce"
                )

                if pd.isna(fim):
                    messagebox.showwarning(
                        "Data inválida",
                        "Informe a data final no formato dd/mm/aaaa.",
                        parent=janela_motoristas
                    )
                    return

            else:
                fim = None

            if inicio is not None and fim is not None and inicio > fim:
                messagebox.showwarning(
                    "Período inválido",
                    "A data inicial não pode ser posterior à data final.",
                    parent=janela_motoristas
                )
                return

            datas_base = pd.to_datetime(
                dados_filtrados["data"],
                dayfirst=True,
                errors="coerce"
            )

            if inicio is not None:
                dados_filtrados = dados_filtrados[
                    datas_base >= inicio
                ].copy()

                datas_base = pd.to_datetime(
                    dados_filtrados["data"],
                    dayfirst=True,
                    errors="coerce"
                )

            if fim is not None:
                dados_filtrados = dados_filtrados[
                    datas_base <= fim
                ].copy()

            # Atualizar base utilizada pelas outras tabelas
            base_motoristas = dados_filtrados.copy()

            # Limpar lista anterior
            for item in lista.get_children():
                lista.delete(item)

            # Limpar detalhes anteriores
            for item in detalhe.get_children():
                detalhe.delete(item)

            for item in historico.get_children():
                historico.delete(item)

            # Limpar cabeçalho do motorista anterior
            label_motorista.config(
                text="Selecione um motorista na tabela acima."
            )

            # Calcular resumo com os dados filtrados
            if base_motoristas.empty:
                messagebox.showinfo(
                    "Consulta",
                    "Nenhum registro encontrado para os filtros informados.",
                    parent=janela_motoristas
                )
                return

            resumo_motoristas = (
                base_motoristas.groupby("cartao_motorista")
                .agg(
                    motorista=("motorista", "first"),
                    validacoes=("quantidade", "sum"),
                    receita=("valor_total", "sum"),
                    linhas=("linha", "nunique"),
                    veiculos=("carro", "nunique")
                )
                .reset_index()
                .sort_values(
                    "validacoes",
                    ascending=False
                )
            )

            # Preencher lista atualizada
            for _, registro in resumo_motoristas.iterrows():

                cartao = str(registro["cartao_motorista"])

                lista.insert(
                    "",
                    "end",
                    iid=cartao,
                    values=(
                        cartao,
                        registro["motorista"],
                        formatar_numero(registro["validacoes"]),
                        f"R$ {formatar_decimal(registro['receita'])}",
                        int(registro["linhas"]),
                        int(registro["veiculos"])
                    )
                )

        # Botão para executar a pesquisa
        tk.Button(
            frame_filtros,
            text="Aplicar Filtros",
            command=aplicar_filtros,
            width=18
        ).grid(
            row=1,
            column=0,
            columnspan=6,
            pady=8
        )

        # ======================================
        # DETALHAMENTO DAS APLICAÇÕES
        # ======================================

        frame_detalhe = tk.LabelFrame(
            janela_motoristas,
            text="Aplicações do Motorista Selecionado",
            padx=10,
            pady=10
        )

        frame_detalhe.pack(
            fill="both",
            expand=False,
            padx=15,
            pady=5
        )

        label_motorista = tk.Label(
            frame_detalhe,
            text="Selecione um motorista na tabela acima.",
            font=("Arial", 11, "bold")
        )

        label_motorista.pack(pady=5)

        colunas_aplicacoes = (
            "aplicacao",
            "classificacao",
            "tarifa",
            "quantidade",
            "percentual",
            "receita"
        )

        detalhe = ttk.Treeview(
            frame_detalhe,
            columns=colunas_aplicacoes,
            show="headings",
            height=7
        )

        cabecalhos_aplicacoes = {
            "aplicacao": "APLICAÇÃO",
            "classificacao": "CLASSIFICAÇÃO",
            "tarifa": "TARIFA",
            "quantidade": "VALIDAÇÕES",
            "percentual": "%",
            "receita": "RECEITA"
        }

        larguras_aplicacoes = {
            "aplicacao": 200,
            "classificacao": 160,
            "tarifa": 120,
            "quantidade": 130,
            "percentual": 100,
            "receita": 150
        }

        for coluna in colunas_aplicacoes:

            detalhe.heading(
                coluna,
                text=cabecalhos_aplicacoes[coluna]
            )

            detalhe.column(
                coluna,
                width=larguras_aplicacoes[coluna],
                anchor="center"
            )

        detalhe.pack(
            fill="both",
            expand=True
        )


        # ======================================
        # HISTÓRICO OPERACIONAL
        # ======================================

        frame_historico = tk.LabelFrame(
            janela_motoristas,
            text="Histórico Operacional do Motorista",
            padx=10,
            pady=10
        )

        # Cabeçalho do histórico e botão de exportação
        frame_cabecalho_historico = tk.Frame(
            frame_historico
        )

        frame_cabecalho_historico.pack(
            fill="x",
            pady=(0, 5)
        )

        tk.Button(
            frame_cabecalho_historico,
            text="📊 Exportar Análise para Excel",
            width=28,
            command=lambda: exportar_analise_excel()
        ).pack(side="right")

        frame_historico.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=5
        )

        colunas_historico = (
            "data",
            "empresa",
            "linha",
            "veiculo",
            "aplicacoes",
            "validacoes",
            "receita"
        )

        historico = ttk.Treeview(
            frame_historico,
            columns=colunas_historico,
            show="headings",
            height=6
        )

        cabecalhos_historico = {
            "data": "DATA",
            "empresa": "EMPRESA",
            "linha": "LINHA",
            "veiculo": "VEÍCULO",
            "aplicacoes": "APLICAÇÕES",
            "validacoes": "VALIDAÇÕES",
            "receita": "RECEITA"
        }

        larguras_historico = {
            "data": 100,
            "empresa": 160,
            "linha": 110,
            "veiculo": 100,
            "aplicacoes": 300,
            "validacoes": 110,
            "receita": 120
        }

        for coluna in colunas_historico:

            historico.heading(
                coluna,
                text=cabecalhos_historico[coluna]
            )

            historico.column(
                coluna,
                width=larguras_historico[coluna],
                anchor="center"
            )

        historico.pack(
            side="left",
            fill="both",
            expand=True
        )

        barra_historico = ttk.Scrollbar(
            frame_historico,
            orient="vertical",
            command=historico.yview
        )

        barra_historico.pack(
            side="right",
            fill="y"
        )

        historico.configure(
            yscrollcommand=barra_historico.set
        )

        # ======================================
        # SELECIONAR MOTORISTA
        # ======================================

        def selecionar_motorista(event=None):

            selecionados = lista.selection()

            if not selecionados:
                return

            cartao = selecionados[0]

            dados_motorista = base_motoristas[
                base_motoristas["cartao_motorista"] == cartao
            ].copy()

            nome = dados_motorista["motorista"].iloc[0]

            total = dados_motorista["quantidade"].sum()

            label_motorista.config(
                text=(
                    f"MOTORISTA: {nome} | "
                    f"CARTÃO: {cartao} | "
                    f"TOTAL DE VALIDAÇÕES: {formatar_numero(total)}"
                )
            )

            # Limpar tabela anterior
            for item in detalhe.get_children():

                detalhe.delete(item)

            # Agrupar aplicações do cartão
            resumo_aplicacoes = (
                dados_motorista.groupby(
                    [
                        "tipo_normalizado",
                        "unidade",
                        "classificacao"
                    ]
                )
                .agg(
                    quantidade=("quantidade", "sum"),
                    receita=("valor_total", "sum")
                )
                .reset_index()
            )

            resumo_aplicacoes["percentual"] = (
                resumo_aplicacoes["quantidade"] / total * 100
                if total > 0
                else 0
            )

            for _, registro in resumo_aplicacoes.iterrows():

                detalhe.insert(
                    "",
                    "end",
                    values=(
                        registro["tipo_normalizado"],
                        registro["classificacao"],
                        f"R$ {formatar_decimal(registro['unidade'])}",
                        formatar_numero(registro["quantidade"]),
                        f"{registro['percentual']:.2f}%".replace(".", ","),
                        f"R$ {formatar_decimal(registro['receita'])}"
                    )
                )


            # ==================================
            # PREENCHER HISTÓRICO OPERACIONAL
            # ==================================

            for item in historico.get_children():

                historico.delete(item)

            resumo_historico = (
                dados_motorista.groupby(
                    [
                        "data",
                        "empresa",
                        "linha",
                        "carro"
                    ],
                    dropna=False,
                    sort=False
                )
                .agg(
                    aplicacoes=(
                        "tipo_normalizado",
                        "nunique"
                    ),
                    validacoes=("quantidade", "sum"),
                    receita=("valor_total", "sum")
                )
                .reset_index()
            )

            for _, registro in resumo_historico.iterrows():

                historico.insert(
                    "",
                    "end",
                    values=(
                        str(registro["data"]),
                        str(registro["empresa"]),
                        str(registro["linha"]),
                        str(registro["carro"]),
                        f"{int(registro['aplicacoes'])} tipos - duplo clique",
                        formatar_numero(registro["validacoes"]),
                        f"R$ {formatar_decimal(registro['receita'])}"
                    )
                )

        lista.bind(
            "<<TreeviewSelect>>",
            selecionar_motorista
        )

        # ======================================
        # DETALHAR APLICAÇÃO POR OPERAÇÃO
        # ======================================

        def detalhar_operacao(event=None):

            selecionados = historico.selection()

            if not selecionados:
                return

            valores = historico.item(
                selecionados[0],
                "values"
            )

            data = str(valores[0])
            empresa = str(valores[1])
            linha = str(valores[2])
            veiculo = str(valores[3])

            cartoes_selecionados = lista.selection()

            if not cartoes_selecionados:
                return

            cartao_selecionado = cartoes_selecionados[0]

            dados_operacao = base_motoristas[
                base_motoristas["cartao_motorista"] == cartao_selecionado
            ].copy()

            dados_operacao = dados_operacao[
                (dados_operacao["data"].astype(str) == data)
                &
                (dados_operacao["empresa"].astype(str) == empresa)
                &
                (dados_operacao["linha"].astype(str) == linha)
                &
                (dados_operacao["carro"].astype(str) == veiculo)
            ]

            if dados_operacao.empty:
                return

            resumo_operacao = (
                dados_operacao.groupby(
                    [
                        "tipo_normalizado",
                        "unidade",
                        "classificacao"
                    ]
                )
                .agg(
                    quantidade=("quantidade", "sum"),
                    receita=("valor_total", "sum")
                )
                .reset_index()
            )

            total = dados_operacao["quantidade"].sum()

            janela_detalhe = tk.Toplevel(
                janela_motoristas
            )

            janela_detalhe.title(
                "Detalhamento da Operação"
            )

            centralizar_janela(
                janela_detalhe,
                900,
                500
            )

            tk.Label(
                janela_detalhe,
                text="DETALHAMENTO DAS APLICAÇÕES",
                font=("Arial", 15, "bold")
            ).pack(pady=12)

            tk.Label(
                janela_detalhe,
                text=(
                    f"DATA: {data} | EMPRESA: {empresa}\n"
                    f"LINHA: {linha} | VEÍCULO: {veiculo}"
                ),
                font=("Arial", 10, "bold"),
                justify="center"
            ).pack(pady=8)

            tk.Label(
                janela_detalhe,
                text=(
                    f"TOTAL DE VALIDAÇÕES: "
                    f"{formatar_numero(total)}"
                ),
                font=("Arial", 11, "bold")
            ).pack(pady=5)

            colunas = (
                "aplicacao",
                "classificacao",
                "tarifa",
                "quantidade",
                "percentual",
                "receita"
            )

            tabela_detalhe = ttk.Treeview(
                janela_detalhe,
                columns=colunas,
                show="headings",
                height=12
            )

            titulos = {
                "aplicacao": "APLICAÇÃO",
                "classificacao": "CLASSIFICAÇÃO",
                "tarifa": "TARIFA",
                "quantidade": "VALIDAÇÕES",
                "percentual": "%",
                "receita": "RECEITA"
            }

            for coluna in colunas:

                tabela_detalhe.heading(
                    coluna,
                    text=titulos[coluna]
                )

                tabela_detalhe.column(
                    coluna,
                    width=140,
                    anchor="center"
                )

            tabela_detalhe.pack(
                fill="both",
                expand=True,
                padx=15,
                pady=10
            )

            for _, registro in resumo_operacao.iterrows():

                percentual = (
                    registro["quantidade"] / total * 100
                    if total > 0
                    else 0
                )

                tabela_detalhe.insert(
                    "",
                    "end",
                    values=(
                        registro["tipo_normalizado"],
                        registro["classificacao"],
                        f"R$ {formatar_decimal(registro['unidade'])}",
                        formatar_numero(registro["quantidade"]),
                        f"{percentual:.2f}%".replace(".", ","),
                        f"R$ {formatar_decimal(registro['receita'])}"
                    )
                )

            tk.Button(
                janela_detalhe,
                text="Fechar",
                width=15,
                command=janela_detalhe.destroy
            ).pack(pady=10)

        historico.bind(
            "<Double-1>",
            detalhar_operacao
        )

        # ==========================================
        # EXPORTAR ANÁLISE DOS MOTORISTAS PARA EXCEL
        # ==========================================

        def exportar_analise_excel():

            if base_motoristas.empty:
                messagebox.showwarning(
                    "Atenção",
                    "Não existem dados para exportar.",
                    parent=janela_motoristas
                )
                return

            caminho = filedialog.asksaveasfilename(
                parent=janela_motoristas,
                defaultextension=".xlsx",
                filetypes=[("Planilha Excel", "*.xlsx")],
                title="Salvar análise dos motoristas"
            )

            if not caminho:
                return

            try:

                dados = base_motoristas.copy()

                # ----------------------------------
                # ABA 1 - RESUMO DOS MOTORISTAS
                # ----------------------------------

                resumo_excel = (
                    dados
                    .groupby(
                        ["cartao_motorista", "motorista"],
                        as_index=False
                    )
                    .agg(
                        validacoes=("quantidade", "sum"),
                        receita=("valor_total", "sum"),
                        linhas=("linha", "nunique"),
                        veiculos=("carro", "nunique")
                    )
                    .sort_values(
                        "motorista"
                    )
                )

                resumo_excel.rename(
                    columns={
                        "cartao_motorista": "Cartão",
                        "motorista": "Motorista",
                        "validacoes": "Total de Validações",
                        "receita": "Receita (R$)",
                        "linhas": "Quantidade de Linhas",
                        "veiculos": "Quantidade de Veículos"
                    },
                    inplace=True
                )

                # ----------------------------------
                # ABA 2 - APLICAÇÕES POR MOTORISTA
                # ----------------------------------

                aplicacoes_excel = (
                    dados
                    .groupby(
                        [
                            "cartao_motorista",
                            "motorista",
                            "tipo_normalizado",
                            "classificacao",
                            "unidade"
                        ],
                        as_index=False
                    )
                    .agg(
                        validacoes=("quantidade", "sum"),
                        receita=("valor_total", "sum")
                    )
                )

                total_motorista = (
                    aplicacoes_excel
                    .groupby("cartao_motorista")["validacoes"]
                    .transform("sum")
                )

                aplicacoes_excel["percentual"] = (
                    aplicacoes_excel["validacoes"]
                    / total_motorista
                )

                aplicacoes_excel.rename(
                    columns={
                        "cartao_motorista": "Cartão",
                        "motorista": "Motorista",
                        "tipo_normalizado": "Aplicação",
                        "classificacao": "Classificação",
                        "unidade": "Tarifa (R$)",
                        "validacoes": "Validações",
                        "percentual": "Percentual",
                        "receita": "Receita (R$)"
                    },
                    inplace=True
                )

                aplicacoes_excel.sort_values(
                    ["Motorista", "Aplicação"],
                    inplace=True
                )

                # ----------------------------------
                # ABA 3 - HISTÓRICO OPERACIONAL
                # ----------------------------------

                historico_excel = (
                    dados
                    .groupby(
                        [
                            "cartao_motorista",
                            "motorista",
                            "data",
                            "empresa",
                            "linha",
                            "carro"
                        ],
                        as_index=False
                    )
                    .agg(
                        tipos_aplicacao=("tipo_normalizado", "nunique"),
                        validacoes=("quantidade", "sum"),
                        receita=("valor_total", "sum")
                    )
                )

                historico_excel.rename(
                    columns={
                        "cartao_motorista": "Cartão",
                        "motorista": "Motorista",
                        "data": "Data",
                        "empresa": "Empresa",
                        "linha": "Linha",
                        "carro": "Veículo",
                        "tipos_aplicacao": "Tipos de Aplicação",
                        "validacoes": "Validações",
                        "receita": "Receita (R$)"
                    },
                    inplace=True
                )

                historico_excel.sort_values(
                    ["Data", "Motorista", "Veículo"],
                    inplace=True
                )

                # ----------------------------------
                # GERAR ARQUIVO EXCEL
                # ----------------------------------

                with pd.ExcelWriter(
                    caminho,
                    engine="openpyxl"
                ) as writer:

                    resumo_excel.to_excel(
                        writer,
                        sheet_name="Resumo dos Motoristas",
                        index=False
                    )

                    aplicacoes_excel.to_excel(
                        writer,
                        sheet_name="Aplicações por Motorista",
                        index=False
                    )

                    historico_excel.to_excel(
                        writer,
                        sheet_name="Histórico Operacional",
                        index=False
                    )

                    # Formatação das planilhas
                    for planilha in writer.sheets.values():

                        planilha.freeze_panes = "A2"
                        planilha.auto_filter.ref = planilha.dimensions

                        for coluna in planilha.columns:

                            largura = max(
                                len(str(celula.value or ""))
                                for celula in coluna
                            )

                            letra = coluna[0].column_letter

                            planilha.column_dimensions[letra].width = min(
                                largura + 3,
                                35
                            )

                    # Formatação de moeda
                    ws_resumo = writer.sheets[
                        "Resumo dos Motoristas"
                    ]

                    for celula in ws_resumo["D"][1:]:
                        celula.number_format = '"R$" #,##0.00'

                    ws_aplicacoes = writer.sheets[
                        "Aplicações por Motorista"
                    ]

                    # Tarifa (coluna E)
                    for celula in ws_aplicacoes["E"][1:]:
                        celula.number_format = '"R$" #,##0.00'

                    # Receita (coluna G)
                    for celula in ws_aplicacoes["G"][1:]:
                        celula.number_format = '"R$" #,##0.00'

                    # Percentual (coluna H)
                    for celula in ws_aplicacoes["H"][1:]:
                        celula.number_format = "0.00%"
                    ws_historico = writer.sheets[
                        "Histórico Operacional"
                    ]

                    for celula in ws_historico["I"][1:]:
                        celula.number_format = '"R$" #,##0.00'

                messagebox.showinfo(
                    "Sucesso",
                    "Planilha Excel exportada com sucesso!\n\n"
                    "Foram criadas três abas:\n"
                    "1. Resumo dos Motoristas\n"
                    "2. Aplicações por Motorista\n"
                    "3. Histórico Operacional",
                    parent=janela_motoristas
                )

            except (OSError, ValueError, KeyError, ImportError, TypeError) as erro:

                messagebox.showerror(
                    "Erro na Exportação",
                    f"Não foi possível gerar a planilha:\n\n{erro}",
                    parent=janela_motoristas
                )


        # Carregar os dados inicialmente
        aplicar_filtros()

    # ==========================================
    # BOTÃO DE ACESSO
    # ==========================================

    tk.Button(
        janela,
        text="👨‍✈️ Análise Individual dos Motoristas",
        width=40,
        command=abrir_analise_motoristas
    ).pack(pady=8)


    # ==========================================
    # FECHAR
    # ==========================================

    tk.Button(
        janela,
        text="Fechar",
        width=15,
        command=janela.destroy
    ).pack(pady=10)



def atualizar_historico_evasao_gui():

    from tkinter import messagebox
    from analise_evasao.integracao import integrar_base_operacional

    try:
        # Garante que as correções estejam carregadas
        carregar_correcoes()

        # Gera a Base Operacional atual
        df = criar_base_operacional()

        if df is None or df.empty:
            messagebox.showwarning(
                "Atenção",
                "Não foi possível gerar a Base Operacional."
            )
            return

        # Prepara os dados para apresentar o resumo
        from analise_evasao.dados import preparar_historico_operacional

        base_preparada = preparar_historico_operacional(
            df,
            correcoes_km
        )


        # Resumo dos registros preparados
        total = len(base_preparada)

        validos = (
            base_preparada["status_dados"] == "VALIDO"
        ).sum()

        pendentes = (
            base_preparada["status_dados"] == "PENDENTE"
        ).sum()

        # Identifica o período dos dados
        datas = pd.to_datetime(
            base_preparada["data"],
            errors="coerce"
        ).dropna()

        if datas.empty:
            messagebox.showwarning(
                "Atenção",
                "Não foram encontradas datas válidas."
            )
            return

        data_inicial = datas.min().strftime("%d/%m/%Y")
        data_final = datas.max().strftime("%d/%m/%Y")

        # Identifica as empresas presentes
        empresas = sorted(
            base_preparada["empresa"].dropna().unique()
        )

        lista_empresas = ", ".join(empresas)

        # Identifica quantas combinações de data e empresa
        # serão atualizadas
        combinacoes = base_preparada[
            ["data", "empresa"]
        ].drop_duplicates()

        total_combinacoes = len(combinacoes)

        mensagem = (
            "CONFIRMAÇÃO DA ATUALIZAÇÃO DO HISTÓRICO\n\n"
            f"Período: {data_inicial} até {data_final}\n"
            f"Empresas: {lista_empresas}\n"
            f"Dias/empresas a atualizar: {total_combinacoes}\n\n"
            f"Total de registros: {total}\n"
            f"Registros válidos: {validos}\n"
            f"Registros pendentes: {pendentes}\n\n"
            "ATENÇÃO:\n"
            "Os registros existentes das mesmas datas e empresas "
            "serão substituídos pelos novos dados.\n\n"
            "Deseja continuar?"
        )

        if not messagebox.askyesno(
            "Confirmar atualização",
            mensagem
        ):
            return


        # Atualiza o histórico oficial
        resultado = integrar_base_operacional(
            df,
            correcoes_km
        )

        messagebox.showinfo(
            "Histórico atualizado",
            f"Histórico atualizado com sucesso!\n\n"
            f"Total de registros no histórico: {len(resultado)}"
        )

    except Exception as erro:
        messagebox.showerror(
            "Erro na atualização",
            f"Não foi possível atualizar o histórico:\n\n{erro}"
        )


def menu_analises():

    janela_analise = tk.Toplevel()

    janela_analise.title(
        "Análises"
    )

    janela_analise.geometry(
        "400x400"
    )

    criar_botao(
        "📊 Relatório Geral",
        relatorio_geral_gui,
        parent=janela_analise
    ).pack(pady=3)

    criar_botao(
        "📋 Relatório Geral por Linha",
        relatorio_geral_linhas_gui,
        parent=janela_analise
    ).pack(pady=3)

    criar_botao(
        "📈 Gráfico Top 5 Linhas",
        mostrar_grafico,
        parent=janela_analise
    ).pack(pady=3)

    criar_botao(
        "🥧 Gráfico Pizza",
        grafico_pizza,
        parent=janela_analise
    ).pack(pady=3)

    criar_botao(
        "🏆 Ranking das Linhas",
        ranking_linhas_gui,
        parent=janela_analise
    ).pack(pady=3)

    criar_botao(
        "👨‍✈️ Ranking de Motoristas",
        ranking_motoristas_gui,
        parent=janela_analise
    ).pack(pady=3)

    criar_botao(
        "🚌 Ranking de Carros",
        ranking_carros_gui,
        parent=janela_analise
    ).pack(pady=3)

    criar_botao(
        "📊 Análise de Aplicações",
        analise_aplicacoes_gui,
        parent=janela_analise
    ).pack(pady=3)

    criar_botao(
        "🔄 Atualizar Histórico de Evasão",
        atualizar_historico_evasao_gui,
        parent=janela_analise
    ).pack(pady=3)

def criar_botao(texto, comando, habilitado=True, parent=None):
    botao = tk.Button(
        parent if parent else janela,
        text=texto,
        command=comando,
        width=35,
        height=1,
        bg="#2c3e50",       # fundo escuro
        fg="#ecf0f1",       # texto claro
        font=("Segoe UI Emoji", 12, "bold"),
        relief="flat",
        cursor="hand2",
        activebackground="#1abc9c",
        activeforeground="white"
    )

    # AQUI ESTÁ O HOVER
    botao.bind("<Enter>", lambda e: botao.config(bg="#1abc9c"))
    botao.bind("<Leave>", lambda e: botao.config(bg="#2c3e50"))

    if not habilitado:
        botao.config(
            state="disabled",
            bg="#95a5a6",
            fg="white"
        )

    botoes_sistema.append(botao)

    return botao


def habilitar_botoes():
    for botao in botoes_sistema:
        botao.config(state="normal")

criar_botao("🌓 Alternar Tema", alternar_tema).pack(pady=3)
criar_botao("📂 Importar Bilhetagem", importar_bilhetagem).pack(pady=3)
criar_botao("🛣️ Importar KM", importar_km).pack(pady=3)
criar_botao("🚍 Importar Viagens", importar_viagens).pack(pady=3)
criar_botao("🔍 Conferências", menu_conferencias).pack(pady=3)
criar_botao("📈 Análises", menu_analises).pack(pady=3)
criar_botao("📊 Relatórios Diários", menu_relatorios_diarios, False).pack(pady=3)
criar_botao("📅 Relatórios Mensais", menu_relatorios_mensais, False).pack(pady=3)
criar_botao("📄 Relatórios PDF", menu_relatorios_pdf, False).pack(pady=3)
criar_botao("💾 Exportar para Excel", exportar_excel, False).pack(pady=3)
#criar_botao("🔍 Conferência Bilhetagem x KM", conferencia_bilhetagem_km, False).pack(pady=3)
#criar_botao("🧾 Conferência KM x Viagens", conferencia_km_viagens, False).pack(pady=3)
#criar_botao("🛠 Correção Manual KM", correcao_manual_km).pack(pady=3)
#criar_botao("📋 Gerenciar Correções KM", gerenciar_correcoes_km, False).pack(pady=3)
#criar_botao("📄 PDF Executivo", exportar_pdf_executivo, False).pack(pady=3)
#criar_botao("📊 Relatório Geral", relatorio_geral_gui, False).pack(pady=3)
#criar_botao("📋 Relatório Geral por Linha", relatorio_geral_linhas_gui, False).pack(pady=3)
#criar_botao("📈 Gráfico Top 5 Linhas", mostrar_grafico, False).pack(pady=3)
#criar_botao("🥧 Gráfico Pizza", grafico_pizza, False).pack(pady=3)
#criar_botao("🏆 Ranking das Linhas", ranking_linhas_gui, False).pack(pady=3)
#criar_botao("👨‍✈️ Ranking de Motoristas", ranking_motoristas_gui, False).pack(pady=3)
#criar_botao("🚌 Ranking de Carros", ranking_carros_gui, False).pack(pady=3)
#criar_botao("🛣️ Relatório Linha Diário", relatorio_linha_diario).pack(pady=3)
#criar_botao("📅 Relatório Linha Mensal", relatorio_linha_mensal).pack(pady=3)
#criar_botao("🚍 Relatório Veículo Diário", relatorio_veiculo_diario).pack(pady=3)
#criar_botao("🚌 Relatório Veículo Mensal", relatorio_veiculo_mensal).pack(pady=3)
#criar_botao("🏢 Relatório Empresa Diário", relatorio_empresa_diario).pack(pady=3)
#criar_botao("🏢 Relatório Empresa Mensal", relatorio_empresa_mensal).pack(pady=3)
#criar_botao("📄 Empresa Mensal PDF", exportar_pdf_empresa_mensal).pack(pady=3)
#criar_botao("🚌 Veículo Mensal PDF", exportar_pdf_veiculo_mensal).pack(pady=3)
#criar_botao("📄 Linha Mensal PDF", exportar_pdf_linha_mensal).pack(pady=3)
#criar_botao("📄 Veículo Diário PDF", exportar_pdf_veiculo_diario).pack(pady=3)
#criar_botao("📄 Linha Diário PDF", exportar_pdf_linha_diario).pack(pady=3)
#criar_botao("📄 Empresa Diário PDF", exportar_pdf_empresa_diario).pack(pady=3)
criar_botao("❌ Sair", janela.quit).pack(pady=5)

carregar_correcoes()
carregar_correcoes_bilhetagem()
carregar_correcoes_troca_veiculo()

janela.mainloop()
