"""
SnapText-CLI - Lightweight Terminal Screenshot OCR Text Extraction Engine
轻量级终端截图OCR文本提取引擎

A zero-dependency-core CLI tool for extracting text from screenshots,
supporting multiple OCR backends with intelligent code detection.
"""

__version__ = "1.0.0"
__author__ = "SnapText Team"
__license__ = "MIT"

from snaptext.core import SnapTextEngine
from snaptext.ocr import get_available_engines, OCRResult

__all__ = [
    "SnapTextEngine",
    "get_available_engines",
    "OCRResult",
    "__version__",
]
