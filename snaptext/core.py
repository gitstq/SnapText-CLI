"""
Core engine for SnapText-CLI
"""

import base64
import io
import re
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

from PIL import Image

from snaptext.ocr import BaseOCREngine, get_ocr_engine
from snaptext.utils.code_detector import CodeDetector
from snaptext.utils.text_processor import TextProcessor


class OutputFormat(Enum):
    """Output format options"""
    TEXT = "text"
    MARKDOWN = "markdown"
    JSON = "json"
    CODE = "code"


@dataclass
class ExtractionResult:
    """Result of text extraction"""
    text: str
    confidence: float
    language: str
    detected_code_language: Optional[str] = None
    code_blocks: List[Dict[str, str]] = field(default_factory=list)
    word_count: int = 0
    char_count: int = 0
    source_path: Optional[str] = None
    engine_used: str = "unknown"
    
    def to_markdown(self) -> str:
        """Convert result to markdown format"""
        lines = [f"# SnapText Extraction Result\n"]
        lines.append(f"**Language**: {self.language}")
        lines.append(f"**Confidence**: {self.confidence:.1%}")
        lines.append(f"**Engine**: {self.engine_used}")
        lines.append(f"**Words**: {self.word_count} | **Characters**: {self.char_count}")
        
        if self.detected_code_language:
            lines.append(f"**Detected Code**: {self.detected_code_language}")
        
        lines.append("\n---\n")
        
        if self.code_blocks:
            lines.append("## Extracted Code Blocks\n")
            for i, block in enumerate(self.code_blocks, 1):
                lang = block.get("language", "")
                code = block.get("code", "")
                lines.append(f"### Block {i} ({lang})\n")
                lines.append(f"```{lang}")
                lines.append(code)
                lines.append("```\n")
        else:
            lines.append("## Extracted Text\n")
            lines.append(f"```\n{self.text}\n```")
        
        return "\n".join(lines)
    
    def to_json(self) -> Dict[str, Any]:
        """Convert result to JSON-serializable dict"""
        return {
            "text": self.text,
            "confidence": self.confidence,
            "language": self.language,
            "detected_code_language": self.detected_code_language,
            "code_blocks": self.code_blocks,
            "word_count": self.word_count,
            "char_count": self.char_count,
            "source_path": self.source_path,
            "engine_used": self.engine_used,
        }


class SnapTextEngine:
    """
    Main engine for screenshot text extraction.
    
    Features:
    - Multiple OCR backend support (Tesseract, EasyOCR, RapidOCR)
    - Intelligent code detection and formatting
    - Batch processing
    - Clipboard integration
    - Zero-dependency core (OCR engines are optional)
    """
    
    # Common programming language patterns
    CODE_PATTERNS = {
        "python": [
            r"def\s+\w+\s*\(",
            r"import\s+\w+",
            r"from\s+\w+\s+import",
            r"class\s+\w+.*:",
            r"if\s+__name__\s*==\s*['\"]__main__['\"]",
        ],
        "javascript": [
            r"function\s+\w+\s*\(",
            r"const\s+\w+\s*=",
            r"let\s+\w+\s*=",
            r"async\s+function",
            r"=>\s*\{",
        ],
        "typescript": [
            r"interface\s+\w+",
            r"type\s+\w+\s*=",
            r":\s*(string|number|boolean|any)",
            r"<\w+>",
        ],
        "java": [
            r"public\s+class\s+\w+",
            r"private\s+\w+\s+\w+",
            r"System\.out\.println",
            r"import\s+java\.",
        ],
        "go": [
            r"func\s+\w+\s*\(",
            r"package\s+\w+",
            r"import\s*\(",
            r"fmt\.Print",
            r"go\s+func",
        ],
        "rust": [
            r"fn\s+\w+\s*\(",
            r"let\s+mut\s+\w+",
            r"impl\s+\w+",
            r"use\s+std::",
        ],
        "cpp": [
            r"#include\s*<",
            r"std::\w+",
            r"int\s+main\s*\(",
            r"cout\s*<<",
        ],
        "bash": [
            r"#!/bin/bash",
            r"echo\s+",
            r"if\s*\[\[",
            r"for\s+\w+\s+in",
        ],
        "sql": [
            r"SELECT\s+",
            r"FROM\s+\w+",
            r"WHERE\s+",
            r"JOIN\s+\w+",
        ],
    }
    
    def __init__(
        self,
        ocr_engine: str = "auto",
        language: str = "auto",
        detect_code: bool = True,
        preserve_formatting: bool = True,
    ):
        """
        Initialize SnapText engine.
        
        Args:
            ocr_engine: OCR engine to use ('tesseract', 'easyocr', 'rapidocr', 'auto')
            language: Language for OCR ('auto', 'en', 'zh', 'ja', etc.)
            detect_code: Whether to detect and format code blocks
            preserve_formatting: Whether to preserve text formatting
        """
        self.ocr_engine_name = ocr_engine
        self.language = language
        self.detect_code = detect_code
        self.preserve_formatting = preserve_formatting
        self._ocr_engine: Optional[BaseOCREngine] = None
        self._code_detector = CodeDetector()
        self._text_processor = TextProcessor()
    
    @property
    def ocr_engine(self) -> BaseOCREngine:
        """Lazy load OCR engine"""
        if self._ocr_engine is None:
            self._ocr_engine = get_ocr_engine(self.ocr_engine_name, self.language)
        return self._ocr_engine
    
    def extract_from_file(
        self,
        image_path: Union[str, Path],
        output_format: OutputFormat = OutputFormat.TEXT,
    ) -> ExtractionResult:
        """
        Extract text from an image file.
        
        Args:
            image_path: Path to the image file
            output_format: Desired output format
            
        Returns:
            ExtractionResult with extracted text and metadata
        """
        path = Path(image_path)
        if not path.exists():
            raise FileNotFoundError(f"Image file not found: {image_path}")
        
        # Load image
        image = Image.open(path)
        
        # Perform OCR
        ocr_result = self.ocr_engine.recognize(image)
        
        # Process result
        result = self._process_ocr_result(ocr_result, str(path))
        
        # Format output
        if output_format == OutputFormat.MARKDOWN:
            result.text = result.to_markdown()
        elif output_format == OutputFormat.JSON:
            import json
            result.text = json.dumps(result.to_json(), indent=2, ensure_ascii=False)
        
        return result
    
    def extract_from_bytes(
        self,
        image_bytes: bytes,
        output_format: OutputFormat = OutputFormat.TEXT,
    ) -> ExtractionResult:
        """
        Extract text from image bytes (useful for clipboard).
        
        Args:
            image_bytes: Raw image bytes
            output_format: Desired output format
            
        Returns:
            ExtractionResult with extracted text and metadata
        """
        image = Image.open(io.BytesIO(image_bytes))
        ocr_result = self.ocr_engine.recognize(image)
        return self._process_ocr_result(ocr_result)
    
    def extract_from_base64(
        self,
        base64_string: str,
        output_format: OutputFormat = OutputFormat.TEXT,
    ) -> ExtractionResult:
        """
        Extract text from base64-encoded image.
        
        Args:
            base64_string: Base64-encoded image string
            output_format: Desired output format
            
        Returns:
            ExtractionResult with extracted text and metadata
        """
        # Remove data URL prefix if present
        if "," in base64_string:
            base64_string = base64_string.split(",", 1)[1]
        
        image_bytes = base64.b64decode(base64_string)
        return self.extract_from_bytes(image_bytes, output_format)
    
    def extract_from_clipboard(self) -> ExtractionResult:
        """
        Extract text from image in clipboard.
        
        Returns:
            ExtractionResult with extracted text and metadata
        """
        try:
            import pyperclip
            
            # Try to get image from clipboard
            # Note: This requires platform-specific handling
            # For now, we'll use PIL's grab for screenshots
            from PIL import ImageGrab
            
            image = ImageGrab.grabclipboard()
            if image is None:
                raise ValueError("No image found in clipboard")
            
            if isinstance(image, list):
                # On some platforms, clipboard returns file paths
                for path in image:
                    if path.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif')):
                        return self.extract_from_file(path)
                raise ValueError("No valid image file in clipboard")
            
            ocr_result = self.ocr_engine.recognize(image)
            return self._process_ocr_result(ocr_result)
            
        except ImportError:
            raise ImportError("pyperclip is required for clipboard support. Install with: pip install pyperclip")
    
    def batch_extract(
        self,
        image_paths: List[Union[str, Path]],
        output_format: OutputFormat = OutputFormat.TEXT,
    ) -> List[ExtractionResult]:
        """
        Extract text from multiple images.
        
        Args:
            image_paths: List of image file paths
            output_format: Desired output format
            
        Returns:
            List of ExtractionResult objects
        """
        results = []
        for path in image_paths:
            try:
                result = self.extract_from_file(path, output_format)
                results.append(result)
            except Exception as e:
                # Create error result
                results.append(ExtractionResult(
                    text=f"Error: {str(e)}",
                    confidence=0.0,
                    language="unknown",
                    source_path=str(path),
                    engine_used="error",
                ))
        return results
    
    def _process_ocr_result(
        self,
        ocr_result: Any,
        source_path: Optional[str] = None,
    ) -> ExtractionResult:
        """Process OCR result and create ExtractionResult"""
        text = ocr_result.text
        confidence = ocr_result.confidence
        detected_lang = ocr_result.language
        
        # Process text
        if self.preserve_formatting:
            text = self._text_processor.preserve_formatting(text)
        
        # Detect code
        code_blocks = []
        detected_code_lang = None
        
        if self.detect_code:
            code_blocks = self._code_detector.detect_code_blocks(text)
            if code_blocks:
                detected_code_lang = code_blocks[0].get("language")
        
        # Count words and characters
        words = text.split()
        word_count = len(words)
        char_count = len(text)
        
        return ExtractionResult(
            text=text,
            confidence=confidence,
            language=detected_lang,
            detected_code_language=detected_code_lang,
            code_blocks=code_blocks,
            word_count=word_count,
            char_count=char_count,
            source_path=source_path,
            engine_used=self.ocr_engine.name,
        )
    
    def detect_code_language(self, text: str) -> Optional[str]:
        """
        Detect the programming language of code in text.
        
        Args:
            text: Text to analyze
            
        Returns:
            Detected language name or None
        """
        scores = {}
        
        for lang, patterns in self.CODE_PATTERNS.items():
            score = 0
            for pattern in patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                score += len(matches)
            if score > 0:
                scores[lang] = score
        
        if scores:
            return max(scores, key=scores.get)
        return None
    
    def get_available_engines(self) -> List[str]:
        """Get list of available OCR engines"""
        from snaptext.ocr import get_available_engines
        return get_available_engines()
