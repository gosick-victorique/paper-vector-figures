"""Offline MathJax TeX -> SVG glyph bridge with deterministic metrics & disk caching.

Uses bundled `workbench/vendor/mathjax/tex-svg.js` via `scripts/render_math.mjs` so
both standalone Python figure builders and Figure Studio share identical publication
mathematical typography without `<tspan dy>` hacks or external TeX installations.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import xml.etree.ElementTree as ET

SCRIPTS_DIR = Path(__file__).resolve().parent
RENDER_MJS = SCRIPTS_DIR / 'render_math.mjs'
DEFAULT_CACHE = SCRIPTS_DIR / '__pycache__' / 'mathjax_glyph_cache_v1.json'


@dataclass(frozen=True)
class MathGlyphMetrics:
    source: str
    font_pt: float
    color: str
    display: bool
    role: str
    units_per_mm: float
    w: float
    h: float
    baseline: float
    view_box: tuple[float, float, float, float]
    ink_bounds: dict[str, float]
    markup: str

    def place(
        self,
        x: float,
        y: float,
        anchor: str = 'start',
        valign: str = 'baseline',
        semantic_ref: str | None = None,
    ) -> tuple[str, tuple[float, float, float, float]]:
        """Place the vector math glyph at (x, y) and return (svg_markup, (bx, by, bw, bh))."""
        if anchor == 'middle':
            px = x - self.w * 0.5
        elif anchor == 'end':
            px = x - self.w
        elif anchor == 'start':
            px = x
        else:
            raise ValueError(f'Unsupported horizontal anchor: {anchor}')

        if valign == 'baseline':
            py = y - self.baseline
        elif valign == 'middle':
            py = y - self.h * 0.5
        elif valign == 'top':
            py = y
        elif valign == 'bottom':
            py = y - self.h
        else:
            raise ValueError(f'Unsupported vertical alignment: {valign}')

        ET.register_namespace('', 'http://www.w3.org/2000/svg')
        root = ET.fromstring(self.markup)
        root.set('x', f'{px:.3f}')
        root.set('y', f'{py:.3f}')
        root.set('width', f'{self.w:.3f}')
        root.set('height', f'{self.h:.3f}')
        root.set('overflow', 'visible')
        if semantic_ref:
            root.set('data-semantic-ref', semantic_ref)
        placed = ET.tostring(root, encoding='unicode')
        return placed, (px, py, self.w, self.h)


class MathBridge:
    """Batch collector and cache-backed renderer for publication TeX math glyphs."""

    def __init__(self, width_mm: float = 177.0, canvas_width: float = 880.0, cache_path: Path | None = None):
        if width_mm <= 0 or canvas_width <= 0:
            raise ValueError('width_mm and canvas_width must be positive')
        self.width_mm = float(width_mm)
        self.canvas_width = float(canvas_width)
        self.units_per_mm = self.canvas_width / self.width_mm
        self.cache_path = cache_path or DEFAULT_CACHE
        self._cache: dict[str, dict] = {}
        self._pending: dict[str, dict] = {}
        if self.cache_path.exists():
            try:
                self._cache = json.loads(self.cache_path.read_text(encoding='utf-8'))
            except (OSError, json.JSONDecodeError):
                self._cache = {}

    def _key(self, source: str, font_pt: float, color: str, display: bool, role: str) -> str:
        payload = f'{source.strip()}|{font_pt:.3f}|{color.lower()}|{int(display)}|{role}|{self.units_per_mm:.6f}'
        return hashlib.sha256(payload.encode('utf-8')).hexdigest()[:24]

    def register(
        self,
        source: str,
        font_pt: float = 8.6,
        color: str = '#22303E',
        display: bool = False,
        role: str | None = None,
    ) -> str:
        actual_role = role or ('display_equation' if display else 'inline_symbol')
        key = self._key(source, font_pt, color, display, actual_role)
        if key not in self._cache and key not in self._pending:
            self._pending[key] = {
                'key': key,
                'source': source.strip(),
                'fontPt': round(float(font_pt), 3),
                'color': color,
                'display': bool(display),
                'role': actual_role,
                'unitsPerMm': round(self.units_per_mm, 6),
            }
        return key

    def flush(self) -> None:
        if not self._pending:
            return
        batch = list(self._pending.values())
        with tempfile.TemporaryDirectory() as tmp:
            in_file = Path(tmp) / 'math_in.json'
            out_file = Path(tmp) / 'math_out.json'
            in_file.write_text(json.dumps(batch, ensure_ascii=False), encoding='utf-8')
            proc = subprocess.run(
                ['node', str(RENDER_MJS), '--input', str(in_file), '--output', str(out_file)],
                capture_output=True,
                text=True,
                check=False,
            )
            if proc.returncode != 0:
                raise RuntimeError(f'MathJax batch render failed: {proc.stderr or proc.stdout}')
            rendered = json.loads(out_file.read_text(encoding='utf-8'))
        self._cache.update(rendered)
        self._pending.clear()
        self.cache_path.parent.mkdir(parents=True, exist_ok=True)
        self.cache_path.write_text(json.dumps(self._cache, ensure_ascii=False, indent=2), encoding='utf-8')

    def get(
        self,
        source: str,
        font_pt: float = 8.6,
        color: str = '#22303E',
        display: bool = False,
        role: str | None = None,
    ) -> MathGlyphMetrics:
        actual_role = role or ('display_equation' if display else 'inline_symbol')
        key = self.register(source, font_pt=font_pt, color=color, display=display, role=actual_role)
        if key not in self._cache:
            self.flush()
        raw = self._cache[key]
        return MathGlyphMetrics(
            source=source.strip(),
            font_pt=float(font_pt),
            color=color,
            display=bool(display),
            role=actual_role,
            units_per_mm=self.units_per_mm,
            w=float(raw['w']),
            h=float(raw['h']),
            baseline=float(raw['baseline']),
            view_box=tuple(float(v) for v in raw['viewBox']),
            ink_bounds=dict(raw.get('inkBounds', {})),
            markup=str(raw['markup']),
        )
