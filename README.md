# SustainStyle

Scan clothing before you buy it and see its real environmental impact.

**Live app:** https://1000496nikhilraimalanifa2.streamlit.app

## What it does
- **Scan a barcode** (camera or photo) with real decoding (zxing-cpp + OpenCV, multi-variant consensus, checksum validation). It never guesses.
- **Read a care label** with on-device OCR (RapidOCR). It extracts fibre %, country of origin, certifications and wash instructions, so any garment from any brand can be scored.
- **Impact engine** (`engine.py`): cradle-to-store estimate from fibre, garment type and weight, spinning/weaving energy, dyeing and finishing, production method (industrial, handloom, khadi, upcycled), country electricity mix, certifications, fabric quality, condition (new, second-hand, rented) and washing routine.
- Six pillars: Climate, Water, Chemicals & microplastics, Circularity, Workers, Durability → overall score, A–E grade and traffic light, plus kg CO₂e, litres of water, CO₂e per wear and cost per wear.
- Explains **why** an item scored as it did, gives tips, runs "what if" comparisons and rejects certification claims that can't apply to the material.
- Greener swaps of the same garment type, closet tracking and comparison, and GreenPoints with streaks, challenges, badges and rewards. Points can't be farmed.

## Data
Factors in `data.py` are rounded estimates within ranges published by Textile Exchange, the Higg MSI, WRAP, Quantis and IEA/Ember. They are meant for comparing options, not as certified product footprints. Catalogue brands are fictional.

## Run locally
```
pip install -r requirements.txt
streamlit run app.py
```

IBCP CRS – Critical & Creative Thinking, FA-2 · Nikhil Raimalani (1000496)
