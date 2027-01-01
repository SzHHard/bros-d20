#!/usr/bin/env python3
"""
Валидатор целостности репозитория bros d20.

Проверяет:
1. Наличие обязательных файлов системы, вселенных и игр.
2. Отсутствие битых относительных Markdown-ссылок.
3. Отсутствие мастерских спойлер-маркеров в папках handouts/.
4. Корректность статов и параметров во всех листах персонажей (layout: character-sheet).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Dict, List, Tuple


ROOT = Path(__file__).resolve().parent.parent

REQUIRED_REPO_FILES = [
    "README.md",
    "AGENTS.md",
    "system/rules/core-rules.md",
    "system/rules/player-cheatsheet.md",
    "system/rules/co-gm-guide.md",
    "system/editorial/voice-and-style.md",
    "system/pipeline/game-creation-pipeline.md",
    "system/pipeline/session-handoff.md",
    "references/pchk-anatomy.md",
    "tools/build_materials.py",
    "tools/validate_repo.py",
]

SPOILER_PATTERNS = [
    re.compile(r"\bGM-ONLY\b", re.IGNORECASE),
    re.compile(r"<!--\s*(gm-only|spoiler)", re.IGNORECASE),
    re.compile(r"ТОЛЬКО ДЛЯ МАСТЕРА", re.IGNORECASE),
]

LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")


def parse_frontmatter(text: str) -> Dict[str, str]:
    lines = text.lstrip("\ufeff").splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    meta: Dict[str, str] = {}
    for line in lines[1:]:
        if line.strip() == "---":
            return meta
        if ":" in line and not line.strip().startswith("#"):
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip('"').strip("'")
    return {}


def strip_code_blocks(text: str) -> str:
    return re.sub(r"```.*?```", "", text, flags=re.DOTALL)


def check_links(md_path: Path, errors: List[str]) -> None:
    content = strip_code_blocks(md_path.read_text(encoding="utf-8"))
    for m in LINK_RE.finditer(content):
        target = m.group(1).strip()
        if not target or target.startswith(("#", "http://", "https://", "mailto:")):
            continue
        target_clean = target.split("#", 1)[0].split("?", 1)[0]
        if not target_clean:
            continue
        # Пропускаем угловые скобки-плейсхолдеры вроде <game>
        if "<" in target_clean or ">" in target_clean:
            continue
        resolved = (md_path.parent / target_clean).resolve()
        if not resolved.exists():
            rel_src = md_path.relative_to(ROOT)
            errors.append(f"Битая ссылка в {rel_src}: '{target}'")
        elif "handouts" in md_path.parts and (ROOT / "players") in resolved.parents:
            rel_src = md_path.relative_to(ROOT)
            errors.append(
                f"Раздатка игрока {rel_src} ссылается на мастерский профиль игрока: '{target}'"
            )


def check_character_sheet(md_path: Path, errors: List[str], warnings: List[str]) -> None:
    meta = parse_frontmatter(md_path.read_text(encoding="utf-8"))
    if meta.get("layout", "").lower() != "character-sheet":
        return

    rel = md_path.relative_to(ROOT)
    required = ("title", "hp", "ac", "str", "dex", "con", "int", "wis", "cha")
    for field in required:
        if not meta.get(field):
            errors.append(f"В листе героя {rel} отсутствует обязательное поле '{field}'")

    # Проверка чисел
    try:
        hp = int(meta.get("hp", "0"))
        if hp <= 0 or hp > 200:
            warnings.append(f"Подозрительное ХП ({hp}) в {rel}")
    except ValueError:
        errors.append(f"Поле 'hp' должно быть целым числом в {rel}")

    try:
        ac = int(meta.get("ac", "0"))
        if ac < 5 or ac > 25:
            warnings.append(f"Подозрительный КБ ({ac}) в {rel}")
    except ValueError:
        errors.append(f"Поле 'ac' должно быть целым числом в {rel}")

    for stat in ("str", "dex", "con", "int", "wis", "cha"):
        val = meta.get(stat, "")
        if not val:
            continue
        try:
            num = int(val)
            if num < -6 or num > 8:
                warnings.append(f"Необычный модификатор {stat}={val} в {rel}")
        except ValueError:
            errors.append(f"Модификатор '{stat}' должен быть числом (например +2 или -1) в {rel}")


def validate() -> Tuple[List[str], List[str]]:
    errors: List[str] = []
    warnings: List[str] = []

    # 1. Базовая структура
    for rel in REQUIRED_REPO_FILES:
        if not (ROOT / rel).is_file():
            errors.append(f"Не найден обязательный файл: {rel}")

    # 2. Вселенные
    universes_dir = ROOT / "universes"
    if not universes_dir.is_dir():
        errors.append("Отсутствует папка universes/")
    else:
        for udir in sorted(p for p in universes_dir.iterdir() if p.is_dir()):
            for req in ("overview.md", "canon.md", "timeline.md"):
                if not (udir / req).is_file():
                    errors.append(f"Во вселенной '{udir.name}' отсутствует {req}")

    # 3. Игры
    games_dir = ROOT / "games"
    if not games_dir.is_dir():
        errors.append("Отсутствует папка games/")
    else:
        for gdir in sorted(p for p in games_dir.iterdir() if p.is_dir()):
            for req in ("BRIEF.md", "STATUS.md", "aftermath.md"):
                if not (gdir / req).is_file():
                    errors.append(f"В игре '{gdir.name}' отсутствует {req}")

            # 3а. Граница спойлеров в handouts/
            handouts_dir = gdir / "handouts"
            if handouts_dir.is_dir():
                for hfile in sorted(handouts_dir.rglob("*")):
                    if hfile.suffix.lower() not in {".md", ".html"} or not hfile.is_file():
                        continue
                    if hfile.name.lower() == "readme.md":
                        continue
                    text = hfile.read_text(encoding="utf-8")
                    for pat in SPOILER_PATTERNS:
                        if pat.search(text):
                            errors.append(
                                f"Обнаружен спойлер-маркер в раздатке игрока: "
                                f"{hfile.relative_to(ROOT)}"
                            )
                    if hfile.suffix.lower() == ".html":
                        if re.search(r"""(?:href|src)\s*=\s*["'][^"']*\bplayers/""", text, re.I):
                            errors.append(f"Ссылка на профиль игрока: {hfile.relative_to(ROOT)}")
                    else:
                        check_character_sheet(hfile, errors, warnings)

    # 4. Проверка ссылок во всех .md (кроме dist/) и проверка шаблона героя
    for md_path in sorted(ROOT.rglob("*.md")):
        if "dist" in md_path.parts or ".git" in md_path.parts:
            continue
        check_links(md_path, errors)
        if "templates" in md_path.parts:
            check_character_sheet(md_path, errors, warnings)

    return errors, warnings


def main() -> int:
    errors, warnings = validate()
    if warnings:
        print("Предупреждения:")
        for w in warnings:
            print(f"  [!] {w}")
    if errors:
        print("Ошибки валидации:")
        for e in errors:
            print(f"  [x] {e}")
        print(f"\nИтог: ошибок — {len(errors)}, предупреждений — {len(warnings)}.")
        return 1

    print(f"Проверка пройдена чисто: ошибок — 0, предупреждений — {len(warnings)}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
