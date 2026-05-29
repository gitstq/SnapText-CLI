"""
Tests for CLI interface
"""

import pytest
from click.testing import CliRunner

from snaptext.cli import main


class TestCLI:
    """Tests for CLI commands"""
    
    def setup_method(self):
        self.runner = CliRunner()
    
    def test_version(self):
        """Test version command"""
        result = self.runner.invoke(main, ["--version"])
        assert result.exit_code == 0
        assert "SnapText-CLI" in result.output
    
    def test_help(self):
        """Test help command"""
        result = self.runner.invoke(main, ["--help"])
        assert result.exit_code == 0
        assert "Extract text from screenshots" in result.output
    
    def test_engines(self):
        """Test engines command"""
        result = self.runner.invoke(main, ["engines"])
        assert result.exit_code == 0
        assert "mock" in result.output


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
