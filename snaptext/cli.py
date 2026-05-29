"""
Command-line interface for SnapText-CLI
"""

import json
import sys
from pathlib import Path
from typing import List, Optional

import click
from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax
from rich.table import Table
from rich.text import Text

from snaptext import __version__
from snaptext.core import ExtractionResult, OutputFormat, SnapTextEngine
from snaptext.ocr import get_available_engines

console = Console()


def print_version(ctx, param, value):
    """Print version and exit"""
    if not value or ctx.resilient_parsing:
        return
    console.print(f"[bold green]SnapText-CLI[/] version {__version__}")
    ctx.exit()


def print_banner():
    """Print application banner"""
    banner = """
╔═══════════════════════════════════════════════════════════════╗
║                                                               ║
║   📸 SnapText-CLI - Screenshot OCR Text Extraction Engine    ║
║   轻量级终端截图OCR文本提取引擎                              ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝
"""
    console.print(banner, style="bold cyan")


@click.group(invoke_without_command=True)
@click.option("--version", "-v", is_flag=True, callback=print_version, 
              expose_value=False, is_eager=True, help="Show version and exit")
@click.option("--engine", "-e", default="auto", 
              help="OCR engine to use (auto/tesseract/easyocr/rapidocr)")
@click.option("--language", "-l", default="auto",
              help="Language for OCR (auto/en/zh/ja/ko)")
@click.pass_context
def main(ctx, engine, language):
    """
    📸 SnapText-CLI - Lightweight Terminal Screenshot OCR Text Extraction Engine
    
    Extract text from screenshots with intelligent code detection.
    
    \b
    Examples:
        snaptext extract screenshot.png
        snaptext extract screenshot.png --format markdown
        snaptext extract screenshot.png --copy
        snaptext clipboard
        snaptext batch ./screenshots/
        snaptext engines
    """
    ctx.ensure_object(dict)
    ctx.obj["engine"] = engine
    ctx.obj["language"] = language
    
    if ctx.invoked_subcommand is None:
        print_banner()
        console.print("\nUse [bold]snaptext --help[/] for usage information.\n")


@main.command()
@click.argument("image_path", type=click.Path(exists=True))
@click.option("--format", "-f", "output_format",
              type=click.Choice(["text", "markdown", "json", "code"]),
              default="text", help="Output format")
@click.option("--output", "-o", type=click.Path(), help="Output file path")
@click.option("--copy", "-c", is_flag=True, help="Copy result to clipboard")
@click.option("--detect-code/--no-detect-code", default=True,
              help="Detect and format code blocks")
@click.option("--verbose", "-V", is_flag=True, help="Show detailed information")
@click.pass_context
def extract(ctx, image_path, output_format, output, copy, detect_code, verbose):
    """
    Extract text from a screenshot image.
    
    \b
    Examples:
        snaptext extract screenshot.png
        snaptext extract screenshot.png --format markdown --output result.md
        snaptext extract screenshot.png --copy
    """
    engine_name = ctx.obj.get("engine", "auto")
    language = ctx.obj.get("language", "auto")
    
    # Map output format
    format_map = {
        "text": OutputFormat.TEXT,
        "markdown": OutputFormat.MARKDOWN,
        "json": OutputFormat.JSON,
        "code": OutputFormat.CODE,
    }
    
    try:
        # Create engine
        snaptext = SnapTextEngine(
            ocr_engine=engine_name,
            language=language,
            detect_code=detect_code,
        )
        
        # Extract text
        with console.status("[bold green]Extracting text..."):
            result = snaptext.extract_from_file(
                image_path,
                output_format=format_map[output_format],
            )
        
        # Display result
        if verbose:
            _display_verbose_result(result)
        else:
            _display_result(result, output_format)
        
        # Save to file
        if output:
            Path(output).write_text(result.text, encoding="utf-8")
            console.print(f"\n[green]✓[/] Result saved to: {output}")
        
        # Copy to clipboard
        if copy:
            try:
                import pyperclip
                pyperclip.copy(result.text)
                console.print("[green]✓[/] Result copied to clipboard")
            except ImportError:
                console.print("[yellow]⚠[/] pyperclip not installed, cannot copy to clipboard")
        
    except Exception as e:
        console.print(f"[red]Error:[/] {str(e)}")
        sys.exit(1)


@main.command()
@click.option("--format", "-f", "output_format",
              type=click.Choice(["text", "markdown", "json"]),
              default="text", help="Output format")
@click.option("--copy", "-c", is_flag=True, help="Copy result to clipboard")
@click.pass_context
def clipboard(ctx, output_format, copy):
    """
    Extract text from image in clipboard.
    
    \b
    Examples:
        snaptext clipboard
        snaptext clipboard --format markdown --copy
    """
    engine_name = ctx.obj.get("engine", "auto")
    language = ctx.obj.get("language", "auto")
    
    try:
        snaptext = SnapTextEngine(
            ocr_engine=engine_name,
            language=language,
        )
        
        with console.status("[bold green]Extracting from clipboard..."):
            result = snaptext.extract_from_clipboard()
        
        _display_result(result, output_format)
        
        if copy:
            try:
                import pyperclip
                pyperclip.copy(result.text)
                console.print("\n[green]✓[/] Result copied to clipboard")
            except ImportError:
                pass
        
    except Exception as e:
        console.print(f"[red]Error:[/] {str(e)}")
        sys.exit(1)


@main.command()
@click.argument("directory", type=click.Path(exists=True, file_okay=False))
@click.option("--output", "-o", type=click.Path(), help="Output directory")
@click.option("--format", "-f", "output_format",
              type=click.Choice(["text", "markdown", "json"]),
              default="text", help="Output format")
@click.option("--pattern", "-p", default="*.{png,jpg,jpeg,bmp,gif}",
              help="File pattern to match")
@click.pass_context
def batch(ctx, directory, output, output_format, pattern):
    """
    Batch extract text from multiple images.
    
    \b
    Examples:
        snaptext batch ./screenshots/
        snaptext batch ./images/ --output ./results/ --format markdown
    """
    engine_name = ctx.obj.get("engine", "auto")
    language = ctx.obj.get("language", "auto")
    
    from pathlib import Path
    
    dir_path = Path(directory)
    image_files = list(dir_path.glob(pattern))
    
    if not image_files:
        console.print(f"[yellow]No images found matching pattern: {pattern}")
        return
    
    console.print(f"[bold]Found {len(image_files)} images[/]")
    
    snaptext = SnapTextEngine(
        ocr_engine=engine_name,
        language=language,
    )
    
    format_map = {
        "text": OutputFormat.TEXT,
        "markdown": OutputFormat.MARKDOWN,
        "json": OutputFormat.JSON,
    }
    
    results = []
    
    with console.status("[bold green]Processing images...") as status:
        for i, image_path in enumerate(image_files, 1):
            status.update(f"[bold green]Processing {i}/{len(image_files)}: {image_path.name}")
            try:
                result = snaptext.extract_from_file(
                    image_path,
                    output_format=format_map[output_format],
                )
                results.append((image_path, result))
            except Exception as e:
                console.print(f"[red]Error processing {image_path.name}:[/] {str(e)}")
    
    # Display summary
    table = Table(title="Batch Processing Results")
    table.add_column("File", style="cyan")
    table.add_column("Words", justify="right")
    table.add_column("Confidence", justify="right")
    table.add_column("Language", style="green")
    
    for image_path, result in results:
        table.add_row(
            image_path.name,
            str(result.word_count),
            f"{result.confidence:.1%}",
            result.detected_code_language or result.language,
        )
    
    console.print(table)
    
    # Save results
    if output:
        output_dir = Path(output)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        for image_path, result in results:
            ext = ".md" if output_format == "markdown" else ".txt"
            if output_format == "json":
                ext = ".json"
            
            output_file = output_dir / f"{image_path.stem}{ext}"
            output_file.write_text(result.text, encoding="utf-8")
        
        console.print(f"\n[green]✓[/] Results saved to: {output}")


@main.command()
def engines():
    """
    List available OCR engines.
    """
    available = get_available_engines()
    
    table = Table(title="Available OCR Engines")
    table.add_column("Engine", style="cyan")
    table.add_column("Status", style="green")
    table.add_column("Description")
    
    descriptions = {
        "tesseract": "Traditional OCR engine, requires Tesseract installation",
        "easyocr": "Deep learning based OCR, GPU optional",
        "rapidocr": "Lightweight ONNX-based OCR, zero external dependencies",
        "mock": "Mock engine for testing (no actual OCR)",
    }
    
    for engine in ["tesseract", "easyocr", "rapidocr", "mock"]:
        status = "✓ Available" if engine in available else "✗ Not installed"
        style = "green" if engine in available else "red"
        table.add_row(engine, f"[{style}]{status}[/]", descriptions.get(engine, ""))
    
    console.print(table)


@main.command()
def tui():
    """
    Launch interactive TUI dashboard.
    """
    try:
        from snaptext.tui.app import run_tui
        run_tui()
    except ImportError:
        console.print("[red]Error:[/] TUI requires textual. Install with: pip install snaptext-cli[tui]")


def _display_result(result: ExtractionResult, format: str):
    """Display extraction result"""
    if format == "json":
        console.print_json(result.text)
    elif format == "markdown":
        console.print(Panel(result.text, title="Extracted Text (Markdown)", 
                          border_style="cyan"))
    else:
        # Try to syntax highlight if code detected
        if result.detected_code_language:
            try:
                syntax = Syntax(result.text, result.detected_code_language,
                              theme="monokai", line_numbers=True)
                console.print(Panel(syntax, title=f"Extracted Code ({result.detected_code_language})",
                                  border_style="green"))
            except:
                console.print(Panel(result.text, title="Extracted Text", 
                                  border_style="cyan"))
        else:
            console.print(Panel(result.text, title="Extracted Text", 
                              border_style="cyan"))


def _display_verbose_result(result: ExtractionResult):
    """Display detailed extraction result"""
    # Info table
    info_table = Table(show_header=False, box=None)
    info_table.add_column("Key", style="cyan")
    info_table.add_column("Value")
    
    info_table.add_row("Source", result.source_path or "clipboard")
    info_table.add_row("Engine", result.engine_used)
    info_table.add_row("Language", result.language)
    info_table.add_row("Confidence", f"{result.confidence:.1%}")
    info_table.add_row("Words", str(result.word_count))
    info_table.add_row("Characters", str(result.char_count))
    
    if result.detected_code_language:
        info_table.add_row("Code Language", f"[green]{result.detected_code_language}[/]")
    
    console.print(Panel(info_table, title="📊 Extraction Info", border_style="blue"))
    
    # Text content
    if result.detected_code_language:
        try:
            syntax = Syntax(result.text, result.detected_code_language,
                          theme="monokai", line_numbers=True)
            console.print(Panel(syntax, title="📝 Extracted Code",
                              border_style="green"))
        except:
            console.print(Panel(result.text, title="📝 Extracted Text",
                              border_style="cyan"))
    else:
        console.print(Panel(result.text, title="📝 Extracted Text",
                          border_style="cyan"))


if __name__ == "__main__":
    main()
