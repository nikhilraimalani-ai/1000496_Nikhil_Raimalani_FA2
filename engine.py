"""SustainStyle impact engine: a simplified, transparent cradle-to-gate LCA plus four qualitative pillars.

score(spec) -> dict with absolute footprints (kg CO2e, litres), six 0-100 pillars, overall score,
grade, traffic light, data confidence, the biggest drivers and concrete improvement tips.
"""
import math
from data import (FIBRES, GARMENTS, DYEING, FINISHES, PRODUCTION, ORIGINS, CERTS, CONDITIONS,
                  CARE, CMT_KWH, TRANSPORT_KG, WASTE)

WEIGHTS = dict(climate=0.22, materials=0.12, water=0.13, chem=0.16, circ=0.12, labour=0.15, dur=0.10)
PILLAR_NAMES = dict(climate="Carbon impact", materials="Materials", water="Water", chem="Chemicals & microplastics",
                    circ="Circularity", labour="Workers", dur="Durability")
BUILD = {"Lightweight / fast-fashion": 0.7, "Standard": 1.0, "Heavyweight / premium": 1.35}

def _clamp(v, lo=0, hi=100):
    return max(lo, min(hi, v))

def _log_score(x, best, worst):
    x = max(best, min(worst, x))
    return 100 * (math.log(worst) - math.log(x)) / (math.log(worst) - math.log(best))

def grade(v):
    return "A" if v >= 75 else "B" if v >= 60 else "C" if v >= 45 else "D" if v >= 30 else "E"

def light(v):
    return "green" if v >= 60 else "yellow" if v >= 45 else "red"

def normalise(comp):
    comp = {k: float(v) for k, v in comp.items() if k in FIBRES and float(v) > 0}
    t = sum(comp.values())
    return {k: v / t for k, v in comp.items()} if t else {}

def certs_valid(spec, shares):
    """Drop certifications that cannot apply to this material (e.g. GOTS on polyester)."""
    ok, dropped = [], []
    kinds = {FIBRES[f]["kind"] for f in shares}
    recycled = sum(s for f, s in shares.items() if FIBRES[f].get("recycled"))
    organic = sum(s for f, s in shares.items() if "organic" in f or f in ("Linen (flax)", "Hemp", "Jute"))
    for c in spec.get("certs", []):
        need = CERTS.get(c, {}).get("needs")
        valid = (need is None or (need == "organic natural" and organic >= 0.7) or (need == "recycled" and recycled >= 0.2)
                 or (need == "cellulosic" and "cellulosic" in kinds) or (need == "animal" and "animal" in kinds))
        (ok if valid and c in CERTS else dropped).append(c)
    return ok, dropped

def score(spec):
    g = GARMENTS[spec["garment"]]
    shares = normalise(spec["comp"])
    if not shares:
        raise ValueError("Fibre composition is empty")
    F = {k: sum(s * FIBRES[f][k] for f, s in shares.items()) for k in ("co2", "water", "chem", "circ", "dur")}
    syn = sum(s for f, s in shares.items() if FIBRES[f]["kind"] == "synthetic")
    recycled = sum(s for f, s in shares.items() if FIBRES[f].get("recycled"))
    elastane = shares.get("Elastane / Spandex", 0)

    prod = PRODUCTION[spec.get("production", "Industrial (power loom / machine knit)")]
    dye_key = spec.get("dyeing", "Unknown")
    if dye_key == "Dope-dyed (solution dyed)" and syn + sum(s for f, s in shares.items() if FIBRES[f]["kind"] == "cellulosic") < 0.5:
        dye_key = "Unknown"       # dope dyeing is impossible for mostly natural fibres
    dye = DYEING[dye_key]
    fins = [FINISHES[f] for f in spec.get("finishes", []) if f in FINISHES]
    origin = spec.get("origin", "Unknown")
    grid = ORIGINS.get(origin, ORIGINS["Unknown"])
    cond = CONDITIONS[spec.get("condition", "New")]
    certs, dropped = certs_valid(spec, shares)
    C = [CERTS[c] for c in certs]
    w = g["kg"] * (spec.get("weight_mult", 1.0))
    upc = prod.get("upcycled", False)

    # ---------------- absolute footprint (production, per item)
    fin_kwh = sum(f["kwh"] for f in fins); fin_water = sum(f["water"] for f in fins)
    mat_co2 = 0 if upc else w * WASTE * F["co2"]
    fab_co2 = w * WASTE * g["fab_kwh"] * prod["fab_mult"] * grid
    wet_co2 = w * WASTE * (dye["kwh"] + fin_kwh) * grid
    cmt_co2 = w * CMT_KWH * grid
    parts = dict(Material=mat_co2, Fabric=fab_co2, Dyeing=wet_co2, Sewing=cmt_co2, Transport=TRANSPORT_KG)
    s = cond["prod_share"]
    if s < 1:
        parts = {k: (v * s if k != "Transport" else v) for k, v in parts.items()}
    co2 = sum(parts.values())
    water = w * WASTE * ((0 if upc else F["water"]) + dye["water"] + fin_water) * s
    new_co2 = sum(v for k, v in parts.items()) if s == 1 else None

    # ---------------- lifetime
    build = BUILD.get(spec.get("build", "Standard"), 1.0)
    wears = max(10, round(g["wears"] * F["dur"] * build * (0.8 if elastane > 0.03 else 1.0)))
    remaining = wears if cond["label"] == "New" else max(10, round(wears * 0.6))
    care = CARE[spec.get("care", "Cold wash, line dry")]
    co2_wear = co2 / remaining + care["co2"]

    # ---------------- pillars (0-100)
    P = {}
    P["climate"] = _log_score(co2 / w, 3.0, 45.0)
    # Materials: how good the fibres themselves are (fibre carbon, chemistry, end-of-life, recycled content)
    P["materials"] = _clamp(0.4 * _log_score(max(F["co2"], 0.6), 0.6, 38.0) + 0.3 * F["chem"] + 0.3 * F["circ"] + 10 * recycled)
    P["water"] = _log_score(max(water / w, 1), 50.0, 12000.0)
    chem = F["chem"] + dye["chem"] + sum(f["chem"] for f in fins) + sum(c.get("chem", 0) for c in C) - 20 * syn
    if s < 1: chem += 10                       # residues long since washed out; no new chemistry
    P["chem"] = _clamp(chem)
    circ = F["circ"] + 20 * recycled + sum(f["circ"] for f in fins) + prod["circ"] + sum(c.get("circ", 0) for c in C)
    kinds = {FIBRES[f]["kind"] for f, sh in shares.items() if sh >= 0.05}
    if len(shares) == 1: circ += 8
    elif len(kinds) > 1: circ -= 15             # natural + synthetic blends can't be recycled today
    if elastane >= 0.02: circ -= 12
    if cond["label"] != "New": circ += 25
    P["circ"] = _clamp(circ)
    lab = max([c["labour"] for c in C if "labour" in c], default=35) + prod["labour"]
    if cond["label"] != "New": lab = max(lab, 70)
    P["labour"] = _clamp(lab)
    P["dur"] = _clamp(50 + (wears / g["wears"] - 1) * 100)
    P = {k: round(v) for k, v in P.items()}
    overall = round(sum(P[k] * WEIGHTS[k] for k in WEIGHTS))

    # ---------------- confidence
    known = [origin != "Unknown", dye_key != "Unknown", bool(spec.get("certs_checked", True)),
             spec.get("production") is not None, spec.get("verified", False)]
    pts = sum(known)
    conf = "High" if pts >= 4 else "Medium" if pts >= 2 else "Low"

    # ---------------- explanations
    drivers, tips = [], []
    top = max(parts, key=parts.get)
    pct = round(parts[top] / co2 * 100)
    why = {"Material": "growing / making the fibre", "Fabric": f"spinning and weaving with {origin if origin != 'Unknown' else 'average'} factory electricity",
           "Dyeing": "dyeing and finishing (hot water baths)", "Sewing": "garment assembly", "Transport": "shipping and retail"}
    drivers.append(f"{pct}% of the carbon comes from {why[top]}.")
    if F["water"] > 3000 and s == 1:
        drivers.append("Conventional cotton is irrigation-heavy, which is why water scores low.")
        tips.append("Organic cotton uses roughly 75% less irrigation water; recycled cotton almost none.")
    if syn >= 0.3:
        drivers.append(f"{round(syn*100)}% synthetic: sheds microplastic fibres in every wash.")
        tips.append("Wash synthetics cold, full loads, ideally in a microfibre-catching bag.")
    if len(kinds) > 1 and len(shares) > 1:
        drivers.append("Natural/synthetic blend: today's recycling plants can't separate these fibres.")
    if elastane >= 0.02:
        tips.append("Mono-material items (100% one fibre) are much easier to recycle than stretch blends.")
    if grid >= 0.6 and parts["Fabric"] + parts["Dyeing"] > parts["Material"] and s == 1:
        tips.append(f"Factory energy dominates. Brands using renewable-powered mills cut this by 50–80%.")
    if any(f in spec.get("finishes", []) for f in ("PFAS water-repellent",)):
        drivers.append("PFAS ('forever chemicals') don't break down in the environment.")
    if "Stonewash / acid wash" in spec.get("finishes", []):
        tips.append("Laser or ozone-finished denim gives a similar look with ~90% less water and chemicals.")
    if not [c for c in C if "labour" in c] and s == 1:
        tips.append("No worker-welfare certification: look for Fairtrade, SA8000 or GOTS.")
    if cond["label"] == "New":
        tips.append("Buying this second-hand would cut its production footprint by over 90%.")
    if F["co2"] > 15:
        drivers.append("Animal fibres carry methane from livestock, so climate impact is high per kg.")
        tips.append("Animal fibres last long: keeping this for years spreads its footprint thin.")
    for d in dropped:
        drivers.append(f"'{d}' was ignored: it can't apply to this material, so the claim isn't credible.")

    return dict(overall=overall, grade=grade(overall), light=light(overall), pillars=P, confidence=conf,
                co2=round(co2, 2), water=round(water), parts={k: round(v, 3) for k, v in parts.items()},
                wears=wears, co2_wear=round(co2_wear, 3), drivers=drivers, tips=tips[:4], certs=certs,
                dropped=dropped, weight=round(w, 2),
                km=round(co2 / 0.17, 1), water_days=round(water / 3))
