"""Demo product catalogue. Brands are fictional; specs are realistic examples of each product type."""
from engine import score

def ean13(base12):
    d = [int(c) for c in base12]
    s = sum(v * (3 if i % 2 else 1) for i, v in enumerate(d))
    return base12 + str((10 - s % 10) % 10)

GOTS, OEKO, BLUE = "GOTS (Global Organic Textile Standard)", "OEKO-TEX Standard 100", "bluesign"
FT, SA, WRAP, GRS = "Fairtrade / Fair Trade Certified", "SA8000", "WRAP (factory)", "GRS (Global Recycled Standard)"
FSC, MIG, RWS, C2C = "FSC / PEFC wood pulp", "OEKO-TEX Made in Green", "Responsible Wool Standard", "Cradle to Cradle Certified"
IND, HL, KH, MTO, UP = ("Industrial (power loom / machine knit)", "Handloom (machine-spun yarn)",
                        "Handspun + handloom (khadi)", "Made-to-order / small batch", "Upcycled from existing fabric")
CONV, LOW, UNDY, PLANT, DOPE = ("Conventional dyeing", "Low-impact reactive dyes", "Undyed / natural colour",
                               "Natural / plant dyes", "Dope-dyed (solution dyed)")
IND_C, IND_F = "Indigo denim, conventional", "Indigo denim, foam / low-water"
FF, STD, PREM = "Lightweight / fast-fashion", "Standard", "Heavyweight / premium"

# (name, brand, garment, composition, origin, dyeing, finishes, production, certs, build, condition, price)
RAW = [
    # T-shirts
    ("Everyday Crew Tee", "Basix", "T-shirt", {"Cotton (conventional)": 100}, "Bangladesh", CONV, ["Plastisol print"], IND, [], FF, "New", 499),
    ("Pure Organic Tee", "Kora Earth", "T-shirt", {"Cotton (organic)": 100}, "India", LOW, [], IND, [GOTS, FT], STD, "New", 899),
    ("Hemp Blend Tee", "Vanya", "T-shirt", {"Hemp": 55, "Cotton (organic)": 45}, "India", PLANT, [], IND, [GOTS], STD, "New", 1099),
    ("Recycled Cotton Tee", "Loop Lab", "T-shirt", {"Cotton (recycled)": 60, "Polyester (recycled)": 40}, "Portugal", UNDY, [], IND, [GRS], STD, "New", 1299),
    ("Dry-Fit Sport Tee", "Sprintr", "T-shirt", {"Polyester (virgin)": 100}, "China", CONV, ["Antimicrobial (silver / triclosan)"], IND, [], FF, "New", 599),
    ("Stretch Slim Tee", "Urbn Edit", "T-shirt", {"Cotton (conventional)": 95, "Elastane / Spandex": 5}, "Bangladesh", CONV, [], IND, [OEKO], FF, "New", 649),
    ("Lyocell Drape Tee", "Mulmul & Co", "T-shirt", {"Lyocell (TENCEL-type)": 100}, "India", LOW, [], IND, [FSC, OEKO], STD, "New", 1199),
    ("Thrifted Band Tee", "Re:wear market", "T-shirt", {"Cotton (conventional)": 100}, "Unknown", "Unknown", ["Plastisol print"], IND, [], STD, "Second-hand / thrifted", 249),
    # Shirts / kurtas
    ("Office Formal Shirt", "Corpwear", "Shirt", {"Cotton (conventional)": 65, "Polyester (virgin)": 35}, "Bangladesh", CONV, ["Anti-wrinkle resin"], IND, [], STD, "New", 1299),
    ("Linen Resort Shirt", "Saltwind", "Shirt", {"Linen (flax)": 100}, "India", LOW, [], IND, [OEKO], STD, "New", 1899),
    ("Organic Oxford Shirt", "Kora Earth", "Shirt", {"Cotton (organic)": 100}, "India", LOW, [], IND, [GOTS, SA], PREM, "New", 2199),
    ("Viscose Printed Shirt", "Trendloop", "Shirt", {"Viscose / Rayon": 100}, "China", CONV, ["Plastisol print"], IND, [], FF, "New", 799),
    ("Khadi Kurta", "Gram Udyog", "Kurta", {"Cotton (conventional)": 100}, "India", UNDY, [], KH, [], STD, "New", 1199),
    ("Handloom Kurta", "Bunkar", "Kurta", {"Cotton (organic)": 100}, "India", PLANT, [], HL, [GOTS, FT], STD, "New", 1799),
    ("Rayon Festive Kurta", "Utsav Fashion", "Kurta", {"Viscose / Rayon": 100}, "India", CONV, ["Sequins / embellishment"], IND, [], FF, "New", 999),
    ("Modal Everyday Kurta", "Mulmul & Co", "Kurta", {"Modal": 100}, "India", LOW, [], IND, [OEKO], STD, "New", 1499),
    # Jeans / trousers / shorts
    ("Skinny Stretch Jeans", "Urbn Edit", "Jeans", {"Cotton (conventional)": 92, "Polyester (virgin)": 6, "Elastane / Spandex": 2}, "Bangladesh", IND_C, ["Stonewash / acid wash"], IND, [], FF, "New", 1499),
    ("Classic Straight Jeans", "Denimworks", "Jeans", {"Cotton (conventional)": 100}, "India", IND_C, [], IND, [WRAP], STD, "New", 1999),
    ("Organic Rigid Jeans", "Indigo Lane", "Jeans", {"Cotton (organic)": 80, "Cotton (recycled)": 20}, "Turkey", IND_F, ["Laser / ozone finish"], IND, [GOTS], PREM, "New", 3499),
    ("Pre-loved Straight Jeans", "Re:wear market", "Jeans", {"Cotton (conventional)": 99, "Elastane / Spandex": 1}, "Unknown", "Unknown", [], IND, [], STD, "Second-hand / thrifted", 699),
    ("Upcycled Patchwork Jeans", "Second Stitch", "Jeans", {"Cotton (conventional)": 100}, "India", "Unknown", [], UP, [], STD, "New", 2299),
    ("Poly Chino Trousers", "Corpwear", "Trousers", {"Polyester (virgin)": 65, "Viscose / Rayon": 35}, "China", CONV, ["Anti-wrinkle resin"], IND, [], STD, "New", 1199),
    ("Linen Trousers", "Saltwind", "Trousers", {"Linen (flax)": 100}, "India", LOW, [], IND, [OEKO], STD, "New", 1999),
    ("Organic Cotton Chinos", "Kora Earth", "Trousers", {"Cotton (organic)": 98, "Elastane / Spandex": 2}, "India", LOW, [], IND, [GOTS], STD, "New", 2299),
    ("Cargo Shorts", "Basix", "Shorts", {"Cotton (conventional)": 100}, "Bangladesh", CONV, [], IND, [], FF, "New", 699),
    ("Hemp Shorts", "Vanya", "Shorts", {"Hemp": 100}, "India", UNDY, [], IND, [], STD, "New", 1199),
    # Dresses / sarees
    ("Fast Fashion Mini Dress", "Trendloop", "Dress", {"Polyester (virgin)": 95, "Elastane / Spandex": 5}, "China", CONV, ["Sequins / embellishment"], IND, [], FF, "New", 899),
    ("Lyocell Midi Dress", "Mulmul & Co", "Dress", {"Lyocell (TENCEL-type)": 100}, "India", LOW, [], IND, [FSC, OEKO], STD, "New", 2499),
    ("Block-print Cotton Dress", "Bunkar", "Dress", {"Cotton (organic)": 100}, "India", PLANT, [], HL, [GOTS], STD, "New", 2199),
    ("Rented Party Dress", "Closet Share", "Dress", {"Polyester (virgin)": 100}, "China", CONV, ["Sequins / embellishment"], IND, [], STD, "Rented", 599),
    ("Synthetic Georgette Saree", "Utsav Fashion", "Saree", {"Polyester (virgin)": 100}, "India", CONV, ["Sequins / embellishment"], IND, [], FF, "New", 1299),
    ("Handloom Cotton Saree", "Bunkar", "Saree", {"Cotton (conventional)": 100}, "India", PLANT, [], HL, [], STD, "New", 2499),
    ("Mulberry Silk Saree", "Kanchi Weaves", "Saree", {"Silk": 100}, "India", CONV, [], HL, [], PREM, "New", 8999),
    ("Pre-loved Silk Saree", "Re:wear market", "Saree", {"Silk": 100}, "India", "Unknown", [], HL, [], PREM, "Second-hand / thrifted", 2999),
    # Hoodies / sweaters / jackets
    ("Fleece Hoodie", "Basix", "Hoodie", {"Cotton (conventional)": 60, "Polyester (virgin)": 40}, "Bangladesh", CONV, ["Plastisol print"], IND, [], FF, "New", 1199),
    ("Organic Cotton Hoodie", "Kora Earth", "Hoodie", {"Cotton (organic)": 100}, "India", LOW, ["Water-based print"], IND, [GOTS, FT], PREM, "New", 2499),
    ("Recycled Fleece Hoodie", "Loop Lab", "Hoodie", {"Cotton (recycled)": 50, "Polyester (recycled)": 50}, "Portugal", UNDY, [], IND, [GRS], PREM, "New", 2999),
    ("Acrylic Knit Sweater", "Trendloop", "Sweater", {"Acrylic": 100}, "China", CONV, [], IND, [], FF, "New", 999),
    ("Merino Wool Sweater", "Highland Knit", "Sweater", {"Wool (conventional)": 100}, "Italy", CONV, [], IND, [RWS], PREM, "New", 4999),
    ("Recycled Wool Sweater", "Loop Lab", "Sweater", {"Wool (recycled)": 70, "Nylon (recycled)": 30}, "Italy", UNDY, [], IND, [GRS], STD, "New", 3299),
    ("Puffer Jacket", "Summit X", "Jacket", {"Nylon (virgin)": 100}, "Vietnam", CONV, ["PFAS water-repellent"], IND, [], STD, "New", 3999),
    ("Recycled Rain Jacket", "Summit X", "Jacket", {"Nylon (recycled)": 100}, "Vietnam", DOPE, ["PFAS-free water-repellent"], IND, [GRS, BLUE], PREM, "New", 5999),
    ("Denim Trucker Jacket", "Denimworks", "Jacket", {"Cotton (conventional)": 100}, "India", IND_C, ["Stonewash / acid wash"], IND, [], STD, "New", 2499),
    ("Thrifted Denim Jacket", "Re:wear market", "Jacket", {"Cotton (conventional)": 100}, "Unknown", "Unknown", [], IND, [], STD, "Second-hand / thrifted", 899),
    # Activewear / leggings / socks
    ("Yoga Leggings", "Sprintr", "Leggings", {"Nylon (virgin)": 78, "Elastane / Spandex": 22}, "China", CONV, [], IND, [], STD, "New", 1299),
    ("Recycled Leggings", "Loop Lab", "Leggings", {"Nylon (recycled)": 78, "Elastane / Spandex": 22}, "Portugal", DOPE, [], IND, [GRS, BLUE], STD, "New", 2299),
    ("Cotton Leggings", "Basix", "Leggings", {"Cotton (conventional)": 95, "Elastane / Spandex": 5}, "India", CONV, [], IND, [], FF, "New", 399),
    ("Training Top", "Sprintr", "Activewear top", {"Polyester (virgin)": 88, "Elastane / Spandex": 12}, "Vietnam", CONV, ["Antimicrobial (silver / triclosan)"], IND, [], STD, "New", 999),
    ("Recycled Training Top", "Loop Lab", "Activewear top", {"Polyester (recycled)": 100}, "Portugal", DOPE, [], IND, [GRS, BLUE], STD, "New", 1599),
    ("Cotton Socks", "Basix", "Socks (pair)", {"Cotton (conventional)": 80, "Nylon (virgin)": 18, "Elastane / Spandex": 2}, "China", CONV, [], IND, [], FF, "New", 149),
    ("Organic Socks", "Kora Earth", "Socks (pair)", {"Cotton (organic)": 85, "Nylon (recycled)": 13, "Elastane / Spandex": 2}, "India", LOW, [], IND, [GOTS], STD, "New", 299),
    ("Bamboo Socks", "Greenfoot", "Socks (pair)", {"Bamboo viscose": 80, "Nylon (virgin)": 18, "Elastane / Spandex": 2}, "China", CONV, [], IND, [], STD, "New", 249),
]

ITEMS = {}
for i, (n, b, g, comp, o, dye, fin, prod, certs, build, cond, price) in enumerate(RAW):
    code = ean13(f"2000000{i+100:05d}")
    spec = dict(code=code, name=n, brand=b, garment=g, comp=comp, origin=o, dyeing=dye, finishes=fin,
                production=prod, certs=certs, build=build, condition=cond, price=price, verified=True)
    spec["score"] = score(spec)
    ITEMS[code] = spec

def alternatives(item, budget=None, n=5):
    out = [a for a in ITEMS.values() if a["garment"] == item["garment"] and a["code"] != item.get("code")
           and a["score"]["overall"] > item["score"]["overall"] and (budget is None or a["price"] <= budget)]
    return sorted(out, key=lambda a: (-a["score"]["overall"], a["price"]))[:n]

def search(q):
    q = q.lower().strip()
    return [i for i in ITEMS.values() if q in i["name"].lower() or q in i["brand"].lower() or q in i["garment"].lower()]
