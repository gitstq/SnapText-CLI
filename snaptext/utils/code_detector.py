"""
Code detection and formatting utilities
"""

import re
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple


@dataclass
class CodeBlock:
    """Represents a detected code block"""
    language: str
    code: str
    start_line: int
    end_line: int
    confidence: float


class CodeDetector:
    """
    Detects and extracts code blocks from text.
    
    Supports detection of:
    - Python, JavaScript, TypeScript, Java, Go, Rust, C++, Bash, SQL
    - Automatic language detection based on syntax patterns
    - Code block extraction with confidence scores
    """
    
    # Language detection patterns with weights
    LANGUAGE_PATTERNS = {
        "python": [
            (r"^\s*def\s+\w+\s*\([^)]*\)\s*:", 3),
            (r"^\s*class\s+\w+.*:", 3),
            (r"^\s*import\s+\w+", 2),
            (r"^\s*from\s+\w+\s+import", 2),
            (r"if\s+__name__\s*==\s*['\"]__main__['\"]", 4),
            (r"^\s*@\w+", 2),  # Decorators
            (r"^\s*elif\s+", 2),
            (r"^\s*except\s+", 2),
            (r"print\s*\(", 1),
            (r"self\.\w+", 1),
        ],
        "javascript": [
            (r"^\s*function\s+\w+\s*\(", 3),
            (r"^\s*const\s+\w+\s*=", 2),
            (r"^\s*let\s+\w+\s*=", 2),
            (r"^\s*var\s+\w+\s*=", 2),
            (r"=>\s*\{", 2),
            (r"^\s*async\s+function", 3),
            (r"^\s*await\s+", 2),
            (r"console\.log\s*\(", 1),
            (r"document\.\w+", 1),
        ],
        "typescript": [
            (r"^\s*interface\s+\w+", 4),
            (r"^\s*type\s+\w+\s*=", 3),
            (r":\s*(string|number|boolean|any|void)\b", 2),
            (r"<\w+>", 2),
            (r"^\s*enum\s+\w+", 3),
            (r"as\s+\w+", 1),
        ],
        "java": [
            (r"^\s*public\s+class\s+\w+", 4),
            (r"^\s*private\s+\w+\s+\w+", 2),
            (r"^\s*protected\s+\w+", 2),
            (r"System\.out\.print", 3),
            (r"^\s*import\s+java\.", 3),
            (r"^\s*package\s+\w+", 2),
            (r"@\w+\s*(public|private|protected)", 2),
        ],
        "go": [
            (r"^\s*func\s+\w+\s*\(", 3),
            (r"^\s*func\s*\(\w+\s+\*?\w+\)", 3),
            (r"^\s*package\s+\w+", 4),
            (r"^\s*import\s*\(", 2),
            (r"fmt\.Print", 2),
            (r"^\s*go\s+func", 3),
            (r"defer\s+", 2),
            (r":=\s*", 1),
        ],
        "rust": [
            (r"^\s*fn\s+\w+\s*\(", 3),
            (r"^\s*let\s+mut\s+\w+", 2),
            (r"^\s*impl\s+\w+", 3),
            (r"^\s*use\s+std::", 2),
            (r"^\s*pub\s+fn", 3),
            (r"^\s*struct\s+\w+", 3),
            (r"^\s*enum\s+\w+", 2),
            (r"&mut\s+", 2),
        ],
        "cpp": [
            (r"^\s*#include\s*<", 3),
            (r"std::\w+", 2),
            (r"^\s*int\s+main\s*\(", 3),
            (r"cout\s*<<", 2),
            (r"cin\s*>>", 2),
            (r"^\s*class\s+\w+\s*\{", 2),
            (r"^\s*namespace\s+\w+", 2),
        ],
        "bash": [
            (r"^#!/bin/bash", 4),
            (r"^#!/bin/sh", 4),
            (r"^\s*echo\s+", 2),
            (r"^\s*if\s*\[\[", 2),
            (r"^\s*for\s+\w+\s+in", 2),
            (r"^\s*while\s+\[\[", 2),
            (r"\$\{?\w+\}?", 1),
            (r"^\s*export\s+\w+", 2),
        ],
        "sql": [
            (r"^\s*SELECT\s+", 3, re.IGNORECASE),
            (r"^\s*FROM\s+\w+", 2, re.IGNORECASE),
            (r"^\s*WHERE\s+", 2, re.IGNORECASE),
            (r"^\s*JOIN\s+\w+", 2, re.IGNORECASE),
            (r"^\s*INSERT\s+INTO", 3, re.IGNORECASE),
            (r"^\s*UPDATE\s+\w+\s+SET", 3, re.IGNORECASE),
            (r"^\s*CREATE\s+TABLE", 3, re.IGNORECASE),
        ],
        "json": [
            (r'^\s*\{', 1),
            (r'^\s*\[', 1),
            (r'"\w+"\s*:', 2),
            (r':\s*"[^"]*"', 1),
            (r':\s*\d+', 1),
        ],
        "yaml": [
            (r'^\w+:\s*$', 2),
            (r'^\s+-\s+\w+:', 2),
            (r'^---\s*$', 3),
            (r'^\.\.\.\s*$', 2),
        ],
    }
    
    def __init__(self, min_confidence: float = 0.3):
        """
        Initialize code detector.
        
        Args:
            min_confidence: Minimum confidence threshold for detection
        """
        self.min_confidence = min_confidence
    
    def detect_language(self, text: str) -> Tuple[str, float]:
        """
        Detect the programming language of text.
        
        Args:
            text: Text to analyze
            
        Returns:
            Tuple of (language, confidence)
        """
        scores: Dict[str, float] = {}
        lines = text.split("\n")
        
        for lang, patterns in self.LANGUAGE_PATTERNS.items():
            score = 0.0
            for pattern_data in patterns:
                if len(pattern_data) == 2:
                    pattern, weight = pattern_data
                    flags = 0
                else:
                    pattern, weight, flags = pattern_data
                
                matches = re.findall(pattern, text, flags)
                score += len(matches) * weight
            
            if score > 0:
                scores[lang] = score
        
        if not scores:
            return ("text", 0.0)
        
        # Normalize scores
        max_score = max(scores.values())
        for lang in scores:
            scores[lang] = scores[lang] / max_score
        
        best_lang = max(scores, key=scores.get)
        return (best_lang, scores[best_lang])
    
    def detect_code_blocks(self, text: str) -> List[Dict[str, str]]:
        """
        Detect and extract code blocks from text.
        
        Args:
            text: Text to analyze
            
        Returns:
            List of code block dictionaries
        """
        blocks = []
        lines = text.split("\n")
        
        # Try to detect language for the whole text
        lang, conf = self.detect_language(text)
        
        if conf >= self.min_confidence:
            blocks.append({
                "language": lang,
                "code": text.strip(),
                "confidence": conf,
            })
        
        return blocks
    
    def is_likely_code(self, text: str) -> bool:
        """
        Check if text is likely to be code.
        
        Args:
            text: Text to analyze
            
        Returns:
            True if text appears to be code
        """
        lang, conf = self.detect_language(text)
        return conf >= self.min_confidence
    
    def format_as_code(self, text: str, language: Optional[str] = None) -> str:
        """
        Format text as a code block.
        
        Args:
            text: Text to format
            language: Language for syntax highlighting (auto-detected if None)
            
        Returns:
            Formatted code block string
        """
        if language is None:
            language, _ = self.detect_language(text)
        
        return f"```{language}\n{text}\n```"
