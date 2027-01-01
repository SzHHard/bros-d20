#!/usr/bin/env python3
"""
Сборщик материалов bros d20: Markdown -> HTML (печать A4 + экран телефона) и PDF.

Только стандартная библиотека Python 3, без внешних зависимостей.
Для автоматического экспорта PDF используется локальный Google Chrome / Chromium (headless).
"""

from __future__ import annotations

import argparse
import base64
import html
import mimetypes
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple


ROOT = Path(__file__).resolve().parent.parent


@dataclass
class Document:
    source_path: Path
    slug: str
    meta: Dict[str, str] = field(default_factory=dict)
    body_md: str = ""
    section_label: str = ""

    @property
    def title(self) -> str:
        return self.meta.get("title") or self.slug.replace("-", " ").capitalize()

    @property
    def subtitle(self) -> str:
        return self.meta.get("subtitle", "")

    @property
    def layout(self) -> str:
        return self.meta.get("layout", "handout").strip().lower()


# ---------------------------------------------------------------------------
# Парсинг YAML-шапки и Markdown (без сторонних библиотек)
# ---------------------------------------------------------------------------

def parse_frontmatter(text: str) -> Tuple[Dict[str, str], str]:
    """Извлекает простой плоский YAML frontmatter из начала документа."""
    text = text.lstrip("\ufeff")
    if not text.startswith("---"):
        return {}, text

    lines = text.splitlines()
    if lines[0].strip() != "---":
        return {}, text

    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break

    if end_idx is None:
        return {}, text

    meta: Dict[str, str] = {}
    for raw_line in lines[1:end_idx]:
        line = raw_line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, val = line.split(":", 1)
        key = key.strip()
        val = val.strip()
        if (val.startswith('"') and val.endswith('"')) or (
            val.startswith("'") and val.endswith("'")
        ):
            val = val[1:-1]
        meta[key] = val

    body = "\n".join(lines[end_idx + 1 :]).lstrip("\n")
    return meta, body


def image_to_data_uri(img_path: Path) -> Optional[str]:
    if not img_path.is_file():
        return None
    mime, _ = mimetypes.guess_type(str(img_path))
    if not mime:
        mime = "image/png"
    raw = img_path.read_bytes()
    b64 = base64.b64encode(raw).decode("ascii")
    return f"data:{mime};base64,{b64}"


def render_inline(text: str, base_dir: Path) -> str:
    """Форматирует инлайн-разметку: код, картинки, ссылки, жирный, курсив."""
    placeholders: List[str] = []

    def stash(snippet: str) -> str:
        token = f"\x00PH{len(placeholders)}\x00"
        placeholders.append(snippet)
        return token

    # 1. Инлайн-код (`...`)
    def repl_code(m: re.Match[str]) -> str:
        code_val = html.escape(m.group(1))
        # Подсвечиваем формулы кубиков чуть выразительнее
        is_dice = bool(re.search(r"\b\d*d(?:4|6|8|10|12|20|100)\b", m.group(1)))
        cls = "dice-chip" if is_dice else "inline-code"
        return stash(f'<code class="{cls}">{code_val}</code>')

    text = re.sub(r"`([^`]+)`", repl_code, text)

    # 2. Изображения ![alt](src)
    def repl_img(m: re.Match[str]) -> str:
        alt = html.escape(m.group(1))
        src = m.group(2).strip()
        if not re.match(r"^(https?://|data:)", src):
            candidate = (base_dir / src).resolve()
            data_uri = image_to_data_uri(candidate)
            if data_uri:
                src = data_uri
        return stash(f'<img class="inline-img" src="{html.escape(src)}" alt="{alt}">')

    text = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", repl_img, text)

    # 3. Ссылки [label](url)
    def repl_link(m: re.Match[str]) -> str:
        label = html.escape(m.group(1))
        href = m.group(2).strip()
        if re.match(r"^https?://", href):
            return stash(
                f'<a href="{html.escape(href)}" target="_blank" rel="noopener">{label}</a>'
            )
        # Локальные ссылки на .md в печатной версии оставляем читаемым текстом
        return stash(f'<span class="doc-ref">{label}</span>')

    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", repl_link, text)

    # 4. Экранируем остальной HTML
    text = html.escape(text)

    # 5. Жирный + курсив, жирный, курсив, зачёркнутый
    text = re.sub(r"\*\*\*(.+?)\*\*\*", r"<strong><em>\1</em></strong>", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*([^*]+?)\*(?!\*)", r"<em>\1</em>", text)
    text = re.sub(r"~~(.+?)~~", r"<del>\1</del>", text)

    # 6. Возвращаем защищённые фрагменты
    for idx, snippet in enumerate(placeholders):
        text = text.replace(f"\x00PH{idx}\x00", snippet)

    return text


def is_table_separator(line: str) -> bool:
    stripped = line.strip()
    if "|" not in stripped:
        return False
    cells = [c.strip() for c in stripped.strip("|").split("|")]
    return bool(cells) and all(re.match(r"^:?-{1,}:?$", c) for c in cells)


def parse_table_row(line: str) -> List[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def markdown_to_html(md: str, base_dir: Path, is_character_sheet: bool = False) -> str:
    """Конвертирует Markdown в чистый HTML с поддержкой таблиц, цитат и секрет-блоков."""
    lines = md.splitlines()
    out: List[str] = []
    i = 0
    n = len(lines)
    in_secret_box = False

    def close_secret_if_open() -> None:
        nonlocal in_secret_box
        if in_secret_box:
            out.append("</div>")
            in_secret_box = False

    while i < n:
        raw = lines[i]
        stripped = raw.strip()

        # Пустая строка
        if not stripped:
            i += 1
            continue

        # Явный разрыв страницы
        if stripped.lower() == "<!-- pagebreak -->":
            close_secret_if_open()
            out.append('<div class="page-break"></div>')
            i += 1
            continue

        # HTML-комментарии пропускаем
        if stripped.startswith("<!--") and stripped.endswith("-->"):
            i += 1
            continue

        # Блок кода ```
        if stripped.startswith("```"):
            code_lines: List[str] = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1
            out.append(
                f'<pre class="code-block"><code>{html.escape(chr(10).join(code_lines))}</code></pre>'
            )
            continue

        # Горизонтальная линия
        if re.match(r"^(-{3,}|\*{3,}|_{3,})$", stripped):
            close_secret_if_open()
            out.append("<hr>")
            i += 1
            continue

        # Заголовки #..####
        hm = re.match(r"^(#{1,4})\s+(.+)$", stripped)
        if hm:
            level = len(hm.group(1))
            heading_text = hm.group(2).strip()
            close_secret_if_open()
            if is_character_sheet and level == 2 and "секрет" in heading_text.lower():
                in_secret_box = True
                out.append('<div class="secret-box">')
                out.append(
                    f'<h2 class="secret-title">{render_inline(heading_text, base_dir)}</h2>'
                )
            else:
                out.append(f"<h{level}>{render_inline(heading_text, base_dir)}</h{level}>")
            i += 1
            continue

        # Цитата (> ...) — используется для зачиток вслух и акцентов
        if stripped.startswith(">"):
            quote_lines: List[str] = []
            while i < n and lines[i].strip().startswith(">"):
                q = re.sub(r"^>\s?", "", lines[i].strip())
                quote_lines.append(q)
                i += 1
            paragraphs = []
            buf: List[str] = []
            for ql in quote_lines:
                if not ql:
                    if buf:
                        paragraphs.append(" ".join(buf))
                        buf = []
                else:
                    buf.append(ql)
            if buf:
                paragraphs.append(" ".join(buf))
            inner = "".join(
                f"<p>{render_inline(p, base_dir)}</p>" for p in paragraphs
            )
            out.append(f'<blockquote class="callout">{inner}</blockquote>')
            continue

        # Таблица
        if "|" in stripped and i + 1 < n and is_table_separator(lines[i + 1]):
            headers = parse_table_row(raw)
            sep_cells = parse_table_row(lines[i + 1])
            aligns: List[str] = []
            for sc in sep_cells:
                if sc.startswith(":") and sc.endswith(":"):
                    aligns.append("center")
                elif sc.endswith(":"):
                    aligns.append("right")
                else:
                    aligns.append("left")
            i += 2
            rows: List[List[str]] = []
            while i < n and lines[i].strip() and "|" in lines[i]:
                rows.append(parse_table_row(lines[i]))
                i += 1

            th_html = []
            for idx, hcell in enumerate(headers):
                al = aligns[idx] if idx < len(aligns) else "left"
                th_html.append(
                    f'<th style="text-align:{al}">{render_inline(hcell, base_dir)}</th>'
                )
            tr_html = []
            for r in rows:
                tds = []
                for idx, cell in enumerate(r):
                    al = aligns[idx] if idx < len(aligns) else "left"
                    tds.append(
                        f'<td style="text-align:{al}">{render_inline(cell, base_dir)}</td>'
                    )
                tr_html.append(f"<tr>{''.join(tds)}</tr>")
            out.append(
                '<div class="table-wrap"><table><thead><tr>'
                + "".join(th_html)
                + "</tr></thead><tbody>"
                + "".join(tr_html)
                + "</tbody></table></div>"
            )
            continue

        # Маркированный или нумерованный список (с поддержкой 1 уровня вложенности)
        ul_match = re.match(r"^(\s*)[-*+]\s+(.+)$", raw)
        ol_match = re.match(r"^(\s*)\d+\.\s+(.+)$", raw)
        if ul_match or ol_match:
            list_tag = "ul" if ul_match else "ol"
            base_indent = len((ul_match or ol_match).group(1))
            items: List[Tuple[str, List[str]]] = []

            while i < n:
                cur = lines[i]
                if not cur.strip():
                    # Если следующая строка продолжает тот же список — идём дальше
                    if i + 1 < n and (
                        re.match(r"^\s*[-*+]\s+", lines[i + 1])
                        or re.match(r"^\s*\d+\.\s+", lines[i + 1])
                    ):
                        i += 1
                        continue
                    break

                m_ul = re.match(r"^(\s*)[-*+]\s+(.+)$", cur)
                m_ol = re.match(r"^(\s*)\d+\.\s+(.+)$", cur)
                m = m_ul or m_ol
                if not m:
                    # Продолжение текста предыдущего пункта
                    if items and cur.startswith("  "):
                        prev_text, prev_sub = items[-1]
                        items[-1] = (prev_text + " " + cur.strip(), prev_sub)
                        i += 1
                        continue
                    break

                indent = len(m.group(1))
                item_text = m.group(2).strip()
                # Чекбоксы [ ] / [x]
                item_text = re.sub(r"^\[ \]\s*", "☐ ", item_text)
                item_text = re.sub(r"^\[[xX]\]\s*", "☑ ", item_text)

                if indent > base_indent and items:
                    items[-1][1].append(item_text)
                else:
                    # Если сменился тип верхнего списка — закрываем текущий
                    if (list_tag == "ul" and not m_ul) or (list_tag == "ol" and not m_ol):
                        break
                    items.append((item_text, []))
                i += 1

            li_parts: List[str] = []
            for main_txt, sub_items in items:
                sub_html = ""
                if sub_items:
                    sub_lis = "".join(
                        f"<li>{render_inline(st, base_dir)}</li>" for st in sub_items
                    )
                    sub_html = f"<ul>{sub_lis}</ul>"
                li_parts.append(
                    f"<li>{render_inline(main_txt, base_dir)}{sub_html}</li>"
                )
            out.append(f"<{list_tag}>{''.join(li_parts)}</{list_tag}>")
            continue

        # Обычный абзац (объединяем соседние строки до пустой или нового блока)
        para_lines: List[str] = []
        while i < n:
            cur = lines[i]
            cs = cur.strip()
            if not cs:
                break
            if (
                cs.startswith("#")
                or cs.startswith(">")
                or cs.startswith("```")
                or cs.startswith("<!--")
                or re.match(r"^(-{3,}|\*{3,}|_{3,})$", cs)
                or re.match(r"^\s*[-*+]\s+", cur)
                or re.match(r"^\s*\d+\.\s+", cur)
                or ("|" in cs and i + 1 < n and is_table_separator(lines[i + 1]))
            ):
                break
            # Жёсткий перенос строки (два пробела в конце строки)
            hard_break = cur.endswith("  ")
            para_lines.append(render_inline(cs, base_dir) + ("<br>" if hard_break else " "))
            i += 1

        para_html = "".join(para_lines).strip()
        if para_html:
            out.append(f"<p>{para_html}</p>")

    close_secret_if_open()
    return "\n".join(out)


# ---------------------------------------------------------------------------
# HTML-рендеринг макетов (печать A4 + удобное чтение на телефоне)
# ---------------------------------------------------------------------------

BASE_CSS = """
:root {
  --bg-page: #f5f1e8;
  --bg-sheet: #fffdf9;
  --ink: #1e1b18;
  --ink-muted: #5d564d;
  --accent: #9b2c1d;
  --accent-soft: #f7e9e4;
  --gold: #9a6b16;
  --gold-soft: #fbf4df;
  --border: #ddd4c6;
  --border-strong: #bfb29e;
  --font-display: Georgia, "Palatino Linotype", "Book Antiqua", Palatino, serif;
  --font-sans: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  --font-mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
}

* {
  box-sizing: border-box;
}

html, body {
  margin: 0;
  padding: 0;
  background: var(--bg-page);
  color: var(--ink);
  font-family: var(--font-sans);
  font-size: 15px;
  line-height: 1.52;
  -webkit-font-smoothing: antialiased;
}

.sheet {
  max-width: 820px;
  margin: 24px auto;
  background: var(--bg-sheet);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 32px 38px 36px;
  box-shadow: 0 8px 28px rgba(30, 27, 24, 0.06);
}

.sheet-header {
  border-bottom: 2px solid var(--ink);
  padding-bottom: 14px;
  margin-bottom: 20px;
}

.eyebrow {
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: var(--accent);
  margin-bottom: 4px;
}

.doc-title {
  font-family: var(--font-display);
  font-size: 28px;
  line-height: 1.15;
  margin: 0;
  color: var(--ink);
}

.doc-subtitle {
  margin: 6px 0 0;
  font-size: 15px;
  color: var(--ink-muted);
}

.doc-tagline {
  margin: 8px 0 0;
  font-style: italic;
  color: var(--ink);
  font-size: 14.5px;
}

h1, h2, h3, h4 {
  font-family: var(--font-display);
  color: var(--ink);
  margin-top: 20px;
  margin-bottom: 8px;
  line-height: 1.25;
  page-break-after: avoid;
  break-after: avoid;
}

h1 { font-size: 23px; }
h2 {
  font-size: 17.5px;
  border-bottom: 1px solid var(--border);
  padding-bottom: 4px;
}
h3 { font-size: 15.5px; }
h4 { font-size: 14px; text-transform: uppercase; letter-spacing: 0.04em; color: var(--ink-muted); }

p {
  margin: 0 0 10px;
}

ul, ol {
  margin: 6px 0 12px;
  padding-left: 22px;
}

li {
  margin-bottom: 5px;
}

hr {
  border: none;
  border-top: 1px solid var(--border);
  margin: 16px 0;
}

.callout {
  margin: 12px 0 14px;
  padding: 12px 16px;
  border-left: 4px solid var(--accent);
  background: var(--accent-soft);
  border-radius: 0 6px 6px 0;
  break-inside: avoid;
}

.callout p:last-child {
  margin-bottom: 0;
}

.dice-chip {
  font-family: var(--font-mono);
  font-size: 0.9em;
  font-weight: 700;
  background: var(--gold-soft);
  color: #6b4606;
  border: 1px solid #e6d19a;
  padding: 1px 6px;
  border-radius: 4px;
  white-space: nowrap;
}

.inline-code {
  font-family: var(--font-mono);
  font-size: 0.88em;
  background: #f1ece2;
  padding: 1px 5px;
  border-radius: 4px;
}

.code-block {
  background: #f3efe7;
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 12px 14px;
  overflow-x: auto;
  font-family: var(--font-mono);
  font-size: 13px;
  line-height: 1.45;
}

.table-wrap {
  width: 100%;
  overflow-x: auto;
  margin: 10px 0 14px;
  break-inside: avoid;
}

table {
  width: 100%;
  border-collapse: collapse;
  font-size: 14px;
}

th, td {
  padding: 7px 10px;
  border-bottom: 1px solid var(--border);
  vertical-align: top;
}

th {
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--ink-muted);
  border-bottom: 2px solid var(--border-strong);
  background: #faf6ee;
}

/* ---------- Карточка персонажа ---------- */

.hero-top {
  display: flex;
  gap: 20px;
  align-items: flex-start;
  justify-content: space-between;
  border-bottom: 2px solid var(--ink);
  padding-bottom: 14px;
  margin-bottom: 16px;
}

.hero-identity {
  flex: 1;
  min-width: 0;
}

.hero-portrait {
  width: 108px;
  height: 108px;
  object-fit: cover;
  border-radius: 8px;
  border: 2px solid var(--border-strong);
  flex-shrink: 0;
}

.vitals-bar {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
  margin-bottom: 14px;
  break-inside: avoid;
}

.vital-card {
  border: 1.5px solid var(--border-strong);
  border-radius: 8px;
  padding: 8px 12px;
  background: #faf6ee;
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 8px;
}

.vital-card.vital-hp {
  border-color: #d69f96;
  background: #fdf5f3;
}

.vital-card.vital-coins {
  border-color: #dfc382;
  background: var(--gold-soft);
}

.vital-label {
  font-size: 11.5px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--ink-muted);
}

.vital-value {
  font-family: var(--font-display);
  font-size: 21px;
  font-weight: 700;
  color: var(--ink);
  white-space: nowrap;
}

.vital-writein {
  font-family: var(--font-sans);
  font-size: 13px;
  font-weight: 400;
  color: var(--ink-muted);
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  gap: 8px;
  margin-bottom: 18px;
  break-inside: avoid;
}

.stat-box {
  border: 1.5px solid var(--ink);
  border-radius: 8px;
  text-align: center;
  padding: 7px 4px 6px;
  background: #fff;
}

.stat-abbr {
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 0.08em;
  color: var(--accent);
}

.stat-mod {
  font-family: var(--font-display);
  font-size: 24px;
  font-weight: 700;
  line-height: 1.15;
  margin: 2px 0;
  color: var(--ink);
}

.stat-name {
  font-size: 10.5px;
  color: var(--ink-muted);
}

.secret-box {
  margin-top: 18px;
  padding: 13px 16px;
  border: 1.5px dashed var(--accent);
  border-radius: 8px;
  background: #fdf8f6;
  break-inside: avoid;
}

.secret-title {
  margin-top: 0 !important;
  border-bottom: none !important;
  padding-bottom: 0 !important;
  font-size: 15px !important;
  color: var(--accent) !important;
}

.secret-box p:last-child {
  margin-bottom: 0;
}

/* ---------- Памятка игрока ---------- */

.layout-cheatsheet .body-content h2 {
  color: var(--accent);
}

/* ---------- Документ Мастера ---------- */

.gm-badge {
  display: inline-block;
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  background: var(--ink);
  color: #fff;
  padding: 2px 8px;
  border-radius: 4px;
  margin-bottom: 6px;
}

.page-break {
  page-break-before: always;
  break-before: page;
  height: 0;
}

.pack-doc + .pack-doc {
  page-break-before: always;
  break-before: page;
  margin-top: 28px;
}

.sheet-footer {
  margin-top: 22px;
  padding-top: 10px;
  border-top: 1px solid var(--border);
  font-size: 11.5px;
  color: var(--ink-muted);
  display: flex;
  justify-content: space-between;
  gap: 12px;
}

.inline-img {
  max-width: 100%;
  height: auto;
  border-radius: 6px;
}

/* ---------- Навигатор index.html ---------- */

.nav-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(230px, 1fr));
  gap: 12px;
  margin: 12px 0 22px;
}

.nav-card {
  border: 1px solid var(--border-strong);
  border-radius: 8px;
  padding: 13px 15px;
  background: #fff;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 10px;
}

.nav-card-title {
  font-family: var(--font-display);
  font-size: 16px;
  font-weight: 700;
  color: var(--ink);
}

.nav-card-sub {
  font-size: 12.5px;
  color: var(--ink-muted);
  margin-top: 2px;
}

.nav-actions {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.btn {
  display: inline-block;
  text-decoration: none;
  font-size: 12.5px;
  font-weight: 600;
  padding: 5px 10px;
  border-radius: 5px;
  border: 1px solid var(--ink);
  color: var(--ink);
  background: #fff;
}

.btn-primary {
  background: var(--accent);
  border-color: var(--accent);
  color: #fff;
}

/* ---------- Адаптация под телефон ---------- */

@media (max-width: 640px) {
  body {
    background: var(--bg-sheet);
    font-size: 15px;
  }
  .sheet {
    margin: 0;
    border: none;
    border-radius: 0;
    box-shadow: none;
    padding: 18px 16px 26px;
  }
  .doc-title {
    font-size: 24px;
  }
  .stats-grid {
    grid-template-columns: repeat(3, 1fr);
  }
  .vitals-bar {
    grid-template-columns: 1fr;
  }
  .hero-top {
    flex-direction: column-reverse;
    gap: 12px;
  }
  .hero-portrait {
    width: 88px;
    height: 88px;
  }
}

/* ---------- Печать на бумагу A4 ---------- */

@page {
  size: A4 portrait;
  margin: 12mm 14mm;
}

@media print {
  html, body {
    background: #fff !important;
    font-size: 10.2pt;
    line-height: 1.42;
  }
  .sheet {
    max-width: none;
    margin: 0;
    padding: 0;
    border: none;
    border-radius: 0;
    box-shadow: none;
    background: #fff !important;
  }
  .pack-doc + .pack-doc {
    margin-top: 0;
  }
  .doc-title {
    font-size: 20pt;
  }
  h2 {
    font-size: 12.5pt;
    margin-top: 12px;
    margin-bottom: 5px;
  }
  p, li {
    margin-bottom: 4px;
  }
  .callout, .secret-box, .vital-card, th {
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }
  .stat-mod {
    font-size: 17pt;
  }
  .vital-value {
    font-size: 15pt;
  }
  .layout-cheatsheet .body-content {
    column-count: 2;
    column-gap: 18px;
  }
  .layout-cheatsheet .body-content h2 {
    margin-top: 10px;
  }
  .layout-cheatsheet .body-content hr {
    display: none;
  }
  .no-print {
    display: none !important;
  }
}
"""


def fmt_mod(val: str) -> str:
    s = str(val).strip()
    if not s:
        return "0"
    if s.startswith(("+", "-")):
        return s
    try:
        n = int(s)
        return f"+{n}" if n > 0 else str(n)
    except ValueError:
        return s


def render_document_article(doc: Document, game_label: str) -> str:
    layout = doc.layout
    is_pc = layout == "character-sheet"
    is_gm = layout == "gm-doc" or doc.meta.get("audience") == "gm"
    body_html = markdown_to_html(doc.body_md, doc.source_path.parent, is_character_sheet=is_pc)

    if is_pc:
        portrait_html = ""
        portrait_rel = doc.meta.get("portrait", "").strip()
        if portrait_rel:
            p_path = (doc.source_path.parent / portrait_rel).resolve()
            if not p_path.is_file():
                # Пробуем относительно корня игры
                for parent in doc.source_path.parents:
                    cand = (parent / portrait_rel).resolve()
                    if cand.is_file():
                        p_path = cand
                        break
            uri = image_to_data_uri(p_path)
            if uri:
                portrait_html = (
                    f'<img class="hero-portrait" src="{uri}" '
                    f'alt="{html.escape(doc.title)}">'
                )

        hp = html.escape(doc.meta.get("hp", "20"))
        ac = html.escape(doc.meta.get("ac", "12"))
        coins = html.escape(doc.meta.get("coins", "2"))
        tagline = doc.meta.get("tagline", "")
        tagline_html = (
            f'<p class="doc-tagline">{html.escape(tagline)}</p>' if tagline else ""
        )
        sub_html = (
            f'<p class="doc-subtitle">{html.escape(doc.subtitle)}</p>'
            if doc.subtitle
            else ""
        )

        stats_meta = [
            ("СИЛ", "Сила", doc.meta.get("str", "0")),
            ("ЛОВ", "Ловкость", doc.meta.get("dex", "0")),
            ("ВЫН", "Выносливость", doc.meta.get("con", "0")),
            ("ИНТ", "Интеллект", doc.meta.get("int", "0")),
            ("МУД", "Мудрость", doc.meta.get("wis", "0")),
            ("ХАР", "Харизма", doc.meta.get("cha", "0")),
        ]
        stats_cards = "".join(
            f'<div class="stat-box">'
            f'<div class="stat-abbr">{abbr}</div>'
            f'<div class="stat-mod">{html.escape(fmt_mod(val))}</div>'
            f'<div class="stat-name">{name}</div>'
            f"</div>"
            for abbr, name, val in stats_meta
        )

        header_html = f"""
        <div class="hero-top">
          <div class="hero-identity">
            <div class="eyebrow">Лист персонажа · {html.escape(game_label)}</div>
            <h1 class="doc-title">{html.escape(doc.title)}</h1>
            {sub_html}
            {tagline_html}
          </div>
          {portrait_html}
        </div>
        <div class="vitals-bar">
          <div class="vital-card vital-hp">
            <span class="vital-label">Здоровье (ХП)</span>
            <span class="vital-value"><span class="vital-writein">___ / </span>{hp}</span>
          </div>
          <div class="vital-card">
            <span class="vital-label">Класс Брони (КБ)</span>
            <span class="vital-value">{ac}</span>
          </div>
          <div class="vital-card vital-coins">
            <span class="vital-label">Монеты</span>
            <span class="vital-value">{coins}<span class="vital-writein"> / ___</span></span>
          </div>
        </div>
        <div class="stats-grid">{stats_cards}</div>
        """
    else:
        badge = '<div class="gm-badge">Только для Мастеров</div>' if is_gm else ""
        eyebrow_txt = doc.section_label or (
            "Материалы Мастера" if is_gm else "Материалы игрока"
        )
        sub_html = (
            f'<p class="doc-subtitle">{html.escape(doc.subtitle)}</p>'
            if doc.subtitle
            else ""
        )
        header_html = f"""
        <header class="sheet-header">
          {badge}
          <div class="eyebrow">{html.escape(eyebrow_txt)} · {html.escape(game_label)}</div>
          <h1 class="doc-title">{html.escape(doc.title)}</h1>
          {sub_html}
        </header>
        """

    footer_left = "bros d20 · Материалы Мастеров" if is_gm else "bros d20 · Для игроков"
    return f"""
    <article class="sheet pack-doc layout-{html.escape(layout)}">
      {header_html}
      <div class="body-content">
        {body_html}
      </div>
      <footer class="sheet-footer">
        <span>{html.escape(footer_left)}</span>
        <span>{html.escape(doc.title)}</span>
      </footer>
    </article>
    """


def wrap_html_page(title: str, body_content: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)}</title>
  <style>{BASE_CSS}</style>
</head>
<body>
{body_content}
</body>
</html>
"""


# ---------------------------------------------------------------------------
# Поиск Chrome и экспорт PDF
# ---------------------------------------------------------------------------

def find_chrome() -> Optional[str]:
    env_path = os.environ.get("CHROME_PATH")
    if env_path and Path(env_path).is_file():
        return env_path

    candidates = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        shutil.which("google-chrome"),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
    ]
    for cand in candidates:
        if cand and Path(cand).is_file():
            return str(cand)
    return None


def html_to_pdf(chrome_bin: str, html_path: Path, pdf_path: Path) -> Tuple[bool, str]:
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="pchk-chrome-") as tmp_profile:
        cmd = [
            chrome_bin,
            "--headless=new",
            "--disable-gpu",
            "--disable-crash-reporter",
            "--no-first-run",
            "--no-default-browser-check",
            "--no-pdf-header-footer",
            f"--user-data-dir={tmp_profile}",
            f"--print-to-pdf={pdf_path.resolve()}",
            html_path.resolve().as_uri(),
        ]
        try:
            proc = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                timeout=30,
            )
        except Exception as exc:
            return False, str(exc)

        if proc.returncode == 0 and pdf_path.is_file() and pdf_path.stat().st_size > 0:
            return True, ""
        err = (proc.stderr or proc.stdout or f"exit code {proc.returncode}").strip()
        return False, err.splitlines()[-1] if err else "unknown chrome error"


# ---------------------------------------------------------------------------
# Сбор документов игры
# ---------------------------------------------------------------------------

def load_document(path: Path, slug: str, section_label: str, default_layout: str) -> Document:
    meta, body = parse_frontmatter(path.read_text(encoding="utf-8"))
    if "layout" not in meta:
        meta["layout"] = default_layout
    if "title" not in meta:
        # Берём первый H1 как заголовок, если не задан в шапке
        m = re.match(r"^\s*#\s+(.+)$", body, flags=re.MULTILINE)
        if m:
            meta["title"] = m.group(1).strip()
            body = re.sub(r"^\s*#\s+.+\n?", "", body, count=1, flags=re.MULTILINE).lstrip("\n")
    return Document(
        source_path=path,
        slug=slug,
        meta=meta,
        body_md=body,
        section_label=section_label,
    )


def collect_md_files(directory: Path) -> List[Path]:
    if not directory.is_dir():
        return []
    files = [
        p
        for p in sorted(directory.rglob("*.md"))
        if p.name.lower() != "readme.md" and not p.name.startswith(".")
    ]
    return files


def collect_player_docs(game_dir: Path) -> List[Document]:
    docs: List[Document] = []
    public_dir = game_dir / "handouts" / "public"
    pcs_dir = game_dir / "handouts" / "pcs"

    # Памятка игрока: берём локальную версию игры, если есть, иначе общую из system/rules/
    local_cheat = public_dir / "player-cheatsheet.md"
    global_cheat = ROOT / "system" / "rules" / "player-cheatsheet.md"
    if local_cheat.is_file():
        docs.append(load_document(local_cheat, "00-player-cheatsheet", "Памятка игрока", "cheatsheet"))
    elif global_cheat.is_file():
        docs.append(load_document(global_cheat, "00-player-cheatsheet", "Памятка игрока", "cheatsheet"))

    for path in collect_md_files(public_dir):
        if path.name == "player-cheatsheet.md":
            continue
        docs.append(load_document(path, f"public-{path.stem}", "Общая раздатка", "handout"))

    for path in collect_md_files(pcs_dir):
        docs.append(load_document(path, f"pc-{path.stem}", "Лист персонажа", "character-sheet"))

    return docs


def collect_gm_docs(game_dir: Path) -> List[Document]:
    docs: List[Document] = []
    sections = [
        ("gm", "Шпаргалка Мастеров"),
        ("plot", "Сюжет и сцены"),
        ("locations", "Локации"),
        ("characters/pcs", "Персонажи (заметки Мастеров)"),
        ("characters/npcs", "NPC"),
        ("mechanics", "Механики и бои"),
    ]
    for rel, label in sections:
        base = game_dir / rel
        for path in collect_md_files(base):
            prefix = rel.replace("/", "-")
            docs.append(load_document(path, f"{prefix}-{path.stem}", label, "gm-doc"))
    return docs


def render_index_html(
    game_label: str,
    player_entries: List[Tuple[Document, Path, Optional[Path]]],
    gm_entries: List[Tuple[Document, Path, Optional[Path]]],
    pack_entries: List[Tuple[str, str, Path, Optional[Path]]],
    dist_dir: Path,
) -> str:
    def make_card(title: str, sub: str, html_p: Path, pdf_p: Optional[Path]) -> str:
        rel_html = html_p.relative_to(dist_dir).as_posix()
        pdf_btn = ""
        if pdf_p and pdf_p.is_file():
            rel_pdf = pdf_p.relative_to(dist_dir).as_posix()
            pdf_btn = f'<a class="btn btn-primary" href="{html.escape(rel_pdf)}">PDF</a>'
        return (
            '<div class="nav-card">'
            f'<div><div class="nav-card-title">{html.escape(title)}</div>'
            f'<div class="nav-card-sub">{html.escape(sub)}</div></div>'
            f'<div class="nav-actions">'
            f'<a class="btn" href="{html.escape(rel_html)}">HTML</a>{pdf_btn}'
            f"</div></div>"
        )

    packs_html = (
        "".join(make_card(t, s, hp, pp) for t, s, hp, pp in pack_entries)
        or "<p>Сборники пока не сформированы.</p>"
    )
    players_html = (
        "".join(
            make_card(d.title, d.subtitle or d.section_label, hp, pp)
            for d, hp, pp in player_entries
        )
        or "<p>Пока нет файлов в <code>handouts/</code>.</p>"
    )
    gm_html = (
        "".join(
            make_card(d.title, d.section_label, hp, pp) for d, hp, pp in gm_entries
        )
        or "<p>Пока нет материалов в <code>gm/</code>, <code>plot/</code> и т.д.</p>"
    )

    body = f"""
    <main class="sheet">
      <header class="sheet-header">
        <div class="eyebrow">Собранные материалы к игре</div>
        <h1 class="doc-title">{html.escape(game_label)}</h1>
        <p class="doc-subtitle">Готово для печати на A4 и пересылки в Telegram. Разделы игроков и Мастеров строго изолированы.</p>
      </header>

      <h2>Сборники для быстрой печати (A4)</h2>
      <div class="nav-grid">{packs_html}</div>

      <h2>Игрокам — строго без спойлеров</h2>
      <div class="nav-grid">{players_html}</div>

      <h2>Только для Мастеров (спойлеры!)</h2>
      <div class="nav-grid">{gm_html}</div>
    </main>
    """
    return wrap_html_page(f"Материалы — {game_label}", body)


def build_game(game_slug: str, only: str, generate_pdf: bool) -> int:
    game_dir = ROOT / "games" / game_slug
    if not game_dir.is_dir():
        print(f"Ошибка: игра '{game_slug}' не найдена в {ROOT / 'games'}", file=sys.stderr)
        return 1

    brief_path = game_dir / "BRIEF.md"
    game_label = game_slug
    if brief_path.is_file():
        bmeta, _ = parse_frontmatter(brief_path.read_text(encoding="utf-8"))
        if bmeta.get("title"):
            game_label = bmeta["title"].replace("Бриф игры — ", "")

    dist_dir = game_dir / "dist"
    players_out = dist_dir / "players"
    gm_out = dist_dir / "gm"
    print_out = dist_dir / "print"
    for folder in (players_out, gm_out, print_out):
        folder.mkdir(parents=True, exist_ok=True)

    chrome = find_chrome() if generate_pdf else None
    if generate_pdf and not chrome:
        print("Примечание: Google Chrome не найден — собираю только HTML (PDF можно сохранить через печать в браузере).")

    pdf_failed_once = False

    def maybe_pdf(html_p: Path) -> Optional[Path]:
        nonlocal pdf_failed_once
        if not chrome or pdf_failed_once:
            return None
        pdf_p = html_p.with_suffix(".pdf")
        ok, err = html_to_pdf(chrome, html_p, pdf_p)
        if not ok:
            print(f"Предупреждение: не удалось собрать PDF через Chrome ({err}). Продолжаю сборку HTML.")
            pdf_failed_once = True
            return None
        return pdf_p

    player_entries: List[Tuple[Document, Path, Optional[Path]]] = []
    gm_entries: List[Tuple[Document, Path, Optional[Path]]] = []
    pack_entries: List[Tuple[str, str, Path, Optional[Path]]] = []

    if only in ("all", "players"):
        pdocs = collect_player_docs(game_dir)
        for doc in pdocs:
            out_html = players_out / f"{doc.slug}.html"
            out_html.write_text(
                wrap_html_page(doc.title, render_document_article(doc, game_label)),
                encoding="utf-8",
            )
            player_entries.append((doc, out_html, maybe_pdf(out_html)))

        # Эти карточки показывают по ходу игры. В стартовый пакет они не входят.
        for source in sorted((game_dir / "handouts" / "public").glob("*-fyi.html")):
            content = source.read_text(encoding="utf-8")
            title = re.search(r"<title>([^<]+)</title>", content, re.IGNORECASE)
            doc = Document(
                source_path=source,
                slug=source.stem,
                meta={"title": html.unescape(title[1].strip()) if title else source.stem},
                section_label="Показать отдельно по ходу игры",
            )
            out_html = players_out / source.name
            out_html.write_text(content, encoding="utf-8")
            player_entries.append((doc, out_html, maybe_pdf(out_html)))

        if pdocs:
            combined = "\n".join(render_document_article(d, game_label) for d in pdocs)
            pack_html = print_out / "players-pack.html"
            pack_html.write_text(
                wrap_html_page(f"Игроки — {game_label}", combined),
                encoding="utf-8",
            )
            pack_entries.append(
                (
                    "Пакет игроков (печать A4)",
                    f"Документов: {len(pdocs)} · без спойлеров",
                    pack_html,
                    maybe_pdf(pack_html),
                )
            )

    if only in ("all", "gm"):
        gdocs = collect_gm_docs(game_dir)
        for doc in gdocs:
            out_html = gm_out / f"{doc.slug}.html"
            out_html.write_text(
                wrap_html_page(doc.title, render_document_article(doc, game_label)),
                encoding="utf-8",
            )
            gm_entries.append((doc, out_html, maybe_pdf(out_html)))

        if gdocs:
            combined = "\n".join(render_document_article(d, game_label) for d in gdocs)
            pack_html = print_out / "gm-pack.html"
            pack_html.write_text(
                wrap_html_page(f"Мастера — {game_label}", combined),
                encoding="utf-8",
            )
            pack_entries.append(
                (
                    "Пакет Мастеров (печать A4)",
                    f"Документов: {len(gdocs)} · спойлеры",
                    pack_html,
                    maybe_pdf(pack_html),
                )
            )

    index_path = dist_dir / "index.html"
    index_path.write_text(
        render_index_html(game_label, player_entries, gm_entries, pack_entries, dist_dir),
        encoding="utf-8",
    )

    total_html = len(player_entries) + len(gm_entries) + len(pack_entries) + 1
    total_pdf = sum(
        1
        for _, _, p in [*player_entries, *gm_entries]
        if p is not None
    ) + sum(1 for _, _, _, p in pack_entries if p is not None)
    print(f"Готово! Собрано для '{game_slug}': HTML={total_html}, PDF={total_pdf}.")
    print(f"Навигатор: {index_path}")
    return 0


def build_demo(generate_pdf: bool) -> int:
    """Собирает временную демонстрацию из шаблона героя и памятки игрока в /tmp."""
    out_dir = Path(tempfile.gettempdir()) / "bros-d20-demo"
    out_dir.mkdir(parents=True, exist_ok=True)
    docs = [
        load_document(
            ROOT / "system" / "rules" / "player-cheatsheet.md",
            "player-cheatsheet",
            "Памятка игрока",
            "cheatsheet",
        ),
        load_document(
            ROOT / "system" / "templates" / "pc-sheet.md",
            "template-pc-sheet",
            "Лист персонажа",
            "character-sheet",
        ),
    ]
    chrome = find_chrome() if generate_pdf else None
    for doc in docs:
        out_html = out_dir / f"{doc.slug}.html"
        out_html.write_text(
            wrap_html_page(doc.title, render_document_article(doc, "Демо макета")),
            encoding="utf-8",
        )
        pdf_note = ""
        if chrome:
            ok, err = html_to_pdf(chrome, out_html, out_html.with_suffix(".pdf"))
            pdf_note = " (+ PDF)" if ok else f" (без PDF: {err})"
        print(f"  {out_html}{pdf_note}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Сборка игровых материалов bros d20 в HTML/PDF под печать и телефон."
    )
    parser.add_argument(
        "game_slug",
        nargs="?",
        help="Папка игры внутри games/ (например, 2026-2027-new-year)",
    )
    parser.add_argument(
        "--only",
        choices=("all", "players", "gm"),
        default="all",
        help="Собрать все материалы, только для игроков или только для Мастеров",
    )
    parser.add_argument(
        "--no-pdf",
        action="store_true",
        help="Не вызывать Chrome для генерации PDF (собрать только HTML)",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Собрать демо-превью макетов в /tmp/bros-d20-demo",
    )
    args = parser.parse_args()

    if args.demo:
        return build_demo(generate_pdf=not args.no_pdf)
    if not args.game_slug:
        parser.error("Укажите название игры (например: 2026-2027-new-year) или флаг --demo")
    return build_game(args.game_slug, only=args.only, generate_pdf=not args.no_pdf)


if __name__ == "__main__":
    raise SystemExit(main())
