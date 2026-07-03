import re
import cv2
import numpy as np
from PIL import Image


class HandwritingOCR:
    def __init__(self):
        self._reader = None
        self._trocr_processor = None
        self._trocr_model = None

    def _get_easyocr(self):
        if self._reader is None:
            import easyocr
            self._reader = easyocr.Reader(['en'], gpu=True)
        return self._reader

    def _get_trocr(self):
        if self._trocr_model is None:
            from transformers import TrOCRProcessor, VisionEncoderDecoderModel
            self._trocr_processor = TrOCRProcessor.from_pretrained("microsoft/trocr-base-handwritten")
            self._trocr_model = VisionEncoderDecoderModel.from_pretrained("microsoft/trocr-base-handwritten")
        return self._trocr_processor, self._trocr_model

    def preprocess_image(self, image: np.ndarray) -> np.ndarray:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
        blurred = cv2.GaussianBlur(gray, (3, 3), 0)
        thresh = cv2.adaptiveThreshold(blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 11, 2)
        kernel = np.ones((2, 2), np.uint8)
        processed = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
        return processed

    def extract_text_easyocr(self, image: np.ndarray) -> str:
        reader = self._get_easyocr()
        results = reader.readtext(image, detail=1, paragraph=True, decoder='greedy')
        lines = []
        for bbox, text, conf in results:
            text = text.strip()
            if text and conf > 0.3:
                lines.append(text)
        return "\n".join(lines)

    def extract_text_trocr(self, image: np.ndarray) -> str:
        processor, model = self._get_trocr()
        pil_image = Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
        pixel_values = processor(images=pil_image, return_tensors="pt").pixel_values
        generated_ids = model.generate(pixel_values, max_length=512)
        text = processor.batch_decode(generated_ids, skip_special_tokens=True)[0]
        return text.strip()

    def extract_text(self, image: np.ndarray, method: str = "easyocr") -> str:
        processed = self.preprocess_image(image)
        try:
            if method == "trocr":
                text = self.extract_text_trocr(image)
            else:
                text = self.extract_text_easyocr(image)
        except Exception:
            text = self.extract_text_easyocr(image)
        return self.clean_text(text)

    def clean_text(self, text: str) -> str:
        text = re.sub(r'\s+', ' ', text).strip()
        replacements = {
            r'(\d)\s*([+\-*/=])\s*(\d)': r'\1 \2 \3',
            r'(\w)\s*=\s*(\w)': r'\1 = \2',
        }
        for pattern, repl in replacements.items():
            text = re.sub(pattern, repl, text)
        return text


def extract_text_from_image(image_path: str, method: str = "easyocr") -> str:
    ocr = HandwritingOCR()
    img = cv2.imread(image_path)
    if img is None:
        raise ValueError(f"Could not read image: {image_path}")
    return ocr.extract_text(img, method)
