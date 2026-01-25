# utils/aggregate_extraction.py

from datetime import datetime, timezone
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)


def _remove_null_fields(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Removes keys with value None from a dictionary.
    """
    return {key: value for key, value in data.items() if value is not None}


def aggregate_extraction(
    documento_origem: str,
    requisitos_eletricos: Dict[str, Any],
    requisitos_mecanicos: Dict[str, Any],
    requisitos_operacionais: Dict[str, Any],
    requisitos_aplicacao: Dict[str, Any],
    informacoes_faltantes: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Builds the final extraction JSON, omitting null-valued fields and
    including extraction timestamp.
    """

    logger.info("Building final extraction JSON for document: %s", documento_origem)

    data_extracao = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    resultado = {
        "documento_origem": documento_origem,
        "data_extracao": data_extracao,
        "requisitos": {
            "eletricos": _remove_null_fields(requisitos_eletricos),
            "mecanicos": _remove_null_fields(requisitos_mecanicos),
            "operacionais": _remove_null_fields(requisitos_operacionais),
            "aplicacao": _remove_null_fields(requisitos_aplicacao),
        },
        "informacoes_faltantes": informacoes_faltantes.get(
            "informacoes_faltantes", []
        ),
    }

    return resultado
