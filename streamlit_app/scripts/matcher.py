# scripts/matcher.py
# High-level orchestration of motor catalog analysis and matching

import logging
from pathlib import Path
from typing import Dict, Any
from datetime import datetime, timezone
import json
from scripts.matching.call_llm_match import call_llm_match
from scripts.utils.prompt_loader import load_prompt
from scripts.utils.json_utils import normalize_llm_json
from scripts.matching.compare_requirements_with_motor import compare_requirements_with_motor
from scripts.matching.build_motor_result import build_motor_analysis_result
import time

# -------------------------------------------------
# Logger configuration
# -------------------------------------------------
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)

# -------------------------------------------------
# Prompt paths
# -------------------------------------------------
PROMPTS_DIR = Path(__file__).parent / "prompts"

PROMPT_ELECTRICAL = PROMPTS_DIR / "match_electrical_requirements.txt"
PROMPT_MECHANICAL = PROMPTS_DIR / "match_mechanical_requirements.txt"
PROMPT_OPERATIONAL = PROMPTS_DIR / "match_operational_requirements.txt"
PROMPT_APPLICATION = PROMPTS_DIR / "match_application_requirements.txt"

PROMPT_COMPARISON = PROMPTS_DIR / "compare_requirements_with_motor.txt"

# -------------------------------------------------
# Public API
# -------------------------------------------------
def run_matching(
    requisitos_json: Dict[str, Any],
    catalog_json: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Perform full catalog analysis and matching using LLM.

    Parameters
    ----------
    requisitos_json : dict
        Extracted motor requirements
    catalog_json : dict
        Motor catalog JSON

    Returns
    -------
    dict
        Structured analysis result
    """

    logger.info("Iniciando análise completa do catálogo")

    # -------------------------------------------------
    # Metadata
    # -------------------------------------------------
    produtos = (
        catalog_json
        .get("catalogo_motores", {})
        .get("produtos", [])
    )

    motores_analisados = len(produtos)

    data_analise = datetime.now(timezone.utc).isoformat()

    # -------------------------------------------------
    # Load prompts
    # -------------------------------------------------
    try:
        prompt_electrical = load_prompt(PROMPT_ELECTRICAL)
        prompt_mechanical = load_prompt(PROMPT_MECHANICAL)
        prompt_operational = load_prompt(PROMPT_OPERATIONAL)
        prompt_application = load_prompt(PROMPT_APPLICATION)
        prompt_comparison = load_prompt(PROMPT_COMPARISON)
    except Exception:
        logger.exception("Falha ao carregar prompts de matching")
        raise

    # -------------------------------------------------
    # Requirements (source)
    # -------------------------------------------------
    requisitos_eletricos = requisitos_json.get("requisitos", {}).get("eletricos", {})
    requisitos_mecanicos = requisitos_json.get("requisitos", {}).get("mecanicos", {})
    requisitos_operacionais = requisitos_json.get("requisitos", {}).get("operacionais", {})
    requisitos_aplicacao = requisitos_json.get("requisitos", {}).get("aplicacao", {})

    requisitos_unificados = {
        **requisitos_eletricos,
        **requisitos_mecanicos,
        **requisitos_operacionais,
        **requisitos_aplicacao,
    }
    
    # -------------------------------------------------
    # Final structured result (initialized early)
    # -------------------------------------------------
    resultado_final = {
        "analise_catalogo": {
            "requisitos_fonte": None,
            "data_analise": data_analise,
            "motores_analisados": motores_analisados,
            "resultados": [],
            "recomendacao_principal": None,
            "alternativas": [],
        }
    }
    
    # -------------------------------------------------
    # LLM calls (explicit and readable)
    # -------------------------------------------------
    for produto in produtos:

        especificacoes = produto.get("especificacoes", {})

        logger.info("Executando matching para motor: %s", produto.get("id", "N/A"))
        
        # -------------------------------------------------
        # Matching Elétrico
        # -------------------------------------------------
        logger.info("Executando matching elétrico")
        electrical_result = call_llm_match(
            requisitos_json=requisitos_eletricos,
            motor_disponivel_json=especificacoes.get("eletricos", {}),
            prompt_text=prompt_electrical,
        )
        electrical_result = normalize_llm_json(electrical_result)
        logger.info("Matching elétrico:\n%s", json.dumps(electrical_result, ensure_ascii=False, indent=2))

        # -------------------------------------------------
        # Matching Mecãnico
        # -------------------------------------------------
        logger.info("Executando matching mecânico")
        mechanical_result = call_llm_match(
            requisitos_json=requisitos_mecanicos,
            motor_disponivel_json=especificacoes.get("mecanicos", {}),
            prompt_text=prompt_mechanical,
        )
        mechanical_result = normalize_llm_json(mechanical_result)
        logger.info("Matching mecânico:\n%s", json.dumps(mechanical_result, ensure_ascii=False, indent=2))
       
        # -------------------------------------------------
        # Matching Operacional
        # -------------------------------------------------
        logger.info("Executando matching operacional")
        operational_result = call_llm_match(
            requisitos_json=requisitos_operacionais,
            motor_disponivel_json=especificacoes.get("operacionais", {}),
            prompt_text=prompt_operational,
        )
        operational_result = normalize_llm_json(operational_result)
        logger.info("Matching operacional:\n%s", json.dumps(operational_result, ensure_ascii=False, indent=2))

        # -------------------------------------------------
        # Matching da Aplicação
        # -------------------------------------------------
        logger.info("Executando matching de aplicação")
        application_result = call_llm_match(
            requisitos_json=requisitos_aplicacao,
            motor_disponivel_json=especificacoes.get("aplicacao", {}),
            prompt_text=prompt_application,
        )
        application_result = normalize_llm_json(application_result)
        logger.info("Matching da aplicação:\n%s", json.dumps(application_result, ensure_ascii=False, indent=2))

        # -------------------------------------------------
        # Unified matching results
        # -------------------------------------------------
        matching_unificado = {
            **electrical_result,
            **mechanical_result,
            **operational_result,
            **application_result,
        }
        logger.info(
            "Requisitos unificados:\n%s",
             json.dumps(requisitos_unificados, ensure_ascii=False, indent=2)
        )

        logger.info(
            "Matching unificado:\n%s",
            json.dumps(matching_unificado, ensure_ascii=False, indent=2)
        ) 
    

        # -------------------------------------------------
        # Comparing results
        # -------------------------------------------------
        result_comparison = compare_requirements_with_motor(
            requisitos_unificados,
            matching_unificado,
            prompt_comparison,
        )
        logger.info(
            "Resultado da comparação:\n%s",
            json.dumps(result_comparison, ensure_ascii=False, indent=2)
        )
    
        # -------------------------------------------------
        # Build motor result
        # -------------------------------------------------

        result_motor = build_motor_analysis_result(
            produto,
            result_comparison,
        )
        logger.info(
            "Resultado da análise do motor:\n%s",
            json.dumps(result_motor, ensure_ascii=False, indent=2)
        )

        # -------------------------------------------------
        # Final structured result
        # -------------------------------------------------
        resultado_final["analise_catalogo"]["resultados"].append(result_motor)

        time.sleep(5) # To avoid overloading the LLM API


    logger.info("Análise de catálogo finalizada com sucesso")
    logger.info(
            "RESULTADO DA ANÁLISE DO MOTOR FINAL:\n%s",
            json.dumps(resultado_final, ensure_ascii=False, indent=2)
        )

    return resultado_final
 
