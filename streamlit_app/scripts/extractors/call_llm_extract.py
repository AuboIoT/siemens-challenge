# scripts/extractors/call_llm_extract.py
# LLM client for extracting structured requirements from filtered PDF JSON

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

DEFAULT_MODEL = os.getenv("LLM_MODEL_EXTRACT", "mistral-small-2506")

# -------------------------------------------------
# Core LLM call
# -------------------------------------------------
def call_llm_extract(
    filtered_json: Dict,
    prompt_text: str,
    model: str = DEFAULT_MODEL,
) -> Optional[Dict]:
    """
    Call LLM to extract requirements from filtered PDF JSON.

    Parameters
    ----------
    filtered_json : dict
        Filtered JSON extracted from the PDF.
    prompt_text : str
        Prompt loaded from a .txt file (system prompt).
    model : str
        LLM model name.

    Returns
    -------
    dict | None
        Parsed JSON response from the LLM, if possible.
    """

    if not API_URL or not API_KEY:
        logger.error("API_URL ou API_KEY não configurados")
        return None

    if not prompt_text.strip():
        logger.error("Prompt está vazio")
        return None

    # -------------------------------------------------
    # Serialize JSON content
    # -------------------------------------------------
    user_content = json.dumps(
        filtered_json,
        ensure_ascii=False,
        indent=2
    )

    logger.info(
        "Chamando LLM | modelo=%s | prompt_chars=%d | json_chars=%d",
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
            "content": prompt_text
        },
        {
            "role": "user",
            "content": user_content
        }
    ]

    payload = {
        "model": model,
        "messages": messages,
        "temperature": 0.1
    }

    try:
        response = requests.post(
            API_URL,
            headers=headers,
            json=payload,
            timeout=90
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
                len(content)
            )

            # -------------------------------------------------
            # Try to parse JSON response
            # -------------------------------------------------
            try:
                parsed = json.loads(content)
                return parsed
            except json.JSONDecodeError:
                logger.warning("Resposta LLM não é JSON válido")
                return {"raw_output": content}

        logger.warning("Formato inesperado da resposta LLM")
        return {"raw_output": response.text}

    except Exception:
        logger.exception("Falha ao chamar o LLM")
        return None
