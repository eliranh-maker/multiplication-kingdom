"""
OCR Service for Tax Reports
Handles PDF and image OCR using Tesseract (with PyMuPDF for computerized PDFs)
"""

import os
import re
import fitz  # PyMuPDF
import pytesseract
from PIL import Image, ImageEnhance, ImageFilter
from typing import Dict, Optional
from pathlib import Path


class OCRService:
    """
    OCR service with dual path:
    - Computerized PDFs: direct text extraction via PyMuPDF (fast, accurate)
    - Scanned PDFs/Images: Tesseract OCR with preprocessing
    """

    # Minimum characters to consider a PDF as having embedded text
    MIN_TEXT_LENGTH = 50

    # Tesseract configuration for Hebrew + English
    TESSERACT_CONFIG = '--oem 3 --psm 6 -l heb+eng'

    # Hebrew character range for confidence calculation
    HEBREW_RANGE = re.compile(r'[\u0590-\u05FF]')

    # Known Hebrew financial keywords for confidence boost
    FINANCIAL_KEYWORDS = [
        'הכנסה', 'מס', 'שכר', 'דוח', 'שנתי', 'ניכוי', 'סה"כ', 'סהכ',
        'תשלום', 'ריבית', 'דיבידנד', 'שכירות', 'רווח', 'הפסד', 'ברוטו',
        'נטו', 'ביטוח', 'לאומי', 'פנסיה', 'קרן', 'השתלמות', 'עוסק',
        'חשבונית', 'מע"מ', 'זיכוי', 'פטור', 'חייב', 'תאריך', 'שם'
    ]

    # DPI for rendering scanned PDFs to images
    RENDER_DPI = 300

    def __init__(self, use_azure: bool = False):
        """
        Initialize OCR service.

        Args:
            use_azure: If True, use Azure Computer Vision (not implemented).
                       If False, use Tesseract.
        """
        self.use_azure = use_azure

        if use_azure:
            raise NotImplementedError(
                "Azure OCR not implemented. Use use_azure=False for Tesseract."
            )

        # Verify Tesseract is installed
        try:
            pytesseract.get_tesseract_version()
        except pytesseract.TesseractNotFoundError:
            # Try common Windows installation paths
            common_paths = [
                r'C:\Program Files\Tesseract-OCR\tesseract.exe',
                r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
            ]
            for path in common_paths:
                if os.path.exists(path):
                    pytesseract.pytesseract.tesseract_cmd = path
                    break
            else:
                raise RuntimeError(
                    "Tesseract not found. Install from: "
                    "https://github.com/UB-Mannheim/tesseract/wiki"
                )

    def process_pdf(self, file_path: str) -> Dict:
        """
        Process a PDF file - auto-detects computerized vs scanned.

        Args:
            file_path: Path to PDF file

        Returns:
            {success: bool, text: str, confidence: float, error: str (optional)}
        """
        if not os.path.exists(file_path):
            return {'success': False, 'text': '', 'confidence': 0.0,
                    'error': f'File not found: {file_path}'}

        try:
            # Try direct text extraction first (computerized PDF)
            text = self._extract_text_from_pdf(file_path)

            if text and len(text.strip()) >= self.MIN_TEXT_LENGTH:
                confidence = self._calculate_confidence(text)
                return {
                    'success': True,
                    'text': text,
                    'confidence': confidence,
                    'method': 'direct_extraction'
                }

            # Fall back to OCR (scanned PDF)
            text = self._ocr_pdf_as_images(file_path)

            if not text or len(text.strip()) < 10:
                return {
                    'success': False,
                    'text': text or '',
                    'confidence': 0.0,
                    'error': 'OCR produced no readable text'
                }

            confidence = self._calculate_confidence(text)
            return {
                'success': True,
                'text': text,
                'confidence': confidence,
                'method': 'tesseract_ocr'
            }

        except Exception as e:
            return {'success': False, 'text': '', 'confidence': 0.0,
                    'error': str(e)}

    def process_image(self, file_path: str) -> Dict:
        """
        Process an image file (JPG, PNG) with Tesseract OCR.

        Args:
            file_path: Path to image file

        Returns:
            {success: bool, text: str, confidence: float, error: str (optional)}
        """
        if not os.path.exists(file_path):
            return {'success': False, 'text': '', 'confidence': 0.0,
                    'error': f'File not found: {file_path}'}

        try:
            image = Image.open(file_path)
            processed = self._preprocess_image(image)
            text = pytesseract.image_to_string(processed, config=self.TESSERACT_CONFIG)

            if not text or len(text.strip()) < 10:
                return {
                    'success': False,
                    'text': text or '',
                    'confidence': 0.0,
                    'error': 'OCR produced no readable text'
                }

            confidence = self._calculate_confidence(text)
            return {
                'success': True,
                'text': text,
                'confidence': confidence,
                'method': 'tesseract_ocr'
            }

        except Exception as e:
            return {'success': False, 'text': '', 'confidence': 0.0,
                    'error': str(e)}

    def _extract_text_from_pdf(self, file_path: str) -> Optional[str]:
        """
        Extract embedded text from a computerized PDF using PyMuPDF.

        Returns:
            Extracted text or None if PDF has no embedded text.
        """
        try:
            doc = fitz.open(file_path)
            all_text = []

            for page in doc:
                text = page.get_text("text")
                if text:
                    all_text.append(text)

            doc.close()

            combined = '\n'.join(all_text).strip()
            return combined if combined else None

        except Exception:
            return None

    def _ocr_pdf_as_images(self, file_path: str) -> str:
        """
        Render PDF pages to images and run Tesseract OCR on each.

        Returns:
            Combined OCR text from all pages.
        """
        doc = fitz.open(file_path)
        all_text = []

        for page_num in range(len(doc)):
            page = doc[page_num]

            # Render page to image at high DPI
            zoom = self.RENDER_DPI / 72  # 72 is default PDF DPI
            matrix = fitz.Matrix(zoom, zoom)
            pix = page.get_pixmap(matrix=matrix)

            # Convert to PIL Image
            image = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)

            # Preprocess for better OCR
            processed = self._preprocess_image(image)

            # Run OCR
            text = pytesseract.image_to_string(processed, config=self.TESSERACT_CONFIG)
            if text and text.strip():
                all_text.append(text)

        doc.close()
        return '\n\n'.join(all_text)

    def _preprocess_image(self, image: Image.Image) -> Image.Image:
        """
        Preprocess image for better Hebrew OCR results.

        Pipeline:
        1. Convert to grayscale
        2. Upscale if too small
        3. Increase contrast
        4. Sharpen
        5. Binarize (adaptive threshold via point transform)
        """
        # Convert to grayscale
        if image.mode != 'L':
            image = image.convert('L')

        # Upscale small images (target ~300 DPI equivalent)
        width, height = image.size
        if width < 1500:
            scale_factor = 1500 / width
            new_size = (int(width * scale_factor), int(height * scale_factor))
            image = image.resize(new_size, Image.LANCZOS)

        # Increase contrast
        enhancer = ImageEnhance.Contrast(image)
        image = enhancer.enhance(1.5)

        # Sharpen
        image = image.filter(ImageFilter.SHARPEN)

        # Binarize: convert to black and white using threshold
        threshold = 140
        image = image.point(lambda x: 255 if x > threshold else 0, '1')

        return image

    def _calculate_confidence(self, text: str) -> float:
        """
        Estimate OCR confidence based on text quality heuristics.

        Factors:
        - Hebrew character ratio
        - Average word length
        - Presence of financial keywords

        Returns:
            Confidence score between 0.0 and 1.0
        """
        if not text or len(text.strip()) == 0:
            return 0.0

        text = text.strip()

        # Factor 1: Hebrew character ratio (0-0.4)
        hebrew_chars = len(self.HEBREW_RANGE.findall(text))
        alpha_chars = sum(1 for c in text if c.isalpha())
        hebrew_ratio = hebrew_chars / max(alpha_chars, 1)
        hebrew_score = min(hebrew_ratio * 0.5, 0.4)

        # Factor 2: Average word length (0-0.3)
        words = text.split()
        if words:
            avg_word_len = sum(len(w) for w in words) / len(words)
            # Good Hebrew words are typically 2-8 chars
            if 2.0 <= avg_word_len <= 8.0:
                word_score = 0.3
            elif 1.5 <= avg_word_len <= 10.0:
                word_score = 0.15
            else:
                word_score = 0.05
        else:
            word_score = 0.0

        # Factor 3: Financial keywords found (0-0.3)
        text_lower = text.lower()
        keywords_found = sum(1 for kw in self.FINANCIAL_KEYWORDS if kw in text_lower)
        keyword_score = min(keywords_found / 10, 1.0) * 0.3

        confidence = hebrew_score + word_score + keyword_score
        return round(min(confidence, 1.0), 2)


if __name__ == "__main__":
    import sys

    service = OCRService(use_azure=False)

    if len(sys.argv) > 1:
        file_path = sys.argv[1]
    else:
        print("Usage: python ocr_service.py <path_to_pdf_or_image>")
        print("Testing with sample...")
        file_path = None

    if file_path:
        ext = Path(file_path).suffix.lower()
        if ext == '.pdf':
            result = service.process_pdf(file_path)
        elif ext in ('.jpg', '.jpeg', '.png'):
            result = service.process_image(file_path)
        else:
            print(f"Unsupported file type: {ext}")
            sys.exit(1)

        print(f"Success: {result['success']}")
        print(f"Confidence: {result.get('confidence', 0):.2f}")
        print(f"Method: {result.get('method', 'N/A')}")
        print(f"Text length: {len(result.get('text', ''))}")
        print(f"\nFirst 500 chars:\n{result.get('text', '')[:500]}")
