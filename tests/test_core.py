"""
Tests for SnapText-CLI core functionality
"""

import pytest
from pathlib import Path
from PIL import Image
import io

from snaptext.core import SnapTextEngine, ExtractionResult, OutputFormat
from snaptext.ocr import MockOCREngine, get_available_engines
from snaptext.utils.code_detector import CodeDetector
from snaptext.utils.text_processor import TextProcessor


class TestCodeDetector:
    """Tests for code detection"""
    
    def setup_method(self):
        self.detector = CodeDetector()
    
    def test_detect_python(self):
        """Test Python code detection"""
        code = '''
def hello_world():
    print("Hello, World!")
    
if __name__ == "__main__":
    hello_world()
'''
        lang, conf = self.detector.detect_language(code)
        assert lang == "python"
        assert conf > 0.5
    
    def test_detect_javascript(self):
        """Test JavaScript code detection"""
        code = '''
function greet(name) {
    console.log("Hello, " + name);
}

const arrow = (x) => x * 2;
'''
        lang, conf = self.detector.detect_language(code)
        assert lang == "javascript"
        assert conf > 0.5
    
    def test_detect_go(self):
        """Test Go code detection"""
        code = '''
package main

import "fmt"

func main() {
    fmt.Println("Hello, World!")
}
'''
        lang, conf = self.detector.detect_language(code)
        assert lang == "go"
        assert conf > 0.5
    
    def test_detect_plain_text(self):
        """Test plain text detection"""
        text = "This is just plain text without any code."
        lang, conf = self.detector.detect_language(text)
        assert conf < 0.5


class TestTextProcessor:
    """Tests for text processing"""
    
    def setup_method(self):
        self.processor = TextProcessor()
    
    def test_clean_whitespace(self):
        """Test whitespace cleaning"""
        text = "Hello   World  \n\n\n  "
        result = self.processor.clean_whitespace(text)
        assert result == "Hello   World"
    
    def test_fix_ocr_errors(self):
        """Test OCR error fixing"""
        text = "Hello ' ' World"
        result = self.processor.fix_errors(text)
        assert "'" in result
    
    def test_count_words(self):
        """Test word counting"""
        text = "Hello World This Is A Test"
        count = self.processor.count_words(text)
        assert count == 6


class TestMockOCREngine:
    """Tests for mock OCR engine"""
    
    def setup_method(self):
        self.engine = MockOCREngine()
    
    def test_is_available(self):
        """Test availability check"""
        assert self.engine.is_available() is True
    
    def test_recognize(self):
        """Test recognition"""
        # Create a simple test image
        img = Image.new('RGB', (100, 50), color='white')
        result = self.engine.recognize(img)
        
        assert result.text != ""
        assert result.confidence > 0
        assert result.language == "en"


class TestSnapTextEngine:
    """Tests for main engine"""
    
    def setup_method(self):
        self.engine = SnapTextEngine(ocr_engine="mock")
    
    def test_get_available_engines(self):
        """Test getting available engines"""
        engines = self.engine.get_available_engines()
        assert "mock" in engines
    
    def test_extract_from_bytes(self):
        """Test extraction from bytes"""
        # Create a simple test image
        img = Image.new('RGB', (100, 50), color='white')
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        image_bytes = buffer.getvalue()
        
        result = self.engine.extract_from_bytes(image_bytes)
        
        assert isinstance(result, ExtractionResult)
        assert result.text != ""
        assert result.engine_used == "mock"
    
    def test_detect_code_language(self):
        """Test code language detection"""
        code = '''
def test():
    print("hello")
'''
        lang = self.engine.detect_code_language(code)
        assert lang == "python"


class TestExtractionResult:
    """Tests for ExtractionResult"""
    
    def test_to_markdown(self):
        """Test markdown conversion"""
        result = ExtractionResult(
            text="Hello World",
            confidence=0.95,
            language="en",
            word_count=2,
            char_count=11,
            engine_used="mock",
        )
        
        md = result.to_markdown()
        assert "# SnapText" in md
        assert "Hello World" in md
    
    def test_to_json(self):
        """Test JSON conversion"""
        result = ExtractionResult(
            text="Hello World",
            confidence=0.95,
            language="en",
            word_count=2,
            char_count=11,
            engine_used="mock",
        )
        
        json_dict = result.to_json()
        assert json_dict["text"] == "Hello World"
        assert json_dict["confidence"] == 0.95


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
