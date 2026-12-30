"""Çalışma föyü üreticisi: doğruluk denetimleri, Carbon MCP köprüsü, edupedia dönüşümü ve gerçek PDF."""
import copy
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

SKILL = Path(__file__).resolve().parents[1] / "skills/calisma-foyu"
SCRIPTS = SKILL / "scripts"
sys.path.insert(0, str(SCRIPTS))
import figures  # noqa: E402
import ortam  # noqa: E402

ORNEK = json.loads((SKILL / "assets/ornek-foy.json").read_text(encoding="utf-8"))
kurulu = pytest.mark.skipif(
    not ortam.HAZIR.exists() and not os.environ.get("FOY_TEST_ZORUNLU"), reason="setup.sh çalıştırılmamış")


def calistir(betik, *args):
    r = subprocess.run([sys.executable, str(SCRIPTS / betik), *map(str, args)], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def lint(tmp_path, degistir):
    foy = copy.deepcopy(ORNEK)
    degistir(foy)
    yol = tmp_path / "foy.json"
    yol.write_text(json.dumps(foy, ensure_ascii=False), encoding="utf-8")
    return calistir("build.py", yol, "--lint-only")


def bloklar(foy):
    return foy["sections"][0]["blocks"]


def sorular(foy):
    return foy["sections"][1]["blocks"][0]["items"]


def test_calc_is_restricted():
    assert figures.calc("sqrt(16)==4") is True
    assert figures.sides("16*12==192") == [192, 192]
    with pytest.raises(ValueError):
        figures.calc("__import__('os').getcwd()")


@kurulu
def test_example_is_clean(tmp_path):
    kod, cikti = lint(tmp_path, lambda f: None)
    assert kod == 0 and "UYARI" not in cikti, cikti


@kurulu
@pytest.mark.parametrize("degistir, beklenen", [
    (lambda f: f["sections"][0].update(facts=[{"text": "x", "ref": "uydurma"}]), "ref biçimi geçersiz"),
    (lambda f: sorular(f)[0].update(level=5), "level 1, 2 ya da 3"),
    (lambda f: bloklar(f)[3].update(check="12*5==61"), "hesap tutmuyor"),
    (lambda f: bloklar(f)[0].pop("text"), "eksik alan 'text'"),
    (lambda f: bloklar(f)[1]["visual"].update(kind="piechart"), "bilinmeyen figür"),
    (lambda f: bloklar(f).append({"type": "figure", "visual": {"kind": "vega", "alt": "x", "spec": {"data": {"url": "https://example.com/a.csv"}}}}), "uzaktan veri"),
    (lambda f: bloklar(f).append({"type": "figure", "visual": {"kind": "svg", "alt": "x", "svg": '<svg><image href="//example.com/x.png"/></svg>'}}), "dış bağlantı"),
    (lambda f: bloklar(f).append({"type": "figure", "visual": {"kind": "svg", "alt": "x", "svg": "<svg><style>@import 'x'</style></svg>"}}), "dış bağlantı"),
])
def test_bad_input_is_rejected_with_a_clear_message(tmp_path, degistir, beklenen):
    kod, cikti = lint(tmp_path, degistir)
    assert kod == 1 and beklenen in cikti and "Traceback" not in cikti, cikti


@kurulu
@pytest.mark.parametrize("ref", ["pasaj:edupedia:ab12:kitap/506/56-67::10", "kitap:506:57", "oer:vikipedi:1", "https://example.org/a", "kullanici:Ders notu.pdf"])
def test_known_refs_are_accepted(tmp_path, ref):
    kod, cikti = lint(tmp_path, lambda f: f["sections"][0].update(facts=[{"text": "x", "ref": ref}]))
    assert kod == 0, cikti


@kurulu
def test_wrong_answer_key_is_flagged(tmp_path):
    _, cikti = lint(tmp_path, lambda f: sorular(f)[0].update(correct=2))
    assert "hiçbir check ifadesinde geçmiyor" in cikti
    _, cikti = lint(tmp_path, lambda f: sorular(f)[1].pop("check"))
    assert "check yok" in cikti


@kurulu
def test_internal_svg_references_are_allowed(tmp_path):
    svg = '<svg viewBox="0 0 9 9"><defs><path id="a" d="M0 0L1 1"/></defs><use href="#a"/><path fill="url(#g)" d="M0 0"/></svg>'
    kod, cikti = lint(tmp_path, lambda f: bloklar(f).append({"type": "figure", "visual": {"kind": "svg", "alt": "x", "svg": svg}}))
    assert kod == 0, cikti


@kurulu
def test_pictogram_saved_from_carbon_mcp_is_used(tmp_path):
    klasor = tmp_path / "piktogram"
    klasor.mkdir()
    (klasor / "yeni-simge.svg").write_text('<?xml version="1.0"?>\n<svg id="L" viewBox="0 0 32 32"><path d="M0 0L9 9"/></svg>', encoding="utf-8")
    kod, cikti = lint(tmp_path, lambda f: f["meta"].update(hero={"pictogram": "yeni-simge"}))
    assert kod == 0, cikti
    (klasor / "yeni-simge.svg").write_text("<svg><script>1</script></svg>", encoding="utf-8")
    kod, cikti = lint(tmp_path, lambda f: f["meta"].update(hero={"pictogram": "yeni-simge"}))
    assert kod == 1 and "güvenli" in cikti


@kurulu
def test_pdf_with_carbon_mcp_example_options(tmp_path):
    """get_charts(vanilla, bar, full) yanıtındaki groupedHorizontalBarOptions olduğu gibi yapıştırılır."""
    foy = copy.deepcopy(ORNEK)
    bloklar(foy)[5]["visual"] = {
        "kind": "carbon", "chart": "GroupedBarChart", "mm": 60, "alt": "Gruplu yatay çubuk",
        "data": [{"group": g, "key": k, "value": v} for g, k, v in [("Ece", "Pzt", 5), ("Ece", "Sal", 7), ("Can", "Pzt", 6), ("Can", "Sal", 9)]],
        "options": {"title": "Horizontal grouped bar (discrete)", "axes": {"left": {"scaleType": "ScaleTypes.LABELS", "mapsTo": "key"}, "bottom": {"mapsTo": "value"}}, "height": "400px"},
    }
    yol, pdf = tmp_path / "foy.json", tmp_path / "foy.pdf"
    yol.write_text(json.dumps(foy, ensure_ascii=False), encoding="utf-8")
    kod, cikti = calistir("build.py", yol, "-o", pdf, "--keep-html")
    assert kod == 0 and "HATA" not in cikti, cikti
    from pypdf import PdfReader
    metin = "\n".join(s.extract_text() for s in PdfReader(pdf).pages)
    assert metin.count("Horizontal grouped bar (discrete)") == 1
    assert "Çözümler" in metin and "192 km" in metin


def test_edupedia_conversion_maps_outcomes_per_section(tmp_path):
    foy = copy.deepcopy(ORNEK)
    foy["meta"]["outcomes"] = ["A.1", "A.2"]
    for i, bolum in enumerate(foy["sections"]):
        bolum.update(outcomes=[f"A.{i + 1}"], facts=[{"text": "olgu", "ref": f"kitap:5:{i + 1}"}])
    yol, hedef = tmp_path / "foy.json", tmp_path / "m.json"
    yol.write_text(json.dumps(foy, ensure_ascii=False), encoding="utf-8")
    kod, cikti = calistir("to_edupedia.py", yol, "--doc", 5, "--pages", "1-2", "--book", "Kitap", "-o", hedef)
    assert kod == 0, cikti
    m = json.loads(hedef.read_text(encoding="utf-8"))
    kazanim = {o["code"]: o["mappedTo"] for o in m["curriculum"]["outcomes"]}
    assert "t1" in kazanim["A.1"] and "t1" not in kazanim["A.2"] and "t2" in kazanim["A.2"]
    assert "A.1" in m["meta"]["sourceCitation"]
