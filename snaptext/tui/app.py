"""
TUI Dashboard for SnapText-CLI
"""

from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.widgets import (
    Button,
    Footer,
    Header,
    Label,
    Static,
    TextArea,
    ListView,
    ListItem,
)
from textual.screen import Screen
from textual.binding import Binding


class ExtractionScreen(Screen):
    """Main extraction screen"""
    
    BINDINGS = [
        Binding("q", "quit", "Quit"),
        Binding("e", "extract_file", "Extract File"),
        Binding("c", "extract_clipboard", "From Clipboard"),
        Binding("b", "batch_mode", "Batch Mode"),
    ]
    
    def compose(self) -> ComposeResult:
        yield Header()
        with Container(classes="main-container"):
            yield Label("📸 SnapText-CLI Dashboard", classes="title")
            yield Label("Extract text from screenshots with OCR", classes="subtitle")
            
            with Horizontal(classes="button-row"):
                yield Button("📁 Extract File", id="extract-file", variant="primary")
                yield Button("📋 From Clipboard", id="extract-clipboard", variant="success")
                yield Button("📦 Batch Mode", id="batch-mode", variant="warning")
            
            yield Static("", id="result-area", classes="result")
        
        yield Footer()
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "extract-file":
            self.action_extract_file()
        elif event.button.id == "extract-clipboard":
            self.action_extract_clipboard()
        elif event.button.id == "batch-mode":
            self.action_batch_mode()
    
    def action_extract_file(self) -> None:
        self.notify("Extract from file - coming soon!", title="Info")
    
    def action_extract_clipboard(self) -> None:
        self.notify("Extract from clipboard - coming soon!", title="Info")
    
    def action_batch_mode(self) -> None:
        self.notify("Batch mode - coming soon!", title="Info")


class SnapTextTUI(App):
    """SnapText TUI Application"""
    
    CSS = """
    .main-container {
        padding: 2;
        align: center middle;
    }
    
    .title {
        text-align: center;
        text-style: bold;
        color: $primary;
        margin-bottom: 1;
    }
    
    .subtitle {
        text-align: center;
        color: $text-muted;
        margin-bottom: 2;
    }
    
    .button-row {
        align: center middle;
        height: auto;
        margin-bottom: 2;
    }
    
    Button {
        margin: 0 1;
        min-width: 20;
    }
    
    .result {
        height: auto;
        min-height: 10;
        border: solid $primary;
        padding: 1;
    }
    """
    
    BINDINGS = [
        Binding("q", "quit", "Quit"),
    ]
    
    SCREENS = {
        "main": ExtractionScreen,
    }
    
    def on_mount(self) -> None:
        self.push_screen("main")


def run_tui():
    """Run the TUI application"""
    app = SnapTextTUI()
    app.run()


if __name__ == "__main__":
    run_tui()
