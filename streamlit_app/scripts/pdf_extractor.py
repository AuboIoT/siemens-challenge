# scripts/pdf_extractor.py

import logging
import tempfile
import os
from pathlib import Path
import json

import opendataloader_pdf
from scripts.llm_client import call_llm
from utils.pdf_json_filter import filter_extracted_pdf_json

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

                logger.info("Enviando conteúdo filtrado para o LLM")

                llm_response = call_llm(filtered_data)

                if llm_response:
                    logger.info("Resposta bruta do LLM:\n%s", llm_response)
                else:
                    logger.warning("Nenhuma resposta retornada pelo LLM")


            except Exception:
                logger.exception(
                    "Erro ao ler o JSON extraído (%s)", json_file.name
                )

    logger.info("Processamento do PDF finalizado")


