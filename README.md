# ⚙️ Motor Requirements Extraction & Matching Challenge

A practical AI-powered solution to **extract**, **normalize**, and **match electrical motor requirements** against a motor catalog using **LLMs, structured JSON, and Docker**.

---

## 🚀 Overview

This application allows you to:

- 📄 Extract **motor requirements** from **PDF technical datasheets**
- 🧠 Normalize extracted data into a **structured JSON schema**
- 📚 Load and inspect a **motor catalog (JSON)**
- 🔍 Match motor requirements against the catalog
- 📊 Visualize results as **JSON and comparison tables**
- ⬇️ Download intermediate and final results

All components run locally using **Docker Compose**.

---

## 🛠️ Tech Stack

- Python  
- Streamlit  
- Mistral LLM API  
- Docker & Docker Compose  
- JSON-based data modeling  

---

## 📦 Installation & Setup

### 1️⃣ Clone the repository

```bash
git clone https://github.com/AuboIoT/siemens-challenge.git
cd siemens-challenge
```

---

### 2️⃣ Configure API Key (Mistral)

Export your Mistral API key in the terminal:

```bash
export API_KEY=XXXXX
```

---

### 3️⃣ Run the application

Make sure Docker Compose is installed, then run:

```bash
docker compose up --build
```

The application will be available in your browser once the build finishes.

Go to your localhost to access the Streamlit UI:
```bash
http://localhost:8501/
```
---

## 🧠 The Challenge

The objective of this challenge is to solve a real industrial problem:

**How to automatically extract motor requirements from technical PDFs and match them against a structured motor catalog.**

### 🔄 Expected Flow

- **Input:** Motor technical specification PDF  
- **Input:** Motor catalog JSON  
- **Output:**  
  - Extracted requirements JSON  
  - Matching result JSON  
  - Comparison table indicating compliance  

![Challenge Flow](images/challenge_flow.png)

---

## 🧩 Solution Architecture (UML)

The solution is designed with modular components for extraction, normalization, and matching.

![UML Diagram](images/uml_solution.png)

---

## 🧪 How to Use the Application

The application is divided into three main sections.

---

### 🔹 Step 1 — Extract Motor Requirements from PDF

Navigate to the section:

**“Extração de Requisitos de Motores Elétricos”**

1. Click **Browse files**
2. Select a PDF containing motor technical specifications
3. Wait for processing

After processing:
- The extracted **JSON requirements** are displayed
- A **Download JSON** button becomes available

![PDF Extraction](images/step1_pdf_extraction.png)

---

### 🔹 Step 2 — Inspect Motor Catalog

Navigate to the section:

**“Catálogo de Motores Elétricos”**

1. Click **Browse files**
2. Select the motor catalog JSON file

After upload:
- The catalog JSON is displayed on screen for inspection

![Catalog Inspection](images/step2_catalog.png)

---

### 🔹 Step 3 — Analysis and Matching

Navigate to the section:

**“Análise e Matching com Catálogo”**

1. Upload:
   - The extracted requirements JSON (from Step 1)
   - The motor catalog JSON
2. Click **“Fazer Matching”**

After matching:
- A result JSON is displayed
- A **Download** button is available
- A comparison table shows requirement compliance

![Matching Results](images/step3.1_matching.png)
![Matching Results](images/step3.2_matching.png)
---

## 📁 Images Folder Structure

```text
images/
├── challenge_flow.png
├── uml_solution.png
├── step1_pdf_extraction.png
├── step2_catalog.png
└── step3.1_matching.png
└── step3.2_matching.png
```

---

## 👤 Author

**Alvaro Martín**