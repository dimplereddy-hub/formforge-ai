"""OCR service using PaddleOCR for text extraction"""
import logging
import os
from typing import Optional, Dict, Any, List
from pathlib import Path

try:
    from paddleocr import PaddleOCR
except ImportError:
    raise ImportError("PaddleOCR not installed. Install with: pip install paddleocr")

from app.config import OCR_LANGUAGES, OCR_USE_ANGLE_CLS
from app.utils import allowed_file


logger = logging.getLogger(__name__)


class OCRService:
    """Handles Optical Character Recognition using PaddleOCR"""
    
    def __init__(
        self,
        languages: Optional[List[str]] = None,
        use_angle_cls: bool = True,
        use_gpu: bool = False
    ):
        """
        Initialize PaddleOCR service
        
        Args:
            languages: List of languages for OCR. Default from config.
            use_angle_cls: Whether to use angle classification
            use_gpu: Whether to use GPU (set to False for CPU-only)
        """
        if languages is None:
            languages = OCR_LANGUAGES
        
        try:
            self.ocr = PaddleOCR(
                use_angle_cls=use_angle_cls,
                lang=languages,
                use_gpu=use_gpu
            )
            logger.info(f"PaddleOCR initialized with languages: {languages}")
        except Exception as e:
            logger.error(f"Failed to initialize PaddleOCR: {e}")
            raise
    
    def extract_text(self, image_path: str) -> str:
        """
        Extract text from an image file
        
        Args:
            image_path: Path to the image or PDF file
        
        Returns:
            Extracted text from the image
        
        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If file type not supported
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"File not found: {image_path}")
        
        filename = os.path.basename(image_path)
        if not allowed_file(filename):
            raise ValueError(f"File type not supported: {filename}")
        
        try:
            result = self.ocr.ocr(image_path, cls=True)
            
            if not result:
                logger.warning(f"No text detected in {image_path}")
                return ""
            
            # Extract text from OCR results
            extracted_text = self._extract_text_from_result(result)
            logger.info(f"Successfully extracted text from {filename}")
            
            return extracted_text
        
        except Exception as e:
            logger.error(f"Error during OCR extraction for {filename}: {e}")
            raise
    
    def extract_text_with_confidence(self, image_path: str) -> Dict[str, Any]:
        """
        Extract text and confidence scores from an image
        
        Args:
            image_path: Path to the image or PDF file
        
        Returns:
            Dictionary with detailed text and confidence information
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"File not found: {image_path}")
        
        filename = os.path.basename(image_path)
        if not allowed_file(filename):
            raise ValueError(f"File type not supported: {filename}")
        
        try:
            result = self.ocr.ocr(image_path, cls=True)
            
            if not result:
                logger.warning(f"No text detected in {image_path}")
                return {
                    "full_text": "",
                    "detailed_text": [],
                    "confidence_score": 0.0
                }
            
            text_data = self._extract_detailed_text(result)
            
            return {
                "full_text": " ".join([item["text"] for item in text_data]),
                "detailed_text": text_data,
                "confidence_score": sum([item["confidence"] for item in text_data]) / len(text_data) if text_data else 0.0
            }
        
        except Exception as e:
            logger.error(f"Error during detailed OCR extraction for {filename}: {e}")
            raise
    
    def extract_text_by_lines(self, image_path: str) -> List[Dict[str, Any]]:
        """
        Extract text organized by lines
        
        Args:
            image_path: Path to the image or PDF file
        
        Returns:
            List of dictionaries, each representing a line of text
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"File not found: {image_path}")
        
        filename = os.path.basename(image_path)
        if not allowed_file(filename):
            raise ValueError(f"File type not supported: {filename}")
        
        try:
            result = self.ocr.ocr(image_path, cls=True)
            
            if not result:
                logger.warning(f"No text detected in {image_path}")
                return []
            
            lines = []
            for line_idx, line in enumerate(result):
                line_text = " ".join([word_info[1] for word_info in line])
                line_confidence = sum([word_info[2] for word_info in line]) / len(line) if line else 0.0
                
                lines.append({
                    "line_number": line_idx + 1,
                    "text": line_text,
                    "confidence": line_confidence,
                    "word_count": len(line)
                })
            
            return lines
        
        except Exception as e:
            logger.error(f"Error during line-based OCR extraction for {filename}: {e}")
            raise
    
    @staticmethod
    def _extract_text_from_result(result: List[List]) -> str:
        """Extract plain text from OCR result"""
        extracted_text = ""
        for line in result:
            for word_info in line:
                text = word_info[1]
                extracted_text += text + " "
        return extracted_text.strip()
    
    @staticmethod
    def _extract_detailed_text(result: List[List]) -> List[Dict[str, Any]]:
        """Extract detailed text information from OCR result"""
        text_data = []
        for line in result:
            for word_info in line:
                text = word_info[1]
                confidence = word_info[2]
                text_data.append({
                    "text": text,
                    "confidence": confidence
                })
        return text_data


# Initialize global OCR service instance
ocr_service = OCRService(
    languages=OCR_LANGUAGES,
    use_angle_cls=OCR_USE_ANGLE_CLS,
    use_gpu=False  # CPU-only
)
