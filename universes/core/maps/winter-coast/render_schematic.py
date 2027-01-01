#!/usr/bin/env python3
"""
Генератор чистой векторной схематичной карты Черноморозья и окрестностей (прототип: Батуми — Гонио — Сарпи).

Проецирует реальные координаты (lon, lat) в чистый A4 Landscape SVG (1600x1131)
и рендерит через локальный Google Chrome headless в PNG (3200x2262), PDF (1 лист A4 Landscape) и HTML.

Режимы (--mode):
  players   — чистая схема для стола (без спойлеров)
  gm        — мастерская схема для 2 ГМов (маршрут банды, зоны, Инцидент, шпаргалка)
  ref       — схема с полупрозрачными подсказками реальных прототипов (Батуми, Гонио, Сарпи, Мтирала...)
  blueprint — чистый рельеф без подписей (заготовка под будущую художественную «покраску»)
"""

from __future__ import annotations

import argparse
import html
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


CHROME_CANDIDATES = [
    os.environ.get("CHROME_PATH"),
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    shutil.which("google-chrome"),
    shutil.which("chromium"),
]


def find_chrome() -> Optional[str]:
    for cand in CHROME_CANDIDATES:
        if cand and Path(cand).is_file():
            return str(cand)
    return None


class Projector:
    def __init__(self, proj: Dict[str, Any]) -> None:
        self.lon_min = float(proj["lon_min"])
        self.lon_max = float(proj["lon_max"])
        self.lat_min = float(proj["lat_min"])
        self.lat_max = float(proj["lat_max"])
        fr = proj["frame"]
        self.fx = float(fr["x"])
        self.fy = float(fr["y"])
        self.fw = float(fr["w"])
        self.fh = float(fr["h"])

    def xy(self, lon: float, lat: float) -> Tuple[float, float]:
        u = (lon - self.lon_min) / (self.lon_max - self.lon_min)
        v = (self.lat_max - lat) / (self.lat_max - self.lat_min)
        return (self.fx + u * self.fw, self.fy + v * self.fh)

    def pts(self, pairs: List[List[float]]) -> List[Tuple[float, float]]:
        return [self.xy(p[0], p[1]) for p in pairs]


def catmull_rom_path(pts: List[Tuple[float, float]], closed: bool = False, tension: float = 0.5) -> str:
    if not pts:
        return ""
    if len(pts) == 1:
        return f"M {pts[0][0]:.1f},{pts[0][1]:.1f}"
    if len(pts) == 2:
        return f"M {pts[0][0]:.1f},{pts[0][1]:.1f} L {pts[1][0]:.1f},{pts[1][1]:.1f}"

    p = list(pts)
    if closed:
        p = [pts[-1]] + p + [pts[0], pts[1]]
    else:
        p = [pts[0]] + p + [pts[-1]]

    d = [f"M {p[1][0]:.1f},{p[1][1]:.1f}"]
    end_idx = len(p) - 2
    for i in range(1, end_idx):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        c1x = p1[0] + (p2[0] - p0[0]) * tension / 3.0
        c1y = p1[1] + (p2[1] - p0[1]) * tension / 3.0
        c2x = p2[0] - (p3[0] - p1[0]) * tension / 3.0
        c2y = p2[1] - (p3[1] - p1[1]) * tension / 3.0
        d.append(f"C {c1x:.1f},{c1y:.1f} {c2x:.1f},{c2y:.1f} {p2[0]:.1f},{p2[1]:.1f}")
    if closed:
        d.append("Z")
    return " ".join(d)


def draw_mountain_chevron(x: float, y: float, scale: float = 1.0) -> str:
    w = 24.0 * scale
    h = 20.0 * scale
    # Классический гравюрный пик: левый освещённый склон белый, правый с косой штриховкой
    left = f"M {x - w:.1f},{y + h*0.45:.1f} L {x:.1f},{y - h:.1f} L {x - w*0.08:.1f},{y + h*0.45:.1f} Z"
    right = f"M {x:.1f},{y - h:.1f} L {x + w:.1f},{y + h*0.45:.1f} L {x - w*0.08:.1f},{y + h*0.45:.1f} Z"
    ridge = f"M {x - w:.1f},{y + h*0.45:.1f} L {x:.1f},{y - h:.1f} L {x + w:.1f},{y + h*0.45:.1f}"
    mid = f"M {x:.1f},{y - h:.1f} L {x - w*0.08:.1f},{y + h*0.45:.1f}"
    hatch = []
    for k in (0.28, 0.52, 0.76):
        hx1 = x + w * k * 0.18
        hy1 = y - h + h * 1.45 * k
        hx2 = x + w * k
        hy2 = y - h + h * 1.45 * k + 1.5 * scale
        hatch.append(f'<line x1="{hx1:.1f}" y1="{hy1:.1f}" x2="{hx2:.1f}" y2="{hy2:.1f}" stroke="#5b6d7c" stroke-width="{0.9*scale:.2f}" opacity="0.65"/>')
    return (
        f'<g class="mtn">'
        f'<path d="{left}" fill="#fdfcf9" opacity="0.92"/>'
        f'<path d="{right}" fill="#cfd9e0" opacity="0.88"/>'
        f'{"".join(hatch)}'
        f'<path d="{ridge}" fill="none" stroke="#364857" stroke-width="{1.5*scale:.2f}" stroke-linejoin="round"/>'
        f'<path d="{mid}" fill="none" stroke="#475b6b" stroke-width="{1.0*scale:.2f}"/>'
        f"</g>"
    )


def draw_pine_cluster(proj: Projector, lon: float, lat: float, count: int, spread: float, seed: int) -> str:
    trees: List[str] = []
    # Детерминированное распределение ёлочек без random
    for i in range(count):
        ang = (seed * 1.7 + i * 2.399963)
        rad = spread * (0.25 + 0.75 * math.sqrt((i + 0.5) / count))
        tlon = lon + math.cos(ang) * rad * 1.15
        tlat = lat + math.sin(ang) * rad * 0.72
        x, y = proj.xy(tlon, tlat)
        s = 0.85 + ((i * 37 + seed) % 5) * 0.08
        trees.append(
            f'<g transform="translate({x:.1f},{y:.1f}) scale({s:.2f})">'
            f'<path d="M 0,-11 L -5.5,0 L -2.5,0 L -6.5,7 L 6.5,7 L 2.5,0 L 5.5,0 Z" fill="#6f8d7c" stroke="#2c4438" stroke-width="0.9" stroke-linejoin="round"/>'
            f'<path d="M 0,-11 L -3,-4 L 0,-5 L 3,-4 Z" fill="#f7f9fa" opacity="0.9"/>'
            f'<line x1="0" y1="7" x2="0" y2="9.5" stroke="#3b3026" stroke-width="1.3"/>'
            f"</g>"
        )
    return "".join(trees)


def draw_trapped_ship(x: float, y: float) -> str:
    return (
        f'<g transform="translate({x:.1f},{y:.1f})">'
        f'<ellipse cx="0" cy="6" rx="14" ry="5" fill="#f4f9fc" stroke="#7ea2ba" stroke-width="0.9" stroke-dasharray="3,2"/>'
        f'<path d="M -9,3 L -6,7 L 6,7 L 10,2 Z" fill="#6f4c31" stroke="#281b12" stroke-width="1.0"/>'
        f'<line x1="0" y1="3" x2="0" y2="-11" stroke="#281b12" stroke-width="1.2"/>'
        f'<path d="M 0,-10 L 8,-4 L 0,-2 Z" fill="#faf5e8" stroke="#423428" stroke-width="0.8"/>'
        f'<path d="M -1,-8 L -6,-3 L -1,-2 Z" fill="#ede4d2" stroke="#423428" stroke-width="0.7"/>'
        f"</g>"
    )


def draw_batumi_footprint(x: float, y: float) -> str:
    """Узнаваемый схематичный план городка на мысу Крюк с маяком и причалами."""
    return (
        f'<g transform="translate({x:.1f},{y:.1f})">'
        # Тёплый силуэт городских кварталов на мысу
        f'<path d="M -22,-6 Q -18,-18 -4,-18 L 12,-14 L 18,4 L 6,16 L -14,12 Z" '
        f'fill="#efe1c6" stroke="#7c5632" stroke-width="1.4" stroke-dasharray="4,2" opacity="0.92"/>'
        # Маленькие домики
        f'<rect x="-12" y="-7" width="8" height="6" fill="#c98e54" stroke="#3e2716" stroke-width="0.9"/>'
        f'<rect x="-1" y="-10" width="9" height="6" fill="#c98e54" stroke="#3e2716" stroke-width="0.9"/>'
        f'<rect x="-9" y="2" width="8" height="6" fill="#b87c45" stroke="#3e2716" stroke-width="0.9"/>'
        f'<rect x="3" y="0" width="9" height="7" fill="#c98e54" stroke="#3e2716" stroke-width="0.9"/>'
        # Маяк на кончике мыса (северо-западный выступ)
        f'<g transform="translate(-14,-15)">'
        f'<polygon points="-2.5,5 2.5,5 1.5,-5 -1.5,-5" fill="#fffdf8" stroke="#2b1e14" stroke-width="1"/>'
        f'<circle cx="0" cy="-6.5" r="2.2" fill="#e6a229" stroke="#754708" stroke-width="0.7"/>'
        f"</g>"
        # Деревянные причалы в восточной защищённой бухте
        f'<line x1="17" y1="-8" x2="29" y2="-13" stroke="#5c4028" stroke-width="2.2"/>'
        f'<line x1="18" y1="-1" x2="31" y2="-3" stroke="#5c4028" stroke-width="2.2"/>'
        f"</g>"
    )


def draw_city_detail_base(proj: Projector, detail: Dict[str, Any]) -> str:
    """Рисует наземную часть плана города (внутри land-clip): кварталы, парк, пруд, улицы, площади."""
    out: List[str] = ['<g class="city-detail-base">']

    for q in detail.get("quarters", []):
        pts = proj.pts(q["points"])
        d = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z"
        fill = q.get("fill", "#ecdcc1")
        stroke = q.get("stroke", "#a88d67")
        out.append(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="0.95" opacity="0.94"/>')

    if detail.get("park_polygon"):
        ppts = proj.pts(detail["park_polygon"])
        pd = catmull_rom_path(ppts, closed=True, tension=0.45)
        out.append(f'<path d="{pd}" fill="#d6e3d3" stroke="#7c997d" stroke-width="1.1" opacity="0.92"/>')
    if detail.get("park_lake"):
        lk = detail["park_lake"]
        lx, ly = proj.xy(lk["lon"], lk["lat"])
        out.append(
            f'<ellipse cx="{lx:.1f}" cy="{ly:.1f}" rx="{lk["rx"]}" ry="{lk["ry"]}" '
            f'transform="rotate({lk.get("rot", 0)} {lx:.1f} {ly:.1f})" '
            f'fill="#cce2f0" stroke="#5381a1" stroke-width="1.4"/>'
        )
        out.append(f'<path d="M {lx-6:.1f},{ly-2:.1f} L {lx+2:.1f},{ly+1:.1f} L {lx+7:.1f},{ly-3:.1f}" fill="none" stroke="#ffffff" stroke-width="0.9" opacity="0.85"/>')

    for st in detail.get("streets", []):
        spts = proj.pts(st["points"])
        sd = catmull_rom_path(spts, closed=False, tension=0.35)
        kind = st.get("kind", "lane")
        if kind == "boulevard":
            out.append(f'<path d="{sd}" fill="none" stroke="#9eb89e" stroke-width="6.8" stroke-linecap="round" opacity="0.58"/>')
            out.append(f'<path d="{sd}" fill="none" stroke="#faf7ef" stroke-width="2.7" stroke-linecap="round"/>')
            out.append(f'<path d="{sd}" fill="none" stroke="#4f7556" stroke-width="1.25" stroke-dasharray="4,3" stroke-linecap="round"/>')
        elif kind == "avenue":
            out.append(f'<path d="{sd}" fill="none" stroke="#fbf9f3" stroke-width="4.5" stroke-linecap="round"/>')
            out.append(f'<path d="{sd}" fill="none" stroke="#7d5935" stroke-width="2.15" stroke-linecap="round"/>')
        else:
            out.append(f'<path d="{sd}" fill="none" stroke="#fbf8f0" stroke-width="2.4" stroke-linecap="round"/>')
            out.append(f'<path d="{sd}" fill="none" stroke="#9e8260" stroke-width="1.15" stroke-linecap="round"/>')

    for pl in detail.get("plazas", []):
        px, py = proj.xy(pl["lon"], pl["lat"])
        r = pl.get("r", 7)
        out.append(f'<rect x="{px-r:.1f}" y="{py-r*0.8:.1f}" width="{r*2:.1f}" height="{r*1.6:.1f}" rx="2" fill="#f7eedb" stroke="#6b4b2a" stroke-width="1.25"/>')

    out.append("</g>")
    return "".join(out)


def draw_city_detail_overlay(proj: Projector, detail: Dict[str, Any], is_blueprint: bool, show_ref: bool) -> str:
    """Рисует выступающие причалы, маяк и подписи улиц (поверх land-clip, без обрезки на берегу)."""
    out: List[str] = ['<g class="city-detail-overlay">']

    for pr in detail.get("piers", []):
        x1, y1 = proj.xy(pr[0][0], pr[0][1])
        x2, y2 = proj.xy(pr[1][0], pr[1][1])
        out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#593c24" stroke-width="3.2" stroke-linecap="round"/>')

    if detail.get("lighthouse"):
        lh = detail["lighthouse"]
        lx, ly = proj.xy(lh["lon"], lh["lat"])
        out.append(
            f'<g transform="translate({lx:.1f},{ly:.1f})">'
            f'<circle r="12" fill="#f5c65d" opacity="0.28"/>'
            f'<polygon points="-3.8,7 3.8,7 2.2,-7 -2.2,-7" fill="#fffdf8" stroke="#241910" stroke-width="1.2"/>'
            f'<line x1="-2.8" y1="0" x2="2.8" y2="0" stroke="#9c2b23" stroke-width="1.6"/>'
            f'<circle cx="0" cy="-9" r="3.0" fill="#e8a427" stroke="#6b4008" stroke-width="0.9"/>'
            f"</g>"
        )

    if not is_blueprint:
        for lb in detail.get("labels", []):
            lx, ly = proj.xy(lb["lon"], lb["lat"])
            rot = lb.get("rotate", 0)
            sz = lb.get("size", 9.6)
            col = lb.get("color", "#4a3826")
            tf = f' transform="rotate({rot} {lx:.1f} {ly:.1f})"' if rot else ""
            out.append(
                f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="{lb.get("anchor", "middle")}"{tf} '
                f'font-family="\'PT Sans\', sans-serif" font-size="{sz:.1f}" font-weight="700" font-style="italic" '
                f'fill="{col}" class="halo">{html.escape(lb["text"])}</text>'
            )
            if show_ref and lb.get("real_ref"):
                rtxt = f'≈ {lb["real_ref"]}'
                out.append(
                    f'<text x="{lx:.1f}" y="{ly + 11.5:.1f}" text-anchor="{lb.get("anchor", "middle")}"{tf} '
                    f'font-family="\'PT Sans\', sans-serif" font-size="8.8" font-weight="700" '
                    f'fill="#0f5e6e" class="halo">{html.escape(rtxt)}</text>'
                )

    out.append("</g>")
    return "".join(out)


def draw_gonio_square_fort(x: float, y: float, scale: float = 1.0) -> str:
    """Узнаваемый силуэт прямоугольной крепости с башнями по периметру (Гонио-Апсарос)."""
    w, h = 34 * scale, 26 * scale
    towers = [
        (-w/2, -h/2), (-w/6, -h/2), (w/6, -h/2), (w/2, -h/2),
        (-w/2, 0),                               (w/2, 0),
        (-w/2, h/2),  (-w/6, h/2),  (w/6, h/2),  (w/2, h/2),
    ]
    ts = 5.8 * scale
    t_svg = "".join(
        f'<rect x="{tx - ts/2:.1f}" y="{ty - ts/2:.1f}" width="{ts:.1f}" height="{ts:.1f}" fill="#d8cbb8" stroke="#2e241b" stroke-width="{1.15*scale:.2f}"/>'
        for tx, ty in towers
    )
    return (
        f'<g transform="translate({x:.1f},{y:.1f}) rotate(-6)">'
        f'<rect x="{-w/2:.1f}" y="{-h/2:.1f}" width="{w:.1f}" height="{h:.1f}" fill="#f3ead9" stroke="#2e241b" stroke-width="{2.5*scale:.2f}"/>'
        f'<rect x="{-w/2+3.5*scale:.1f}" y="{-h/2+3.5*scale:.1f}" width="{w-7*scale:.1f}" height="{h-7*scale:.1f}" fill="none" stroke="#85735c" stroke-width="0.9" stroke-dasharray="2.5,2"/>'
        f'{t_svg}'
        f"</g>"
    )


def draw_marker_icon(icon: str, x: float, y: float, highlight: bool = False) -> str:
    ring_col = "#9c2b23" if highlight else "#1f3548"
    bg = "#fff7e3" if highlight else "#fcfbf8"
    r = 11.5 if highlight else 9.5

    if icon == "town":
        return (
            f'<g transform="translate({x:.1f},{y:.1f})">'
            f'<circle r="{r + 2:.1f}" fill="{bg}" stroke="{ring_col}" stroke-width="2.2"/>'
            f'<circle r="{r - 1.5:.1f}" fill="none" stroke="{ring_col}" stroke-width="0.8" stroke-dasharray="2,1.5"/>'
            f'<path d="M -5,4 L -5,-2 L 0,-6.5 L 5,-2 L 5,4 Z" fill="{ring_col}"/>'
            f'<rect x="-1.5" y="0" width="3" height="4" fill="{bg}"/>'
            f"</g>"
        )
    if icon == "fort_square":
        # Небольшой акцент-значок поверх уже нарисованного плана крепости
        return (
            f'<g transform="translate({x:.1f},{y:.1f})">'
            f'<circle r="4.5" fill="#9c2b23" stroke="#fff7e3" stroke-width="1.6"/>'
            f"</g>"
        )
    if icon == "tavern":
        return (
            f'<g transform="translate({x:.1f},{y:.1f})">'
            f'<circle r="{r:.1f}" fill="#fdf2dc" stroke="#8f4f12" stroke-width="1.8"/>'
            f'<rect x="-4.5" y="-3.5" width="7" height="7.5" rx="1" fill="#8f4f12"/>'
            f'<path d="M 2.5,-2 C 6,-2 6,2.5 2.5,2.5" fill="none" stroke="#8f4f12" stroke-width="1.5"/>'
            f'<path d="M -3.5,-5 Q -1,-7 1.5,-5" fill="none" stroke="#c78328" stroke-width="1.2"/>'
            f"</g>"
        )
    if icon == "port":
        return (
            f'<g transform="translate({x:.1f},{y:.1f})">'
            f'<circle r="{r:.1f}" fill="#eaf3f8" stroke="#1d4d73" stroke-width="1.8"/>'
            f'<line x1="0" y1="-5" x2="0" y2="5" stroke="#1d4d73" stroke-width="1.6"/>'
            f'<line x1="-3.5" y1="-2" x2="3.5" y2="-2" stroke="#1d4d73" stroke-width="1.4"/>'
            f'<path d="M -5,1.5 Q 0,6.5 5,1.5" fill="none" stroke="#1d4d73" stroke-width="1.6"/>'
            f"</g>"
        )
    if icon == "bridge":
        return (
            f'<g transform="translate({x:.1f},{y:.1f})">'
            f'<circle r="{r:.1f}" fill="{bg}" stroke="#59422c" stroke-width="1.8"/>'
            f'<path d="M -6,2 L -6,-2 L 6,-2 L 6,2 M -5,2 Q 0,-3 5,2" fill="none" stroke="#59422c" stroke-width="1.7"/>'
            f"</g>"
        )
    if icon == "arch_bridge":
        return (
            f'<g transform="translate({x:.1f},{y:.1f})">'
            f'<circle r="{r + 0.5:.1f}" fill="#fbf5e8" stroke="#6b421f" stroke-width="1.9"/>'
            f'<path d="M -6.5,3.5 Q 0,-5.5 6.5,3.5" fill="none" stroke="#6b421f" stroke-width="2.1"/>'
            f'<path d="M -6.5,0 Q 0,-7.5 6.5,0" fill="none" stroke="#6b421f" stroke-width="1.1"/>'
            f"</g>"
        )
    if icon == "pass":
        return (
            f'<g transform="translate({x:.1f},{y:.1f})">'
            f'<circle r="{r + 0.5:.1f}" fill="#fff4f2" stroke="#8f2920" stroke-width="1.9"/>'
            f'<path d="M -5,-4.5 Q -1.5,0 -5,4.5 M 5,-4.5 Q 1.5,0 5,4.5" fill="none" stroke="#8f2920" stroke-width="2.0" stroke-linecap="round"/>'
            f"</g>"
        )
    if icon == "ruins":
        return (
            f'<g transform="translate({x:.1f},{y:.1f})">'
            f'<circle r="{r:.1f}" fill="{bg}" stroke="#4b555f" stroke-width="1.7"/>'
            f'<path d="M -5,4 L -5,-3 L -2.5,-3 L -2.5,-1 L 0,-1 L 0,-4.5 L 4.5,-4.5 L 4.5,4 Z" fill="#4b555f"/>'
            f"</g>"
        )
    if icon == "forest_lodge":
        return (
            f'<g transform="translate({x:.1f},{y:.1f})">'
            f'<circle r="{r:.1f}" fill="#eef5f0" stroke="#2d5940" stroke-width="1.8"/>'
            f'<path d="M 0,-5.5 L -5,1 L -2,1 L -5.5,5 L 5.5,5 L 2,1 L 5,1 Z" fill="#2d5940"/>'
            f"</g>"
        )
    if icon == "watchtower":
        return (
            f'<g transform="translate({x:.1f},{y:.1f})">'
            f'<circle r="{r:.1f}" fill="{bg}" stroke="#3b4d5e" stroke-width="1.7"/>'
            f'<path d="M -3.5,5 L -2.5,-3 L 2.5,-3 L 3.5,5 Z M -4.5,-3 L 0,-6.5 L 4.5,-3 Z" fill="#3b4d5e"/>'
            f"</g>"
        )
    if icon == "mine":
        return (
            f'<g transform="translate({x:.1f},{y:.1f})">'
            f'<circle r="{r:.1f}" fill="#f6f2ea" stroke="#524334" stroke-width="1.8"/>'
            f'<path d="M -5,4 L -5,-1 A 5,5 0 0 1 5,-1 L 5,4 Z" fill="#524334"/>'
            f'<path d="M -2.5,4 L -2.5,0 A 2.5,2.5 0 0 1 2.5,0 L 2.5,4 Z" fill="#f6f2ea"/>'
            f"</g>"
        )
    if icon == "peak":
        return (
            f'<g transform="translate({x:.1f},{y:.1f})">'
            f'<circle r="{r:.1f}" fill="#eef4f8" stroke="#2d475c" stroke-width="1.7"/>'
            f'<polygon points="0,-5.5 -5.5,4.5 5.5,4.5" fill="#2d475c"/>'
            f'<polygon points="0,-5.5 -2,-1.5 0,-2.3 2,-1.5" fill="#ffffff"/>'
            f"</g>"
        )
    if icon == "ambush":
        return (
            f'<g transform="translate({x:.1f},{y:.1f})">'
            f'<circle r="8.5" fill="#fff0ef" stroke="#b5261e" stroke-width="1.9"/>'
            f'<line x1="-4" y1="-4" x2="4" y2="4" stroke="#b5261e" stroke-width="1.8"/>'
            f'<line x1="4" y1="-4" x2="-4" y2="4" stroke="#b5261e" stroke-width="1.8"/>'
            f"</g>"
        )
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="#24384a"/>'


def draw_compass(cx: float, cy: float) -> str:
    return f"""
    <g transform="translate({cx:.1f},{cy:.1f})">
      <circle r="40" fill="#faf7f0" fill-opacity="0.88" stroke="#334a5e" stroke-width="1.2"/>
      <circle r="34" fill="none" stroke="#6f8799" stroke-width="0.8" stroke-dasharray="3,2"/>
      <polygon points="0,-31 5,-5 0,0" fill="#1e364a"/>
      <polygon points="0,-31 -5,-5 0,0" fill="#dbe6ee" stroke="#1e364a" stroke-width="0.9"/>
      <polygon points="0,31 5,5 0,0" fill="#dbe6ee" stroke="#1e364a" stroke-width="0.9"/>
      <polygon points="0,31 -5,5 0,0" fill="#526c80"/>
      <polygon points="31,0 5,5 0,0" fill="#1e364a"/>
      <polygon points="31,0 5,-5 0,0" fill="#dbe6ee" stroke="#1e364a" stroke-width="0.9"/>
      <polygon points="-31,0 -5,-5 0,0" fill="#1e364a"/>
      <polygon points="-31,0 -5,5 0,0" fill="#dbe6ee" stroke="#1e364a" stroke-width="0.9"/>
      <circle r="3.5" fill="#b3842b" stroke="#1e364a" stroke-width="1"/>
      <text x="0" y="-44" text-anchor="middle" font-family="'PT Serif', Georgia, serif" font-size="13" font-weight="700" fill="#1e364a" class="halo">С</text>
      <text x="0" y="54" text-anchor="middle" font-family="'PT Serif', Georgia, serif" font-size="12" font-weight="700" fill="#465f73" class="halo">Ю</text>
      <text x="-47" y="4" text-anchor="middle" font-family="'PT Serif', Georgia, serif" font-size="12" font-weight="700" fill="#465f73" class="halo">З</text>
      <text x="47" y="4" text-anchor="middle" font-family="'PT Serif', Georgia, serif" font-size="12" font-weight="700" fill="#465f73" class="halo">В</text>
    </g>
    """


def draw_scale_bar(x: float, y: float, proj: Projector, km_total: float = 10.0, caption: Optional[str] = None) -> str:
    # 1° lon ≈ 83 км
    x0, _ = proj.xy(proj.lon_min, 41.62)
    x1, _ = proj.xy(proj.lon_min + (km_total / 83.0), 41.62)
    w = x1 - x0
    seg = w / 4.0
    bars = []
    for i in range(4):
        fill = "#1f3649" if i % 2 == 0 else "#fbf9f3"
        bars.append(f'<rect x="{x + i*seg:.1f}" y="{y:.1f}" width="{seg:.1f}" height="8" fill="{fill}" stroke="#1f3649" stroke-width="1.1"/>')
    title = caption or f"≈ {km_total:g} вёрст · ~2,5 часа по снегу (1 ч на санях)"
    half = km_total / 2.0
    half_str = f"{half:g}".replace(".", ",")
    tot_str = f"{km_total:g}".replace(".", ",")
    return f"""
    <g>
      <rect x="{x - 14:.1f}" y="{y - 26:.1f}" width="{max(w + 28, 290):.1f}" height="56" rx="5" fill="#faf7f0" fill-opacity="0.92" stroke="#8b9aa6" stroke-width="1.1"/>
      <text x="{x + max(w, 262)/2:.1f}" y="{y - 9:.1f}" text-anchor="middle" font-family="'PT Sans', sans-serif" font-size="11.2" font-weight="700" fill="#1e3447">{html.escape(title)}</text>
      {"".join(bars)}
      <text x="{x:.1f}" y="{y + 21:.1f}" text-anchor="middle" font-family="'PT Sans', sans-serif" font-size="10" fill="#455a6b">0</text>
      <text x="{x + w/2:.1f}" y="{y + 21:.1f}" text-anchor="middle" font-family="'PT Sans', sans-serif" font-size="10" fill="#455a6b">{half_str}</text>
      <text x="{x + w:.1f}" y="{y + 21:.1f}" text-anchor="middle" font-family="'PT Sans', sans-serif" font-size="10" fill="#455a6b">{tot_str} вёрст</text>
    </g>
    """


def render_svg(data: Dict[str, Any], mode: str) -> str:
    proj = Projector(data["projection"])
    fr = data["projection"]["frame"]
    fx, fy, fw, fh = fr["x"], fr["y"], fr["w"], fr["h"]
    meta = data["meta"]
    is_blueprint = mode == "blueprint"
    show_gm = mode == "gm"
    show_ref = mode == "ref"

    parts: List[str] = []

    # 1. Внешняя рамка + координатная сетка А–Ж / 1–5 по бордюру
    parts.append(f'<rect x="0" y="0" width="1600" height="1131" fill="#ede8dc"/>')
    parts.append(f'<rect x="12" y="12" width="1576" height="1107" fill="none" stroke="#263b4d" stroke-width="2.2"/>')
    parts.append(f'<rect x="17" y="17" width="1566" height="1097" fill="none" stroke="#7d909e" stroke-width="0.9"/>')

    cols = ["А", "Б", "В", "Г", "Д", "Е", "Ж", "З"]
    rows = ["1", "2", "3", "4", "5", "6"]
    col_w = fw / len(cols)
    row_h = fh / len(rows)
    if not is_blueprint:
        for idx, label in enumerate(cols):
            cx = fx + (idx + 0.5) * col_w
            parts.append(f'<text x="{cx:.1f}" y="30" text-anchor="middle" font-family="\'PT Sans\', sans-serif" font-size="11" font-weight="700" fill="#3a5163">{label}</text>')
            parts.append(f'<text x="{cx:.1f}" y="1113" text-anchor="middle" font-family="\'PT Sans\', sans-serif" font-size="11" font-weight="700" fill="#3a5163">{label}</text>')
            if idx > 0:
                gx = fx + idx * col_w
                parts.append(f'<line x1="{gx:.1f}" y1="17" x2="{gx:.1f}" y2="{fy:.1f}" stroke="#7d909e" stroke-width="0.8"/>')
                parts.append(f'<line x1="{gx:.1f}" y1="{fy+fh:.1f}" x2="{gx:.1f}" y2="1114" stroke="#7d909e" stroke-width="0.8"/>')
        for idx, label in enumerate(rows):
            cy = fy + (idx + 0.5) * row_h + 4
            parts.append(f'<text x="26" y="{cy:.1f}" text-anchor="middle" font-family="\'PT Sans\', sans-serif" font-size="11" font-weight="700" fill="#3a5163">{label}</text>')
            parts.append(f'<text x="1574" y="{cy:.1f}" text-anchor="middle" font-family="\'PT Sans\', sans-serif" font-size="11" font-weight="700" fill="#3a5163">{label}</text>')
            if idx > 0:
                gy = fy + idx * row_h
                parts.append(f'<line x1="17" y1="{gy:.1f}" x2="{fx:.1f}" y2="{gy:.1f}" stroke="#7d909e" stroke-width="0.8"/>')
                parts.append(f'<line x1="{fx+fw:.1f}" y1="{gy:.1f}" x2="1583" y2="{gy:.1f}" stroke="#7d909e" stroke-width="0.8"/>')

    # 2. Обрезаемая область самой карты
    parts.append('<g clip-path="url(#map-clip)">')

    # Море (западная акватория)
    parts.append(f'<rect x="{fx}" y="{fy}" width="{fw}" height="{fh}" fill="url(#sea-grad)"/>')

    # Лёгкая гравюрная рябь открытого моря
    for wlon, wlat, wlen in [
        (41.43, 41.73, 48), (41.46, 41.66, 62), (41.44, 41.58, 52),
        (41.50, 41.75, 42), (41.48, 41.54, 58), (41.42, 41.62, 44),
        (41.55, 41.71, 40), (41.47, 41.61, 36), (41.45, 41.51, 48),
    ]:
        wx, wy = proj.xy(wlon, wlat)
        parts.append(
            f'<path d="M {wx:.1f},{wy:.1f} q 10,-3 20,0 t 20,0 t {wlen-40:.1f},0" '
            f'fill="none" stroke="#8fb0c7" stroke-width="1.1" opacity="0.55"/>'
        )

    # Прибрежный паковый лёд (замёрзшая кромка и бухта)
    ice_pts = proj.pts(data["pack_ice_polygon"])
    ice_d = catmull_rom_path(ice_pts, closed=True, tension=0.4)
    parts.append(f'<path d="{ice_d}" fill="url(#ice-grad)" stroke="#88adc4" stroke-width="1.4" stroke-dasharray="7,4"/>')

    # Плавающие льдины у кромки
    for floe in data["ice_floes"]:
        flx, fly = proj.xy(floe["lon"], floe["lat"])
        parts.append(
            f'<ellipse cx="{flx:.1f}" cy="{fly:.1f}" rx="{floe["rx"]}" ry="{floe["ry"]}" '
            f'transform="rotate({floe["rot"]} {flx:.1f} {fly:.1f})" '
            f'fill="#ebf4fa" stroke="#85a8bf" stroke-width="1.0" opacity="0.88"/>'
        )

    # Суша (береговая линия Батуми — Гонио — Сарпи — Зелёный Мыс — Петра)
    land_pts = proj.pts(data["coastline_land_polygon"])
    land_d = catmull_rom_path(land_pts, closed=True, tension=0.35)
    # Мягкая тень/береговая отмывка в море
    parts.append(f'<path d="{land_d}" fill="none" stroke="#96b7cc" stroke-width="10" opacity="0.45"/>')
    parts.append(f'<path d="{land_d}" fill="#f6f3eb" stroke="#314759" stroke-width="2.0"/>')

    # Слои рельефа (топографические ступени высоты к горам на востоке)
    band_styles = {
        1: ("#ebe6d9", "#c5baa5", "1.1", "none"),
        2: ("#e1dbd0", "#aba18f", "1.2", "5,3"),
        3: ("#f0f3f5", "#8f9fa9", "1.3", "none"),
    }
    for band in data["elevation_bands"]:
        bpts = proj.pts(band["points"])
        bd = catmull_rom_path(bpts, closed=True, tension=0.4)
        fill, stroke, sw, dash = band_styles[band["level"]]
        da = f' stroke-dasharray="{dash}"' if dash != "none" else ""
        parts.append(f'<path d="{bd}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{da} opacity="0.85"/>')

    # Обрезка внутренних слоёв по береговой линии суши (чтобы горы/лес не залезали в море)
    parts.append(f'<defs><clipPath id="land-clip"><path d="{land_d}"/></clipPath></defs>')
    parts.append('<g clip-path="url(#land-clip)">')

    # Замёрзшие старицы / прибрежные озёрца (Камышовые Старицы)
    for lag in data["lagoons"]:
        lx, ly = proj.xy(lag["lon"], lag["lat"])
        parts.append(
            f'<ellipse cx="{lx:.1f}" cy="{ly:.1f}" rx="{lag["rx"]}" ry="{lag["ry"]}" '
            f'transform="rotate({lag["rot"]} {lx:.1f} {ly:.1f})" '
            f'fill="#d2e4ef" stroke="#789eb5" stroke-width="1.1"/>'
        )

    # Леса (еловые массивы на Зелёном Мысу, предгорьях и ущелье)
    for idx, cl in enumerate(data["forest_clusters"]):
        parts.append(draw_pine_cluster(proj, cl["lon"], cl["lat"], cl["count"], cl["spread"], seed=idx + 11))

    # Реки (Гремячка с дельтой, Ущельница, Слёзная)
    for riv in data["rivers"]:
        rpts = proj.pts(riv["points"])
        rd = catmull_rom_path(rpts, closed=False, tension=0.45)
        w = riv["width"]
        parts.append(f'<path d="{rd}" fill="none" stroke="#5381a1" stroke-width="{w + 2.2:.1f}" stroke-linecap="round" stroke-linejoin="round" opacity="0.75"/>')
        parts.append(f'<path d="{rd}" fill="none" stroke="#c8e1f0" stroke-width="{w:.1f}" stroke-linecap="round" stroke-linejoin="round"/>')

    # Горные пики (гравюрные треугольники — Вьюжный Хребет, Гора Слёзная, южный отрог у Сарпи)
    for pk in data["mountain_peaks"]:
        px, py = proj.xy(pk["lon"], pk["lat"])
        parts.append(draw_mountain_chevron(px, py, pk.get("scale", 1.0)))

    # Специальные узнаваемые планы ключевых точек (Батумский мыс / городская сетка и квадратный форт Гонио)
    if data.get("city_detail"):
        parts.append(draw_city_detail_base(proj, data["city_detail"]))
    elif data.get("special_footprints", {}).get("batumi_town_cape"):
        bt = data["special_footprints"]["batumi_town_cape"]
        bx, by = proj.xy(bt["lon"], bt["lat"])
        parts.append(draw_batumi_footprint(bx, by))

    gf = data["special_footprints"]["gonio_square_fort"]
    gx, gy = proj.xy(gf["lon"], gf["lat"])
    parts.append(draw_gonio_square_fort(gx, gy, scale=float(gf.get("scale", 1.0))))

    parts.append("</g>")  # end land-clip

    # Повторный чёткий контур берега поверх клиппинга
    parts.append(f'<path d="{land_d}" fill="none" stroke="#283d4f" stroke-width="1.9"/>')

    # Выступающие пирсы, маяк и подписи улиц поверх береговой линии (без обрезки!)
    if data.get("city_detail"):
        parts.append(draw_city_detail_overlay(proj, data["city_detail"], is_blueprint=is_blueprint, show_ref=show_ref))

    # Вмёрзшие парусники в бухте
    for sh in data["ships"]:
        sx, sy = proj.xy(sh["lon"], sh["lat"])
        parts.append(draw_trapped_ship(sx, sy))

    # Тонкая координатная сетка внутри карты (очень деликатная, для схематичности)
    if not is_blueprint:
        for idx in range(1, len(cols)):
            gx = fx + idx * col_w
            parts.append(f'<line x1="{gx:.1f}" y1="{fy}" x2="{gx:.1f}" y2="{fy+fh}" stroke="#4e687a" stroke-width="0.6" stroke-dasharray="4,6" opacity="0.22"/>')
        for idx in range(1, len(rows)):
            gy = fy + idx * row_h
            parts.append(f'<line x1="{fx}" y1="{gy:.1f}" x2="{fx+fw}" y2="{gy:.1f}" stroke="#4e687a" stroke-width="0.6" stroke-dasharray="4,6" opacity="0.22"/>')

    # GM-зоны (полупрозрачные эллипсы)
    if show_gm:
        for z in data["zones"]:
            zx, zy = proj.xy(z["lon"], z["lat"])
            rot = z.get("rot", 0)
            parts.append(
                f'<ellipse cx="{zx:.1f}" cy="{zy:.1f}" rx="{z["rx"]}" ry="{z["ry"]}" '
                f'transform="rotate({rot} {zx:.1f} {zy:.1f})" '
                f'fill="{z["fill"]}" stroke="{z["stroke"]}" stroke-width="1.6" stroke-dasharray="5,3"/>'
            )
            ldx = z.get("label_dx", 0)
            ldy = z.get("label_dy", 0)
            parts.append(
                f'<text x="{zx + ldx:.1f}" y="{zy + ldy:.1f}" text-anchor="middle" '
                f'font-family="\'PT Sans\', sans-serif" font-size="11.5" font-weight="700" fill="{z["stroke"]}" class="halo">{html.escape(z["label"])}</text>'
            )
            if z.get("sublabel"):
                parts.append(
                    f'<text x="{zx + ldx:.1f}" y="{zy + ldy + 13:.1f}" text-anchor="middle" '
                    f'font-family="\'PT Sans\', sans-serif" font-size="10.2" font-style="italic" fill="{z["stroke"]}" class="halo">{html.escape(z["sublabel"])}</text>'
                )

    # Дороги, тропы и GM-маршруты
    roads = {route["id"]: route["points"] for route in data["routes"] if "points" in route}
    for rt in data["routes"]:
        layer = rt.get("layer", "all")
        if layer == "gm" and not show_gm:
            continue
        rpts = proj.pts(roads[rt.get("follows", rt["id"])])
        rd = catmull_rom_path(rpts, closed=False, tension=0.45)
        st = rt["style"]
        if st == "road":
            parts.append(f'<path d="{rd}" fill="none" stroke="#fbf9f3" stroke-width="5.2" stroke-linecap="round" opacity="0.85"/>')
            parts.append(f'<path d="{rd}" fill="none" stroke="#7d5832" stroke-width="2.5" stroke-linecap="round"/>')
        elif st == "trail":
            parts.append(f'<path d="{rd}" fill="none" stroke="#6c5842" stroke-width="1.7" stroke-dasharray="5,4" stroke-linecap="round"/>')
        elif st == "gm_route":
            parts.append(f'<path d="{rd}" fill="none" stroke="#b5261e" stroke-width="3.2" stroke-dasharray="9,5" stroke-linecap="round" marker-end="url(#arrow-red)"/>')
        elif st == "gm_smuggler":
            parts.append(f'<path d="{rd}" fill="none" stroke="#7b2f8a" stroke-width="2.6" stroke-dasharray="6,4" stroke-linecap="round" marker-end="url(#arrow-purple)"/>')

        if not is_blueprint and rt.get("label"):
            lidx = min(rt.get("label_idx", len(rpts) // 2), len(rpts) - 1)
            lx, ly = rpts[lidx]
            lx += rt.get("dx", 0)
            ly += rt.get("dy", 0)
            col = "#a81f18" if st == "gm_route" else ("#6c247a" if st == "gm_smuggler" else "#593e24")
            fw_txt = "700" if st in ("gm_route", "gm_smuggler") else "600"
            parts.append(
                f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="middle" '
                f'font-family="\'PT Sans\', sans-serif" font-size="11" font-weight="{fw_txt}" fill="{col}" class="halo">{html.escape(rt["label"])}</text>'
            )

    # Крупные подписи регионов, моря и рек
    if not is_blueprint:
        for reg in data["regions"]:
            if show_gm and reg.get("hide_in_gm"):
                continue
            rx, ry = proj.xy(reg["lon"], reg["lat"])
            rot = reg.get("rotate", 0)
            kind = reg["kind"]
            if kind == "sea":
                col, fstyle, ls = "#254d6e", "italic", "3.2"
            elif kind == "mountains":
                col, fstyle, ls = "#354959", "normal", "2.6"
            else:
                col, fstyle, ls = "#4b5a63", "italic", "1.4"
            tf = f' transform="rotate({rot} {rx:.1f} {ry:.1f})"' if rot else ""
            parts.append(
                f'<g{tf}>'
                f'<text x="{rx:.1f}" y="{ry:.1f}" text-anchor="middle" '
                f'font-family="\'PT Serif\', Georgia, serif" font-size="{reg["size"]}" font-weight="700" font-style="{fstyle}" '
                f'letter-spacing="{ls}" fill="{col}" class="halo-strong">{html.escape(reg["text"])}</text>'
            )
            if reg.get("subtext"):
                parts.append(
                    f'<text x="{rx:.1f}" y="{ry + 16:.1f}" text-anchor="middle" '
                    f'font-family="\'PT Sans\', sans-serif" font-size="11.2" font-style="italic" fill="{col}" class="halo">{html.escape(reg["subtext"])}</text>'
                )
            parts.append("</g>")

        # Подпись реки Гремячка вдоль русла
        rl = data.get("river_label", {"lon": 41.630, "lat": 41.578, "rot": 24})
        rx, ry = proj.xy(rl["lon"], rl["lat"])
        parts.append(
            f'<text x="{rx:.1f}" y="{ry:.1f}" transform="rotate({rl.get("rot", 24)} {rx:.1f} {ry:.1f})" text-anchor="middle" '
            f'font-family="\'PT Serif\', Georgia, serif" font-size="12.5" font-style="italic" font-weight="700" fill="#23577a" class="halo">р. Гремячка</text>'
        )

    # Стрелки расширения мира на краях карты
    if not is_blueprint:
        dir_vec = {"N": (0, -18), "S": (0, 18), "E": (18, 0), "W": (-18, 0)}
        for arr in data["expansion_arrows"]:
            ax, ay = proj.xy(arr["lon"], arr["lat"])
            vx, vy = dir_vec[arr["dir"]]
            parts.append(
                f'<line x1="{ax - vx*0.5:.1f}" y1="{ay - vy*0.5:.1f}" x2="{ax + vx:.1f}" y2="{ay + vy:.1f}" '
                f'stroke="#2f4d66" stroke-width="2.2" marker-end="url(#arrow-blue)"/>'
            )
            anchor = "end" if arr["dir"] == "E" else ("start" if arr["dir"] == "W" else "start")
            tx = ax - 20 if arr["dir"] == "E" else (ax + 24 if arr["dir"] == "W" else ax + 14)
            ty = ay + 18 if arr["dir"] == "E" else (ay + 4 if arr["dir"] == "W" else (ay + 4 if arr["dir"] == "N" else ay + 2))
            parts.append(
                f'<text x="{tx:.1f}" y="{ty:.1f}" text-anchor="{anchor}" '
                f'font-family="\'PT Sans\', sans-serif" font-size="10.8" font-weight="700" font-style="italic" fill="#264761" class="halo">{html.escape(arr["text"])}</text>'
            )

    # Маркеры локаций
    for mk in data["markers"]:
        layer = mk.get("layer", "all")
        if layer == "gm" and not show_gm:
            continue
        mx, my = proj.xy(mk["lon"], mk["lat"])
        parts.append(draw_marker_icon(mk["icon"], mx, my, highlight=mk.get("highlight", False)))
        if is_blueprint:
            continue

        pos = mk.get("label_pos", "right")
        anchor = "end" if "left" in pos else ("start" if "right" in pos else "middle")
        lx = mx + mk.get("dx", 0)
        ly = my + mk.get("dy", 0)
        is_hl = mk.get("highlight", False)
        name_sz = 15.0 if is_hl else 13.0
        name_col = "#7e1f18" if is_hl else ("#a32018" if layer == "gm" else "#182b3b")
        parts.append(
            f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="{anchor}" '
            f'font-family="\'PT Serif\', Georgia, serif" font-size="{name_sz:.1f}" font-weight="700" fill="{name_col}" class="halo-strong">{html.escape(mk["name"])}</text>'
        )
        if mk.get("sub"):
            parts.append(
                f'<text x="{lx:.1f}" y="{ly + 14:.1f}" text-anchor="{anchor}" '
                f'font-family="\'PT Sans\', sans-serif" font-size="10.8" font-style="italic" fill="#3f5261" class="halo">{html.escape(mk["sub"])}</text>'
            )
        if show_ref and mk.get("real_ref"):
            ry_off = 28 if mk.get("sub") else 15
            badge_txt = f"≈ {mk['real_ref']}"
            bw = len(badge_txt) * 6.5 + 14
            bx_rect = lx - bw if anchor == "end" else (lx - bw / 2 if anchor == "middle" else lx)
            parts.append(
                f'<rect x="{bx_rect:.1f}" y="{ly + ry_off - 11:.1f}" width="{bw:.1f}" height="16" rx="3" fill="#0f5e6e" fill-opacity="0.92"/>'
                f'<text x="{bx_rect + bw/2:.1f}" y="{ly + ry_off + 1:.1f}" text-anchor="middle" '
                f'font-family="\'PT Sans\', sans-serif" font-size="10.2" font-weight="700" fill="#ffffff">{html.escape(badge_txt)}</text>'
            )

    # Номерные пины GM-узлов на карте
    if show_gm:
        for note in data["gm_notes"]:
            nx, ny = proj.xy(note["lon"], note["lat"])
            parts.append(
                f'<g transform="translate({nx:.1f},{ny:.1f})">'
                f'<circle r="11" fill="#b5261e" stroke="#fff8ee" stroke-width="2.2"/>'
                f'<text x="0" y="4" text-anchor="middle" font-family="\'PT Sans\', sans-serif" font-size="12" font-weight="700" fill="#ffffff">{note["num"]}</text>'
                f"</g>"
            )

    parts.append("</g>")  # end map-clip

    # Внутренняя рамка карты
    parts.append(f'<rect x="{fx}" y="{fy}" width="{fw}" height="{fh}" fill="none" stroke="#263b4d" stroke-width="2.0"/>')

    if not is_blueprint:
        # 3. Картуш-заголовок (верхний левый угол — в открытом море)
        badge_txt = meta["badge_gm"] if show_gm else (meta["badge_ref"] if show_ref else meta["badge_players"])
        badge_bg = "#9c261d" if show_gm else ("#0f5e6e" if show_ref else "#1e4563")
        parts.append(f"""
        <g transform="translate(56, 54)">
          <rect x="0" y="0" width="388" height="108" rx="6" fill="#faf7f0" fill-opacity="0.95" stroke="#263b4d" stroke-width="1.8"/>
          <rect x="5" y="5" width="378" height="98" rx="4" fill="none" stroke="#9aa9b5" stroke-width="0.9"/>
          <text x="194" y="37" text-anchor="middle" font-family="'PT Serif', Georgia, serif" font-size="21" font-weight="700" letter-spacing="0.6" fill="#182b3b">{html.escape(meta["region_name"])}</text>
          <text x="194" y="59" text-anchor="middle" font-family="'PT Sans', sans-serif" font-size="12.2" font-style="italic" fill="#465b6b">{html.escape(meta["subtitle"])}</text>
          <rect x="34" y="71" width="320" height="23" rx="11.5" fill="{badge_bg}"/>
          <text x="194" y="86.5" text-anchor="middle" font-family="'PT Sans', sans-serif" font-size="10.8" font-weight="700" letter-spacing="0.9" fill="#ffffff">{html.escape(badge_txt)}</text>
        </g>
        """)

        # 4. Роза ветров (верхний правый угол)
        parts.append(draw_compass(1490, 114))

        # 5. Масштабная линейка (слева внизу, в открытом море)
        sc = data.get("scale_bar", {})
        parts.append(draw_scale_bar(72, 1044, proj, km_total=float(sc.get("km", 10.0)), caption=sc.get("caption")))

        # 6. Легенда — паркуется в СВОБОДНОМ МОРЕ сразу под картушем (верх-лево),
        #    чтобы вообще не пересекаться с Фортом Каменный Двор, Сарпи и побережьем!
        leg_rows = [
            ("town", "Приграничный городок / маяк"),
            ("fort_square", "Древний квадратный форт"),
            ("tavern", "Трактир (точка завязки)"),
            ("port", "Вмёрзший причал / корабли"),
            ("bridge", "Мост / горбатый арочный мост"),
            ("pass", "Скальный проход / застава"),
            ("mine", "Штольни / руины / сторожка"),
            ("road", "Санный тракт / зимняя тропа"),
        ]
        if show_gm:
            leg_rows.extend([
                ("gm_route", "Караван по Санному тракту"),
                ("gm_smuggler", "Тайный путь мафии по льду"),
                ("gm_pin", "Узлы сцен для 2 Мастеров"),
            ])
        row_step = 19.5 if show_gm else 21
        lh = 34 + len(leg_rows) * row_step
        ly_top = 176
        leg_svg = [
            f'<g transform="translate(56, {ly_top})">',
            f'<rect x="0" y="0" width="292" height="{lh:.1f}" rx="6" fill="#faf7f0" fill-opacity="0.94" stroke="#263b4d" stroke-width="1.5"/>',
            f'<text x="14" y="21" font-family="\'PT Sans\', sans-serif" font-size="11.2" font-weight="700" letter-spacing="0.8" fill="#1e364a">УСЛОВНЫЕ ОБОЗНАЧЕНИЯ</text>',
            f'<line x1="14" y1="27" x2="278" y2="27" stroke="#c3cdd4" stroke-width="1"/>',
        ]
        for idx, (kind, label) in enumerate(leg_rows):
            ry = 43 + idx * row_step
            if kind == "road":
                leg_svg.append(f'<line x1="14" y1="{ry-4}" x2="36" y2="{ry-4}" stroke="#7d5832" stroke-width="2.4"/>')
                leg_svg.append(f'<line x1="14" y1="{ry+2}" x2="36" y2="{ry+2}" stroke="#6c5842" stroke-width="1.5" stroke-dasharray="4,3"/>')
            elif kind == "gm_route":
                leg_svg.append(f'<line x1="14" y1="{ry-1}" x2="36" y2="{ry-1}" stroke="#b5261e" stroke-width="2.6" stroke-dasharray="6,3"/>')
            elif kind == "gm_smuggler":
                leg_svg.append(f'<line x1="14" y1="{ry-1}" x2="36" y2="{ry-1}" stroke="#7b2f8a" stroke-width="2.4" stroke-dasharray="5,3"/>')
            elif kind == "gm_pin":
                leg_svg.append(f'<circle cx="25" cy="{ry-1}" r="7.5" fill="#b5261e"/><text x="25" y="{ry+2.5}" text-anchor="middle" font-family="\'PT Sans\', sans-serif" font-size="9.5" font-weight="700" fill="#fff">1</text>')
            elif kind == "fort_square":
                leg_svg.append(f'<rect x="17" y="{ry-7}" width="16" height="12" fill="#f3ead9" stroke="#2e241b" stroke-width="1.6"/>')
            else:
                leg_svg.append(f'<g transform="translate(25, {ry-1}) scale(0.70)">{draw_marker_icon(kind, 0, 0, highlight=(kind=="town"))}</g>')
            leg_svg.append(f'<text x="46" y="{ry+3}" font-family="\'PT Sans\', sans-serif" font-size="11.0" fill="#223544">{html.escape(label)}</text>')
        leg_svg.append("</g>")
        parts.append("".join(leg_svg))

        # 7. Шпаргалка Мастеров — паркуется в открытом море СЛЕВА под легендой (строго выше Форта и масштаба!)
        if show_gm:
            notes = data["gm_notes"]
            box_w = 292
            wrapped: List[Tuple[int, str, List[str]]] = []
            total_lines = 0
            for nt in notes:
                words = nt["text"].split()
                lines: List[str] = []
                cur = ""
                for wd in words:
                    if len(cur) + len(wd) + 1 <= 40:
                        cur = (cur + " " + wd).strip()
                    else:
                        lines.append(cur)
                        cur = wd
                if cur:
                    lines.append(cur)
                wrapped.append((nt["num"], nt["title"], lines))
                total_lines += 1 + len(lines)
            box_h = 34 + total_lines * 12.2 + len(notes) * 5.0
            bx = 56.0
            by = ly_top + lh + 12.0
            gm_box = [
                f'<g transform="translate({bx:.1f}, {by:.1f})">',
                f'<rect x="0" y="0" width="{box_w}" height="{box_h:.1f}" rx="6" fill="#fffaf5" fill-opacity="0.96" stroke="#9c261d" stroke-width="1.7"/>',
                f'<rect x="0" y="0" width="{box_w}" height="24" rx="6" fill="#9c261d"/>',
                f'<rect x="0" y="15" width="{box_w}" height="9" fill="#9c261d"/>',
                f'<text x="12" y="16.5" font-family="\'PT Sans\', sans-serif" font-size="11.0" font-weight="700" letter-spacing="0.7" fill="#ffffff">ШПАРГАЛКА ДЛЯ 2 МАСТЕРОВ</text>',
            ]
            cy = 38.0
            for num, title, lines in wrapped:
                gm_box.append(f'<circle cx="17" cy="{cy - 3.2:.1f}" r="7.5" fill="#b5261e"/>')
                gm_box.append(f'<text x="17" y="{cy:.1f}" text-anchor="middle" font-family="\'PT Sans\', sans-serif" font-size="9.5" font-weight="700" fill="#ffffff">{num}</text>')
                gm_box.append(f'<text x="30" y="{cy:.1f}" font-family="\'PT Sans\', sans-serif" font-size="10.8" font-weight="700" fill="#231c18">{html.escape(title)}</text>')
                cy += 12.6
                for ln in lines:
                    gm_box.append(f'<text x="30" y="{cy:.1f}" font-family="\'PT Sans\', sans-serif" font-size="9.8" fill="#473c35">{html.escape(ln)}</text>')
                    cy += 11.8
                cy += 5.2
            gm_box.append("</g>")
            parts.append("".join(gm_box))

        # 8. Памятка сверки в режиме ref
        if show_ref:
            ref_box = data.get("ref_note", {
                "line1": "• Проекция строго равномасштабная: ~46 × 32 км (A4 Landscape).",
                "line2": "• Узнаваемые якоря: мыс-крюк + бухта, дельта с мостом,",
                "line3": "  прямоугольный форт, скальный прижим, горбатый арочный мост.",
            })
            parts.append(f"""
            <g transform="translate(1152, 962)">
              <rect x="0" y="0" width="394" height="118" rx="6" fill="#f3fafb" fill-opacity="0.96" stroke="#0f5e6e" stroke-width="1.8"/>
              <rect x="0" y="0" width="394" height="27" rx="6" fill="#0f5e6e"/>
              <rect x="0" y="17" width="394" height="10" fill="#0f5e6e"/>
              <text x="14" y="18" font-family="'PT Sans', sans-serif" font-size="11.5" font-weight="700" letter-spacing="0.7" fill="#ffffff">СВЕРКА РЕЛЬЕФА (1:1 К ПОБЕРЕЖЬЮ АДЖАРИИ)</text>
              <text x="14" y="46" font-family="'PT Sans', sans-serif" font-size="11" fill="#183840">{html.escape(ref_box["line1"])}</text>
              <text x="14" y="64" font-family="'PT Sans', sans-serif" font-size="11" fill="#183840">{html.escape(ref_box["line2"])}</text>
              <text x="14" y="80" font-family="'PT Sans', sans-serif" font-size="11" fill="#183840">{html.escape(ref_box["line3"])}</text>
              <text x="14" y="99" font-family="'PT Sans', sans-serif" font-size="11" font-weight="700" fill="#0f5e6e">• Когда утвердим схему — «покрасим» её в выбранный арт-стиль!</text>
            </g>
            """)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 1131" width="1600" height="1131">
  <defs>
    <clipPath id="map-clip"><rect x="{fx}" y="{fy}" width="{fw}" height="{fh}"/></clipPath>
    <linearGradient id="sea-grad" x1="0" y1="0" x2="1" y2="0.2">
      <stop offset="0%" stop-color="#9cb9ce"/>
      <stop offset="55%" stop-color="#b8d0e0"/>
      <stop offset="100%" stop-color="#cfe0eb"/>
    </linearGradient>
    <linearGradient id="ice-grad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#e3f0f7" stop-opacity="0.92"/>
      <stop offset="100%" stop-color="#f4f9fc" stop-opacity="0.96"/>
    </linearGradient>
    <marker id="arrow-red" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 0,1 L 10,5 L 0,9 z" fill="#b5261e"/>
    </marker>
    <marker id="arrow-purple" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 0,1 L 10,5 L 0,9 z" fill="#7b2f8a"/>
    </marker>
    <marker id="arrow-blue" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0,1.5 L 9.5,5 L 0,8.5 z" fill="#2f4d66"/>
    </marker>
    <style>
      .halo {{ paint-order: stroke fill; stroke: #faf7f0; stroke-width: 3.8px; stroke-linejoin: round; }}
      .halo-strong {{ paint-order: stroke fill; stroke: #faf7f0; stroke-width: 5.2px; stroke-linejoin: round; }}
    </style>
  </defs>
  {"".join(parts)}
</svg>"""


def wrap_html(title: str, svg: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<title>{html.escape(title)}</title>
<style>
  @page {{ size: A4 landscape; margin: 0; }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{ width: 1600px; height: 1131px; overflow: hidden; background: #ede8dc; }}
  svg {{ display: block; width: 1600px; height: 1131px; }}
  @media print {{
    html, body {{ width: 297mm; height: 210mm; }}
    svg {{ width: 297mm; height: 210mm; }}
  }}
</style>
</head>
<body>{svg}</body>
</html>"""


def render_with_chrome(html_path: Path, png_path: Optional[Path], pdf_path: Optional[Path], scale: int = 2) -> None:
    chrome = find_chrome()
    if not chrome:
        raise RuntimeError("Google Chrome не найден для рендера PNG/PDF")
    with tempfile.TemporaryDirectory(prefix="pchk-schem-") as tmp:
        env = dict(os.environ, HOME=tmp)
        prof = str(Path(tmp) / "prof")
        base_cmd = [
            chrome, "--headless=new", "--disable-gpu", "--no-sandbox",
            "--disable-crash-reporter", "--no-first-run", "--no-default-browser-check",
            "--no-pdf-header-footer", f"--user-data-dir={prof}",
        ]
        if png_path:
            png_path.parent.mkdir(parents=True, exist_ok=True)
            cmd = base_cmd + [
                "--window-size=1600,1131",
                f"--force-device-scale-factor={scale}",
                f"--screenshot={png_path.resolve()}",
                html_path.resolve().as_uri(),
            ]
            subprocess.run(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True, timeout=30)
        if pdf_path:
            pdf_path.parent.mkdir(parents=True, exist_ok=True)
            cmd = base_cmd + [
                f"--print-to-pdf={pdf_path.resolve()}",
                html_path.resolve().as_uri(),
            ]
            subprocess.run(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True, timeout=30)


def main() -> int:
    parser = argparse.ArgumentParser(description="Рендер схематичной карты Черноморозья и окрестностей.")
    parser.add_argument("spec", type=Path, help="Путь к schematic-data.json")
    parser.add_argument("--mode", choices=("players", "gm", "ref", "blueprint"), default="players")
    parser.add_argument("--png", type=Path)
    parser.add_argument("--pdf", type=Path)
    parser.add_argument("--html", type=Path)
    parser.add_argument("--svg", type=Path)
    parser.add_argument("--scale", type=int, default=2)
    args = parser.parse_args()

    data = json.loads(args.spec.read_text(encoding="utf-8"))
    svg = render_svg(data, args.mode)
    if args.svg:
        args.svg.parent.mkdir(parents=True, exist_ok=True)
        args.svg.write_text(svg, encoding="utf-8")

    title = f'{data["meta"]["region_name"]} ({args.mode})'
    page = wrap_html(title, svg)

    if args.html:
        args.html.parent.mkdir(parents=True, exist_ok=True)
        args.html.write_text(page, encoding="utf-8")
        html_src = args.html
        tmp_ctx = None
    else:
        tmp_ctx = tempfile.TemporaryDirectory(prefix="pchk-schem-html-")
        html_src = Path(tmp_ctx.name) / "map.html"
        html_src.write_text(page, encoding="utf-8")

    try:
        if args.png or args.pdf:
            render_with_chrome(html_src, args.png, args.pdf, scale=args.scale)
    finally:
        if tmp_ctx is not None:
            tmp_ctx.cleanup()

    print(f"OK [{args.mode}]:", ", ".join(str(p) for p in (args.png, args.pdf, args.html, args.svg) if p))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
