import io, json, random
from datetime import date
import streamlit as st
import barcode
from barcode.writer import ImageWriter
from PIL import Image, ImageDraw, ImageFont

import catalog as C
import ui
from data import FIBRES, GARMENTS, DYEING, FINISHES, PRODUCTION, ORIGINS, CERTS, CONDITIONS, CARE
from engine import score, grade, PILLAR_NAMES, WEIGHTS, BUILD
from scanner import decode, checksum_ok
import label
try:
    from streamlit_js_eval import streamlit_js_eval
except Exception:          # persistence is optional
    streamlit_js_eval = None

st.set_page_config(page_title="SustainStyle", page_icon="🌿", layout="centered", initial_sidebar_state="collapsed")
ui.inject()

# ---------------------------------------------------------------- state
S = st.session_state
for k, v in dict(page="Scan", item=None, pts=0, log=[], awarded=set(), redeemed=set(), scans=set(), days=set(),
                 budget=2500, last_reward=None, pending=None, closet={}, draft=None, draft_id=0,
                 username="", care="Cold wash, line dry", daily={}, recent=[], onboarded=False, loaded=False).items():
    S.setdefault(k, v)

def go(p): S.goto = p
CAPS = {"scan": 10, "swap": 5, "skip": 3, "preloved": 3}   # max rewarded actions per day (anti-farming)
def add_points(key, pts, text):
    if key in S.awarded: return False
    kind, today = key[0], str(date.today())
    used = S.daily.setdefault(today, {}).get(kind, 0)
    if kind in CAPS and used >= CAPS[kind]:
        S.capped = kind; return False
    S.daily[today][kind] = used + 1
    S.awarded.add(key); S.pts += pts; S.days.add(date.today())
    S.log.insert(0, dict(day=str(date.today()), text=text, pts=pts)); return True
def streak():
    n, d = 0, date.today()
    while d in S.days: n += 1; d = date.fromordinal(d.toordinal() - 1)
    return n
LEVELS = [(0, "Seedling 🌱"), (150, "Sprout 🌿"), (400, "Sapling 🌳"), (800, "Forest 🌲")]
def level():
    cur = max(i for i, (t, _) in enumerate(LEVELS) if S.pts >= t)
    return LEVELS[cur][1], LEVELS[cur][0], (LEVELS[cur + 1][0] if cur + 1 < len(LEVELS) else None)

def open_item(it, source, award=True):
    it = dict(it); it.setdefault("care", S.care)
    it["score"] = score(it)
    S.item = it
    if award:                      # only real scans/label reads earn points, not browsing
        S.scans.add(it["code"])
        add_points(("scan", it["code"]), 10, f"{source} {it['name']}")
    S.recent = [it] + [r for r in S.recent if r["code"] != it["code"]][:5]
    go("Result")

def start_draft(d):
    S.draft = d; S.draft_id += 1

def fmt_kg(v): return f"{v:.1f} kg" if v >= 1 else f"{v*1000:.0f} g"
def fmt_l(v): return f"{v/1000:.1f}k L" if v >= 1000 else f"{v:.0f} L"

# ---------------------------------------------------------------- persistence (browser localStorage)
LS_KEY = "sustainstyle_v1"
def snapshot():
    return json.dumps(dict(pts=S.pts, log=S.log[:60], awarded=[list(k) for k in S.awarded], redeemed=sorted(S.redeemed),
                           scans=sorted(S.scans), days=sorted(str(d) for d in S.days), closet=S.closet, budget=S.budget,
                           username=S.username, care=S.care, daily={k: v for k, v in S.daily.items() if k >= str(date.fromordinal(date.today().toordinal() - 2))},
                           recent=S.recent[:6], onboarded=S.onboarded), separators=(",", ":"), default=str)
def restore(d):
    S.pts = int(d.get("pts", 0)); S.log = d.get("log", []); S.awarded = {tuple(k) for k in d.get("awarded", [])}
    S.redeemed = set(d.get("redeemed", [])); S.scans = set(d.get("scans", [])); S.days = {date.fromisoformat(x) for x in d.get("days", [])}
    S.closet = d.get("closet", {}); S.budget = int(d.get("budget", 2500)); S.username = d.get("username", "")
    S.care = d.get("care", S.care) if d.get("care") in CARE else S.care; S.daily = d.get("daily", {}); S.recent = d.get("recent", [])
    S.onboarded = bool(d.get("onboarded", False))
if streamlit_js_eval and not S.loaded:
    raw = streamlit_js_eval(js_expressions=f"localStorage.getItem('{LS_KEY}') || '{{}}'", key="ls_load")
    if raw is not None:
        try:
            if raw and raw != "{}": restore(json.loads(raw))
        except Exception:
            pass
        S.loaded = True; S.last_saved = snapshot()

# ---------------------------------------------------------------- header + nav
if "goto" in S: S.page = S.pop("goto")
ui.hero()
st.write("")
PAGES = ["Scan", "Result", "Swaps", "Closet", "Points", "Profile"]
NAV_ICON = {"Scan": "📷", "Result": "🌍", "Swaps": "♻️", "Closet": "👚", "Points": "🌿", "Profile": "👤"}
st.radio("Navigate", PAGES, key="page", horizontal=True, label_visibility="collapsed", format_func=lambda p: f"{NAV_ICON[p]} {p}")
st.write("")

# ================================================================ SCAN
if S.page == "Scan":
    if "scanmode_next" in S:
        S.scanmode = S.pop("scanmode_next")
    if "bsrc_next" in S:
        S.bsrc = S.pop("bsrc_next")
    if not S.onboarded:
        ui.html('<div class="card soft"><div class="h">👋 Welcome to SustainStyle</div><div class="li"><b>1</b><span>Scan the barcode on the price tag, or photograph the care label inside the garment.</span></div>'
                '<div class="li"><b>2</b><span>See its real footprint: carbon, water, chemicals, workers and how long it will last.</span></div>'
                '<div class="li"><b>3</b><span>Pick a greener swap or skip the buy, and earn GreenPoints.</span></div></div>')
        if st.button("Get started", type="primary", use_container_width=True):
            S.onboarded = True; st.rerun()
    hello = f", {S.username}" if S.username else ""
    ui.html(f'<div style="text-align:center;margin-top:6px"><div class="h" style="font-size:1.5rem">Shopping today{hello}?</div>'
            '<div class="mut">Scan the tag, read the care label, or search. We show the real impact before you buy.</div></div>')
    if st.button("Scan now", key="scan_now", icon=":material/photo_camera:"):
        S.scanmode_next = "Scan barcode"; S.bsrc_next = "Live camera"; st.rerun()
    if st.button("No tag handy? Try a demo scan →", key="demo_scan", type="tertiary"):
        S.scanmode_next = "Scan barcode"; S.pending = random.choice([c for c, i in C.ITEMS.items() if i["condition"] == "New"])
        S.pending_demo = True; st.rerun()
    MODE_LABEL = {"Scan barcode": "📷 Barcode", "Read care label": "🏷️ Care label", "Type number": "⌨️ Type code",
                  "Search": "🔎 Search", "Enter details": "✍️ Enter details"}
    mode = st.radio("How", list(MODE_LABEL), horizontal=True, label_visibility="collapsed", key="scanmode", format_func=MODE_LABEL.get)

    if mode == "Scan barcode":
        src = st.radio("Source", ["Take / upload photo", "Live camera"], horizontal=True, label_visibility="collapsed", key="bsrc")
        f = st.camera_input("Point at the barcode") if src == "Live camera" else st.file_uploader("Photo of the barcode", type=["png", "jpg", "jpeg", "webp"], key="bup")
        st.caption("On a phone, “Take / upload photo” opens your rear camera. Fill at least half the frame with the bars, in good light.")
        if f is not None:
            try:
                img = Image.open(io.BytesIO(f.getvalue())); img.load()
                img.thumbnail((2000, 2000))          # phone photos can be 12+ MP; keep decoding fast
                res = decode(img)
            except Exception:
                res = None
            if res: S.pending = res[0]
            else:
                S.pending = None
                st.error("Couldn't read a barcode. Move closer, hold steady and avoid glare, or type the number under the bars.")
    elif mode == "Type number":
        typed = st.text_input("Number under the barcode (8, 12 or 13 digits)", max_chars=13).strip()
        if typed:
            if checksum_ok(typed): S.pending = typed
            else:
                S.pending = None; st.error("That number fails the barcode check digit, so there's a typo. Please re-check it.")
    elif mode == "Read care label":
        st.markdown("**Photograph the sewn-in care label** (the one listing % cotton, polyester…). This works for any garment, from any brand.")
        if not label.ocr_available():
            st.warning("Label reading isn't available on this server. Use “Enter details” instead.")
        else:
            src = st.radio("Source", ["Take / upload photo", "Live camera"], horizontal=True, label_visibility="collapsed", key="lsrc")
            f = st.camera_input("Point at the care label") if src == "Live camera" else st.file_uploader("Photo of the care label", type=["png", "jpg", "jpeg", "webp"], key="lup")
            if f is not None:
                key = hash(f.getvalue())
                if S.get("ocr_key") != key:
                    with st.spinner("Reading the label…"):
                        try:
                            img = Image.open(io.BytesIO(f.getvalue())); img.load()
                            img.thumbnail((1600, 1600))
                            lines = label.ocr_lines(img)
                        except Exception:
                            lines = []
                    S.ocr_key, S.ocr_lines = key, lines
                lines = S.get("ocr_lines", [])
                p = label.parse(lines) if lines else None
                if not p or not p["comp"]:
                    st.error("We couldn't find fibre percentages on that photo. Get closer so the text is sharp, or type them in “Enter details”.")
                    if lines:
                        with st.expander("Text we could read"): st.write(" / ".join(lines))
                else:
                    ok = p["total"] == 100
                    (st.success if ok else st.warning)(
                        "Found: **" + ui.comp_str(p["comp"]) + "**" + ("" if ok else f" (adds to {p['total']}%, please check)"))
                    extra = [f"Made in **{p['origin']}**" if p["origin"] != "Unknown" else None,
                             ("Certified: " + ", ".join(p["certs"])) if p["certs"] else None,
                             f"Care: {p['care']}" if p["care"] else None]
                    for e in filter(None, extra): st.write("• " + e)
                    if st.button("Confirm & add details →", type="primary", use_container_width=True):
                        start_draft(dict(comp=p["comp"], origin=p["origin"], certs=p["certs"], care=p["care"] or S.care, source="label"))
                        S.scanmode_next = "Enter details"; st.rerun()
    elif mode == "Search":
        q = st.text_input("Search products, brands or types", placeholder="e.g. jeans, linen, Kora Earth")
        res = C.search(q) if q else []
        if q and not res: st.info("No matches in our catalogue. Try “Read care label” to score any item.")
        for it in res[:12]:
            ui.item_card(it, show_grade=True)
            if st.button("View score", key=f"s-{it['code']}", use_container_width=True):
                open_item(it, "Looked up", award=False); st.rerun()

    if mode in ("Scan barcode", "Type number") and S.pending:
        code = S.pending; it = C.ITEMS.get(code)
        st.success(f"Read barcode **{code}**")
        if it:
            if S.get("pending_demo"): st.caption("Demo scan: a random catalogue item, so you can try the flow without a real tag. Demo scans don't earn points.")
            st.write(f"Found **{it['name']}** by {it['brand']}. Is this the item you're holding?")
            c1, c2 = st.columns(2)
            if c1.button("Yes, show score", use_container_width=True, type="primary"):
                demo = S.pop("pending_demo", False); S.pending = None
                open_item(it, "Scanned", award=not demo); st.rerun()
            if c2.button("No, wrong item", use_container_width=True):
                S.pending = None; S.pop("pending_demo", None); st.rerun()
        else:
            info = S.get("lookup", {}).get(code)
            if info is None:
                with st.spinner("Checking open product databases…"):
                    info = label.online_lookup(code) or {}
                S.setdefault("lookup", {})[code] = info
            if info:
                st.info(f"Online record: **{info['name']}**{' by ' + info['brand'] if info.get('brand') else ''} ({info['source']}). "
                        "It has no fibre data, so we need the care label to score it honestly.")
            else:
                st.warning("This barcode isn't in our catalogue or the open databases. We won't invent a score. "
                           "Read the care label instead and we'll calculate one.")
            c1, c2 = st.columns(2)
            if c1.button("📷 Read care label", type="primary", use_container_width=True):
                S.pending = None; S.scanmode_next = "Read care label"; S.pending_name = info.get("name"); st.rerun()
            if c2.button("Type details", use_container_width=True):
                S.pending = None; start_draft(dict(code=code, name=info.get("name") or "", brand=info.get("brand") or ""))
                S.scanmode_next = "Enter details"; st.rerun()

    if mode == "Enter details":
        d = S.draft or {}
        if d.get("source") == "label": st.success("Label details filled in. Add what you know; leave the rest as “Unknown”.")
        with st.form(f"builder{S.draft_id}"):
            c1, c2 = st.columns([3, 2])
            name = c1.text_input("Item name", d.get("name") or S.get("pending_name") or "My item")
            brand = c2.text_input("Brand (optional)", d.get("brand", ""))
            c1, c2, c3 = st.columns(3)
            gl = list(GARMENTS)
            garment = c1.selectbox("Type", gl, index=gl.index(d.get("garment", "T-shirt")))
            price = c2.number_input("Price (Rs)", 0, 500000, int(d.get("price", 999)), 50)
            cl = list(CONDITIONS)
            cond = c3.selectbox("Condition", cl, index=cl.index(d.get("condition", "New")))
            st.markdown("**Fibre content** (from the care label)")
            fl = ["—"] + list(FIBRES)
            comp_in = list((d.get("comp") or {"Cotton (conventional)": 100}).items()) + [("—", 0)] * 4
            rows = []
            for i in range(4):
                a, b = st.columns([3, 1])
                f0, p0 = comp_in[i]
                rows.append((a.selectbox(f"Fibre {i+1}", fl, index=fl.index(f0) if f0 in fl else 0, label_visibility="collapsed" if i else "visible"),
                             b.number_input("%", 0, 100, int(p0), key=f"p{i}-{S.draft_id}", label_visibility="collapsed" if i else "visible")))
            st.markdown("**How it was made** (check the tag or brand website; “Unknown” is fine)")
            ol = list(ORIGINS); dl = list(DYEING); pl = list(PRODUCTION); bl = list(BUILD); crl = list(CARE)
            c1, c2 = st.columns(2)
            origin = c1.selectbox("Made in", ol, index=ol.index(d.get("origin", "Unknown")))
            dyeing = c2.selectbox("Dyeing", dl, index=dl.index(d.get("dyeing", "Unknown")))
            prod = st.selectbox("Production method", pl, index=pl.index(d.get("production", pl[0])))
            fins = st.multiselect("Finishes / treatments", list(FINISHES), default=d.get("finishes", []))
            certs = st.multiselect("Certifications on the tag", list(CERTS), default=[c for c in d.get("certs", []) if c in CERTS])
            c1, c2 = st.columns(2)
            build = c1.selectbox("Fabric quality", bl, index=bl.index(d.get("build", "Standard")))
            care = c2.selectbox("How you'll wash it", crl, index=crl.index(d.get("care") or S.care))
            ok = st.form_submit_button("Calculate impact", type="primary", use_container_width=True)
        if ok:
            comp = {}
            for f, p in rows:
                if f != "—" and p > 0: comp[f] = comp.get(f, 0) + p
            if sum(comp.values()) != 100:
                st.error(f"Fibres add up to {sum(comp.values())}%. They must total 100%.")
            else:
                code = d.get("code") or f"custom-{abs(hash((name, brand, garment, tuple(comp.items()), origin))) % 10**8}"
                it = dict(code=code, name=name.strip() or "My item", brand=brand.strip(), garment=garment, comp=comp, origin=origin,
                          dyeing=dyeing, finishes=fins, production=prod, certs=certs, build=build, condition=cond, care=care,
                          price=int(price), verified=False, custom=True)
                S.draft = None; S.pending_name = None
                open_item(it, "Scored"); st.rerun()

    if S.recent and mode != "Enter details":
        ui.html('<div class="sec">Recently checked</div>')
        for r in S.recent[:3]:
            c1, c2 = st.columns([4, 1])
            with c1: ui.item_card(r, show_grade=True)
            if c2.button("Open", key=f"rec-{r['code']}", use_container_width=True):
                S.item = r; go("Result"); st.rerun()

    with st.expander("🧪 Demo kit: test barcodes & a sample care label"):
        st.caption("Open this on a second screen (or print it) and scan with your phone.")
        for it in [C.ITEMS[c] for c in list(C.ITEMS)[::9]]:
            buf = io.BytesIO()
            barcode.get("ean13", it["code"][:12], writer=ImageWriter()).write(buf, options={"module_width": 0.4, "module_height": 14, "dpi": 200})
            st.image(buf.getvalue(), caption=f"{it['name']} ({it['brand']})", width=260)
        im = Image.new("RGB", (460, 330), (247, 245, 238)); dr = ImageDraw.Draw(im)
        try: fnt = ImageFont.truetype("DejaVuSans-Bold.ttf", 24)
        except Exception: fnt = ImageFont.load_default()
        for i, t in enumerate(["MADE IN BANGLADESH", "65% POLYESTER", "35% COTTON", "MACHINE WASH 40°C", "TUMBLE DRY LOW", "OEKO-TEX STANDARD 100"]):
            dr.text((24, 18 + i * 50), t, font=fnt, fill=(25, 25, 25))
        st.image(im, caption="Sample care label", width=300)


# ================================================================ RESULT
elif S.page == "Result":
    it = S.item
    if not it:
        ui.html('<div class="card empty"><div class="e">🔍</div><div class="h">Nothing scanned yet</div><div class="mut">Scan a tag or read a care label to see its impact.</div></div>')
        st.button("Go to Scan", on_click=go, args=("Scan",), type="primary", use_container_width=True)
    else:
        sc = it["score"]
        ui.item_card(it)
        lab = {'green': '🟢 Better choice', 'yellow': '🟡 Moderate impact', 'red': '🔴 High impact'}[sc['light']]
        ui.html(f'<div class="card"><div class="score">{ui.ring(sc["overall"], sc["light"])}'
                f'<div><div class="mut">Eco grade</div><div class="grade {sc["light"]}">{sc["grade"]}</div>'
                f'<span class="pill {sc["light"]}">{lab}</span></div>{ui.traffic(sc["light"])}</div>'
                f'<div style="margin-top:10px"><span class="pill grey">Data confidence: {sc["confidence"]}</span>'
                f'<span class="pill grey">{"✓ Catalogue data" if it.get("verified") else "From your inputs"}</span></div></div>')
        c1, c2 = st.columns(2)
        in_closet = it["code"] in S.closet
        if c1.button("✓ In closet" if in_closet else "＋ Add to closet", use_container_width=True, disabled=in_closet):
            S.closet[it["code"]] = it
            if it.get("condition", "New") != "New": add_points(("preloved", it["code"]), 30, f"Chose pre-loved {it['name']}")
            st.toast("Added to your closet"); st.rerun()
        c2.button("Greener swaps →", type="primary", use_container_width=True, on_click=go, args=("Swaps",))
        cpw = f"Rs {it['price']/sc['wears']:.0f}" if it.get("price") else "–"
        ui.html('<div class="sec">My eco impact: this item</div>' + ui.tiles([
            ("Carbon", fmt_kg(sc["co2"]) + " CO₂e", f"≈ {sc['km']} km in a petrol car"),
            ("Water", fmt_l(sc["water"]), f"≈ {sc['water_days']:,} days of drinking water"),
            ("Per wear", fmt_kg(sc["co2_wear"]) + " CO₂e", f"incl. washing: {it.get('care', S.care).lower()}"),
            ("Lifetime", f"~{sc['wears']} wears", f"cost per wear {cpw}")]))
        ui.html('<div class="card"><div class="h" style="font-size:.95rem">Where the carbon comes from</div>' + ui.stack(sc["parts"]) + '</div>')
        bars = "".join(ui.bar_html(f"{PILLAR_NAMES[k]} <span class='mut'>· {int(WEIGHTS[k]*100)}%</span>", v) for k, v in sc["pillars"].items())
        ui.html('<div class="sec">Score breakdown</div><div class="card">' + bars + '</div>')
        if sc["drivers"]:
            ui.html('<div class="sec">Why this score</div><div class="card">' + ui.bullets(sc["drivers"], "🔎") + '</div>')
        if sc["tips"]:
            ui.html('<div class="sec">How to do better</div><div class="card soft">' + ui.bullets(sc["tips"], "💡") + '</div>')
        # what-if
        alt = []
        if it.get("condition", "New") == "New":
            s2 = score({**it, "condition": "Second-hand / thrifted"}); alt.append(("Bought second-hand", s2))
        if it.get("care") != "Cold wash, line dry":
            s3 = score({**it, "care": "Cold wash, line dry"}); alt.append(("Washed cold & line-dried", s3))
        if alt:
            rows = "".join(f'<div class="li"><b>↗</b><span>{n}: <b>{s["grade"]} · {s["overall"]}</b> '
                           f'({s["overall"]-sc["overall"]:+d}), {fmt_kg(s["co2_wear"])} CO₂e per wear</span></div>' for n, s in alt)
            ui.html('<div class="sec">What if…</div><div class="card">' + rows + '</div>')
        share = (f"I checked {it['name']} on SustainStyle: eco grade {sc['grade']} ({sc['overall']}/100), "
                 f"{fmt_kg(sc['co2'])} CO2e to make. Check your clothes before you buy: https://1000496nikhilraimalanifa2.streamlit.app")
        import urllib.parse as _u
        ui.html('<div class="sec">Share my eco score</div>')
        c1, c2 = st.columns(2)
        c1.link_button("WhatsApp", "https://wa.me/?text=" + _u.quote(share), use_container_width=True, icon=":material/chat:")
        c2.link_button("Post on X", "https://twitter.com/intent/tweet?text=" + _u.quote(share), use_container_width=True, icon=":material/share:")
        with st.expander("How we calculate this"):
            st.write("We estimate a cradle-to-store footprint: fibre production + spinning/weaving + dyeing & finishing "
                     "(using the electricity carbon intensity of the country it was made in) + sewing + transport, with ~15% production waste. "
                     "Seven areas are scored 0–100 and weighted: Carbon impact 22%, Chemicals & microplastics 16%, Workers 15%, Water 13%, "
                     "Materials 12%, Circularity 12%, Durability 10%. Grades: A 75+, B 60+, C 45+, D 30+, E below 30.")
            st.write("Worker welfare can only be scored from independent certifications. With none, we score it as unverified (35/100). "
                     "Certifications that can't apply to the material (e.g. GOTS on polyester) are ignored.")
            st.caption("Factors are rounded estimates within ranges published by Textile Exchange, the Higg MSI, WRAP and IEA grid data. "
                       "They're for comparing options, not certified product footprints.")

# ================================================================ SWAPS
elif S.page == "Swaps":
    it = S.item
    if not it:
        ui.html('<div class="card empty"><div class="e">♻️</div><div class="h">Scan something first</div><div class="mut">We\'ll suggest better options of the same type.</div></div>')
        st.button("Go to Scan", on_click=go, args=("Scan",), type="primary", use_container_width=True)
    else:
        sc = it["score"]
        ui.html(f'<div class="sec" style="margin-top:4px">Suggested alternatives: greener {it["garment"].lower()}s</div>'
                f'<div class="mut">Compared with {it["name"]} ({sc["grade"]} · {sc["overall"]})</div>')
        only = st.toggle(f"Only within my budget (Rs {S.budget:,})", value=False)
        alts = C.alternatives(it, S.budget if only else None)
        if not alts:
            st.success("Nothing in our catalogue beats this for its type. Wear it often and look after it.")
        for a in alts:
            d = a["price"] - it.get("price", a["price"])
            diff = f"Rs {-d:,} cheaper" if d < 0 else (f"Rs {d:,} more" if d > 0 else "Same price")
            dco2 = it["score"]["co2"] - a["score"]["co2"]; dw = it["score"]["water"] - a["score"]["water"]
            saved = []
            if dco2 > 0.05: saved.append(f"−{fmt_kg(dco2)} CO₂e")
            if dw > 20: saved.append(f"−{fmt_l(dw)} water")
            worse = []
            if dco2 < -0.05: worse.append(f"+{fmt_kg(-dco2)} CO₂e")
            if dw < -20: worse.append(f"+{fmt_l(-dw)} water")
            extra = (f'<div style="margin-top:10px"><span class="pill {"green" if d <= 0 else "yellow"}">{diff}</span>'
                     + "".join(f'<span class="pill green">{x}</span>' for x in saved)
                     + "".join(f'<span class="pill red">{x}</span>' for x in worse) + '</div>')
            ui.item_card(a, extra, show_grade=True)
            c1, c2 = st.columns(2)
            if c1.button("Choose this", key=f"pick-{a['code']}", use_container_width=True, type="primary"):
                gain = a["score"]["overall"] - sc["overall"]
                pts = 20 + gain + (20 if a["condition"] != "New" else 0)
                got = add_points(("swap", it["code"], a["code"]), pts, f"Swapped to {a['name']}")
                S.closet[a["code"]] = a
                S.last_reward = f"Great swap! +{pts} GreenPoints and {a['name']} added to your closet." if got else "You already got points for this swap."
                go("Points"); st.rerun()
            if c2.button("Details", key=f"det-{a['code']}", use_container_width=True):
                open_item(a, "Viewed", award=False); st.rerun()
        st.write("")
        if st.button("⏳ Pause: skip buying this for now", use_container_width=True):
            got = add_points(("skip", it["code"]), 40, f"Skipped buying {it['name']}")
            S.last_reward = (f"Nice. +40 GreenPoints, and Rs {it.get('price', 0):,} not spent." if got else "You already got points for skipping this.")
            go("Points"); st.rerun()

# ================================================================ CLOSET
elif S.page == "Closet":
    items = list(S.closet.values())
    ui.html('<div class="sec" style="margin-top:4px">My closet · My eco impact</div>')
    if not items:
        ui.html('<div class="card empty"><div class="e">👚</div><div class="h">Your closet is empty</div><div class="mut">Add items from their result page to track your wardrobe\'s footprint.</div></div>')
    else:
        avg = round(sum(i["score"]["overall"] for i in items) / len(items))
        co2 = sum(i["score"]["co2"] for i in items); water = sum(i["score"]["water"] for i in items)
        ui.html(ui.tiles([("Items", str(len(items)), "tracked"), ("Average grade", f"{grade(avg)} · {avg}", "across your closet"),
                          ("Carbon", fmt_kg(co2), f"≈ {co2/0.17:.0f} km driven"), ("Water", fmt_l(water), "to produce these")]))
        for i in sorted(items, key=lambda x: -x["score"]["overall"]):
            ui.item_card(i, show_grade=True)
        st.markdown("**Compare two items**")
        names = {f"{i['name']} ({i['score']['grade']})": i for i in items}
        if len(names) >= 2:
            c1, c2 = st.columns(2)
            a = names[c1.selectbox("Item A", list(names), index=0)]; b = names[c2.selectbox("Item B", list(names), index=1)]
            def row(lbl, x, y, higher=True, fmt=str):
                wx = (x > y) if higher else (x < y); wy = (y > x) if higher else (y < x)
                return f'<tr><td>{lbl}</td><td class="{"win" if wx else ""}">{fmt(x)}</td><td class="{"win" if wy else ""}">{fmt(y)}</td></tr>'
            t = ('<div class="card"><table class="cmp"><tr><th></th><th>A</th><th>B</th></tr>'
                 + row("Overall", a["score"]["overall"], b["score"]["overall"])
                 + "".join(row(PILLAR_NAMES[k], a["score"]["pillars"][k], b["score"]["pillars"][k]) for k in WEIGHTS)
                 + row("CO₂e / wear", a["score"]["co2_wear"], b["score"]["co2_wear"], False, lambda v: fmt_kg(v))
                 + row("Water", a["score"]["water"], b["score"]["water"], False, fmt_l) + '</table></div>')
            ui.html(t)
        else:
            st.caption("Add one more item to compare.")
        rm = st.selectbox("Remove an item", ["—"] + list(names))
        if rm != "—" and st.button("Remove", use_container_width=True):
            S.closet.pop(names[rm]["code"], None); st.rerun()

# ================================================================ POINTS
elif S.page == "Points":
    if S.last_reward:
        st.success("🎉 " + S.last_reward); S.last_reward = None
    if S.get("capped"):
        st.info(f"Daily limit reached for '{S.pop('capped')}' points. Come back tomorrow, the action still counts for your closet.")
    lv, lo, hi = level()
    pct = int(min(1.0, (S.pts - lo) / (hi - lo)) * 100) if hi else 100
    nxt = f"{hi - S.pts} to next level" if hi else "Top level"
    ui.html(f'<div class="pts"><div style="opacity:.85;font-size:.85rem">Total GreenPoints</div><div class="big">{S.pts}</div>'
            f'<div class="lv"><span>{lv}</span><span>{nxt}</span></div><div class="track" style="background:#ffffff33"><div class="fill white" style="width:{pct}%"></div></div>'
            f'<div class="streak">🔥 {streak()}-day streak</div></div>')
    swaps = sum(1 for k in S.awarded if k[0] == "swap"); skips = sum(1 for k in S.awarded if k[0] == "skip")
    pre = sum(1 for k in S.awarded if k[0] == "preloved")
    ch = "".join(ui.bar_html(lbl, int(min(n, g) / g * 100), right=f"{min(n, g)}/{g}", color="green")
                 for lbl, n, g in (("📷 Scan 5 items", len(S.scans), 5), ("♻️ Make 2 greener swaps", swaps, 2),
                                   ("⏳ Skip 1 impulse buy", skips, 1), ("🧺 Add 1 pre-loved item", pre, 1)))
    ui.html('<div class="sec">Weekly challenges</div><div class="card">' + ch + '</div>')
    B = [("🌱", "First scan", len(S.scans) >= 1), ("♻️", "Swap starter", swaps >= 1), ("🔥", "3-day streak", streak() >= 3),
         ("⏳", "Mindful shopper", skips >= 1), ("🧺", "Thrift hero", pre >= 1), ("🏅", "10 scans", len(S.scans) >= 10)]
    ui.html('<div class="sec">Badges</div><div class="badges">' + "".join(
        f'<div class="badge {"" if on else "lock"}"><div class="ic">{ic}</div>{n}</div>' for ic, n, on in B) + '</div>')
    ui.html('<div class="sec">Recent eco actions</div>')
    if not S.log: ui.html('<div class="card sand mut">Nothing yet. Scan an item to start earning points.</div>')
    for r in S.log[:8]:
        ui.html(f'<div class="act"><span>🌿</span>{r["text"]}<b class="{"neg" if r["pts"] < 0 else ""}">{"+" if r["pts"] >= 0 else ""}{r["pts"]}</b></div>')
    ui.html('<div class="sec">Redeem points</div>')
    for i, (n, c) in enumerate([("🌳 Plant a tree", 150), ("🔧 Clothing repair voucher", 300), ("🏷️ Rs 200 thrift-store credit", 400)]):
        done = i in S.redeemed
        if st.button(f"{n} — {c} pts" + (" (redeemed)" if done else ""), key=f"r{i}", disabled=done or S.pts < c, use_container_width=True):
            S.pts -= c; S.redeemed.add(i); S.log.insert(0, dict(day=str(date.today()), text=f"Redeemed {n}", pts=-c)); st.rerun()
    st.caption("Points are awarded once per item and action, with daily limits (10 scans, 5 swaps, 3 skips), so they can't be farmed. "
               "Rewards are demo placeholders in this prototype: no real trees or vouchers yet.")

# ================================================================ PROFILE
elif S.page == "Profile":
    ui.html('<div class="sec" style="margin-top:4px">Profile & settings</div>')
    S.username = st.text_input("Your first name", S.username)
    S.budget = st.slider("Budget per item (Rs)", 500, 10000, S.budget, 250, help="Used to filter swap suggestions.")
    crl = list(CARE)
    S.care = st.selectbox("How you usually wash clothes", crl, index=crl.index(S.care), help="Changes the per-wear footprint.")
    st.selectbox("Language", ["English", "हिन्दी (coming soon)", "ગુજરાતી (coming soon)"], index=0)
    with st.expander("About the eco-score"):
        st.write("SustainStyle scores clothing on six things: climate, water, chemicals & microplastics, circularity, "
                 "worker welfare and durability. Material, garment type, how it was dyed and finished, how it was produced, "
                 "where it was made, certifications, quality and condition all change the result.")
        st.write("Sources for the factors: Textile Exchange Materials Market Report and Preferred Fiber data; Higg Materials "
                 "Sustainability Index summaries; WRAP Valuing Our Clothes; Quantis Measuring Fashion; IEA / Ember electricity "
                 "carbon intensity. Values are rounded estimates for comparison.")
    with st.expander("Data behind the score"):
        import pandas as pd
        st.caption("Per kg of fibre. Chemicals and circularity are 0–100 (higher is better).")
        st.dataframe(pd.DataFrame([dict(Fibre=k, **{"kg CO₂e": v["co2"], "Water (L)": v["water"], "Chemicals": v["chem"], "Circularity": v["circ"], "Durability ×": v["dur"]})
                                   for k, v in FIBRES.items()]), hide_index=True, use_container_width=True)
        st.caption("Factory electricity (kg CO₂e per kWh)")
        st.dataframe(pd.DataFrame([dict(Country=k, **{"kg CO₂e/kWh": v}) for k, v in ORIGINS.items()]), hide_index=True, use_container_width=True)
    with st.expander("Backup & restore"):
        st.download_button("⬇️ Download my data", snapshot(), file_name="sustainstyle_backup.json", mime="application/json", use_container_width=True)
        up = st.file_uploader("Restore from a backup file", type=["json"], key="restore")
        if up is not None and st.button("Restore", use_container_width=True):
            try:
                restore(json.loads(up.getvalue().decode())); st.success("Restored."); st.rerun()
            except Exception:
                st.error("That file isn't a valid SustainStyle backup.")
    with st.expander("Privacy"):
        st.write("Photos are processed in memory to read the barcode or label and are never stored. Your closet and points "
                 "are saved only in this browser (local storage) — nothing is sent to a server or shared.")
    if st.button("Reset my data", use_container_width=True):
        for k in list(S.keys()):
            if k not in ("loaded",): del S[k]
        if streamlit_js_eval: streamlit_js_eval(js_expressions=f"localStorage.removeItem('{LS_KEY}')", key="ls_clear")
        S.wiped = True; st.rerun()

# ---------------------------------------------------------------- autosave
if streamlit_js_eval and S.get("loaded"):
    snap = snapshot()
    if snap != S.get("last_saved"):
        streamlit_js_eval(js_expressions=f"localStorage.setItem('{LS_KEY}', {json.dumps(snap)}); 1", key=f"ls_save_{abs(hash(snap)) % 10**9}")
        S.last_saved = snap
