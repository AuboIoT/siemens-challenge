import re
import json
import logging

logger = logging.getLogger(__name__)

def normalize_llm_json(raw_response):
    """
    Standardizes LLM output into a Python dictionary.
    Handles raw strings, dictionaries with 'raw_output' (for Mistral) keys, 
    and markdown code block wrappers.
    """
    if not raw_response:
        return None

    try:
        # 1. Extract the actual content to process
        content = ""
        if isinstance(raw_response, str):
            content = raw_response
        elif isinstance(raw_response, dict):
            # Handle cases where the LLM wrapper returns a dict containing the text
            content = raw_response.get("raw_output", "")
            # If no 'raw_output', but it's already a dict, it might be already parsed
            if not content and raw_response:
                return raw_response
        else:
            logger.error(f"Unexpected LLM response type: {type(raw_response)}")
            return None

        # 2. Clean the string
        cleaned = content.strip()

        # Remove markdown wrappers (e.g., ```json ... ```)
        # Supports case-insensitive 'json' and multiline blocks
        cleaned = re.sub(
            r"^```(?:json)?|```$", 
            "", 
            cleaned, 
            flags=re.IGNORECASE | re.MULTILINE
        ).strip()

        # 3. Parse and return
        return json.loads(cleaned)

    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse JSON from LLM: {e}. Content: {cleaned[:100]}...")
        return None
    except Exception as e:
        logger.exception("An unexpected error occurred during JSON normalization")
        return None

