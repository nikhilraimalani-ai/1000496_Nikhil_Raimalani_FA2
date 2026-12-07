"""Read a garment care label: OCR the photo, then parse fibre %, country of origin, certifications and care."""
import re, json, urllib.request
from data import ALIASES, ORIGINS, CERTS

_OCR = None
def ocr_available():
    try:
        import rapidocr_onnxruntime  # noqa
        return True
    except Exception:
        return False

def ocr_lines(img):
    """img: PIL image -> list of text lines (top-to-bottom)."""
    global _OCR
    import numpy as np
    if _OCR is None:
        from rapidocr_onnxruntime import RapidOCR
        _OCR = RapidOCR()
    arr = np.array(img.convert("RGB"))[:, :, ::-1]
    res, _ = _OCR(arr)
    if not res:
        return []
    res.sort(key=lambda r: (round(r[0][0][1] / 12), r[0][0][0]))
    return [r[1] for r in res if float(r[2]) > 0.5]

_KEYS = sorted(((k.replace(" ", ""), v) for k, v in ALIASES.items()), key=lambda kv: -len(kv[0]))
_CERT_WORDS = {"GOTS": "GOTS (Global Organic Textile Standard)", "MADEINGREEN": "OEKO-TEX Made in Green",
               "OEKO": "OEKO-TEX Standard 100", "BLUESIGN": "bluesign", "FAIRTRADE": "Fairtrade / Fair Trade Certified",
               "FAIRTRADECERTIFIED": "Fairtrade / Fair Trade Certified", "SA8000": "SA8000", "GRS": "GRS (Global Recycled Standard)",
               "GLOBALRECYCLED": "GRS (Global Recycled Standard)", "FSC": "FSC / PEFC wood pulp", "RWS": "Responsible Wool Standard",
               "RESPONSIBLEWOOL": "Responsible Wool Standard", "CRADLETOCRADLE": "Cradle to Cradle Certified"}

def _fibre(word, suffix=False):
    for k, v in _KEYS:
        if (word.endswith(k) if suffix else word.startswith(k)):
            return v
    return None

def parse(lines):
    """Return dict(comp, origin, certs, care, found) from OCR'd or typed label text."""
    text = " \n".join(lines)
    flat = re.sub(r"[^A-Z0-9%°\n]", "", text.upper().replace("O%", "0%").replace("℃", "°C").replace("º", "°").replace("˚", "°"))
    comp = {}
    for line in flat.split("\n"):
        if re.match(r"^[A-Z]{3,}\d{1,3}%", line):                     # COTTON80%POLYESTER20%
            pairs = [(m.group(2), m.group(1), True) for m in re.finditer(r"([A-Z]{3,}?)(\d{1,3})%", line)]
        else:                                                         # 60%COTTON40%POLYESTER
            pairs = [(m.group(1), m.group(2), False) for m in re.finditer(r"(\d{1,3})%([A-Z]+)", line)]
        for pct, word, suffix in pairs:
            f = _fibre(word.lower(), suffix=suffix)
            if f and 0 < int(pct) <= 100 and f not in comp:
                comp[f] = int(pct)
    if comp and sum(comp.values()) != 100:
        # keep the first set of fibres that adds to 100 (labels often repeat in several languages)
        acc, keep = 0, {}
        for f, p in comp.items():
            if acc + p <= 100:
                keep[f] = p; acc += p
        comp = keep
    up = flat.replace("\n", "")
    origin = "Unknown"
    m = re.search(r"MADEIN([A-Z]+)", up)
    if m:
        for c in ORIGINS:
            if c != "Unknown" and m.group(1).startswith(c.upper().replace(" ", "")):
                origin = c
    certs = sorted({v for k, v in _CERT_WORDS.items() if k in up})
    if "OEKO-TEX Made in Green" in certs and "OEKO-TEX Standard 100" in certs:
        certs.remove("OEKO-TEX Standard 100")
    care = None
    if "DRYCLEAN" in up and "DONOTDRYCLEAN" not in up:
        care = "Dry clean"
    else:
        t = (re.search(r"([0-9][0-9O])°C", up) or re.search(r"([0-9][0-9O])C", up)
             or re.search(r"WASH(?:AT)?([0-9][0-9O])", up))
        temp = int(t.group(1).replace("O", "0")) if t else None
        tumble = "TUMBLEDRY" in up and "DONOTTUMBLE" not in up and "NOTUMBLE" not in up
        if temp:
            care = ("Warm wash, tumble dry" if tumble else "Warm wash, line dry") if temp > 30 else "Cold wash, line dry"
    return dict(comp=comp, origin=origin, certs=certs, care=care, total=sum(comp.values()))

def online_lookup(code, timeout=4):
    """Try the open Open Products Facts database for a product name/brand. Returns dict or None."""
    try:
        url = f"https://world.openproductsfacts.org/api/v2/product/{code}.json?fields=product_name,brands,categories"
        req = urllib.request.Request(url, headers={"User-Agent": "SustainStyle-student-prototype/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            j = json.loads(r.read().decode())
        if j.get("status") == 1:
            p = j.get("product", {})
            name = (p.get("product_name") or "").strip()
            if name:
                return dict(name=name, brand=(p.get("brands") or "").split(",")[0].strip(), source="Open Products Facts")
    except Exception:
        return None
    return None
