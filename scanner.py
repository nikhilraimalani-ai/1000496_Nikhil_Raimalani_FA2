"""Real barcode decoding from a photo. No guessing: returns None if nothing is read."""
import numpy as np
import cv2
import zxingcpp
from PIL import Image, ImageOps

FORMATS = (zxingcpp.BarcodeFormat.EAN13 | zxingcpp.BarcodeFormat.EAN8 |
           zxingcpp.BarcodeFormat.UPCA |
           zxingcpp.BarcodeFormat.Code128)

def checksum_ok(code: str) -> bool:
    if not code.isdigit() or len(code) not in (8, 12, 13):
        return False
    d = [int(c) for c in code]
    body, chk = d[:-1], d[-1]
    s = sum(v * (3 if (len(body) - i) % 2 == 1 else 1) for i, v in enumerate(body))
    return (10 - s % 10) % 10 == chk

def _variants(gray):
    yield gray
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
    yield clahe.apply(gray)
    for scale in (0.5, 1.5, 2.0):
        yield cv2.resize(gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC if scale > 1 else cv2.INTER_AREA)
    yield cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 31, 10)
    yield cv2.GaussianBlur(gray, (0, 0), 1.2)
    yield cv2.filter2D(gray, -1, np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]]))

def decode(img: Image.Image, min_votes: int = 2):
    """Return (code, format_name) only if >= min_votes independent preprocessing variants agree
    on the same checksum-valid code. Returns None otherwise (never guesses)."""
    from collections import Counter
    try:
        img = ImageOps.exif_transpose(img)
    except Exception:
        pass
    img = img.convert("RGB")
    gray = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2GRAY)
    votes, fmt = Counter(), {}
    for g in _variants(gray):
        seen = set()
        for r in zxingcpp.read_barcodes(g, formats=FORMATS, try_rotate=True, try_downscale=True, try_invert=False):
            if r.text in seen:
                continue
            if checksum_ok(r.text) or r.format == zxingcpp.BarcodeFormat.Code128:
                seen.add(r.text)
                votes[r.text] += 1
                fmt[r.text] = str(r.format).split(".")[-1]
        if votes and votes.most_common(1)[0][1] >= min_votes:
            break
    if not votes:
        return None
    code, n = votes.most_common(1)[0]
    # a rival code with equal votes means the read is ambiguous
    if n < min_votes or (len(votes) > 1 and votes.most_common(2)[1][1] == n):
        return None
    return code, fmt[code]
