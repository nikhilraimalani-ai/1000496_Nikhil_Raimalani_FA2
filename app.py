import io
from datetime import date
import streamlit as st
import barcode
from barcode.writer import ImageWriter
from PIL import Image

import catalog as C
import ui
from scanner import decode, checksum_ok

st.set_page_config(page_title="SustainStyle", page_icon="🌿", layout="centered", initial_sidebar_state="collapsed")
ui.inject()

# ---------- state ----------
S = st.session_state
S.setdefault("page", "Scan")
S.setdefault("item", None)          # currently viewed item dict
S.setdefault("pts", 0)
S.setdefault("log", [])             # [{day, text, pts}]
S.setdefault("awarded", set())      # (code, action) -> blocks point farming
S.setdefault("redeemed", set())
S.setdefault("scans", set())
S.setdefault("days", set())
S.setdefault("budget", 1500)
S.setdefault("last_reward", None)
S.setdefault("pending", None)       # decoded code waiting for user confirmation

def go(p): S.goto = p
def add_points(code, action, pts, text):
    key = (code, action)
    if key in S.awarded:
        return False
    S.awarded.add(key); S.pts += pts; S.days.add(date.today())
    S.log.insert(0, dict(day=str(date.today()), text=text, pts=pts))
    return True

def streak():
    # consecutive days up to today with at least one eco action
    n, d = 0, date.today()
    while d in S.days:
        n += 1; d = date.fromordinal(d.toordinal() - 1)
    return n

LEVELS = [(0, "Seedling 🌱"), (100, "Sprout 🌿"), (300, "Sapling 🌳"), (600, "Forest 🌲")]
def level():
    cur = max(i for i, (t, _) in enumerate(LEVELS) if S.pts >= t)
    nxt = LEVELS[cur + 1][0] if cur + 1 < len(LEVELS) else None
    return LEVELS[cur][1], LEVELS[cur][0], nxt

# ---------- header + nav ----------
if "goto" in S:
    S.page = S.pop("goto")
ui.hero()
st.write("")
PAGES = ["Scan", "Result", "Greener options", "GreenPoints", "Customize"]
st.radio("Navigate", PAGES, key="page", horizontal=True, label_visibility="collapsed")
st.write("")

def show_item(it, extra=""):
    ui.item_card(it, extra)

# ---------- SCAN ----------
if S.page == "Scan":
    ui.html('<div style="text-align:center;margin-top:6px"><div class="h" style="font-size:1.5rem">Shopping today?</div>'
            '<div class="mut">Check any item before you buy it</div></div>')
    ui.html(f'<div class="scanbox">{ui.SCANNER}</div>')
    ui.html('<div class="steps"><div class="step"><i>📷</i>Scan the tag</div><div class="step"><i>🌍</i>See the impact</div><div class="step"><i>🌱</i>Pick greener</div></div>')
    st.caption("Fill at least half the frame with the barcode, in good light.")
    mode = st.radio("Input", ["Camera", "Upload photo", "Type barcode number", "No barcode / enter label"],
                    horizontal=True, label_visibility="collapsed")
    code = None
    if mode in ("Camera", "Upload photo"):
        f = st.camera_input("Scan barcode") if mode == "Camera" else st.file_uploader("Photo of the barcode", type=["png", "jpg", "jpeg", "webp"])
        if f is not None:
            try:
                img = Image.open(io.BytesIO(f.getvalue()))
                img.load()
                res = decode(img)
            except Exception:
                res = None
            if res:
                S.pending = res[0]
            else:
                S.pending = None
                st.error("Couldn't read a barcode. Move closer so the bars fill the frame, hold steady, and avoid glare. Or type the number below the bars.")
    elif mode == "Type barcode number":
        typed = st.text_input("Number under the barcode (8, 12 or 13 digits)", max_chars=13).strip()
        if typed:
            if checksum_ok(typed): S.pending = typed
            else:
                S.pending = None
                st.error("That number fails the barcode check digit, so there's a typo. Please re-check it.")

    if mode != "No barcode / enter label" and S.pending:
        code = S.pending
        it = C.ITEMS.get(code)
        st.success(f"Read barcode **{code}**")
        if it:
            st.write(f"Match in catalog: **{it['name']}** — is this the item you're holding?")
            c1, c2 = st.columns(2)
            if c1.button("Yes, show score", use_container_width=True, type="primary"):
                S.item = it; S.scans.add(code); add_points(code, "scan", 10, f"Scanned {it['name']}"); S.pending = None; go("Result"); st.rerun()
            if c2.button("No, wrong item", use_container_width=True):
                S.pending = None; st.rerun()
        else:
            st.warning("This barcode isn't in our catalog yet, so we can't invent a score. "
                       "Enter the fibre content from the care label instead.")
            if st.button("Enter care-label details", type="primary"):
                S.pending = None; S.manual_code = code; st.rerun()

    if mode == "No barcode / enter label" or S.get("manual_code"):
        st.markdown("**Enter details from the care label**")
        with st.form("manual"):
            name = st.text_input("Item name", "My item")
            cat = st.selectbox("Type", sorted({i["category"] for i in C.ITEMS.values()}))
            price = st.number_input("Price (Rs)", 0, 100000, 500, 50)
            cond = st.radio("Condition", ["new", "pre-loved"], horizontal=True)
            fibres = list(C.FIBRES)
            comp = {}
            cols = st.columns([3, 1])
            f1 = cols[0].selectbox("Fibre 1", fibres); p1 = cols[1].number_input("%", 0, 100, 100, key="p1")
            f2 = cols[0].selectbox("Fibre 2 (optional)", ["—"] + fibres); p2 = cols[1].number_input("%", 0, 100, 0, key="p2")
            f3 = cols[0].selectbox("Fibre 3 (optional)", ["—"] + fibres); p3 = cols[1].number_input("%", 0, 100, 0, key="p3")
            ok = st.form_submit_button("Get eco-score", type="primary")
        if ok:
            for f, p in ((f1, p1), (f2, p2), (f3, p3)):
                if f != "—" and p > 0: comp[f] = comp.get(f, 0) + p
            if sum(comp.values()) != 100:
                st.error(f"Percentages add up to {sum(comp.values())}%, they must total 100%.")
            else:
                code = S.get("manual_code") or f"manual-{name}-{price}"
                it = dict(code=code, name=name, category=cat, price=int(price), composition=comp, condition=cond,
                          score=C.score(comp, cond), manual=True)
                S.item = it; S.manual_code = None; S.scans.add(code)
                add_points(code, "scan", 10, f"Looked up {name}"); go("Result"); st.rerun()

    with st.expander("Test barcodes for the demo (scan from another screen or a printout)"):
        for it in list(C.ITEMS.values())[:6]:
            buf = io.BytesIO()
            barcode.get("ean13", it["code"][:12], writer=ImageWriter()).write(buf, options={"module_width": 0.4, "module_height": 14, "dpi": 200, "write_text": True})
            st.image(buf.getvalue(), caption=it["name"], width=260)

# ---------- RESULT ----------
elif S.page == "Result":
    it = S.item
    if not it:
        st.info("Scan or look up an item first."); st.button("Go to Scan", on_click=go, args=("Scan",))
    else:
        sc = it["score"]
        show_item(it)
        lab = {'green': '🟢 Eco-friendly', 'yellow': '🟡 Moderate', 'red': '🔴 Harmful'}[sc['light']]
        ui.html(f'<div class="card"><div class="score">{ui.ring(sc["overall"], sc["light"])}'
                f'<div><div class="mut">Eco grade</div><div class="grade {sc["light"]}">{sc["grade"]}</div>'
                f'<span class="pill {sc["light"]}">{lab}</span></div>{ui.traffic(sc["light"])}</div></div>')
        conf = "Medium" if not it.get("manual") else "Low–Medium"
        bars = "".join(ui.bar_html(l, sc[k]) for l, k in (("🧵 Materials", "materials"), ("💧 Water", "water"), ("☁️ Carbon", "carbon")))
        ui.html('<div class="card">' + bars +
                '<div class="bar"><div class="top"><span>👥 Labour</span><span>No data</span></div><div class="track"></div></div>'
                f'<span class="pill grey">Data confidence: {conf}</span><span class="pill grey">Fibre content only</span></div>')
        with st.expander("How is this calculated?"):
            st.write("Each fibre has simplified 0–100 sub-scores for materials, water and carbon. "
                     "Your garment's score is the weighted average by fibre percentage, then the three are averaged. "
                     f"Pre-loved items get +{C.PRELOVED_BONUS} (reuse avoids new production), capped at 100. "
                     "Grades: A 75+, B 60+, C 40+, D 25+, E below. Traffic light: green 60+, yellow 40–59, red under 40.")
            st.warning("Sub-scores are illustrative values informed by published life-cycle ranges. "
                       "They are not audited brand data.")
        st.button("See greener options →", type="primary", use_container_width=True, on_click=go, args=("Greener options",))

# ---------- ALTERNATIVES ----------
elif S.page == "Greener options":
    it = S.item
    if not it:
        st.info("Scan or look up an item first."); st.button("Go to Scan", on_click=go, args=("Scan",))
    else:
        ui.html('<div class="sec" style="margin-top:4px">Greener alternatives</div><div class="mut">Higher score, and often cheaper.</div>')
        only_budget = st.toggle(f"Only within my budget (Rs {S.budget:,})", value=False)
        alts = C.alternatives(it["score"]["overall"], it["category"], it["price"], it["code"], S.budget if only_budget else None)
        if not alts:
            st.success("Nothing in our catalog scores higher in this category. This is already one of the better options we know of.")
        for a in alts:
            d = a["price"] - it["price"]
            diff = f"Rs {-d} cheaper" if d < 0 else (f"Rs {d} more" if d > 0 else "Same price")
            dtone = "green" if d < 0 else "yellow" if d == 0 else "red"
            sc2 = a["score"]
            extra = (f'<div style="margin-top:10px"><span class="pill {sc2["light"]}">{sc2["grade"]} · {sc2["overall"]}/100</span>'
                     f'<span class="pill {dtone}">{diff}</span></div>')
            ui.item_card(a, extra)
            if st.button("Choose this", key=f"pick-{a['code']}", use_container_width=True, type="primary"):
                pts = 50 if a["condition"] == "pre-loved" else 30
                got = add_points(it["code"], f"swap-{a['code']}", pts, f"Swapped to {a['name']}")
                S.last_reward = (f"Great choice! +{pts} GreenPoints for choosing {a['name']}" if got
                                 else "You already got points for this swap.", max(0, -d))
                go("GreenPoints"); st.rerun()
        st.write("")
        if st.button("⏳ Pause & skip buying this", use_container_width=True):
            got = add_points(it["code"], "skip", 40, f"Skipped buying {it['name']}")
            S.last_reward = (f"Nice. +40 GreenPoints, and Rs {it['price']} not spent." if got else "You already got points for skipping this item.", it["price"] if got else 0)
            go("GreenPoints"); st.rerun()

# ---------- DASHBOARD ----------
elif S.page == "GreenPoints":
    if S.last_reward:
        st.success("🎉 " + S.last_reward[0]); S.last_reward = None
    lv, lo, hi = level()
    pct = int(min(1.0, (S.pts - lo) / (hi - lo)) * 100) if hi else 100
    nxt = f"{hi - S.pts} to next level" if hi else "Top level"
    ui.html(f'<div class="pts"><div style="opacity:.85;font-size:.85rem">Total GreenPoints</div><div class="big">{S.pts}</div>'
            f'<div class="lv"><span>{lv}</span><span>{nxt}</span></div><div class="track" style="background:#ffffff33"><div class="fill white" style="width:{pct}%"></div></div>'
            f'<div class="streak">🔥 {streak()}-day streak</div></div>')
    swaps = sum(1 for k in S.awarded if k[1].startswith("swap-")); skips = sum(1 for k in S.awarded if k[1] == "skip")
    ch = "".join(ui.bar_html(label, int(min(n, goal) / goal * 100), right=f"{min(n, goal)}/{goal}", color="green")
                 for label, n, goal in (("📷 Scan 5 items", len(S.scans), 5), ("♻️ Choose 2 greener swaps", swaps, 2), ("⏳ Skip 1 impulse buy", skips, 1)))
    ui.html('<div class="sec">Weekly challenges</div><div class="card">' + ch + '</div>')
    ui.html('<div class="sec">Badges</div>')
    B = [("🌱", "First scan", len(S.scans) >= 1), ("♻️", "Swap starter", swaps >= 1), ("🔥", "3-day streak", streak() >= 3),
         ("⏳", "Mindful shopper", skips >= 1), ("🏅", "5 scans", len(S.scans) >= 5), ("🌳", "100 points", S.pts >= 100)]
    ui.html('<div class="badges">' + "".join(
        f'<div class="badge {"" if on else "lock"}"><div class="ic">{ic}</div>{n}</div>' for ic, n, on in B) + '</div>')
    ui.html('<div class="sec">Recent eco actions</div>')
    if not S.log:
        ui.html('<div class="card sand mut">Nothing yet. Scan an item to start earning points.</div>')
    for r in S.log[:6]:
        neg = "neg" if r["pts"] < 0 else ""
        ui.html(f'<div class="act"><span>🌿</span>{r["text"]}<b class="{neg}">{"+" if r["pts"] >= 0 else ""}{r["pts"]}</b></div>')
    ui.html('<div class="sec">Redeem points</div>')
    for i, (n, c) in enumerate([("🔧 Repair voucher", 300), ("🌳 Plant a tree", 150), ("🏷️ Rs 100 eco-store coupon", 200)]):
        done = i in S.redeemed
        if st.button(f"{n} — {c} pts" + (" (redeemed)" if done else ""), key=f"r{i}", disabled=done or S.pts < c, use_container_width=True):
            S.pts -= c; S.redeemed.add(i); S.log.insert(0, dict(day=str(date.today()), text=f"Redeemed {n}", pts=-c)); st.rerun()

# ---------- CUSTOMIZE ----------
elif S.page == "Customize":
    ui.html('<div class="sec" style="margin-top:4px">Customize</div>')
    st.selectbox("Language", ["English", "हिन्दी", "ગુજરાતી", "سنڌي"], help="Prototype: interface text is English only for now.")
    S.budget = st.slider("Monthly clothing budget (Rs)", 500, 5000, S.budget, 250)
    st.caption("The budget filters which alternatives are shown. It doesn't change an item's eco-score.")
