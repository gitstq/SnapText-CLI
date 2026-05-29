"""
Text processing utilities for SnapText-CLI
"""

import re
from typing import List, Optional, Tuple


class TextProcessor:
    """
    Text processing utilities for OCR results.
    
    Features:
    - Preserve formatting and indentation
    - Clean up OCR artifacts
    - Join fragmented lines
    - Fix common OCR errors
    """
    
    # Common OCR error corrections
    OCR_CORRECTIONS = [
        (r"[''](['\"])", r"\1"),  # Fix quote artifacts
        (r"(\w)[''](\w)", r"\1'\2"),  # Fix apostrophes
        (r"\s+([.,;:!?])", r"\1"),  # Fix spacing before punctuation
        (r"([.,;:!?])([A-Za-z])", r"\1 \2"),  # Add space after punctuation
        (r"\n{3,}", "\n\n"),  # Reduce multiple newlines
        (r"[ \t]+\n", "\n"),  # Remove trailing whitespace
    ]
    
    # Patterns that indicate line continuation
    CONTINUATION_PATTERNS = [
        r"^\s*[+\-*/&|\\]$",  # Operators at end of line
        r"^\s*[,;]$",  # Commas and semicolons
        r"^\s*\(.*[^)]$",  # Unclosed parentheses
        r"^\s*\[.*[^\]]$",  # Unclosed brackets
        r"^\s*\{.*[^\}]$",  # Unclosed braces
    ]
    
    def __init__(
        self,
        preserve_indentation: bool = True,
        fix_ocr_errors: bool = True,
        join_fragmented_lines: bool = True,
    ):
        """
        Initialize text processor.
        
        Args:
            preserve_indentation: Whether to preserve indentation
            fix_ocr_errors: Whether to fix common OCR errors
            join_fragmented_lines: Whether to join fragmented lines
        """
        self.preserve_indentation = preserve_indentation
        self.fix_ocr_errors = fix_ocr_errors
        self.join_fragmented_lines = join_fragmented_lines
    
    def process(self, text: str) -> str:
        """
        Process OCR text with all enabled transformations.
        
        Args:
            text: Raw OCR text
            
        Returns:
            Processed text
        """
        if self.fix_ocr_errors:
            text = self.fix_errors(text)
        
        if self.join_fragmented_lines:
            text = self.join_lines(text)
        
        text = self.clean_whitespace(text)
        
        return text
    
    def preserve_formatting(self, text: str) -> str:
        """
        Preserve formatting while cleaning up OCR artifacts.
        
        Args:
            text: Raw OCR text
            
        Returns:
            Text with preserved formatting
        """
        lines = text.split("\n")
        processed_lines = []
        
        for line in lines:
            # Preserve indentation
            if self.preserve_indentation:
                # Count leading spaces
                leading_spaces = len(line) - len(line.lstrip())
                processed_line = " " * leading_spaces + line.lstrip()
            else:
                processed_line = line.strip()
            
            processed_lines.append(processed_line)
        
        return "\n".join(processed_lines)
    
    def fix_errors(self, text: str) -> str:
        """
        Fix common OCR errors.
        
        Args:
            text: Text with potential OCR errors
            
        Returns:
            Corrected text
        """
        result = text
        
        for pattern, replacement in self.OCR_CORRECTIONS:
            result = re.sub(pattern, replacement, result)
        
        return result
    
    def join_lines(self, text: str) -> str:
        """
        Join fragmented lines that should be together.
        
        Args:
            text: Text with potentially fragmented lines
            
        Returns:
            Text with joined lines
        """
        lines = text.split("\n")
        result_lines = []
        current_line = ""
        
        for line in lines:
            if not current_line:
                current_line = line
                continue
            
            # Check if current line should continue
            should_continue = self._should_continue(current_line, line)
            
            if should_continue:
                # Join with space if needed
                if current_line and not current_line.endswith((" ", "\t", "-")):
                    current_line += " "
                current_line += line
            else:
                result_lines.append(current_line)
                current_line = line
        
        if current_line:
            result_lines.append(current_line)
        
        return "\n".join(result_lines)
    
    def _should_continue(self, current: str, next_line: str) -> bool:
        """Check if next line should be joined to current"""
        if not next_line.strip():
            return False
        
        # Check continuation patterns
        for pattern in self.CONTINUATION_PATTERNS:
            if re.search(pattern, current):
                return True
        
        # Check if next line starts with lowercase (likely continuation)
        if next_line.strip() and next_line.strip()[0].islower():
            # But not if it's an indentation (code block)
            if not next_line.startswith(" ") and not next_line.startswith("\t"):
                return True
        
        return False
    
    def clean_whitespace(self, text: str) -> str:
        """
        Clean up whitespace while preserving meaningful formatting.
        
        Args:
            text: Text to clean
            
        Returns:
            Cleaned text
        """
        # Remove trailing whitespace from lines
        lines = [line.rstrip() for line in text.split("\n")]
        
        # Remove leading/trailing empty lines
        while lines and not lines[0].strip():
            lines.pop(0)
        while lines and not lines[-1].strip():
            lines.pop()
        
        # Reduce multiple blank lines to double
        result = []
        prev_blank = False
        for line in lines:
            is_blank = not line.strip()
            if is_blank and prev_blank:
                continue
            result.append(line)
            prev_blank = is_blank
        
        return "\n".join(result)
    
    def extract_words(self, text: str) -> List[str]:
        """
        Extract words from text.
        
        Args:
            text: Text to extract words from
            
        Returns:
            List of words
        """
        # Split on whitespace and punctuation
        words = re.findall(r"\b\w+\b", text)
        return words
    
    def count_words(self, text: str) -> int:
        """
        Count words in text.
        
        Args:
            text: Text to count words in
            
        Returns:
            Word count
        """
        return len(self.extract_words(text))
    
    def detect_language(self, text: str) -> str:
        """
        Detect the natural language of text.
        
        Args:
            text: Text to analyze
            
        Returns:
            Language code (en, zh, ja, ko, etc.)
        """
        # Count character types
        cjk_count = len(re.findall(r"[\u4e00-\u9fff\u3040-\u309f\u30a0-\u30ff\uac00-\ud7af]", text))
        latin_count = len(re.findall(r"[a-zA-Z]", text))
        
        total = cjk_count + latin_count
        if total == 0:
            return "unknown"
        
        cjk_ratio = cjk_count / total
        
        if cjk_ratio > 0.5:
            # Check specific CJK languages
            hanzi_count = len(re.findall(r"[\u4e00-\u9fff]", text))
            hiragana_count = len(re.findall(r"[\u3040-\u309f]", text))
            katakana_count = len(re.findall(r"[\u30a0-\u30ff]", text))
            hangul_count = len(re.findall(r"[\uac00-\ud7af]", text))
            
            if hangul_count > hanzi_count:
                return "ko"
            elif hiragana_count + katakana_count > hanzi_count * 0.3:
                return "ja"
            else:
                return "zh"
        
        return "en"
