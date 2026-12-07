"""Catalog and transparent eco-scoring for SustainStyle.

IMPORTANT: sub-scores below are simplified, illustrative values informed by
published life-cycle ranges. They are NOT audited data. The app says so.
"""
import barcode

# fibre: (materials, water, carbon) sub-scores, 0-100, higher = lower impact
FIBRES = {
    "Cotton (conventional)": (30, 25, 40),
    "Cotton (organic)": (70, 65, 55),
    "Cotton (recycled)": (85, 85, 75),
    "Polyester": (25, 70, 25),
    "Polyester (recycled)": (60, 80, 55),
    "Nylon": (20, 65, 20),
    "Viscose": (35, 40, 40),
    "Lyocell / Tencel": (80, 70, 70),
    "Linen": (75, 70, 75),
    "Hemp": (85, 80, 80),
    "Wool": (40, 30, 25),
    "Acrylic": (15, 60, 20),
    "Elastane": (15, 60, 25),
}
PRELOVED_BONUS = 25  # reuse avoids new production; capped at 100

def ean13(base12: str) -> str:
    return barcode.get("ean13", base12).get_fullcode()

_RAW = [
    # base12 (prefix 2 = GS1 in-store/internal range, so no clash with real products)
    ("200000000011", "Everyday Tee", "T-shirt", 499, {"Cotton (conventional)": 100}, "new"),
    ("200000000028", "Pre-loved Tee", "T-shirt", 249, {"Cotton (conventional)": 100}, "pre-loved"),
    ("200000000035", "Organic Cotton Tee", "T-shirt", 599, {"Cotton (organic)": 100}, "new"),
    ("200000000042", "Poly Sport Tee", "T-shirt", 349, {"Polyester": 100}, "new"),
    ("200000000059", "Hemp Blend Tee", "T-shirt", 699, {"Hemp": 55, "Cotton (organic)": 45}, "new"),
    ("200000000066", "Slim Fit Jeans", "Jeans", 1299, {"Cotton (conventional)": 98, "Elastane": 2}, "new"),
    ("200000000073", "Pre-loved Jeans", "Jeans", 599, {"Cotton (conventional)": 98, "Elastane": 2}, "pre-loved"),
    ("200000000080", "Recycled Denim Jeans", "Jeans", 1799, {"Cotton (recycled)": 60, "Cotton (organic)": 38, "Elastane": 2}, "new"),
    ("200000000097", "Fleece Hoodie", "Hoodie", 1199, {"Polyester": 80, "Cotton (conventional)": 20}, "new"),
    ("200000000103", "Organic Cotton Hoodie", "Hoodie", 1599, {"Cotton (organic)": 100}, "new"),
    ("200000000110", "Linen Shirt", "Shirt", 999, {"Linen": 100}, "new"),
    ("200000000127", "Viscose Shirt", "Shirt", 799, {"Viscose": 100}, "new"),
]

ITEMS = {}
for base, name, cat, price, comp, cond in _RAW:
    code = ean13(base)
    ITEMS[code] = dict(code=code, name=name, category=cat, price=price, composition=comp, condition=cond)

def score(composition: dict, condition: str = "new") -> dict:
    total = sum(composition.values())
    assert abs(total - 100) < 0.01, "composition must sum to 100"
    out = []
    for i in range(3):
        v = sum(FIBRES[f][i] * p for f, p in composition.items()) / 100
        if condition == "pre-loved":
            v = min(100, v + PRELOVED_BONUS)
        out.append(round(v))
    overall = round(sum(out) / 3)
    return dict(materials=out[0], water=out[1], carbon=out[2], overall=overall,
                grade=grade(overall), light=light(overall))

def grade(s):
    return "A" if s >= 75 else "B" if s >= 60 else "C" if s >= 40 else "D" if s >= 25 else "E"

def light(s):
    return "green" if s >= 60 else "yellow" if s >= 40 else "red"

for it in ITEMS.values():
    it["score"] = score(it["composition"], it["condition"])

def alternatives(item_score: int, category: str, price: int, exclude_code=None, budget=None):
    alts = [i for i in ITEMS.values()
            if i["category"] == category and i["code"] != exclude_code
            and i["score"]["overall"] > item_score
            and (budget is None or i["price"] <= budget)]
    return sorted(alts, key=lambda i: (-i["score"]["overall"], i["price"]))
