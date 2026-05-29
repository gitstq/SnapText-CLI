"""
OCR engine implementations for SnapText-CLI
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple


@dataclass
class OCRResult:
    """Result from OCR recognition"""
    text: str
    confidence: float
    language: str
    boxes: Optional[List[Dict[str, Any]]] = None
    raw_result: Optional[Any] = None


class BaseOCREngine(ABC):
    """Base class for OCR engines"""
    
    name: str = "base"
    
    def __init__(self, language: str = "auto"):
        self.language = language
    
    @abstractmethod
    def recognize(self, image: Any) -> OCRResult:
        """
        Perform OCR on an image.
        
        Args:
            image: PIL Image object
            
        Returns:
            OCRResult with recognized text
        """
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Check if the OCR engine is available"""
        pass
    
    def get_supported_languages(self) -> List[str]:
        """Get list of supported languages"""
        return ["en", "zh", "ja", "ko", "auto"]


class TesseractEngine(BaseOCREngine):
    """Tesseract OCR engine wrapper"""
    
    name = "tesseract"
    
    # Language code mapping
    LANG_MAP = {
        "en": "eng",
        "zh": "chi_sim+chi_tra",
        "ja": "jpn",
        "ko": "kor",
        "auto": "eng+chi_sim+chi_tra+jpn+kor",
    }
    
    def __init__(self, language: str = "auto"):
        super().__init__(language)
        self._tesseract = None
    
    def _get_tesseract(self):
        if self._tesseract is None:
            try:
                import pytesseract
                self._tesseract = pytesseract
            except ImportError:
                raise ImportError(
                    "pytesseract is not installed. "
                    "Install with: pip install pytesseract\n"
                    "Also ensure Tesseract is installed on your system."
                )
        return self._tesseract
    
    def is_available(self) -> bool:
        try:
            self._get_tesseract()
            return True
        except ImportError:
            return False
    
    def recognize(self, image: Any) -> OCRResult:
        tesseract = self._get_tesseract()
        
        # Get language code
        lang = self.LANG_MAP.get(self.language, "eng")
        
        # Configure for code recognition
        config = "--psm 6 --oem 3"
        
        # Perform OCR
        data = tesseract.image_to_data(image, lang, output_type=tesseract.Output.DICT)
        
        # Extract text
        text_parts = []
        confidences = []
        
        for i, word in enumerate(data["text"]):
            if word.strip():
                text_parts.append(word)
                conf = data["conf"][i]
                if conf > 0:
                    confidences.append(conf)
        
        text = " ".join(text_parts)
        
        # Calculate average confidence
        avg_conf = sum(confidences) / len(confidences) / 100 if confidences else 0.5
        
        # Build boxes for positioning
        boxes = []
        for i, word in enumerate(data["text"]):
            if word.strip():
                boxes.append({
                    "text": word,
                    "x": data["left"][i],
                    "y": data["top"][i],
                    "width": data["width"][i],
                    "height": data["height"][i],
                    "confidence": data["conf"][i] / 100,
                })
        
        return OCRResult(
            text=text,
            confidence=avg_conf,
            language=self.language,
            boxes=boxes,
            raw_result=data,
        )


class EasyOCREngine(BaseOCREngine):
    """EasyOCR engine wrapper"""
    
    name = "easyocr"
    
    LANG_MAP = {
        "en": ["en"],
        "zh": ["ch_sim", "ch_tra"],
        "ja": ["ja"],
        "ko": ["ko"],
        "auto": ["en", "ch_sim", "ch_tra", "ja", "ko"],
    }
    
    def __init__(self, language: str = "auto", gpu: bool = False):
        super().__init__(language)
        self.gpu = gpu
        self._reader = None
    
    def _get_reader(self):
        if self._reader is None:
            try:
                import easyocr
                langs = self.LANG_MAP.get(self.language, ["en"])
                self._reader = easyocr.Reader(langs, gpu=self.gpu)
            except ImportError:
                raise ImportError(
                    "easyocr is not installed. "
                    "Install with: pip install easyocr"
                )
        return self._reader
    
    def is_available(self) -> bool:
        try:
            import easyocr
            return True
        except ImportError:
            return False
    
    def recognize(self, image: Any) -> OCRResult:
        reader = self._get_reader()
        
        import numpy as np
        img_array = np.array(image)
        
        # Perform OCR
        results = reader.readtext(img_array)
        
        # Extract text and calculate confidence
        text_parts = []
        confidences = []
        boxes = []
        
        for detection in results:
            bbox, text, conf = detection
            if text.strip():
                text_parts.append(text)
                confidences.append(conf)
                
                # Calculate bounding box
                x_coords = [p[0] for p in bbox]
                y_coords = [p[1] for p in bbox]
                boxes.append({
                    "text": text,
                    "x": min(x_coords),
                    "y": min(y_coords),
                    "width": max(x_coords) - min(x_coords),
                    "height": max(y_coords) - min(y_coords),
                    "confidence": conf,
                })
        
        text = " ".join(text_parts)
        avg_conf = sum(confidences) / len(confidences) if confidences else 0.5
        
        return OCRResult(
            text=text,
            confidence=avg_conf,
            language=self.language,
            boxes=boxes,
            raw_result=results,
        )


class RapidOCREngine(BaseOCREngine):
    """RapidOCR engine wrapper (lightweight ONNX-based)"""
    
    name = "rapidocr"
    
    def __init__(self, language: str = "auto"):
        super().__init__(language)
        self._engine = None
    
    def _get_engine(self):
        if self._engine is None:
            try:
                from rapidocr_onnxruntime import RapidOCR
                self._engine = RapidOCR()
            except ImportError:
                raise ImportError(
                    "rapidocr-onnxruntime is not installed. "
                    "Install with: pip install rapidocr-onnxruntime"
                )
        return self._engine
    
    def is_available(self) -> bool:
        try:
            from rapidocr_onnxruntime import RapidOCR
            return True
        except ImportError:
            return False
    
    def recognize(self, image: Any) -> OCRResult:
        engine = self._get_engine()
        
        import numpy as np
        img_array = np.array(image)
        
        # Perform OCR
        result, elapse = engine(img_array)
        
        if result is None:
            return OCRResult(
                text="",
                confidence=0.0,
                language=self.language,
            )
        
        # Extract text
        text_parts = []
        confidences = []
        boxes = []
        
        for item in result:
            bbox, text, conf = item
            if text.strip():
                text_parts.append(text)
                confidences.append(float(conf))
                
                # Calculate bounding box
                x_coords = [p[0] for p in bbox]
                y_coords = [p[1] for p in bbox]
                boxes.append({
                    "text": text,
                    "x": min(x_coords),
                    "y": min(y_coords),
                    "width": max(x_coords) - min(x_coords),
                    "height": max(y_coords) - min(y_coords),
                    "confidence": float(conf),
                })
        
        text = " ".join(text_parts)
        avg_conf = sum(confidences) / len(confidences) if confidences else 0.5
        
        return OCRResult(
            text=text,
            confidence=avg_conf,
            language=self.language,
            boxes=boxes,
            raw_result=result,
        )


class MockOCREngine(BaseOCREngine):
    """Mock OCR engine for testing without dependencies"""
    
    name = "mock"
    
    def is_available(self) -> bool:
        return True
    
    def recognize(self, image: Any) -> OCRResult:
        # Return mock data for testing
        return OCRResult(
            text="[Mock OCR Result] This is a simulated OCR output for testing purposes.",
            confidence=0.95,
            language="en",
            boxes=[],
        )


def get_available_engines() -> List[str]:
    """Get list of available OCR engines"""
    engines = ["mock"]  # Mock is always available
    
    # Check Tesseract
    try:
        import pytesseract
        engines.append("tesseract")
    except ImportError:
        pass
    
    # Check EasyOCR
    try:
        import easyocr
        engines.append("easyocr")
    except ImportError:
        pass
    
    # Check RapidOCR
    try:
        from rapidocr_onnxruntime import RapidOCR
        engines.append("rapidocr")
    except ImportError:
        pass
    
    return engines


def get_ocr_engine(engine: str = "auto", language: str = "auto") -> BaseOCREngine:
    """
    Get an OCR engine instance.
    
    Args:
        engine: Engine name ('tesseract', 'easyocr', 'rapidocr', 'auto')
        language: Language for OCR
        
    Returns:
        OCR engine instance
    """
    available = get_available_engines()
    
    if engine == "auto":
        # Prefer RapidOCR (lightweight), then Tesseract, then EasyOCR
        for preferred in ["rapidocr", "tesseract", "easyocr", "mock"]:
            if preferred in available:
                engine = preferred
                break
    
    if engine not in available:
        raise ValueError(
            f"OCR engine '{engine}' is not available. "
            f"Available engines: {available}"
        )
    
    # Create engine instance
    if engine == "tesseract":
        return TesseractEngine(language)
    elif engine == "easyocr":
        return EasyOCREngine(language)
    elif engine == "rapidocr":
        return RapidOCREngine(language)
    else:
        return MockOCREngine(language)
