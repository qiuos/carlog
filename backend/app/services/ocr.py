import asyncio
import logging

logger = logging.getLogger(__name__)

_ocr_engine = None


def _get_ocr_engine():
    """Lazy-initialize PaddleOCR engine (singleton)."""
    global _ocr_engine
    if _ocr_engine is None:
        from paddleocr import PaddleOCR
        _ocr_engine = PaddleOCR(use_angle_cls=True, lang="ch", show_log=False)
    return _ocr_engine


async def extract_text(image_path: str) -> str:
    """
    Use PaddleOCR to extract text from an image file.
    Runs OCR in a thread pool to avoid blocking the async event loop.
    """
    try:
        engine = _get_ocr_engine()
        result = await asyncio.to_thread(engine.ocr, image_path, cls=True)

        texts = []
        if result and result[0]:
            for line in result[0]:
                if line and len(line) >= 2:
                    texts.append(line[1][0])

        return "\n".join(texts)
    except Exception as e:
        logger.error(f"OCR failed: {e}")
        return ""
