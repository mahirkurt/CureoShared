"""Paket sözleşmesi: sürüm eşitliği, bağlayıcılar, beceri adları ve güncel yüzeyler."""
import json
import re
import subprocess
import sys
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[1]
REPO = PLUGIN.parents[1]


def _json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_versions_match():
    entry = _json(REPO / ".claude-plugin/marketplace.json")["plugins"][0]
    versions = {_json(PLUGIN / d / "plugin.json")["version"] for d in (".claude-plugin", ".codex-plugin", ".cursor-plugin")}
    assert versions == {entry["version"]}


CARBON = "https://mcp.carbondesignsystem.com/mcp"


def test_connectors_are_public_https_without_static_credentials():
    servers = _json(PLUGIN / ".mcp.json")["mcpServers"]
    assert set(servers) == {"edupedia", "maarif-mufredat", "egitim-kaynak", "carbon-mcp"}
    assert servers.pop("carbon-mcp") == {"type": "http", "url": CARBON}
    for server in servers.values():
        assert set(server) == {"type", "url"}
        assert re.fullmatch(r"https://[a-z-]+\.cureonics\.com/mcp", server["url"])


def test_skill_names_match_directories():
    for path in (PLUGIN / "skills").glob("*/SKILL.md"):
        front = path.read_text(encoding="utf-8").split("---\n", 2)[1]
        assert f"name: {path.parent.name}\n" in front
        assert "description: " in front


def test_only_tools_of_the_edupedia_server_are_used():
    known = {"durum", "rehber", "kapsam", "kaynak_oku", "belirtke", "tasarim", "gorsel", "derle", "dis_tasarim", "teslim", "pedagoji_kaniti"}
    for folder in ("skills", "commands", "surfaces"):
        for path in (PLUGIN / folder).rglob("*.md"):
            used = set(re.findall(r"\bedupedia_([a-z_]+)", path.read_text(encoding="utf-8")))
            assert used <= known, (path, used - known)


def test_surfaces_are_current():
    subprocess.run([sys.executable, str(PLUGIN / "scripts/build_surfaces.py"), "--check"], check=True)
