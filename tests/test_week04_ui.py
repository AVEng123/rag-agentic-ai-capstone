"""Validate optional UI code without requiring Streamlit to run in pytest."""
import ast
from pathlib import Path

def test_ui_syntax_and_endpoints():
    source = Path("ui/week04_app.py").read_text(encoding="utf-8")
    ast.parse(source)
    assert '"/ask_batched"' not in source or 'ask_batched' in source
    assert '/ask_batched' in source
    assert '/ask' in source
    assert '/health' in source
