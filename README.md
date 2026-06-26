# Motor Requirements Extraction & Matching Challenge

An AI-powered solution to **extract**, **normalize**, and **match** electrical motor requirements from technical PDF datasheets against a motor catalog using **LLMs**, **structured JSON**, and **Docker**.

> Selected in the Siemens Challenge selective process.

<p align="center">
  <img src="assets/me2.webp" alt="Alvaro Martin" width="150" style="border-radius: 50%;" />
</p>

<h1 align="center">Hi, I'm Alvaro Martin</h1>

<p align="center">
  <strong>AI Engineer | IoT Researcher</strong>
</p>

<p align="center">
  <a href="https://alvaro-martin.github.io/personal-site/">Personal Site</a> ·
  <a href="https://github.com/alvaro-martin">GitHub</a> ·
  <a href="https://linkedin.com/in/almartinuni">LinkedIn</a>
</p>

---

## Overview

This application automates the process of extracting motor requirements from PDF technical specifications, normalizing them into structured JSON, and matching them against a motor catalog to find the best-fit motor. It uses a **multi-step LLM pipeline** with Mistral AI models to perform intelligent extraction, matching, and compliance analysis.

**Key capabilities:**

- Extract **electrical**, **mechanical**, **operational**, and **application** requirements from PDF datasheets
- Normalize extracted data into a **structured JSON schema**
- Match requirements against a **motor catalog** with per-motor scoring
- Classify motors as **RECOMENDADO**, **ACEITAVEL**, or **NAO_RECOMENDADO**
- Visualize results as **JSON** and **comparison tables**
- Download intermediate and final results

All components run locally using **Docker Compose**.

---

## The Challenge

How to automatically extract motor requirements from technical PDFs and match them against a structured motor catalog?

**Input:**
- Motor technical specification PDF
- Motor catalog JSON

**Output:**
- Extracted requirements JSON
- Matching result JSON with scores
- Comparison table indicating compliance

![Challenge Flow](images/challenge_flow.png)

---

## Architecture & Pipeline

### High-Level Architecture

![UML Diagram](images/uml_solution.png)

### Extraction Pipeline

The extraction pipeline processes PDF documents through multiple stages to produce structured requirements:

```mermaid
flowchart LR
    A[PDF Upload] --> B[OpenDataLoader-PDF]
    B --> C[JSON + Markdown]
    C --> D[Filter Metadata]
    D --> E[LLM Extract x4]
    E --> F[Aggregate]

    subgraph E [LLM Extraction]
        E1[Electrical]
        E2[Mechanical]
        E3[Operational]
        E4[Application]
    end

    F --> G[Structured Requirements JSON]
```

1. **PDF Ingestion**: User uploads a motor specification PDF
2. **OpenDataLoader-PDF**: Converts PDF to structured JSON + Markdown
3. **Filter**: Removes bounding boxes, fonts, and images to reduce payload
4. **4x LLM Extraction**: Separate Mistral calls for electrical, mechanical, operational, and application requirements
5. **Aggregate**: Combines all extractions into a single structured JSON with missing information detection

### Matching Pipeline

The matching pipeline compares extracted requirements against each motor in the catalog:

```mermaid
flowchart LR
    A[Requirements JSON] --> D[LLM Match x4]
    B[Catalog JSON] --> C[Per Motor Loop]
    C --> D

    subgraph D [LLM Match]
        D1[Electrical]
        D2[Mechanical]
        D3[Operational]
        D4[Application]
    end

    D --> E[Unified Matching]
    E --> F[LLM Compare]
    F --> G[Score & Classify]
    G --> H[Motor Result]
```

1. **Per-Motor Loop**: Iterates over every motor in the catalog
2. **4x LLM Match**: Normalizes motor specs to match the requirements structure
3. **LLM Compare**: Classifies each criterion as met, partially met, not met, or superior
4. **Score & Classify**: Calculates a weighted suitability score and classification

### Scoring & Classification System

Each motor receives a weighted score based on requirement criticality:

| Category | Weight | Examples |
|---|---|---|
| **Critical** | 10 | Power (kW), Voltage (V), Frequency (Hz), IP Rating, Flow Rate, Head, Fluid |
| **Important** | 6 | Speed (RPM), Torque (Nm), Nominal Current, Insulation Class, Duty Cycle |
| **Desirable** | 3 | Efficiency, Power Factor, Mounting Type, Coupling Type, Rotation Direction |

**Impact Multipliers** for partially met requirements:

| Impact Level | Multiplier |
|---|---|
| Low | 0.9 |
| Medium | 0.6 |
| High | 0.2 |

**Classification Thresholds:**

| Score | Classification |
|---|---|
| >= 85% | **RECOMENDADO** (Recommended) |
| >= 60% | **ACEITAVEL** (Acceptable) |
| < 60% | **NAO_RECOMENDADO** (Not Recommended) |

---

## Tech Stack

| Component | Technology |
|---|---|
| Language | Python 3.10 |
| UI Framework | Streamlit |
| LLM Provider | Mistral AI |
| Extraction Model | `mistral-small-2506` |
| Matching Model | `devstral-2512` |
| PDF Parser | OpenDataLoader-PDF |
| Containerization | Docker & Docker Compose |
| Data Format | JSON |

---

## Project Structure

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

## Prerequisites

- **Docker** and **Docker Compose** installed
- A **Mistral AI** API key ([Get one here](https://console.mistral.ai/))

---

## Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/AuboIoT/siemens-challenge.git
cd siemens-challenge
```

### 2. Configure API Key

Export your Mistral API key in the terminal:

```bash
export API_KEY=your_mistral_api_key_here
```

### 3. Run the application

```bash
docker compose up --build
```

The application will be available at: **http://localhost:8501/**

---

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `API_KEY` | *(required)* | Mistral AI API key |
| `API_URL` | `https://api.mistral.ai/v1/chat/completions` | Mistral API endpoint |
| `LLM_MODEL` | `devstral-2512` | Model used for matching and comparison |
| `LLM_MODEL_EXTRACT` | `mistral-small-2506` | Model used for PDF extraction |
| `STREAMLIT_SERVER_HEADLESS` | `true` | Run Streamlit without browser opening |

---

## How to Use the Application

### Step 1 - Extract Motor Requirements from PDF

Navigate to **"Extracao de Requisitos de Motores Eletricos"**:

1. Click **Browse files** and select a PDF containing motor technical specifications
2. Click **Extrair dados do PDF** and wait for processing
3. View the extracted JSON requirements
4. Download the JSON using the **Download JSON** button

![PDF Extraction](images/step1_pdf_extraction.png)

### Step 2 - Inspect Motor Catalog

Navigate to **"Catalogo de Motores Eletricos"**:

1. Click **Browse files** and select the motor catalog JSON file
2. Inspect the catalog data displayed on screen

![Catalog Inspection](images/step2_catalog.png)

### Step 3 - Match and Compare

Navigate to **"Analise e Matching com Catalogo"**:

1. Upload the extracted requirements JSON (from Step 1)
2. Upload the motor catalog JSON
3. Click **Fazer Matching**

After processing:
- View the matching result JSON with scores for each motor
- Download the results
- View the comparison table showing requirement compliance

![Matching Results](images/step3.1_matching.png)
![Comparison Table](images/step3.2_matching.png)

---

## Sample Data

The `streamlit_app/tech_specs/` folder contains 3 sample PDF datasheets for testing:

| File | Description |
|---|---|
| `Technical_Especification_sheet.pdf` | Sheet-based specification layout |
| `Technical_Especification_table.pdf` | Table-based specification layout |
| `Technical_Especification_text.pdf` | Text-based specification layout |

---

## License

This project is licensed under the **GNU General Public License v3.0** - see the [LICENSE](LICENSE) file for details.

---

## Author

**Alvaro Martin** - AI Engineer | IoT Researcher
