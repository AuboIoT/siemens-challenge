import streamlit as st
import json
from scripts import pdf_extractor

# -------------------------------------------------
# Page config
# -------------------------------------------------
st.set_page_config(
    page_title="Extração de Requisitos – Motores Elétricos",
    layout="wide"
)

st.title("Extração de Requisitos de Motores Elétricos")

st.markdown(
    """
    Esta aplicação processa um PDF de especificação técnica e extrai
    automaticamente os requisitos em formato JSON estruturado.
    """
)

# -------------------------------------------------
# Session state init
# -------------------------------------------------
if "extracted_data" not in st.session_state:
    st.session_state.extracted_data = None

if "catalog_json" not in st.session_state:
    st.session_state.catalog_json = None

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

