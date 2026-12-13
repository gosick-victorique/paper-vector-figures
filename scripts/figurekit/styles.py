"""Publication design tokens and physical unit conversions (mm / pt -> SVG units)."""
from __future__ import annotations

import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_STYLE_PATH = REPO_ROOT / 'references' / 'styles' / 'paper-default.json'


def lerp_hex(c1: str, c2: str, t: float) -> str:
    """Linearly interpolate between two #RRGGBB colors for t in [0, 1]."""
    t = max(0.0, min(1.0, float(t)))
    r1, g1, b1 = int(c1[1:3], 16), int(c1[3:5], 16), int(c1[5:7], 16)
    r2, g2, b2 = int(c2[1:3], 16), int(c2[3:5], 16), int(c2[5:7], 16)
    r = round(r1 + (r2 - r1) * t)
    g = round(g1 + (g2 - g1) * t)
    b = round(b1 + (b2 - b1) * t)
    return f'#{r:02X}{g:02X}{b:02X}'


def relative_luminance(hex_color: str) -> float:
    """Return perceptual relative luminance in [0, 1] for #RRGGBB."""
    c = hex_color.lstrip('#')
    if len(c) != 6:
        return 1.0
    r, g, b = int(c[0:2], 16) / 255.0, int(c[2:4], 16) / 255.0, int(c[4:6], 16) / 255.0
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def auto_contrast_ink(bg_hex: str, dark: str = '#1E293B', light: str = '#FFFFFF') -> str:
    """Choose dark or white text ink for readable print contrast over `bg_hex`."""
    return light if relative_luminance(bg_hex) < 0.50 else dark


class PaperStyle:
    """Physical publication tokens bound to a target insertion width and SVG viewBox."""

    def __init__(self, width_mm: float = 177.0, canvas_width: float = 960.0, style_path: Path | None = None):
        if width_mm <= 0 or canvas_width <= 0:
            raise ValueError('width_mm and canvas_width must be positive')
        self.width_mm = float(width_mm)
        self.canvas_width = float(canvas_width)
        self.units_per_mm = self.canvas_width / self.width_mm
        self.path = style_path or DEFAULT_STYLE_PATH
        self.data = json.loads(self.path.read_text(encoding='utf-8'))

    def mm_to_units(self, mm: float) -> float:
        return float(mm) * self.units_per_mm

    def pt_to_units(self, pt: float) -> float:
        return float(pt) * (25.4 / 72.0) * self.units_per_mm

    def units_to_pt(self, units: float) -> float:
        return float(units) / self.units_per_mm * (72.0 / 25.4)

    @property
    def font_family(self) -> str:
        return self.data['typography']['font_family_sans']

    def font_role(self, role: str) -> tuple[float, int, float]:
        """Return (font_size_units, font_weight, font_pt) for a named typography role."""
        spec = self.data['typography']['roles'][role]
        pt = float(spec['pt'])
        weight = int(spec['weight'])
        return (self.pt_to_units(pt), weight, pt)

    def stroke(self, role: str) -> float:
        """Return SVG stroke-width units for a named print stroke role."""
        pt = float(self.data['strokes_pt'][role])
        return self.pt_to_units(pt)

    def ink(self, key: str = 'primary') -> str:
        return self.data['palette']['ink'][key]

    def role(self, name: str) -> dict[str, str]:
        return self.data['palette']['roles'][name]
