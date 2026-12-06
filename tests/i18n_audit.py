"""i18n audit (v2.0): list UI strings that lack a translation.

Run with the project venv::

    venv\\Scripts\\python.exe tests\\i18n_audit.py

It walks the sources with the AST (so multi-line and implicitly-concatenated
literals are collected), adds the dynamic tables (tweaks, sections, themes,
accents, start tabs, release notes) and reports every English source key that
is missing from a language table. Exit code 1 when anything is missing.
"""

from __future__ import annotations

import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# methods/constructors whose string arguments are shown through i18n
_NAMES_ATTR = {"tr", "bind"}          # i18n.tr(...), i18n.bind(...)
_NAMES_CALL = {
    "InfoButton": (0, 1),             # title + body
    "SectionCard": (0,),               # card title
    "_label": (0,),                    # settings row label
    "_toggle_row": (0, 1),             # toggle title + detail
    "_run_repair": (0,),               # toolbox repair action label
}
_SKIP_DIRS = {"venv", ".git", "__pycache__", "build", "dist", "node_modules",
              "tests"}


def literal(node: ast.AST | None) -> str | None:
    if node is None:
        return None
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        left, right = literal(node.left), literal(node.right)
        if left is not None and right is not None:
            return left + right
    return None


def collect_sources() -> set[str]:
    keys: set[str] = set()
    for path in sorted(ROOT.rglob("*.py")):
        if any(part in _SKIP_DIRS for part in path.parts):
            continue
        try:
            # utf-8-sig: several source files start with a BOM
            tree = ast.parse(path.read_text(encoding="utf-8-sig"))
        except (OSError, SyntaxError):
            continue
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            func = node.func
            if isinstance(func, ast.Attribute):
                name = func.attr
            elif isinstance(func, ast.Name):
                name = func.id
            else:
                continue
            if name in _NAMES_ATTR:
                arg = node.args[0] if name == "tr" else (
                    node.args[1] if len(node.args) > 1 else None)
                text = literal(arg)
                if text:
                    keys.add(text)
            elif name in _NAMES_CALL:
                for index in _NAMES_CALL[name]:
                    if index < len(node.args):
                        text = literal(node.args[index])
                        if text:
                            keys.add(text)
    return keys


def collect_tables() -> set[str]:
    """Dynamic keys that only exist as data structures."""
    from core import profiles
    from ui.pages import settings_page, updates_page

    keys: set[str] = set()
    for spec in profiles.TWEAKS.values():
        keys.update((spec.label, spec.detail))
    for spec in profiles.SECTIONS.values():
        keys.update((spec.name, spec.detail))
    for spec in profiles.PROFILES.values():
        keys.update((spec.name, spec.subtitle, spec.detail))
    for _key, label, _swatch in settings_page._THEMES:
        keys.add(label)
    for _color, name in settings_page._ACCENTS:
        keys.add(name)
    for label, _idx in settings_page._START_PAGES:
        keys.add(label)
    for release in updates_page.RELEASE_NOTES:
        keys.add(release["version"])
        keys.add(release["title"])
        keys.update(release["badges"])
        for item in release["items"]:
            keys.add(item["text"])
            keys.add(item["tag"])
    return keys


def all_source_keys() -> set[str]:
    """Every translatable key the app can show (code + dynamic tables)."""
    import re

    keys = collect_sources() | collect_tables()
    # pure version badges (v1.2.3) are identifiers, not translatable copy
    return {k for k in keys if not re.fullmatch(r"v\d+\.\d+\.\d+", k)}


def main() -> int:
    import json

    from utils import i18n

    keys = all_source_keys()
    print(f"collected {len(keys)} English source keys")
    total_missing = 0
    missing_all: list[str] = []
    for code in ("ru", "de", "fr", "es", "zh", "ko"):
        table = i18n.TRANSLATIONS.get(code, {})
        missing = sorted(k for k in keys if k not in table)
        print(f"  {code}: {len(missing)} missing")
        total_missing += len(missing)
        if code == "ru":
            missing_all = missing
            if missing:
                # ASCII-safe dump so the console code page can't mangle it
                target = Path(__file__).with_name("missing_keys.json")
                target.write_text(
                    json.dumps(missing, ensure_ascii=True, indent=1),
                    encoding="utf-8")
                print(f"  wrote {target.name}")
    if missing_all:
        print("  --- missing in ru ---")
        for key in missing_all:
            print(f"    {key!r}")
    return 1 if total_missing else 0


if __name__ == "__main__":
    raise SystemExit(main())
