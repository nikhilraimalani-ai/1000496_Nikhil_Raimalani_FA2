"""Run with:  python -m pytest -q tests"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from engine import score
from label import parse
from scanner import checksum_ok
import catalog as C

def s(**kw):
    base = dict(garment="T-shirt", comp={"Cotton (conventional)": 100}, origin="Bangladesh", dyeing="Conventional dyeing")
    base.update(kw); return score(base)

def test_grades_in_range():
    for it in C.ITEMS.values():
        sc = it["score"]
        assert 0 <= sc["overall"] <= 100 and sc["grade"] in "ABCDE"
        assert all(0 <= v <= 100 for v in sc["pillars"].values())

def test_second_hand_beats_new():
    assert s(condition="Second-hand / thrifted")["overall"] > s()["overall"] + 20

def test_organic_certified_beats_conventional():
    assert s(comp={"Cotton (organic)": 100}, certs=["GOTS (Global Organic Textile Standard)"])["overall"] > s()["overall"]

def test_fake_cert_is_ignored():
    r = s(comp={"Polyester (virgin)": 100}, certs=["GOTS (Global Organic Textile Standard)"])
    assert r["dropped"] and not r["certs"]

def test_garment_type_changes_footprint():
    assert s(garment="Jeans")["co2"] > s(garment="T-shirt")["co2"] * 2

def test_process_and_origin_matter():
    assert s(origin="Portugal")["co2"] < s(origin="India")["co2"]
    assert s(dyeing="Undyed / natural colour")["pillars"]["chem"] > s()["pillars"]["chem"]
    assert s(finishes=["PFAS water-repellent"])["pillars"]["chem"] < s()["pillars"]["chem"]

def test_elastane_blend_hurts_circularity():
    assert s(comp={"Cotton (conventional)": 95, "Elastane / Spandex": 5})["pillars"]["circ"] < s()["pillars"]["circ"]

def test_label_parsing():
    p = parse(["60% COTTON", "40% POLYESTER", "MADE IN INDIA", "MACHINE WASH 30°C", "GOTS"])
    assert p["comp"] == {"Cotton (conventional)": 60, "Polyester (virgin)": 40}
    assert p["origin"] == "India" and p["care"] == "Cold wash, line dry"
    assert parse(["COTTON 80% POLYESTER 20%"])["comp"] == {"Cotton (conventional)": 80, "Polyester (virgin)": 20}
    assert parse(["Shell: Polyamide 100%"])["comp"] == {"Nylon (virgin)": 100}
    assert parse(["MACHINEWASH4O°C", "TUMBLEDRYLOW"])["care"] == "Warm wash, tumble dry"

def test_barcode_checksums():
    assert all(checksum_ok(c) for c in C.ITEMS)
    assert not checksum_ok("2000000001006")
