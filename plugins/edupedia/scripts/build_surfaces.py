#!/usr/bin/env python3
"""claude.ai ve ChatGPT paketlerini becerilerden üretir (yalnız stdlib).

    python3 plugins/edupedia/scripts/build_surfaces.py           # yaz
    python3 plugins/edupedia/scripts/build_surfaces.py --check   # bayat dosya varsa exit 1
    python3 plugins/edupedia/scripts/build_surfaces.py --zip     # yaz + dist/edupedia-claude-ai.zip, dist/calisma-foyu.zip
"""
from __future__ import annotations

import argparse
import json
import sys
import zipfile
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[1]
SKILLS = ("konu-anlatimi", "deneme-sinavi")
DESCRIPTION = (
    "Türkiye Yüzyılı Maarif Modeli kazanımlarına dayalı konu anlatımı ve resmî şablona göre deneme sınavı "
    "hazırlar, HTML, PDF veya DOCX indirme bağlantısı verir. Ders materyali, LGS veya TYT denemesi isteklerinde kullan."
)


def _body(name: str) -> str:
    return (PLUGIN / "skills" / name / "SKILL.md").read_text(encoding="utf-8").split("---\n", 2)[2].strip()


def render() -> dict[str, str]:
    version = json.loads((PLUGIN / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))["version"]
    url = json.loads((PLUGIN / ".mcp.json").read_text(encoding="utf-8"))["mcpServers"]["edupedia"]["url"]
    flow = (
        f"`edupedia` MCP ucu: {url} (Google hesabıyla OAuth; statik Authorization başlığı ekleme).\n"
        "İstenen materyal türüne göre aşağıdaki akışı uygula.\n\n" + "\n\n".join(map(_body, SKILLS)) + "\n"
    )
    header = f'---\nname: edupedia\ndescription: {json.dumps(DESCRIPTION, ensure_ascii=False)}\nmetadata:\n  version: "{version}"\n---\n\n'
    return {
        "surfaces/claude-ai/edupedia/SKILL.md": header + "# edupedia\n\n" + flow,
        "surfaces/chatgpt/chatgpt-instructions.md": "# edupedia — ChatGPT talimatı\n\n" + flow,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--zip", action="store_true")
    args = ap.parse_args()
    files = render()
    if args.check:
        stale = [r for r, t in files.items() if not (PLUGIN / r).is_file() or (PLUGIN / r).read_text(encoding="utf-8") != t]
        print("\n".join(f"bayat: {r}" for r in stale) or "yüzeyler güncel")
        return bool(stale)
    for rel, text in files.items():
        path = PLUGIN / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    if args.zip:
        target = PLUGIN / "dist/edupedia-claude-ai.zip"
        target.parent.mkdir(exist_ok=True)
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("edupedia/SKILL.md", files["surfaces/claude-ai/edupedia/SKILL.md"])
        print(target)
        target = PLUGIN / "dist/calisma-foyu.zip"
        source = PLUGIN / "skills/calisma-foyu"
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as zf:
            for path in sorted(source.rglob("*")):
                if path.is_file() and "__pycache__" not in path.parts:
                    zf.write(path, Path("calisma-foyu") / path.relative_to(source))
        print(target)
    return 0


if __name__ == "__main__":
    sys.exit(main())
