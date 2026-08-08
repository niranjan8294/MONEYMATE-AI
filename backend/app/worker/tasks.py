from app.worker.celery_app import celery_app
import time

@celery_app.task
def process_document_ocr(file_path: str, user_id: int):
    """
    Placeholder for Document OCR Agent logic.
    In a real implementation, this would trigger the LangChain/LlamaIndex pipeline
    to extract data from a receipt or statement.
    """
    # Simulate processing time
    time.sleep(2)
    return {"status": "success", "extracted_data": {}, "user_id": user_id}
