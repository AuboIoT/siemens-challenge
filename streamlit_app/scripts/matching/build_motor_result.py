# scripts/matching/build_motor_result.py

from typing import Dict, Any

# -------------------------------------------------
# Criticity configuration
# -------------------------------------------------
CRITICAL = [
    "potencia_kw", "tensao_v", "frequencia_hz", "grau_protecao",
    "altura_manometrica", "vazao_m3h", "fluido"
]

IMPORTANT = [
    "rotacao_rpm", "torque_nm", "corrente_nominal_a", "classe_isolamento",
    "regime_trabalho", "temp_ambiente_max_c", "altitude_max_m",
    "tipo_bomba", "ambiente"
]

DESIRABLE = [
    "eficiencia", "fator_potencia", "tipo_montagem", "tipo_acoplamento",
    "altura_eixo_mm", "sentido_rotacao", "tipo_refrigeracao", "normas"
]

BASE_WEIGHTS = {
    "critical": 10,
    "important": 6,
    "desirable": 3,
}

TOTAL_RAW_SCORE = (
    len(CRITICAL) * BASE_WEIGHTS["critical"] +
    len(IMPORTANT) * BASE_WEIGHTS["important"] +
    len(DESIRABLE) * BASE_WEIGHTS["desirable"]
)

WEIGHT_FACTOR = 100 / TOTAL_RAW_SCORE

IMPACT_MULTIPLIER = {
    "baixo": 0.9,
    "medio": 0.6,
    "alto": 0.2,
}

# -------------------------------------------------
# Helper: get base weight
# -------------------------------------------------
def _get_base_weight(key: str) -> float:
    if key in CRITICAL:
        return BASE_WEIGHTS["critical"] * WEIGHT_FACTOR
    if key in IMPORTANT:
        return BASE_WEIGHTS["important"] * WEIGHT_FACTOR
    if key in DESIRABLE:
        return BASE_WEIGHTS["desirable"] * WEIGHT_FACTOR
    return 0.0

# -------------------------------------------------
# Score calculation
# -------------------------------------------------
def calculate_score_and_classification(
    result_comparison: Dict[str, Any]
) -> Dict[str, Any]:

    score = 0.0

    # Atendidos
    for key in result_comparison.get("atendidos", []):
        score += _get_base_weight(key) * 1.0

    # Superiores
    for key in result_comparison.get("superiores", []):
        score += _get_base_weight(key) * 1.05

    # Parcialmente atendidos
    for item in result_comparison.get("parcialmente_atendidos", []):
        key = item.get("criterio")
        impacto = item.get("impacto", "medio")
        multiplier = IMPACT_MULTIPLIER.get(impacto, 0.6)
        score += _get_base_weight(key) * multiplier

    # Não atendidos → peso zero (não soma nada)

    score = round(score, 2)

    if score >= 85:
        classificacao = "RECOMENDADO"
    elif score >= 60:
        classificacao = "ACEITAVEL"
    else:
        classificacao = "NAO_RECOMENDADO"

    return {
        "score_adequacao": score,
        "classificacao": classificacao,
    }

# -------------------------------------------------
# Final motor result builder
# -------------------------------------------------
def build_motor_analysis_result(
    motor_json: Dict[str, Any],
    result_comparison: Dict[str, Any],
) -> Dict[str, Any]:

    scoring = calculate_score_and_classification(result_comparison)

    return {
        "codigo_produto": motor_json.get("codigo_produto"),
        "descricao": motor_json.get("descricao_comercial"),
        "score_adequacao": scoring["score_adequacao"],
        "classificacao": scoring["classificacao"],
        "analise_detalhada": result_comparison,
        "preco_base_brl": motor_json.get("comercial", {}).get("preco_base_brl"),
        "prazo_entrega_dias": motor_json.get("comercial", {}).get("prazo_entrega_dias"),
        "disponibilidade": motor_json.get("comercial", {}).get("disponibilidade"),
    }

