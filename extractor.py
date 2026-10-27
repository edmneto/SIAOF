import pdfplumber
import re

LIMITE_NOME = 4

def normalizar_linha(valor):
    if valor is None:
        return ""

    texto = str(valor).upper().strip()

    # Caso especial para códigos numéricos antigos
    if texto == "608":
        return "T608"

    if re.fullmatch(r'\d{3,4}', texto):
        return texto

    match = re.search(r'\b([A-Z]{1,3}\d{3,4}[A-Z]?)\b', texto)

    if not match:
        return ""

    linha = match.group(1)

    # Remove prefixos utilizados em alguns relatórios
    if linha.startswith("SUA"):
        linha = "A" + linha[3:]

    elif linha.startswith("SUT"):
        linha = "T" + linha[3:]

    elif linha.startswith("SA"):
        linha = "A" + linha[2:]

    elif linha.startswith("ST"):
        linha = "T" + linha[2:]

    elif linha.startswith("UA"):
        linha = "A" + linha[2:]

    elif linha.startswith("UC"):
        linha = "C" + linha[2:]

    elif linha.startswith("UT"):
        linha = "T" + linha[2:]

    elif linha.startswith("SU"):
        linha = linha[2:]

    # Mantém compatibilidade com o padrão antigo Uxxxx
    elif re.fullmatch(r"U\d{4}", linha):
        linha = "A" + linha[1:4]

    return linha

def extrair_dados_pdf(caminho_pdf):
    dados = []

    with pdfplumber.open(caminho_pdf) as pdf:
        for pagina in pdf.pages:
            texto = pagina.extract_text()
                    
            if not texto:
                continue

            linhas = texto.split("\n")
        
            carro_atual = None
            linha_rota = None
            motorista_atual = None
            cartao_motorista_atual = None
            empresa_atual = None
            data_operacao = None
            
            for linha in linhas:
                                  
                # CAPTURA EMPRESA            
                empresa_match = re.match(r'^\d+\s*-\s*.*(?:VIPER|PERICUM|INOVARE).*$', linha, re.IGNORECASE)

                if empresa_match:
                    empresa_atual = linha.strip()
                
                if "Carro:" in linha:
                    carro_atual = linha.split(":")[1].strip()
                    
                # CAPTURA MOTORISTA
                match_motorista = re.search(r'(54\.01\.\d+)\s+(.+)', linha)

                data_match = re.search(
                    r'(\d{2}/\d{2}/\d{4})',
                    linha
                )

                if data_match:
                    data_operacao = data_match.group(1)

                if match_motorista:
                    cartao_motorista_atual = match_motorista.group(1)
                    nome_extraido = match_motorista.group(2).strip()
                    
                    # REMOVE QUALQUER TIPO DE "DATA" (mesmo quebrado)
                    nome_extraido = re.split(r'(?:Data|DSata|DHaOta|DaOta)', nome_extraido, flags=re.IGNORECASE)[0]
                    nome_extraido = re.sub(r'(Data.*)$', '', nome_extraido, flags=re.IGNORECASE)

                    # LIMPEZA (mantém letras, números e espaços)
                    nome_extraido = re.sub(r'[^A-Z0-9\s]', '', nome_extraido)
                    nome_extraido = re.sub(r'\s+', ' ', nome_extraido).strip()

                    if nome_extraido:
                        if "RESERVA" in nome_extraido:
                            motorista_atual = nome_extraido
                        else:
                            partes = nome_extraido.split()
                            motorista_atual = " ".join(partes[:LIMITE_NOME])

                # IDENTIFICA E NORMALIZA A LINHA
                linha_normalizada = normalizar_linha(linha)

                if linha_normalizada:
                    linha_rota = linha_normalizada
    
                padrao = re.match(r'([A-Z \-]+)\s+([\d,]+)\s+(\d+)\s+([\d,]+)', linha)

                if padrao:
                    tipo = padrao.group(1).strip()
                    unidade = float(padrao.group(2).replace(",", "."))
                    qtd = int(padrao.group(3))
                    total = float(padrao.group(4).replace(",", "."))
                    
                    if not linha_rota:
                        continue

                    dados.append({
                        "empresa": empresa_atual,
                        "data": data_operacao,
                        "carro": carro_atual,
                        "linha": linha_rota,
                        "motorista": motorista_atual,
                        "cartao_motorista": cartao_motorista_atual,
                        "unidade": unidade,
                        "tipo": tipo,
                        "quantidade": qtd,
                        "valor_total": total
                    })

    return dados