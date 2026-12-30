#!/usr/bin/env python3
"""Enhance Platane/snk SVG outputs to match the @ByteBySway obsidian/cyan design system."""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

THEMES = {
    "dark": {
        "bg": "#090b10",
        "border": "#1e293b",
        "grid_empty": "#131926",
        "grid_stroke": "rgba(148,163,184,0.07)",
        "dots": ["#131926", "#0c4a6e", "#0284c7", "#38bdf8", "#a5f3fc"],
        "snake": "#38bdf8",
        "snake_glow": "#38bdf8",
        "snake_stroke": "#e0f2fe",
        "label_color": "#94a3b8",
        "muted_color": "#64748b",
        "accent": "#38bdf8",
        "glow_std": "2.2",
        "glow_opacity": "0.75",
        "ambient_opacity": "0.10",
        "line_opacity": "0.50",
    },
    "light": {
        "bg": "#ffffff",
        "border": "#e2e8f0",
        "grid_empty": "#f1f5f9",
        "grid_stroke": "rgba(15,23,42,0.06)",
        "dots": ["#f1f5f9", "#bae6fd", "#38bdf8", "#0284c7", "#0c4a6e"],
        "snake": "#0284c7",
        "snake_glow": "#38bdf8",
        "snake_stroke": "#0c4a6e",
        "label_color": "#334155",
        "muted_color": "#64748b",
        "accent": "#0284c7",
        "glow_std": "1.1",
        "glow_opacity": "0.30",
        "ambient_opacity": "0.06",
        "line_opacity": "0.35",
    },
}


def enhance(input_path: Path, output_path: Path, mode: str) -> None:
    t = THEMES[mode]
    svg = input_path.read_text(encoding="utf-8")

    vb_match = re.search(r'viewBox="([^"]+)"', svg)
    if not vb_match:
        raise ValueError(f"No viewBox found in {input_path}")
    vx, vy, vw, vh = [float(x) for x in vb_match.group(1).split()]

    pad_x, pad_top, pad_bottom = 22.0, 26.0, 14.0
    nx = vx - pad_x
    ny = vy - pad_top
    nw = vw + pad_x * 2
    nh = vh + pad_top + pad_bottom

    # 1. Replace root CSS variables with cohesive obsidian/cyan palette
    new_vars = (
        f":root{{"
        f"--cb:{t['grid_stroke']};"
        f"--cs:{t['snake']};"
        f"--ce:{t['grid_empty']};"
        f"--c0:{t['dots'][0]};"
        f"--c1:{t['dots'][1]};"
        f"--c2:{t['dots'][2]};"
        f"--c3:{t['dots'][3]};"
        f"--c4:{t['dots'][4]}"
        f"}}"
    )
    svg = re.sub(r":root\{[^}]*\}", new_vars, svg, count=1)

    # 2. Polish styling while preserving Platane/snk tapered snake segment radii
    extra_css = (
        f".s{{filter:url(#snk-glow);stroke:{t['snake_stroke']};stroke-width:0.3px}}"
        f".snk-card{{fill:{t['bg']};stroke:{t['border']};stroke-width:1px}}"
        f".snk-label{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif;"
        f"font-size:10px;font-weight:600;letter-spacing:0.12em;fill:{t['label_color']}}}"
        f".snk-muted{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif;"
        f"font-size:9px;font-weight:500;letter-spacing:0.06em;fill:{t['muted_color']}}}"
    )
    svg = svg.replace("</style>", extra_css + "</style>", 1)

    # 3. Expand viewBox/width/height for outer luxury card frame
    svg = re.sub(
        r'<svg\s+viewBox="[^"]+"\s+width="[^"]+"\s+height="[^"]+"',
        f'<svg viewBox="{nx:g} {ny:g} {nw:g} {nh:g}" width="{int(nw)}" height="{int(nh)}"',
        svg,
        count=1,
    )

    # 4. Build right-aligned minimal Less ... More legend
    legend_right = nx + nw - 24
    legend_y = ny + 18
    legend_boxes = []
    box_size = 9
    box_gap = 3
    total_boxes_w = 5 * box_size + 4 * box_gap
    start_x = legend_right - 34 - total_boxes_w
    for idx, color in enumerate(t["dots"]):
        bx = start_x + idx * (box_size + box_gap)
        legend_boxes.append(
            f'<rect x="{bx:g}" y="{legend_y - 7:g}" width="{box_size}" height="{box_size}" '
            f'rx="2" ry="2" fill="{color}" stroke="{t["grid_stroke"]}" stroke-width="0.75"/>'
        )
    legend_svg = (
        f'<text class="snk-muted" x="{start_x - 6:g}" y="{legend_y + 1:g}" text-anchor="end">Less</text>'
        + "".join(legend_boxes)
        + f'<text class="snk-muted" x="{start_x + total_boxes_w + 6:g}" y="{legend_y + 1:g}" text-anchor="start">More</text>'
    )

    # 5. Build defs (glow filter, subtle ambient top light, hairline horizon highlight) + card header
    backdrop = (
        f'<defs>'
        f'<filter id="snk-glow" x="-45%" y="-45%" width="190%" height="190%">'
        f'<feGaussianBlur in="SourceGraphic" stdDeviation="{t["glow_std"]}" result="blur"/>'
        f'<feFlood flood-color="{t["snake_glow"]}" flood-opacity="{t["glow_opacity"]}" result="color"/>'
        f'<feComposite in="color" in2="blur" operator="in" result="glow"/>'
        f'<feMerge><feMergeNode in="glow"/><feMergeNode in="SourceGraphic"/></feMerge>'
        f'</filter>'
        f'<radialGradient id="snk-ambient" cx="50%" cy="0%" r="75%">'
        f'<stop offset="0%" stop-color="{t["accent"]}" stop-opacity="{t["ambient_opacity"]}"/>'
        f'<stop offset="100%" stop-color="{t["accent"]}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<linearGradient id="snk-frame-glow" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{t["accent"]}" stop-opacity="0"/>'
        f'<stop offset="50%" stop-color="{t["accent"]}" stop-opacity="{t["line_opacity"]}"/>'
        f'<stop offset="100%" stop-color="{t["accent"]}" stop-opacity="0"/>'
        f'</linearGradient>'
        f'</defs>'
        f'<rect class="snk-card" x="{nx + 0.5:g}" y="{ny + 0.5:g}" width="{nw - 1:g}" height="{nh - 1:g}" rx="12" ry="12"/>'
        f'<rect x="{nx + 0.5:g}" y="{ny + 0.5:g}" width="{nw - 1:g}" height="{nh - 1:g}" rx="12" ry="12" fill="url(#snk-ambient)"/>'
        f'<line x1="{nx + 40:g}" y1="{ny + 0.5:g}" x2="{nx + nw - 40:g}" y2="{ny + 0.5:g}" stroke="url(#snk-frame-glow)" stroke-width="1"/>'
        f'<circle cx="{nx + 24:g}" cy="{legend_y - 2.5:g}" r="3" fill="{t["accent"]}" opacity="0.95"/>'
        f'<text class="snk-label" x="{nx + 35:g}" y="{legend_y + 1:g}">CONTRIBUTION ACTIVITY · @BYTEBYSWAY</text>'
        + legend_svg
    )

    style_end = svg.find("</style>")
    if style_end == -1:
        raise ValueError("No </style> tag found in SVG")
    insert_at = style_end + len("</style>")
    svg = svg[:insert_at] + backdrop + svg[insert_at:]

    # 6. Strict XML integrity check
    ET.fromstring(svg)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(svg, encoding="utf-8")
    print(f"Enhanced [{mode}] {output_path} ({len(svg)} bytes, {int(nw)}x{int(nh)})")


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[3] not in THEMES:
        print("Usage: enhance_snake.py <input.svg> <output.svg> <dark|light>", file=sys.stderr)
        sys.exit(2)
    enhance(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
