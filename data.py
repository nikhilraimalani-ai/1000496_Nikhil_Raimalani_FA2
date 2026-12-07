"""Reference data for the SustainStyle impact model.

All factors are simplified, rounded values chosen to sit inside the ranges reported in public
sources (Textile Exchange Material Change reports, Higg Materials Sustainability Index summaries,
WRAP / Quantis apparel LCAs, IEA grid factors). They are estimates for comparison, not audited data.
"""

# ---------------------------------------------------------------- fibres
# co2: kg CO2e per kg of fibre (cradle to fibre gate)
# water: litres of (mostly irrigation / process) water per kg of fibre
# chem: 0-100, higher = fewer hazardous chemicals in fibre production
# circ: 0-100, end-of-life recyclability / biodegradability of the fibre itself
# dur:  durability multiplier on expected wears (1.0 = average)
# kind: natural / cellulosic / synthetic / animal (controls which processes make sense)
FIBRES = {
    "Cotton (conventional)":   dict(co2=2.4,  water=8000, chem=30, circ=60, dur=1.0,  kind="natural"),
    "Cotton (organic)":        dict(co2=1.5,  water=1800, chem=80, circ=62, dur=1.0,  kind="natural"),
    "Cotton (recycled)":       dict(co2=0.6,  water=150,  chem=75, circ=55, dur=0.85, kind="natural", recycled=True),
    "Cotton (BCI / better)":   dict(co2=2.0,  water=6000, chem=45, circ=60, dur=1.0,  kind="natural"),
    "Linen (flax)":            dict(co2=1.1,  water=400,  chem=78, circ=78, dur=1.3,  kind="natural"),
    "Hemp":                    dict(co2=1.0,  water=500,  chem=85, circ=78, dur=1.35, kind="natural"),
    "Jute":                    dict(co2=0.8,  water=300,  chem=80, circ=80, dur=1.1,  kind="natural"),
    "Polyester (virgin)":      dict(co2=3.4,  water=60,   chem=45, circ=30, dur=1.2,  kind="synthetic"),
    "Polyester (recycled)":    dict(co2=1.6,  water=40,   chem=55, circ=38, dur=1.2,  kind="synthetic", recycled=True),
    "Nylon (virgin)":          dict(co2=7.5,  water=110,  chem=38, circ=28, dur=1.35, kind="synthetic"),
    "Nylon (recycled)":        dict(co2=2.6,  water=60,   chem=52, circ=35, dur=1.35, kind="synthetic", recycled=True),
    "Acrylic":                 dict(co2=6.2,  water=200,  chem=25, circ=12, dur=0.8,  kind="synthetic"),
    "Elastane / Spandex":      dict(co2=9.0,  water=150,  chem=28, circ=5,  dur=0.9,  kind="synthetic"),
    "Viscose / Rayon":         dict(co2=3.4,  water=650,  chem=32, circ=58, dur=0.8,  kind="cellulosic"),
    "Bamboo viscose":          dict(co2=3.6,  water=600,  chem=30, circ=58, dur=0.8,  kind="cellulosic"),
    "Modal":                   dict(co2=2.4,  water=450,  chem=62, circ=62, dur=0.95, kind="cellulosic"),
    "Lyocell (TENCEL-type)":   dict(co2=1.8,  water=300,  chem=82, circ=70, dur=1.0,  kind="cellulosic"),
    "Wool (conventional)":     dict(co2=22.0, water=500,  chem=48, circ=72, dur=1.5,  kind="animal"),
    "Wool (recycled)":         dict(co2=1.2,  water=60,   chem=65, circ=70, dur=1.3,  kind="animal", recycled=True),
    "Silk":                    dict(co2=24.0, water=1500, chem=55, circ=65, dur=1.1,  kind="animal"),
    "Cashmere":                dict(co2=38.0, water=1800, chem=45, circ=62, dur=1.2,  kind="animal"),
    "Leather":                 dict(co2=17.0, water=1200, chem=15, circ=25, dur=2.0,  kind="animal"),
}

ALIASES = {  # words found on care labels -> fibre key
    "organiccotton": "Cotton (organic)", "organic cotton": "Cotton (organic)",
    "recycledcotton": "Cotton (recycled)", "recycled cotton": "Cotton (recycled)",
    "cotton": "Cotton (conventional)", "coton": "Cotton (conventional)", "algodon": "Cotton (conventional)",
    "recycledpolyester": "Polyester (recycled)", "recycled polyester": "Polyester (recycled)", "rpet": "Polyester (recycled)",
    "polyester": "Polyester (virgin)", "poliester": "Polyester (virgin)",
    "recyclednylon": "Nylon (recycled)", "recycled nylon": "Nylon (recycled)", "recycledpolyamide": "Nylon (recycled)",
    "nylon": "Nylon (virgin)", "polyamide": "Nylon (virgin)",
    "acrylic": "Acrylic", "elastane": "Elastane / Spandex", "spandex": "Elastane / Spandex", "lycra": "Elastane / Spandex",
    "elasthane": "Elastane / Spandex",
    "lyocell": "Lyocell (TENCEL-type)", "tencel": "Lyocell (TENCEL-type)", "modal": "Modal",
    "bamboo": "Bamboo viscose", "viscose": "Viscose / Rayon", "rayon": "Viscose / Rayon",
    "linen": "Linen (flax)", "flax": "Linen (flax)", "hemp": "Hemp", "jute": "Jute",
    "recycledwool": "Wool (recycled)", "recycled wool": "Wool (recycled)", "merino": "Wool (conventional)",
    "wool": "Wool (conventional)", "silk": "Silk", "cashmere": "Cashmere", "leather": "Leather",
}

# ---------------------------------------------------------------- garment types
# kg: typical finished weight; wears: typical lifetime wears for an average-quality item
# fab_kwh: spinning + knitting/weaving energy per kg; cons: construction
GARMENTS = {
    "T-shirt":       dict(kg=0.18, wears=45,  fab_kwh=9,  cons="knit",  icon="👕"),
    "Shirt":         dict(kg=0.25, wears=60,  fab_kwh=11, cons="woven", icon="👔"),
    "Kurta":         dict(kg=0.30, wears=60,  fab_kwh=11, cons="woven", icon="🥻"),
    "Jeans":         dict(kg=0.70, wears=120, fab_kwh=12, cons="denim", icon="👖"),
    "Trousers":      dict(kg=0.45, wears=100, fab_kwh=11, cons="woven", icon="👖"),
    "Shorts":        dict(kg=0.25, wears=60,  fab_kwh=10, cons="woven", icon="🩳"),
    "Dress":         dict(kg=0.35, wears=40,  fab_kwh=11, cons="woven", icon="👗"),
    "Saree":         dict(kg=0.55, wears=30,  fab_kwh=12, cons="woven", icon="🥻"),
    "Hoodie":        dict(kg=0.55, wears=90,  fab_kwh=10, cons="knit",  icon="🧥"),
    "Sweater":       dict(kg=0.45, wears=80,  fab_kwh=10, cons="knit",  icon="🧶"),
    "Jacket":        dict(kg=0.90, wears=150, fab_kwh=13, cons="woven", icon="🧥"),
    "Leggings":      dict(kg=0.20, wears=60,  fab_kwh=10, cons="knit",  icon="🩱"),
    "Activewear top":dict(kg=0.15, wears=60,  fab_kwh=10, cons="knit",  icon="🎽"),
    "Socks (pair)":  dict(kg=0.05, wears=50,  fab_kwh=9,  cons="knit",  icon="🧦"),
}

# ---------------------------------------------------------------- wet processing
# kwh / water per kg of fabric, chem delta on the chemicals pillar
DYEING = {
    "Unknown":                         dict(kwh=6,   water=100, chem=-5,  note="Assumed conventional dyeing"),
    "Undyed / natural colour":         dict(kwh=0.5, water=10,  chem=+15, note="No dye bath at all"),
    "Conventional dyeing":             dict(kwh=6,   water=100, chem=-10, note="Hot dye baths, high water use"),
    "Low-impact reactive dyes":        dict(kwh=4.5, water=60,  chem=+2,  note="Better fixation, less rinse water"),
    "Natural / plant dyes":            dict(kwh=4,   water=80,  chem=+8,  note="Plant-based colourants"),
    "Dope-dyed (solution dyed)":       dict(kwh=1,   water=5,   chem=+10, note="Colour added before spinning (synthetics/cellulosics only)"),
    "Indigo denim, conventional":      dict(kwh=8,   water=150, chem=-15, note="Multiple indigo dips, sulphur chemistry"),
    "Indigo denim, foam / low-water":  dict(kwh=4,   water=20,  chem=-3,  note="Foam or nitrogen indigo, ~90% less water"),
}

FINISHES = {
    "Stonewash / acid wash":            dict(kwh=3,   water=60, chem=-12, circ=-3),
    "Hand-sanded / distressed":         dict(kwh=1,   water=10, chem=-6,  circ=-5),
    "Laser / ozone finish":             dict(kwh=0.6, water=2,  chem=-1,  circ=0),
    "PFAS water-repellent":             dict(kwh=0.5, water=5,  chem=-30, circ=-8),
    "PFAS-free water-repellent":        dict(kwh=0.5, water=5,  chem=-5,  circ=-2),
    "Anti-wrinkle resin":               dict(kwh=0.5, water=5,  chem=-15, circ=-3),
    "Antimicrobial (silver / triclosan)": dict(kwh=0.3, water=3, chem=-12, circ=-4),
    "Plastisol print":                  dict(kwh=0.3, water=2,  chem=-10, circ=-6),
    "Water-based print":                dict(kwh=0.3, water=4,  chem=-3,  circ=-1),
    "Sequins / embellishment":          dict(kwh=0.3, water=0,  chem=-4,  circ=-10),
}

PRODUCTION = {
    "Industrial (power loom / machine knit)": dict(fab_mult=1.0,  circ=0, labour=0),
    "Handloom (machine-spun yarn)":           dict(fab_mult=0.45, circ=2, labour=+5),
    "Handspun + handloom (khadi)":            dict(fab_mult=0.08, circ=3, labour=+8),
    "Made-to-order / small batch":            dict(fab_mult=0.95, circ=6, labour=+3),
    "Upcycled from existing fabric":          dict(fab_mult=0.0,  circ=20, labour=+3, upcycled=True),
}

# grid carbon intensity kg CO2e per kWh (rounded, recent IEA/Ember-style national averages)
ORIGINS = {
    "Unknown": 0.65, "India": 0.71, "Bangladesh": 0.58, "China": 0.56, "Vietnam": 0.47,
    "Pakistan": 0.42, "Sri Lanka": 0.50, "Cambodia": 0.60, "Indonesia": 0.68, "Turkey": 0.44,
    "Portugal": 0.17, "Italy": 0.26, "Spain": 0.15, "USA": 0.37, "UK": 0.20,
}

# certification -> effects; 'needs' restricts it to materials it can apply to
CERTS = {
    "GOTS (Global Organic Textile Standard)": dict(chem=+25, labour=78, circ=+3, needs="organic natural"),
    "OEKO-TEX Standard 100":                  dict(chem=+12),
    "OEKO-TEX Made in Green":                 dict(chem=+18, labour=68),
    "bluesign":                               dict(chem=+22),
    "Fairtrade / Fair Trade Certified":       dict(labour=88),
    "SA8000":                                 dict(labour=72),
    "WRAP (factory)":                         dict(labour=62),
    "GRS (Global Recycled Standard)":         dict(chem=+8, labour=62, circ=+6, needs="recycled"),
    "FSC / PEFC wood pulp":                   dict(chem=+6, needs="cellulosic"),
    "Responsible Wool Standard":              dict(chem=+4, labour=60, needs="animal"),
    "Cradle to Cradle Certified":             dict(chem=+20, circ=+18, labour=60),
}

CONDITIONS = {
    "New": dict(prod_share=1.0, label="New"),
    "Second-hand / thrifted": dict(prod_share=0.08, label="Second-hand"),
    "Rented": dict(prod_share=0.15, label="Rented"),
}

# typical consumer-use footprint per wear, by care routine (kg CO2e, litres)
CARE = {
    "Cold wash, line dry":  dict(co2=0.02, water=4),
    "Warm wash, line dry":  dict(co2=0.05, water=4),
    "Warm wash, tumble dry": dict(co2=0.18, water=4),
    "Dry clean":            dict(co2=0.30, water=0),
}

CMT_KWH = 2.0        # cutting, making, trimming per kg
TRANSPORT_KG = 0.25  # average shipping + retail per item, kg CO2e
WASTE = 1.15         # ~15% cutting / production waste
