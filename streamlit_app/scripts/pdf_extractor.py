# scripts/pdf_extractor.py

import logging

# -------------------------------------------------
# Logger configuration
# -------------------------------------------------
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

if not logger.handlers:
    handler = logging.StreamHandler()  # stdout → docker logs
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
        pdf_file.type
    )

    # Placeholder for future steps
    # - salvar PDF
    # - extrair texto/tabelas
    # - chamar LLM
    # - gerar JSON

    logger.info("PDF processed")
