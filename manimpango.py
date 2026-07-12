"""Minimal compatibility stub for Manim when all text is pre-rendered as images.
The project does not instantiate Manim Text/MarkupText, so Pango SVG methods are unused.
"""
from dataclasses import dataclass
from pathlib import Path

@dataclass
class TextSetting:
    start: int
    end: int
    font: str = ""
    slant: str = "NORMAL"
    weight: str = "NORMAL"
    line_num: int = 0
    color: str = "#000000"
    font_size: float = 48
    line_spacing: float = 0
    disable_ligatures: bool = False
    features: str = ""

class PangoUtils:
    @staticmethod
    def remove_last_M(path):
        return path

class MarkupUtils:
    @staticmethod
    def validate(text):
        return ""
    @staticmethod
    def text2svg(*args, **kwargs):
        raise RuntimeError("Text objects are disabled; use pre-rendered PNG text assets.")

def list_fonts():
    return ["Noto Sans CJK SC"]

def text2svg(*args, **kwargs):
    raise RuntimeError("Text objects are disabled; use pre-rendered PNG text assets.")

def register_font(path):
    return True

def unregister_font(path):
    return True
