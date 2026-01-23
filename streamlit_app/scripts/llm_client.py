# scripts/llm_client.py
# Minimal LLM client for sending extracted PDF content to an LLM
# API_URL and API_KEY are provided via docker-compose environment variables

import os
import json
import logging
import requests
from typing import Optional, Union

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

# -------------------------------------------------
# Core LLM call
# -------------------------------------------------
def call_llm(
    extracted_content: Union[str, dict],
    model: str = "mistral-small-2506"
) -> Optional[str]:
    """
    Send extracted PDF content to the LLM.

    extracted_content:
        - string (markdown / text)
        - or dict (JSON extracted from OpenDataLoader)
    """

    if not API_URL or not API_KEY:
        logger.warning("API_URL or API_KEY not configured")
        return None

    # Normalize content to string
    if isinstance(extracted_content, dict):
        content_str = json.dumps(extracted_content, ensure_ascii=False, indent=2)
    else:
        content_str = str(extracted_content)

    logger.info("Chamando LLM | tamanho_payload=%d chars", len(content_str))

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }

    # -------------------------------------------------
    # MOCK SYSTEM PROMPT (to be refined later)
    # -------------------------------------------------
    system_prompt = (
        "You are an assistant that analyzes technical specification documents. "
        "The user will provide extracted content from a PDF. "
        "Later, you will be asked to extract electrical, mechanical, operational, "
        "and application requirements, identify missing information, "
        "and estimate extraction confidence. "
        "For now, just analyze the content."
    )

    messages = [
        {
            "role": "system",
            "content": system_prompt
        },
        {
            "role": "user",
            "content": content_str
        }
    ]

    payload = {
        "model": model,
        "messages": messages
    }

    try:
        response = requests.post(
            API_URL,
            headers=headers,
            json=payload,
            timeout=60
        )

        logger.info(
            "Resposta LLM | status=%s",
            response.status_code
        )

        if response.status_code != 200:
            logger.error("Erro LLM: %s", response.text)
            return None

        data = response.json()

        # Standard chat completion structure
        if (
            isinstance(data, dict)
            and "choices" in data
            and len(data["choices"]) > 0
            and "message" in data["choices"][0]
        ):
            content = data["choices"][0]["message"].get("content")
            logger.info("Resposta LLM recebida | tamanho=%d chars", len(content or ""))
            return content

        logger.warning("Formato inesperado da resposta LLM")
        return response.text

    except Exception:
        logger.exception("Falha ao chamar o LLM")
        return None

