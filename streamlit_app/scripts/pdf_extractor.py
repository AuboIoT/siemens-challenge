# scripts/pdf_extractor.py

import logging
import tempfile
import os
from pathlib import Path
import json
import re
import opendataloader_pdf
from scripts.extractors.call_llm_extract import call_llm_extract
from scripts.utils.pdf_json_filter import filter_extracted_pdf_json
from scripts.utils.prompt_loader import load_prompt
from scripts.utils.calculate_missing_information import calculate_missing_information
from scripts.utils.aggregate_extraction import aggregate_extraction

# Base directory: scripts/
BASE_DIR = Path(__file__).resolve().parent

PROMPTS_DIR = BASE_DIR / "prompts"
ELECTRICAL_PROMPT_PATH = PROMPTS_DIR / "electrical_requirements_pt.txt"
MECHANICAL_PROMPT_PATH = PROMPTS_DIR / "mechanical_requirements_pt.txt"
OPERATIONAL_PROMPT_PATH = PROMPTS_DIR / "operational_requirements_pt.txt"
APPLICATION_PROMPT_PATH = PROMPTS_DIR / "application_requirements_pt.txt"

# -------------------------------------------------
# Logger configuration (stdout → Docker logs)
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
# PDF processing entry point
# -------------------------------------------------
def process_pdf(pdf_file):
    """
    pdf_file: Streamlit UploadedFile object
    """
    logger.info("Iniciando processamento do PDF")
    
    # Variable to store the aggregate requirements and missing information as JSON.
    aggregate_requirements = None

    if pdf_file is None:
        logger.warning("Nenhum arquivo PDF recebido")
        return

    logger.info(
        "Arquivo recebido | nome=%s | tamanho=%d bytes | tipo=%s",
        pdf_file.name,
        pdf_file.size,
        pdf_file.type,
    )

    # -------------------------------------------------
    # Save uploaded PDF to a temp file
    # -------------------------------------------------
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_dir = Path(tmp_dir)

        pdf_path = tmp_dir / pdf_file.name
        output_dir = tmp_dir / "output"

        with open(pdf_path, "wb") as f:
            f.write(pdf_file.read())

        logger.info("PDF salvo temporariamente em %s", pdf_path)

        # -------------------------------------------------
        # OpenDataLoader PDF → Markdown + JSON
        # -------------------------------------------------
        try:
            logger.info("Iniciando extração com OpenDataLoader PDF")

            opendataloader_pdf.convert(
                input_path=str(pdf_path),
                output_dir=str(output_dir),
                format="markdown,json",
            )

            logger.info("Extração concluída com sucesso")
            logger.info("Arquivos gerados em %s", output_dir)

        except Exception:
            logger.exception("Erro durante a conversão do PDF")
            return

        # -------------------------------------------------
        # Log extracted JSON content (for container logs)
        # -------------------------------------------------
        json_files = list(output_dir.glob("*.json"))

        if not json_files:
            logger.warning("Nenhum arquivo JSON foi gerado")
            return

        for json_file in json_files:
            logger.info("Processando arquivo JSON extraído: %s", json_file.name)

            try:
                with open(json_file, "r", encoding="utf-8") as f:
                    data = json.load(f)

                logger.info(
                    "JSON carregado | chaves=%s",
                    list(data.keys()) if isinstance(data, dict) else "lista"
                )
                
                # -------------------------------------------------
                # Filter extracted JSON before sending to the LLM
                # -------------------------------------------------
                filtered_data = filter_extracted_pdf_json(data)

                logger.info(
                    "JSON filtrado | tamanho original=%d | tamanho filtrado=%d",
                    len(json.dumps(data, ensure_ascii=False)),
                    len(json.dumps(filtered_data, ensure_ascii=False)),
                    )

                # Preview filtered content
                preview = json.dumps(filtered_data, ensure_ascii=False)
                logger.info("Preview do conteúdo filtrado:\n%s", preview)
                
                logger.info("=========EXTRAÇÃO DE REQUISITOS ELÉTRICOS=============")
                logger.info("Carregando prompt de requisitos elétricos: %s", ELECTRICAL_PROMPT_PATH)

                electrical_prompt_file = load_prompt(ELECTRICAL_PROMPT_PATH)
                
                logger.info("Chamando a LLM com o prompt para extrair os requisitos eletricos")
                
                raw_llm_response_electrical = call_llm_extract(filtered_data, electrical_prompt_file)

                # Defensive JSON normalization (LLM output hardening)
                electrical_requirements = None

                if raw_llm_response_electrical:
                    try:
                        if isinstance(raw_llm_response_electrical, str):
                            cleaned = raw_llm_response_electrical.strip()

                            # Remove ```json or ``` wrappers if present
                            cleaned = re.sub(
                                r"^```(?:json)?|```$",
                                "",
                                cleaned,
                                flags=re.IGNORECASE | re.MULTILINE,
                            ).strip()

                            electrical_requirements = json.loads(cleaned)

                        elif (isinstance(raw_llm_response_electrical, dict) and "raw_output" in raw_llm_response_electrical):
                            cleaned = raw_llm_response_electrical["raw_output"].strip()

                            cleaned = re.sub(
                                r"^```(?:json)?|```$",
                                "",
                                cleaned,
                                flags=re.IGNORECASE | re.MULTILINE,
                            ).strip()

                            electrical_requirements = json.loads(cleaned)

                        else:
                            raise ValueError("Formato inesperado da resposta da LLM")

                    except Exception:
                        logger.exception(
                            "Falha ao normalizar o JSON retornado pela LLM"
                        )


                if electrical_requirements:
                    logger.info(
                        "Requisitos elétricos extraídos com sucesso:\n%s",
                        json.dumps(electrical_requirements, ensure_ascii=False, indent=2)
                    )
                else:
                    logger.warning("Falha ao extrair requisitos elétricos")

                
                logger.info("=========EXTRAÇÃO DE REQUISITOS MECÂNICOS=============")
                logger.info("Carregando prompt de requisitos mecânicos: %s", MECHANICAL_PROMPT_PATH)

                mechanical_prompt_file = load_prompt(MECHANICAL_PROMPT_PATH)

                logger.info("Chamando a LLM com o prompt para extrair os requisitos mecânicos")

                raw_llm_response_mechanical = call_llm_extract(filtered_data, mechanical_prompt_file)

                # Defensive JSON normalization (LLM output hardening)
                mechanical_requirements = None

                if raw_llm_response_mechanical:
                    try:
                        if isinstance(raw_llm_response_mechanical, str):
                            cleaned = raw_llm_response_mechanical.strip()

                            # Remove ```json or ``` wrappers if present
                            cleaned = re.sub(
                                r"^```(?:json)?|```$",
                                "",
                                cleaned,
                                flags=re.IGNORECASE | re.MULTILINE,
                            ).strip()

                            mechanical_requirements = json.loads(cleaned)

                        elif (isinstance(raw_llm_response_mechanical, dict) and "raw_output" in raw_llm_response_mechanical):
                            cleaned = raw_llm_response_mechanical["raw_output"].strip()

                            cleaned = re.sub(
                                r"^```(?:json)?|```$",
                                "",
                                cleaned,
                                flags=re.IGNORECASE | re.MULTILINE,
                            ).strip()

                            mechanical_requirements = json.loads(cleaned)

                        else:
                            raise ValueError("Formato inesperado da resposta da LLM")

                    except Exception:
                        logger.exception(
                            "Falha ao normalizar o JSON retornado pela LLM"
                        )


                if mechanical_requirements:
                    logger.info(
                        "Requisitos mecânicos extraídos com sucesso:\n%s",
                        json.dumps(mechanical_requirements, ensure_ascii=False, indent=2)
                    )
                else:
                    logger.warning("Falha ao extrair requisitos mecânicos")

                
                logger.info("=========EXTRAÇÃO DE REQUISITOS OPERACIONAIS=============")
                logger.info("Carregando prompt de requisitos operacionais: %s", OPERATIONAL_PROMPT_PATH)

                operational_prompt_file = load_prompt(OPERATIONAL_PROMPT_PATH)

                logger.info("Chamando a LLM com o prompt para extrair os requisitos operacionais")

                raw_llm_response_operational = call_llm_extract(filtered_data, operational_prompt_file)

                # Defensive JSON normalization (LLM output hardening)
                operational_requirements = None

                if raw_llm_response_operational:
                    try:
                        if isinstance(raw_llm_response_operational, str):
                            cleaned = raw_llm_response_operational.strip()

                            # Remove ```json or ``` wrappers if present
                            cleaned = re.sub(
                                r"^```(?:json)?|```$",
                                "",
                                cleaned,
                                flags=re.IGNORECASE | re.MULTILINE,
                            ).strip()

                            operational_requirements = json.loads(cleaned)

                        elif (isinstance(raw_llm_response_operational, dict) and "raw_output" in raw_llm_response_operational):
                            cleaned = raw_llm_response_operational["raw_output"].strip()

                            cleaned = re.sub(
                                r"^```(?:json)?|```$",
                                "",
                                cleaned,
                                flags=re.IGNORECASE | re.MULTILINE,
                            ).strip()

                            operational_requirements = json.loads(cleaned)

                        else:
                            raise ValueError("Formato inesperado da resposta da LLM")

                    except Exception:
                        logger.exception(
                            "Falha ao normalizar o JSON retornado pela LLM"
                        )


                if operational_requirements:
                    logger.info(
                        "Requisitos operacionais extraídos com sucesso:\n%s",
                        json.dumps(operational_requirements, ensure_ascii=False, indent=2)
                    )
                else:
                    logger.warning("Falha ao extrair requisitos operacionais")

                
                logger.info("=========EXTRAÇÃO DE REQUISITOS DA APLICAÇÃO=============")
                logger.info("Carregando prompt de requisitos da aplicação: %s", APPLICATION_PROMPT_PATH)

                application_prompt_file = load_prompt(APPLICATION_PROMPT_PATH)

                logger.info("Chamando a LLM com o prompt para extrair os requisitos da aplicação")

                raw_llm_response_application = call_llm_extract(filtered_data, application_prompt_file)

                # Defensive JSON normalization (LLM output hardening)
                application_requirements = None

                if raw_llm_response_application:
                    try:
                        if isinstance(raw_llm_response_application, str):
                            cleaned = raw_llm_response_application.strip()

                            # Remove ```json or ``` wrappers if present
                            cleaned = re.sub(
                                r"^```(?:json)?|```$",
                                "",
                                cleaned,
                                flags=re.IGNORECASE | re.MULTILINE,
                            ).strip()

                            application_requirements = json.loads(cleaned)

                        elif (isinstance(raw_llm_response_application, dict) and "raw_output" in raw_llm_response_application):
                            cleaned = raw_llm_response_application["raw_output"].strip()

                            cleaned = re.sub(
                                r"^```(?:json)?|```$",
                                "",
                                cleaned,
                                flags=re.IGNORECASE | re.MULTILINE,
                            ).strip()

                            application_requirements = json.loads(cleaned)

                        else:
                            raise ValueError("Formato inesperado da resposta da LLM")

                    except Exception:
                        logger.exception(
                            "Falha ao normalizar o JSON retornado pela LLM"
                        )


                if application_requirements:
                    logger.info(
                        "Requisitos da aplicação extraídos com sucesso:\n%s",
                        json.dumps(application_requirements, ensure_ascii=False, indent=2)
                    )
                else:
                    logger.warning("Falha ao extrair requisitos da aplicação")

                # Call function to calculate the missing information
                missing_information = calculate_missing_information(electrical_requirements, mechanical_requirements, operational_requirements, application_requirements)

                logger.info("=================MISSING INFORMATION==================")
                logger.info("Missing information:\n%s", 
                            json.dumps(missing_information, ensure_ascii=False, indent=2)
                           )
                

                logger.info("=================AGGREGATION OF REQUIREMENTS EXTRACTION==================")
                aggregate_requirements = aggregate_extraction(pdf_file.name, electrical_requirements, mechanical_requirements, operational_requirements, application_requirements, missing_information)
                logger.info("Aggregated requirements in JSON:\n%s",
                            json.dumps(aggregate_requirements, ensure_ascii=False, indent=2)
                )
                


            except Exception:
                logger.exception(
                    "Erro ao ler o JSON extraído (%s)", json_file.name
                )

    logger.info("Processamento do PDF finalizado")

    return aggregate_requirements


