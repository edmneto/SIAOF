Versão: 1.0 (MVP Funcional)
# SIAOF – Sistema Integrado de Análise Operacional e Financeira

## Sistema Automatizado de Extração e Análise de Dados de Bilhetagem para Apoio à Tomada de Decisão no Setor de Tráfego

### Sobre o projeto

O **SIAOF (Sistema Integrado de Análise Operacional e Financeira)** é uma aplicação desenvolvida em Python com o objetivo de automatizar o processamento, a consolidação e a análise de dados operacionais utilizados por empresas do transporte coletivo urbano.

O sistema foi desenvolvido durante a disciplina **Prática Profissional Supervisionada** do curso de Tecnologia em Análise e Desenvolvimento de Sistemas da Universidade Estadual do Maranhão (UEMA), tendo como estudo de caso a empresa **VIPER Transportes e Turismo LTDA**.

---

## Principais funcionalidades

* Importação automática de relatórios de Bilhetagem (PDF)
* Importação de relatórios de KM Operacional (Excel)
* Importação de relatórios de Viagens (CSV)
* Consolidação automática dos dados
* Relatórios por Linha
* Relatórios por Veículo
* Relatórios por Empresa
* Ranking das Linhas
* Conferência Bilhetagem × KM
* Conferência KM × Viagens
* Conferência Bilhetagem × Viagens
* Correções Manuais de KM
* Persistência das correções em arquivo JSON
* Exportação para Excel
* Geração de Relatórios Executivos em PDF
* Interface gráfica intuitiva (Tkinter)
* Executável para Windows (.exe)

---

## Tecnologias utilizadas

* Python 3.13
* Tkinter
* Pandas
* NumPy
* OpenPyXL
* PDFPlumber
* ReportLab
* Matplotlib
* JSON
* PyInstaller

---

## Estrutura do projeto

SIAOF/
│
├── gui.py
├── extractor.py
├── processor.py
├── reports.py
├── main.py
├── utils.py
├── correcoes_km.json
├── requirements.txt
├── README.md
└── siaof.png

## Fluxo de funcionamento

1. Importar o relatório de Bilhetagem (PDF);
2. Importar o relatório de KM Operacional (Excel);
3. Importar o relatório de Viagens (CSV);
4. Processar automaticamente os dados;
5. Executar as conferências operacionais;
6. Aplicar correções manuais, quando necessário;
7. Gerar relatórios e indicadores;
8. Exportar os resultados em PDF ou Excel.


## Funcionalidades em desenvolvimento

* Banco de dados relacional
* Dashboard gerencial
* Interface gráfica aprimorada
* Controle de Banco de Horas
* Integração com sistemas corporativos
* Inteligência Artificial para análise operacional
* Versão Web


## Como executar

### Pelo executável

Basta executar:

SIAOF.exe

### Pelo código-fonte

Instale as dependências:

pip install -r requirements.txt

Execute:

python gui.py


## Instituição

Universidade Estadual do Maranhão (UEMA)

Curso Superior de Tecnologia em Análise e Desenvolvimento de Sistemas

Disciplina: Prática Profissional Supervisionada

---

## Autores

* Edmar Rodrigues de Sousa Neto
* Klerylson Cardoso Soeiro
* Wanderley Pereira Moraes Junior

---

## Licença

Projeto acadêmico desenvolvido para fins educacionais.

© 2026 – Todos os direitos reservados aos autores.
