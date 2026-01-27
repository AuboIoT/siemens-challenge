import streamlit as st
import json
from scripts import pdf_extractor
from scripts import matcher
import pandas as pd

# -------------------------------------------------
# Page config
# -------------------------------------------------
st.set_page_config(
    page_title="Siemens Challenge",
    layout="wide"
)

st.title("Siemens Challenge: Extração de Requisitos de Motores Elétricos")

st.markdown(
    """
    Esta aplicação tem a capacidade de extração de requisitos de um PDF de uma especificação técnica de motores elétricos destinados a bombas industriais. Além disso Analiza técnicamente os motores de um catalogo e faz propostas comerciais usando IA.
    """
)

# -------------------------------------------------
# Session state init
# -------------------------------------------------
if "extracted_data" not in st.session_state:
    st.session_state.extracted_data = None

if "catalog_json" not in st.session_state:
    st.session_state.catalog_json = None

if "requirements_json" not in st.session_state:
    st.session_state.requirements_json = None

if "matching_result" not in st.session_state:
    st.session_state.matching_result = None

# -------------------------------------------------
# Section 1 – PDF Extraction
# -------------------------------------------------
st.divider()
st.subheader("📄 Extração de Requisitos de Motores Elétricos")

uploaded_file = st.file_uploader(
    "Upload do PDF de especificação",
    type=["pdf"],
    key="pdf_uploader"
)

if st.button("Extrair dados do PDF"):
    if uploaded_file is None:
        st.warning("Por favor, faça o upload de um arquivo PDF.")
    else:
        with st.spinner("Processando PDF..."):
            extracted = pdf_extractor.process_pdf(uploaded_file)
            st.session_state.extracted_data = extracted
        st.success("PDF processado com sucesso")

# -------------------------------------------------
# Download JSON
# -------------------------------------------------
if st.session_state.extracted_data:
    st.download_button(
        label="📥 Download JSON extraído",
        data=json.dumps(
            st.session_state.extracted_data,
            indent=2,
            ensure_ascii=False
        ),
        file_name="requisitos_extraidos.json",
        mime="application/json"
    )

# -------------------------------------------------
# JSON visualization (PDF extraction)
# -------------------------------------------------
if st.session_state.extracted_data:
    st.subheader("📦 Visualização do JSON extraído")
    st.json(st.session_state.extracted_data)

# -------------------------------------------------
# Section 2 – Motor Catalog (JSON)
# -------------------------------------------------
st.divider()
st.subheader("📚 Catálogo de Motores Eléctricos")

catalog_file = st.file_uploader(
    "Upload do catálogo de motores (.json)",
    type=["json"],
    key="catalog_uploader"
)

if catalog_file is not None:
    try:
        catalog_data = json.load(catalog_file)
        st.session_state.catalog_json = catalog_data
        st.success("Catálogo carregado com sucesso")
    except json.JSONDecodeError:
        st.error("Arquivo JSON inválido. Verifique o conteúdo.")

# -------------------------------------------------
# JSON visualization (Catalog)
# -------------------------------------------------
if st.session_state.catalog_json:
    st.subheader("🔍 Visualização do Catálogo de Motores")
    st.json(st.session_state.catalog_json)


# -------------------------------------------------
# Section 3 – Análise e Matching com Catálogo
# -------------------------------------------------
st.divider()
st.subheader("🧠 Análise e Matching com Catálogo")

requirements_file = st.file_uploader(
    "Upload de requisitos de motores (.json)",
    type=["json"],
    key="requirements_uploader"
)

if requirements_file is not None:
    try:
        requirements_data = json.load(requirements_file)
        st.session_state.requirements_json = requirements_data
        st.success("Requisitos carregados com sucesso")
    except json.JSONDecodeError:
        st.error("Arquivo JSON inválido. Verifique o conteúdo.")

catalog_match_file = st.file_uploader(
    "Upload do catálogo de motores (.json)",
    type=["json"],
    key="catalog_match_uploader"
)

if catalog_match_file is not None:
    try:
        catalog_match_data = json.load(catalog_match_file)
        st.session_state.catalog_json = catalog_match_data
        st.success("Catálogo carregado com sucesso")
    except json.JSONDecodeError:
        st.error("Arquivo JSON inválido. Verifique o conteúdo.")

# -------------------------------------------------
# Run Matching
# -------------------------------------------------
if st.button("⚙️ Fazer Matching"):
    if st.session_state.requirements_json is None:
        st.warning("Faça o upload dos requisitos do motor.")
    elif st.session_state.catalog_json is None:
        st.warning("Faça o upload do catálogo de motores.")
    else:
        with st.spinner("Executando matching..."):
            result = matcher.run_matching(
                st.session_state.requirements_json,
                st.session_state.catalog_json
            )
            st.session_state.matching_result = result

        st.success("Matching concluído com sucesso")

# -------------------------------------------------
# Matching Result Visualization
# -------------------------------------------------
if st.session_state.matching_result:
    st.subheader("✅ Resultado do Matching")
    st.json(st.session_state.matching_result)

    st.download_button(
        label="📥 Download resultado do matching",
        data=json.dumps(
            st.session_state.matching_result,
            indent=2,
            ensure_ascii=False
        ),
        file_name="resultado_matching.json",
        mime="application/json"
    )

# -------------------------------------------------
# Section 4 – Tabela Comparativa de Requisitos x Motores
# -------------------------------------------------
if st.session_state.requirements_json and st.session_state.matching_result:

    st.divider()
    st.subheader("📊 Comparação Visual de Requisitos x Motores")

    # ----------------------------
    # 1. Collect all requirements
    # ----------------------------
    requisitos = st.session_state.requirements_json.get("requisitos", {})
    requirement_keys = []

    for categoria in requisitos.values():
        for key in categoria.keys():
            requirement_keys.append(key)

    # ----------------------------
    # 2. Emoji mapping
    # ----------------------------
    STATUS_ICON = {
        "atendidos": "✅",
        "parcialmente_atendidos": "⚠️",
        "nao_atendidos": "❌",
        "superiores": "➕"
    }

    # ----------------------------
    # 3. Prepare motor data
    # ----------------------------
    resultados = st.session_state.matching_result["analise_catalogo"]["resultados"]

    # Sort motors by score (descending)
    resultados = sorted(
        resultados,
        key=lambda x: x.get("score_adequacao", 0),
        reverse=True
    )

    # ----------------------------
    # 4. Build table structure
    # ----------------------------
    table_data = {"Requisitos": requirement_keys}

    for motor in resultados:
        codigo = motor.get("codigo_produto", "N/A")
        score = motor.get("score_adequacao", 0)
        column_name = f"{codigo} ({score:.1f}%)"

        analise = motor.get("analise_detalhada", {})

        atendidos = set(analise.get("atendidos", []))
        nao_atendidos = set(analise.get("nao_atendidos", []))
        superiores = set(analise.get("superiores", []))

        parcialmente_atendidos = {
            item["criterio"]
            for item in analise.get("parcialmente_atendidos", [])
            if "criterio" in item
        }

        column_values = []

        for req in requirement_keys:
            if req in atendidos:
                column_values.append(STATUS_ICON["atendidos"])
            elif req in parcialmente_atendidos:
                column_values.append(STATUS_ICON["parcialmente_atendidos"])
            elif req in nao_atendidos:
                column_values.append(STATUS_ICON["nao_atendidos"])
            elif req in superiores:
                column_values.append(STATUS_ICON["superiores"])
            else:
                column_values.append("—")

        table_data[column_name] = column_values

    # ----------------------------
    # 5. Render table
    # ----------------------------
    df = pd.DataFrame(table_data)

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

