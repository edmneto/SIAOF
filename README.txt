# SIAOF — Sistema Integrado de Análise Operacional e Financeira

**Versão 1.0 — MVP Funcional**

Sistema desenvolvido em Python para processamento, consolidação e análise de dados operacionais e financeiros de empresas de transporte coletivo.

## 1. Sobre o projeto

O **SIAOF (Sistema Integrado de Análise Operacional e Financeira)** é uma aplicação desktop desenvolvida em Python com o objetivo de automatizar o processamento, a consolidação e a análise de informações operacionais relacionadas ao transporte coletivo urbano.

A solução busca facilitar a conferência de dados de bilhetagem, quilometragem e viagens, proporcionando informações organizadas para acompanhamento operacional, geração de relatórios e apoio à tomada de decisões gerenciais.

O projeto foi desenvolvido no contexto da disciplina **Prática Profissional Supervisionada**, do curso Superior de Tecnologia em Análise e Desenvolvimento de Sistemas da Universidade Estadual do Maranhão (UEMA), utilizando como estudo de caso a empresa VIPER Transportes e Turismo LTDA.

## 2. Objetivos

- Automatizar a importação e o processamento de dados operacionais.
- Consolidar informações provenientes de diferentes relatórios.
- Facilitar a conferência entre bilhetagem, quilometragem e viagens.
- Identificar inconsistências e divergências nos registros operacionais.
- Disponibilizar relatórios e indicadores para acompanhamento da operação.
- Apoiar a análise operacional e financeira por meio de informações estruturadas.

## 3. Funcionalidades implementadas

### 3.1. Importação e processamento de dados

- Importação de relatórios de bilhetagem em PDF.
- Importação de arquivos de quilometragem operacional.
- Importação de arquivos de viagens.
- Extração e normalização de informações.
- Processamento e consolidação das bases operacionais.

### 3.2. Conferências operacionais

- Conferência Bilhetagem × KM.
- Conferência KM × Viagens.
- Conferência Bilhetagem × Viagens.
- Identificação de divergências e registros pendentes de conciliação.

### 3.3. Gerenciamento de correções

- Correções manuais de quilometragem.
- Correções de registros de bilhetagem.
- Correções de data por sessão de bilhetagem.
- Gerenciamento de trocas de veículos.
- Persistência local das correções em arquivos JSON.

### 3.4. Relatórios e indicadores

- Relatórios diários por linha.
- Relatórios diários por empresa.
- Relatórios diários por veículo.
- Relatórios mensais por linha.
- Relatórios mensais por empresa.
- Relatórios mensais por veículo.
- Relatórios gerais.
- Ranking de linhas.
- Ranking de motoristas.
- Ranking de veículos.

### 3.5. Gráficos e análises

- Gráficos para visualização de informações operacionais.
- Gráficos de distribuição por categorias.
- Análise de aplicações.
- Histórico de informações relacionadas à evasão.
- Visualização de indicadores nos relatórios e análises individuais.

### 3.6. Exportação de informações

- Exportação de dados para planilhas Excel.
- Geração de relatórios executivos em PDF.
- Emissão de relatórios operacionais para consulta e acompanhamento.

### 3.7. Interface gráfica

- Interface desktop desenvolvida com Tkinter.
- Organização das funcionalidades em menus.
- Alternância entre tema claro e escuro.
- Janelas de consulta, conferência e gerenciamento.

## 4. Tecnologias utilizadas

| Tecnologia | Aplicação |
|---|---|
| Python 3.13 | Linguagem principal |
| Tkinter | Interface gráfica |
| Pandas | Manipulação e consolidação de dados |
| NumPy | Operações numéricas |
| Matplotlib | Gráficos e visualizações |
| PDFPlumber | Extração de informações de PDFs |
| OpenPyXL | Manipulação de planilhas Excel |
| ReportLab | Geração de relatórios PDF |
| JSON | Persistência local de correções |
| PyInstaller | Geração do executável para Windows |

As versões das dependências estão especificadas no arquivo `requirements.txt`.

## 5. Estrutura do projeto

```text
SIAOF/
│
├── gui.py
├── extractor.py
├── processor.py
├── reports.py
├── main.py
├── utils.py
├── requirements.txt
├── README.txt
└── siaof.png
```

**Responsabilidade dos principais módulos:**

- `gui.py`: interface gráfica, importações, conferências, correções, relatórios e análises.
- `extractor.py`: extração de informações dos relatórios PDF e normalização de linhas.
- `processor.py`: processamento dos dados extraídos.
- `reports.py`: funções de geração de relatórios, rankings e gráficos.
- `main.py`: inicialização da aplicação.
- `utils.py`: funções auxiliares.
- `requirements.txt`: dependências do projeto.
- `siaof.png`: imagem de identificação do sistema.

**Observação:** os arquivos JSON utilizados para armazenar correções operacionais são mantidos localmente e não fazem parte da estrutura pública do repositório.

## 6. Fluxo de funcionamento

1. Importação dos relatórios de bilhetagem.
2. Importação dos arquivos de quilometragem.
3. Importação dos arquivos de viagens.
4. Extração e processamento das informações.
5. Consolidação das bases operacionais.
6. Execução das conferências entre os dados.
7. Identificação e tratamento de divergências.
8. Geração de relatórios, rankings e análises.
9. Exportação das informações para Excel e PDF.

## 7. Funcionalidades em desenvolvimento

O SIAOF encontra-se em evolução contínua. Entre as funcionalidades planejadas estão:

- Módulo integrado de análise de possíveis evasões de receitas por motorista e linha.
- Dashboard gerencial com indicadores consolidados.
- Banco de dados relacional.
- Controle de banco de horas.
- Integração com sistemas corporativos.
- Aplicação de Inteligência Artificial à análise operacional.
- Desenvolvimento de uma versão web.

A análise de possíveis evasões tem como finalidade identificar padrões e anormalidades que possam justificar verificações operacionais adicionais, não constituindo, isoladamente, comprovação de irregularidade.

## 8. Como executar

### 8.1. Pelo executável

Quando disponibilizado, execute o arquivo:

```text
SIAOF.exe
```

### 8.2. Pelo código-fonte

**Requisitos:** Python 3.13 e Windows com suporte à interface Tkinter.

Clone o repositório:

```bash
git clone https://github.com/edmneto/SIAOF.git
```

Entre na pasta:

```bash
cd SIAOF
```

Crie um ambiente virtual:

```bash
python -m venv .venv
```

Ative o ambiente virtual no Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

Execute o sistema:

```bash
python gui.py
```

## 9. Instituição e contexto acadêmico

**Universidade:** Universidade Estadual do Maranhão (UEMA)
**Curso:** Superior de Tecnologia em Análise e Desenvolvimento de Sistemas
**Disciplina:** Prática Profissional Supervisionada
**Área de aplicação:** Transporte coletivo urbano.

## 10. Autores

- Edmar Rodrigues de Sousa Neto
- Klerylson Cardoso Soeiro
- Wanderley Pereira Moraes Junior

## 11. Licença e finalidade

Projeto acadêmico desenvolvido para fins educacionais e de demonstração tecnológica.

© 2026 — Direitos reservados aos autores.

---

**SIAOF — Informação organizada para uma gestão operacional mais eficiente.**