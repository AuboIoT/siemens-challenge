# utils/calculate_missing_information.py

import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)


def calculate_missing_information(
    electrical: Dict[str, Any],
    mechanical: Dict[str, Any],
    operational: Dict[str, Any],
    application: Dict[str, Any],
) -> Dict[str, List[str]]:
    """
    Identifies missing information across requirement JSONs.

    Missing information is defined strictly as keys whose value is None.

    Returns:
        {
            "informacoes_faltantes": [<list of field names>]
        }
    """

    logger.info("Calculating missing information from requirements")

    missing_fields: List[str] = []

    def find_null_fields(data: Dict[str, Any], section_name: str):
        for key, value in data.items():
            if value is None:
                logger.debug(
                    "Missing field detected | section=%s | field=%s",
                    section_name,
                    key
                )
                missing_fields.append(key)

    find_null_fields(electrical, "electrical")
    find_null_fields(mechanical, "mechanical")
    find_null_fields(operational, "operational")
    find_null_fields(application, "application")

    return {
        "informacoes_faltantes": missing_fields
    }

