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

# -------------------------------------------------
# Upload section
# -------------------------------------------------
uploaded_file = st.file_uploader(
    "Upload do PDF de especificação",
    type=["pdf"]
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
# JSON visualization
# -------------------------------------------------
if st.session_state.extracted_data:
    st.divider()
    st.subheader("📦 Visualização do JSON extraído")
    st.json(st.session_state.extracted_data)

