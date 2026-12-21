"""Publication design tokens, preset resolution, and physical unit conversions (mm / pt -> SVG units)."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
STYLES_DIR = REPO_ROOT / 'references' / 'styles'
DEFAULT_STYLE_PATH = STYLES_DIR / 'paper-default.json'


def list_style_presets() -> list[str]:
    """Return available named style presets in references/styles (excluding policy files)."""
    presets: list[str] = []
    if not STYLES_DIR.exists():
        return presets
    for p in sorted(STYLES_DIR.glob('*.json')):
        try:
            data = json.loads(p.read_text(encoding='utf-8'))
        except (OSError, ValueError):
            continue
        if isinstance(data, dict) and 'palette' in data and 'strokes_pt' in data:
            presets.append(p.stem)
    return presets


def resolve_style_path(style: str | Path | None = None) -> Path:
    """Resolve a preset name ('paper-default', 'journal-okabe-ito') or explicit JSON path."""
    if style is None:
        return DEFAULT_STYLE_PATH
    cand = Path(style)
    if cand.exists():
        return cand
    name = str(style).strip()
    if name.endswith('.json'):
        in_dir = STYLES_DIR / name
    else:
        in_dir = STYLES_DIR / f'{name}.json'
    if in_dir.exists():
        return in_dir
    raise FileNotFoundError(
        f'Unknown style preset or path {style!r}; available presets: {list_style_presets()}'
    )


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
    """Return perceptual relative luminance (Rec. 709 sRGB luma) in [0, 1] for #RRGGBB."""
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

    def __init__(
        self,
        width_mm: float = 177.0,
        canvas_width: float = 960.0,
        style_path: Path | str | None = None,
        preset: str | None = None,
    ):
        if width_mm <= 0 or canvas_width <= 0:
            raise ValueError('width_mm and canvas_width must be positive')
        self.width_mm = float(width_mm)
        self.canvas_width = float(canvas_width)
        self.units_per_mm = self.canvas_width / self.width_mm
        chosen = style_path if style_path is not None else preset
        self.path = resolve_style_path(chosen)
        self.data = json.loads(self.path.read_text(encoding='utf-8'))

    @property
    def name(self) -> str:
        return str(self.data.get('name', self.path.stem))

    def mm_to_units(self, mm: float) -> float:
        return float(mm) * self.units_per_mm

    def pt_to_units(self, pt: float) -> float:
        return float(pt) * (25.4 / 72.0) * self.units_per_mm

    def units_to_pt(self, units: float) -> float:
        return float(units) / self.units_per_mm * (72.0 / 25.4)

    @property
    def font_family(self) -> str:
        typo = self.data['typography']
        return str(typo.get('font_family') or typo['font_family_sans'])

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

    def arrow_spec(self) -> dict[str, Any]:
        """Return arrowhead geometry specification in SVG units."""
        raw = self.data.get('arrow') or {}
        style = str(raw.get('style', 'spearhead'))
        spec: dict[str, Any] = {'style': style}
        if 'length_pt' in raw:
            spec['length_units'] = self.pt_to_units(float(raw['length_pt']))
        if 'width_pt' in raw:
            spec['width_units'] = self.pt_to_units(float(raw['width_pt']))
        return spec

    def line_pattern(self, role: str) -> str | None:
        """Return SVG stroke-dasharray string scaled to viewBox units for a connection role, or None if solid."""
        patterns = self.data.get('line_patterns_pt')
        if not isinstance(patterns, dict) or role not in patterns:
            return None
        spec = patterns[role]
        if not spec:
            return None
        return ','.join(f'{self.pt_to_units(float(v)):.2f}' for v in spec)

    def ink(self, key: str = 'primary', fallback: str | None = None) -> str:
        inks = self.data['palette']['ink']
        if key in inks:
            return inks[key]
        if fallback is not None and fallback in inks:
            return inks[fallback]
        return inks['primary']

    def role(self, name: str) -> dict[str, str]:
        roles = self.data['palette']['roles']
        if name in roles:
            return roles[name]
        aliases = {
            'interaction': 'trace',
            'selection': 'controller',
            'feedback': 'auxiliary',
            'control': 'controller',
        }
        if name in aliases and aliases[name] in roles:
            return roles[aliases[name]]
        raise KeyError(f'Unknown color role {name!r} in style {self.name!r}')
