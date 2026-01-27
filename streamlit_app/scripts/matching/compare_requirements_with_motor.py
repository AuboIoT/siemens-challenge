# scripts/matching/compare_requirements_with_motor.py

from typing import Dict, Any
import json
import logging

from scripts.matching.call_llm_compare import call_llm_compare
from scripts.utils.json_utils import normalize_llm_json

logger = logging.getLogger(__name__)

def compare_requirements_with_motor(
    requisitos_unificados: Dict[str, Any],
    matching_unificado: Dict[str, Any],
    prompt_text: str,
) -> Dict[str, Any]:
    """
    Compares unified requirements with unified motor features using an LLM.

    Returns ONLY the comparison JSON with the structure:
    {
      "atendidos": [...],
      "parcialmente_atendidos": [...],
      "nao_atendidos": [...],
      "superiores": [...]
    }
    """

    logger.info("Executando comparação LLM entre requisitos e motor")

    resultado = call_llm_compare(
        requisitos_unificados=requisitos_unificados,
        motor_mapeado_unificado=matching_unificado,
        prompt_text=prompt_text,
    )

    resultado = normalize_llm_json(resultado)

    logger.info(
        "Resultado da comparação:\n%s",
        json.dumps(resultado, ensure_ascii=False, indent=2)
    )

    return resultado

