# scripts/matchers/call_llm_compare.py
# LLM client for COMPARING unified requirements
# against unified motor features

import os
import json
import logging
import requests
from typing import Optional, Dict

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
# Environment configuration
# -------------------------------------------------
API_URL = os.getenv("API_URL")
API_KEY = os.getenv("API_KEY")

DEFAULT_MODEL = os.getenv("LLM_MODEL", "devstral-small-latest")

# -------------------------------------------------
# Core LLM call
# -------------------------------------------------
def call_llm_compare(
    requisitos_unificados: Dict,
    motor_mapeado_unificado: Dict,
    prompt_text: str,
    model: str = DEFAULT_MODEL,
) -> Optional[Dict]:
    """
    Call LLM to compare unified requirements against
    unified motor features and classify compliance.

    Returns ONLY the comparison JSON.
    """

    if not API_URL or not API_KEY:
        logger.error("API_URL ou API_KEY não configurados")
        return None

    if not prompt_text.strip():
        logger.error("Prompt está vazio")
        return None

    # -------------------------------------------------
    # Serialize user content with explicit semantics
    # -------------------------------------------------
    user_content = (
        "---REQUISITOS_UNIFICADOS---\n"
        f"{json.dumps(requisitos_unificados, ensure_ascii=False, indent=2)}\n\n"
        "---MOTOR_MAPEADO_UNIFICADO---\n"
        f"{json.dumps(motor_mapeado_unificado, ensure_ascii=False, indent=2)}"
    )

    logger.info(
        "Chamando LLM (COMPARE) | modelo=%s | prompt_chars=%d | json_chars=%d",
        model,
        len(prompt_text),
        len(user_content),
    )

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }

    messages = [
        {
            "role": "system",
            "content": prompt_text,
        },
        {
            "role": "user",
            "content": user_content,
        },
    ]

    payload = {
        "model": model,
        "messages": messages,
        "temperature": 0.1,
    }

    try:
        response = requests.post(
            API_URL,
            headers=headers,
            json=payload,
            timeout=90,
        )

        logger.info("Resposta LLM | status=%s", response.status_code)

        if response.status_code != 200:
            logger.error("Erro LLM: %s", response.text)
            return None

        data = response.json()

        if (
            isinstance(data, dict)
            and "choices" in data
            and data["choices"]
            and "message" in data["choices"][0]
        ):
            content = data["choices"][0]["message"].get("content", "")

            logger.info(
                "Resposta LLM recebida | tamanho=%d chars",
                len(content),
            )

            try:
                return json.loads(content)
            except json.JSONDecodeError:
                logger.warning("Resposta LLM não é JSON válido")
                return {"raw_output": content}

        logger.warning("Formato inesperado da resposta LLM")
        return {"raw_output": response.text}

    except Exception:
        logger.exception("Falha ao chamar o LLM (COMPARE)")
        return None

