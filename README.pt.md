# Extracao e Matching de Requisitos de Motores Eletricos

Uma solucao impulsionada por IA para **extrair**, **normalizar** e **combinar** requisitos de motores eletricos a partir de datasheets tecnicos em PDF contra um catalogo de motores usando **LLMs**, **JSON estruturado** e **Docker**.

> Selecionado no processo seletivo do Siemens Challenge.

<p align="center">
  <img src="assets/me2.webp" alt="Alvaro Martin" width="150" style="border-radius: 50%;" />
</p>

<h1 align="center">Ola, eu sou o Alvaro Martin</h1>

<p align="center">
  <strong>Engenheiro de IA | Pesquisador IoT</strong>
</p>

<p align="center">
  <a href="https://alvaro-martin.github.io/personal-site/">Site Pessoal</a> ·
  <a href="https://github.com/alvaro-martin">GitHub</a> ·
  <a href="https://linkedin.com/in/almartinuni">LinkedIn</a>
</p>

---

## Visao Geral

Esta aplicacao automatiza o processo de extrair requisitos de motores a partir de especificacoes tecnicas em PDF, normaliza-los em JSON estruturado e combina-los contra um catalogo de motores para encontrar o motor mais adequado. Ela utiliza um **pipeline multi-etapa com LLMs** modelos da Mistral AI para realizar extracao inteligente, matching e analise de conformidade.

**Capacidades principais:**

- Extrair requisitos **eletricos**, **mecanicos**, **operacionais** e de **aplicacao** a partir de datasheets em PDF
- Normalizar dados extraidos em um **schema JSON estruturado**
- Combinar requisitos contra um **catalogo de motores** com pontuacao por motor
- Classificar motores como **RECOMENDADO**, **ACEITAVEL** ou **NAO_RECOMENDADO**
- Visualizar resultados como **JSON** e **tabelas comparativas**
- Baixar resultados intermediarios e finais

Todos os componentes rodam localmente usando **Docker Compose**.

---

## O Desafio

Como extrair automaticamente requisitos de motores a partir de PDFs tecnicos e combina-los contra um catalogo de motores estruturado?

**Entrada:**
- PDF de especificacao tecnica do motor
- JSON do catalogo de motores

**Saida:**
- JSON dos requisitos extraidos
- JSON do resultado do matching com pontuacoes
- Tabela comparativa indicando conformidade

![Fluxo do Desafio](images/challenge_flow.png)

---

## Arquitetura e Pipeline

### Arquitetura de Alto Nivel

![Diagrama UML](images/uml_solution.png)

### Pipeline de Extracao

O pipeline de extracao processa documentos PDF em varias etapas para produzir requisitos estruturados:

```mermaid
flowchart LR
    A[Upload do PDF] --> B[OpenDataLoader-PDF]
    B --> C[JSON + Markdown]
    C --> D[Filtrar Metadados]
    D --> E[LLM Extract x4]
    E --> F[Agregar]

    subgraph E [Extracao com LLM]
        E1[Eletricos]
        E2[Mecanicos]
        E3[Operacionais]
        E4[Aplicacao]
    end

    F --> G[JSON de Requisitos Estruturados]
```

1. **Ingestao do PDF**: O usuario faz upload de um PDF de especificacao do motor
2. **OpenDataLoader-PDF**: Converte o PDF em JSON estruturado + Markdown
3. **Filtro**: Remove bounding boxes, fontes e imagens para reduzir o payload
4. **4x Extracao com LLM**: Chamadas separadas da Mistral para requisitos eletricos, mecanicos, operacionais e de aplicacao
5. **Agregacao**: Combina todas as extracoes em um unico JSON estruturado com deteccao de informacoes faltantes

### Pipeline de Matching

O pipeline de matching compara os requisitos extraidos contra cada motor no catalogo:

```mermaid
flowchart LR
    A[JSON de Requisitos] --> D[LLM Match x4]
    B[JSON do Catalogo] --> C[Loop por Motor]
    C --> D

    subgraph D [LLM Match]
        D1[Eletricos]
        D2[Mecanicos]
        D3[Operacionais]
        D4[Aplicacao]
    end

    D --> E[Matching Unificado]
    E --> F[LLM Compare]
    F --> G[Pontuar e Classificar]
    G --> H[Resultado do Motor]
```

1. **Loop por Motor**: Itera sobre cada motor no catalogo
2. **4x LLM Match**: Normaliza as especificacoes do motor para corresponder a estrutura de requisitos
3. **LLM Compare**: Classifica cada criterio como atendido, parcialmente atendido, nao atendido ou superior
4. **Pontuar e Classificar**: Calcula uma pontuacao de adequacao ponderada e classificacao

### Sistema de Pontuacao e Classificacao

Cada motor recebe uma pontuacao ponderada com base na criticidade dos requisitos:

| Categoria | Peso | Exemplos |
|---|---|---|
| **Critico** | 10 | Potencia (kW), Tensao (V), Frequencia (Hz), Grau de Protecao, Vazao, Altura Manometrica, Fluido |
| **Importante** | 6 | Rotacao (RPM), Torque (Nm), Corrente Nominal, Classe de Isolamento, Regime de Trabalho |
| **Desejavel** | 3 | Eficiencia, Fator de Potencia, Tipo de Montagem, Tipo de Acoplamento, Sentido de Rotacao |

**Multiplicadores de Impacto** para requisitos parcialmente atendidos:

| Nivel de Impacto | Multiplicador |
|---|---|
| Baixo | 0.9 |
| Medio | 0.6 |
| Alto | 0.2 |

**Limites de Classificacao:**

| Pontuacao | Classificacao |
|---|---|
| >= 85% | **RECOMENDADO** |
| >= 60% | **ACEITAVEL** |
| < 60% | **NAO_RECOMENDADO** |

---

## Stack Tecnologica

| Componente | Tecnologia |
|---|---|
| Linguagem | Python 3.10 |
| Framework de UI | Streamlit |
| Provedor LLM | Mistral AI |
| Modelo de Extracao | `mistral-small-2506` |
| Modelo de Matching | `devstral-2512` |
| Parser de PDF | OpenDataLoader-PDF |
| Containerizacao | Docker & Docker Compose |
| Formato de Dados | JSON |

---

## Estrutura do Projeto

```
siemens-challenge/
├── assets/
│   └── me2.webp
├── images/
│   ├── challenge_flow.png
│   ├── uml_solution.png
│   ├── step1_pdf_extraction.png
│   ├── step2_catalog.png
│   ├── step3.1_matching.png
│   └── step3.2_matching.png
├── streamlit_app/
│   ├── app.py
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── tech_specs/
│   │   ├── Technical_Especification_sheet.pdf
│   │   ├── Technical_Especification_table.pdf
│   │   └── Technical_Especification_text.pdf
│   └── scripts/
│       ├── pdf_extractor.py
│       ├── matcher.py
│       ├── extractors/
│       │   └── call_llm_extract.py
│       ├── matching/
│       │   ├── call_llm_match.py
│       │   ├── call_llm_compare.py
│       │   ├── compare_requirements_with_motor.py
│       │   └── build_motor_result.py
│       ├── prompts/
│       │   ├── electrical_requirements_pt.txt
│       │   ├── mechanical_requirements_pt.txt
│       │   ├── operational_requirements_pt.txt
│       │   ├── application_requirements_pt.txt
│       │   ├── match_electrical_requirements.txt
│       │   ├── match_mechanical_requirements.txt
│       │   ├── match_operational_requirements.txt
│       │   ├── match_application_requirements.txt
│       │   └── compare_requirements_with_motor.txt
│       └── utils/
│           ├── aggregate_extraction.py
│           ├── calculate_missing_information.py
│           ├── json_utils.py
│           ├── pdf_json_filter.py
│           └── prompt_loader.py
├── compose.yml
├── LICENSE
└── README.md
```

---

## Pre-requisitos

- **Docker** e **Docker Compose** instalados
- Uma chave de API da **Mistral AI** ([Obtenha aqui](https://console.mistral.ai/))

---

## Instalacao e Configuracao

### 1. Clone o repositorio

```bash
git clone https://github.com/AuboIoT/siemens-challenge.git
cd siemens-challenge
```

### 2. Configure a Chave de API

Exporte sua chave de API da Mistral no terminal:

```bash
export API_KEY=sua_chave_api_mistral_aqui
```

### 3. Execute a aplicacao

```bash
docker compose up --build
```

A aplicacao estara disponivel em: **http://localhost:8501/**

---

## Variaveis de Ambiente

| Variavel | Padrao | Descricao |
|---|---|---|
| `API_KEY` | *(obrigatorio)* | Chave de API da Mistral AI |
| `API_URL` | `https://api.mistral.ai/v1/chat/completions` | Endpoint da API Mistral |
| `LLM_MODEL` | `devstral-2512` | Modelo usado para matching e comparacao |
| `LLM_MODEL_EXTRACT` | `mistral-small-2506` | Modelo usado para extracao do PDF |
| `STREAMLIT_SERVER_HEADLESS` | `true` | Rodar Streamlit sem abrir o navegador |

---

## Como Usar a Aplicacao

### Etapa 1 - Extrair Requisitos do Motor a partir do PDF

Navegue ate **"Extracao de Requisitos de Motores Eletricos"**:

1. Clique em **Browse files** e selecione um PDF com especificacoes tecnicas do motor
2. Clique em **Extrair dados do PDF** e aguarde o processamento
3. Visualize os requisitos JSON extraidos
4. Baixe o JSON usando o botao **Download JSON**

![Extracao do PDF](images/step1_pdf_extraction.png)

### Etapa 2 - Inspecionar o Catalogo de Motores

Navegue ate **"Catalogo de Motores Eletricos"**:

1. Clique em **Browse files** e selecione o arquivo JSON do catalogo de motores
2. Inspecione os dados do catalogo exibidos na tela

![Inspecao do Catalogo](images/step2_catalog.png)

### Etapa 3 - Matching e Comparacao

Navegue ate **"Analise e Matching com Catalogo"**:

1. Faca upload do JSON de requisitos extraidos (da Etapa 1)
2. Faca upload do JSON do catalogo de motores
3. Clique em **Fazer Matching**

Apos o processamento:
- Visualize o JSON do resultado do matching com pontuacoes para cada motor
- Baixe os resultados
- Visualize a tabela comparativa mostrando a conformidade dos requisitos

![Resultados do Matching](images/step3.1_matching.png)
![Tabela Comparativa](images/step3.2_matching.png)

---

## Dados de Amostra

A pasta `streamlit_app/tech_specs/` contem 3 PDFs de amostra para testes:

| Arquivo | Descricao |
|---|---|
| `Technical_Especification_sheet.pdf` | Layout de especificacao em folha |
| `Technical_Especification_table.pdf` | Layout de especificacao em tabela |
| `Technical_Especification_text.pdf` | Layout de especificacao em texto |

---

## Licenca

Este projeto esta licenciado sob a **GNU General Public License v3.0** - veja o arquivo [LICENSE](LICENSE) para detalhes.

---

## Autor

**Alvaro Martin** - Engenheiro de IA | Pesquisador IoT
