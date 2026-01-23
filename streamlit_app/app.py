import streamlit as st
from datetime import datetime
from scripts import pdf_extractor

st.set_page_config(
    page_title="Extração de Requisitos – Motores Elétricos",
    layout="wide"
)

st.title("Extração de Requisitos de Motores Elétricos")

# -----------------------------
# Upload section
# -----------------------------
uploaded_file = st.file_uploader(
    "Upload do PDF de especificação",
    type=["pdf"]
)

# ✅ Button action
if st.button("Extrair dados do PDF"):
    if uploaded_file is None:
        st.warning("Por favor, faça o upload de um arquivo PDF.")
    else:
        pdf_extractor.process_pdf(uploaded_file)
        st.success("PDF processed")

st.divider()
st.subheader("Dados extraídos")

# -----------------------------
# Helper: aligned label + input
# -----------------------------
def labeled_input(label, key, disabled=False):
    col_label, col_field = st.columns([1, 3], vertical_alignment="center")

    with col_label:
        st.markdown(f"**{label}**")

    with col_field:
        st.text_input(
            label=label,
            key=key,
            label_visibility="collapsed",
            disabled=disabled
        )

# -----------------------------
# General info
# -----------------------------
labeled_input("documento_origem", "documento_origem")
labeled_input("data_extracao", "data_extracao")

st.divider()

# -----------------------------
# Electrical requirements
# -----------------------------
st.markdown("### Requisitos Elétricos")

labeled_input("potencia_kw", "potencia_kw")
labeled_input("tensao_v", "tensao_v")
labeled_input("corrente_nominal_a", "corrente_nominal_a")
labeled_input("frequencia_hz", "frequencia_hz")
labeled_input("fator_potencia", "fator_potencia")
labeled_input("classe_isolamento", "classe_isolamento")

st.divider()

# -----------------------------
# Mechanical requirements
# -----------------------------
st.markdown("### Requisitos Mecânicos")

labeled_input("rotacao_rpm", "rotacao_rpm")
labeled_input("torque_nm", "torque_nm")
labeled_input("tipo_montagem", "tipo_montagem")
labeled_input("tipo_acoplamento", "tipo_acoplamento")
labeled_input("sentido_rotacao", "sentido_rotacao")
labeled_input("altura_eixo_mm", "altura_eixo_mm")
labeled_input("comprimento_mm", "comprimento_mm")

st.divider()

# -----------------------------
# Operational requirements
# -----------------------------
st.markdown("### Requisitos Operacionais")

labeled_input("grau_protecao", "grau_protecao")
labeled_input("eficiencia", "eficiencia")
labeled_input("regime_trabalho", "regime_trabalho")
labeled_input("temp_ambiente_max_c", "temp_ambiente_max_c")
labeled_input("altitude_max_m", "altitude_max_m")
labeled_input("tipo_refrigeracao", "tipo_refrigeracao")

st.divider()

# -----------------------------
# Application requirements
# -----------------------------
st.markdown("### Requisitos da Aplicação")

labeled_input("tipo_bomba", "tipo_bomba")
labeled_input("fluido", "fluido")
labeled_input("vazao_m3h", "vazao_m3h")
labeled_input("altura_manometrica_m", "altura_manometrica_m")
labeled_input("pressao_kpa", "pressao_kpa")
labeled_input("ambiente", "ambiente")
labeled_input("normas", "normas")

# -----------------------------
# Missig information
# -----------------------------
st.markdown("### Informações Faltantes")

labeled_input("informacoes_faltantes", "informacoes_faltantes")

# -----------------------------
# Extraction Confidence
# -----------------------------
st.markdown("### Confiança da extração")

labeled_input("eletricos", "electricos")
labeled_input("mecanicos", "mecanicos")
labeled_input("operacionais", "operacionais")
labeled_input("aplicacao", "aplicacao")
