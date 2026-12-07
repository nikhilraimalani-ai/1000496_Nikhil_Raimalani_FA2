"""Visual layer for SustainStyle: CSS + small HTML components."""
import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
:root{--g9:#124a28;--g7:#1f7a3a;--g5:#2e9d4f;--g2:#bfe8c9;--g1:#e3f4e6;--earth:#8a6a45;--sand:#f6efe0;--ink:#1d2a20;--mut:#5d6b60;--red:#d64535;--amb:#e59a1c}
html,body,[class*="css"],.stApp{font-family:'Plus Jakarta Sans',system-ui,sans-serif!important;color:var(--ink)}
.stApp{background:radial-gradient(1200px 500px at 50% -10%,#d9f0dd 0%,transparent 60%),linear-gradient(180deg,#f3efe2 0%,#eef5ea 100%)}
header[data-testid="stHeader"]{background:transparent}
#MainMenu,footer{visibility:hidden}
.block-container{max-width:520px!important;padding:1rem 1rem 4rem!important}
/* hero */
.hero{position:relative;overflow:hidden;border-radius:28px;padding:22px 22px 24px;color:#fff;background:linear-gradient(135deg,#1f7a3a 0%,#124a28 100%);box-shadow:0 14px 30px #124a2833}
.hero:before{content:"";position:absolute;right:-40px;top:-50px;width:190px;height:190px;border-radius:50%;background:#ffffff14}
.hero:after{content:"";position:absolute;right:30px;bottom:-70px;width:150px;height:150px;border-radius:50%;background:#ffffff10}
.hero .logo{font-weight:800;font-size:1.55rem;font-style:italic;letter-spacing:-.5px}
.hero .tag{opacity:.88;font-size:.92rem;margin-top:4px;max-width:78%}
.hero svg.leaf{position:absolute;right:18px;top:16px;width:64px;height:64px;opacity:.95}
/* cards */
.card{background:#fff;border-radius:22px;padding:16px;box-shadow:0 6px 18px #1d2a2010;border:1px solid #e7ede4;margin:12px 0}
.card.soft{background:var(--g1);border-color:#d3ebd8;box-shadow:none}
.card.sand{background:var(--sand);border-color:#eadfc6;box-shadow:none}
.row{display:flex;align-items:center;gap:14px}
.grow{flex:1;min-width:0}
.tile{width:62px;height:62px;border-radius:18px;display:grid;place-items:center;font-size:2rem;flex:none;background:linear-gradient(135deg,#f1e6cf,#e2d2ad)}
.tile.sm{width:52px;height:52px;font-size:1.6rem;border-radius:15px}
.h{font-weight:800;font-size:1.05rem;letter-spacing:-.2px}
.mut{color:var(--mut);font-size:.85rem}
.pill{display:inline-flex;align-items:center;gap:6px;padding:4px 12px;border-radius:99px;font-weight:700;font-size:.8rem;margin:2px 4px 2px 0}
.pill.green{background:#d9f1de;color:#14532d}.pill.yellow{background:#fdefd2;color:#8a5a06}.pill.red{background:#fde4e0;color:#9c2a1d}.pill.neutral{background:var(--g1);color:var(--g9)}.pill.grey{background:#eceee9;color:#4b574d}
/* bars */
.bar{margin:11px 0}
.bar .top{display:flex;justify-content:space-between;font-weight:700;font-size:.9rem;margin-bottom:5px}
.track{height:12px;background:#e6ebe3;border-radius:99px;overflow:hidden}
.fill{height:100%;border-radius:99px}
.fill.green{background:linear-gradient(90deg,#46bb68,#2e9d4f)}.fill.yellow{background:linear-gradient(90deg,#f2b640,#e59a1c)}.fill.red{background:linear-gradient(90deg,#ec6a58,#d64535)}.fill.white{background:linear-gradient(90deg,#d7f5de,#ffffff)}
/* score */
.score{display:flex;align-items:center;gap:16px}
.ringwrap{position:relative;width:132px;height:132px;flex:none}
.ringwrap .num{position:absolute;inset:0;display:grid;place-items:center;text-align:center;line-height:1}
.ringwrap .num b{font-size:2.3rem;font-weight:800}.ringwrap .num span{font-size:.75rem;color:var(--mut)}
.grade{font-size:4rem;font-weight:800;line-height:.9}
.grade.green{color:var(--g5)}.grade.yellow{color:var(--amb)}.grade.red{color:var(--red)}
.light{background:#1d2a20;border-radius:18px;padding:9px;display:grid;gap:7px;margin-left:auto}
.light i{width:22px;height:22px;border-radius:50%;display:block;background:#33403a}
.light i.on.red{background:#ff5a47;box-shadow:0 0 14px #ff5a47}.light i.on.yellow{background:#ffc247;box-shadow:0 0 14px #ffc247}.light i.on.green{background:#4ce07a;box-shadow:0 0 14px #4ce07a}
/* points hero */
.pts{border-radius:26px;padding:20px;color:#fff;background:linear-gradient(135deg,#2e9d4f,#124a28);box-shadow:0 14px 30px #124a2833;position:relative;overflow:hidden}
.pts:before{content:"🌿";position:absolute;right:14px;top:6px;font-size:5.4rem;opacity:.16}
.pts .big{font-size:3.4rem;font-weight:800;line-height:1}
.pts .lv{display:flex;justify-content:space-between;font-size:.85rem;opacity:.92;margin:12px 0 6px}
.streak{display:inline-flex;gap:6px;align-items:center;background:#fff2;border-radius:99px;padding:5px 12px;font-weight:700;font-size:.85rem;margin-top:10px}
/* badges */
.badges{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
.badge{text-align:center;font-size:.76rem;font-weight:700}
.badge .ic{width:100%;height:78px;border-radius:22px;display:grid;place-items:center;font-size:2rem;margin-bottom:6px;background:linear-gradient(135deg,#d9f1de,#b5e3c2);box-shadow:0 4px 10px #2e9d4f22}
.badge.lock .ic{background:#ecece8;filter:grayscale(1);opacity:.5;box-shadow:none}
.act{display:flex;gap:12px;align-items:center;padding:11px 14px;border-radius:16px;background:#fff;border:1px solid #e7ede4;margin:7px 0;font-weight:600;font-size:.9rem}
.act b{margin-left:auto;color:var(--g7)}.act b.neg{color:var(--red)}
.sec{font-weight:800;font-size:1.05rem;margin:22px 0 6px;letter-spacing:-.2px}
/* scan hero graphic */
.scanbox{position:relative;margin:40px auto 8px;width:160px;height:160px;border-radius:50%;display:grid;place-items:center;background:radial-gradient(circle at 35% 30%,#46bb68,#1f7a3a);box-shadow:0 0 0 14px #e3f4e6,0 0 0 28px #f1faf2}
.scanbox svg{width:72px;height:72px}
.steps{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:34px 0 8px}
.step{background:#fff;border-radius:18px;padding:12px 6px;text-align:center;font-size:.78rem;font-weight:700;border:1px solid #e7ede4}.step i{display:block;font-style:normal;font-size:1.5rem;margin-bottom:4px}
/* streamlit widgets */
.stButton>button{border-radius:16px;font-weight:800;padding:.7rem 1rem;border:1.5px solid #cfe0d1;background:#fff;color:var(--ink);transition:.15s}
.stButton>button:hover{border-color:var(--g5);color:var(--g7);transform:translateY(-1px)}
.stButton>button[kind="primary"]{background:linear-gradient(135deg,#2e9d4f,#1f7a3a);color:#fff;border:0;box-shadow:0 8px 18px #1f7a3a44}
.stButton>button[kind="primary"]:hover{color:#fff;filter:brightness(1.06)}
.stButton>button:disabled{opacity:.45}
div[role="radiogroup"]{gap:6px!important;flex-wrap:wrap}
[data-testid="stRadioOption"]{background:#fff;border:1.5px solid #dbe6d9;border-radius:99px;padding:6px 14px!important;margin:0!important;cursor:pointer}
[data-testid="stRadioOption"]>div>div:first-child{display:none!important}
[data-testid="stRadioOption"][data-selected="true"]{background:linear-gradient(135deg,#2e9d4f,#1f7a3a);border-color:transparent;box-shadow:0 6px 14px #1f7a3a44}
[data-testid="stRadioOption"][data-selected="true"] p{color:#fff!important}
[data-testid="stRadioOption"] p{font-size:.85rem!important;font-weight:700;color:#1d2a20!important}
[data-testid="stRadioOption"][data-selected="true"] p{color:#fff!important}
[data-testid="stToolbar"],[data-testid="stAppDeployButton"],.stAppDeployButton,[data-testid="stDecoration"]{display:none!important}
[data-testid="stExpander"]{border-radius:18px!important;border:1px solid #e3ebe0!important;background:#fff}
[data-testid="stCameraInput"],[data-testid="stFileUploader"] section{border-radius:20px}
[data-testid="stForm"]{border-radius:22px;border:1px solid #e3ebe0;background:#fff}
[data-testid="stAlert"]{border-radius:16px}
/* v2 components */
.score{flex-wrap:nowrap}.score>div:nth-child(2){flex:1;min-width:0}
@media (max-width:380px){.ringwrap{width:108px;height:108px}.ringwrap svg{width:108px;height:108px}.ringwrap .num b{font-size:1.9rem}.grade{font-size:3.1rem}.light i{width:17px;height:17px}.light{padding:7px;gap:5px}}
.tiles{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:12px 0}
.tilebox{background:#fff;border:1px solid #e7ede4;border-radius:18px;padding:12px 14px}
.tilebox .k{font-size:.75rem;color:var(--mut);font-weight:700;text-transform:uppercase;letter-spacing:.4px}
.tilebox .v{font-size:1.45rem;font-weight:800;line-height:1.15;margin-top:2px}
.tilebox .s{font-size:.76rem;color:var(--mut)}
.stack{display:flex;height:16px;border-radius:99px;overflow:hidden;margin:8px 0 10px}
.stack span{display:block;height:100%}
.legend{display:flex;flex-wrap:wrap;gap:6px 12px;font-size:.78rem;color:var(--mut)}
.legend i{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:5px;vertical-align:-1px}
.li{display:flex;gap:10px;padding:9px 0;border-bottom:1px dashed #e3ebe0;font-size:.9rem;line-height:1.35}.li:last-child{border:0}
.li b{flex:none}
.brand{font-size:.72rem;font-weight:800;color:var(--g7);text-transform:uppercase;letter-spacing:.6px}
.gpill{display:inline-grid;place-items:center;min-width:44px;height:44px;border-radius:14px;font-weight:800;font-size:1.2rem;color:#fff;flex:none}
.gpill.green{background:linear-gradient(135deg,#46bb68,#1f7a3a)}.gpill.yellow{background:linear-gradient(135deg,#f2b640,#e08a10)}.gpill.red{background:linear-gradient(135deg,#ec6a58,#c63a2a)}
.cmp{width:100%;border-collapse:collapse;font-size:.85rem}.cmp td,.cmp th{padding:7px 6px;border-bottom:1px solid #edf1ea;text-align:center}.cmp td:first-child,.cmp th:first-child{text-align:left;color:var(--mut)}
.cmp .win{color:var(--g7);font-weight:800}
.empty{text-align:center;padding:26px 10px}.empty .e{font-size:2.6rem}
/* v3: bottom tab bar + scan CTA */
.block-container{padding-bottom:7.5rem!important}
.st-key-page{position:fixed!important;left:0!important;right:0!important;bottom:0;width:100%!important;max-width:none!important;z-index:1000;background:#ffffff;border-top:1px solid #e3ebe0;padding:6px 6px calc(6px + env(safe-area-inset-bottom));box-shadow:0 -6px 18px #1d2a2012}
.st-key-page div[role="radiogroup"]{flex-wrap:nowrap!important;justify-content:space-around;gap:0!important;max-width:560px;margin:0 auto}
.st-key-page [data-testid="stRadioOption"]{background:transparent!important;border:0!important;box-shadow:none!important;padding:6px 4px!important;border-radius:14px;flex:1;justify-content:center}
.st-key-page [data-testid="stRadioOption"] p{font-size:.7rem!important;color:#5d6b60!important;text-align:center;white-space:normal;line-height:1.25;max-width:2.6em;margin:0 auto;word-break:normal!important;overflow-wrap:normal!important}
.st-key-page [data-testid="stRadioOption"]>div{width:100%}
.st-key-page [data-testid="stRadioOption"][data-selected="true"]{background:#e3f4e6!important}
.st-key-page [data-testid="stRadioOption"][data-selected="true"] p{color:#1f7a3a!important;font-weight:800}
.st-key-scan_now,.st-key-demo_scan{width:100%!important}
.st-key-scan_now .stButton,.st-key-demo_scan .stButton{display:flex;justify-content:center;width:100%}
.st-key-scan_now{margin:30px 0 14px}
.st-key-scan_now button>div,.st-key-scan_now button>span{display:flex!important;flex-direction:column!important;align-items:center;gap:4px}
.st-key-scan_now button span[data-has-shortcut]{display:flex!important;flex-direction:column!important;align-items:center!important;gap:6px}
.st-key-scan_now button p{font-size:1.1rem!important;font-weight:800!important;color:#fff!important}
.st-key-scan_now button{width:168px!important;height:168px!important;border-radius:50%!important;border:0!important;color:#fff!important;font-size:1.15rem!important;font-weight:800!important;flex-direction:column;gap:6px;background:radial-gradient(circle at 35% 30%,#46bb68,#1f7a3a)!important;box-shadow:0 0 0 14px #e3f4e6,0 0 0 28px #f1faf2,0 14px 30px #1f7a3a55!important;animation:pulse 2.4s ease-in-out infinite}
.st-key-scan_now button:hover{transform:scale(1.03)}
.st-key-scan_now [data-testid="stIconMaterial"]{font-size:3rem!important;color:#fff}
@keyframes pulse{0%,100%{box-shadow:0 0 0 14px #e3f4e6,0 0 0 28px #f1faf2,0 14px 30px #1f7a3a55}50%{box-shadow:0 0 0 18px #e3f4e6,0 0 0 34px #f1faf2,0 14px 30px #1f7a3a55}}
.st-key-demo_scan{margin:18px 0 6px}
.st-key-demo_scan button{color:#1f7a3a!important;font-weight:700!important}
</style>
"""

LEAF = '<svg class="leaf" viewBox="0 0 64 64" fill="none"><path d="M10 54C10 28 28 10 54 10c0 26-18 44-44 44z" fill="#ffffff" opacity=".95"/><path d="M10 54C22 40 32 30 46 18" stroke="#1f7a3a" stroke-width="3" stroke-linecap="round"/></svg>'
SCANNER = ('<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.7" stroke-linecap="round">'
           '<path d="M4 8V5a1 1 0 0 1 1-1h3M16 4h3a1 1 0 0 1 1 1v3M20 16v3a1 1 0 0 1-1 1h-3M8 20H5a1 1 0 0 1-1-1v-3"/>'
           '<path d="M7 9v6M10 9v6M13 9v6M16 9v6" stroke-width="1.5"/></svg>')
from data import GARMENTS
ICON = {k: v["icon"] for k, v in GARMENTS.items()}

def inject():
    st.markdown(CSS, unsafe_allow_html=True)

def html(s):
    st.markdown(s.replace("\n", ""), unsafe_allow_html=True)

def hero():
    html(f'<div class="hero">{LEAF}<div class="logo">SustainStyle</div>'
         '<div class="tag">Know what you wear. Choose greener. Earn points.</div></div>')

def tone(v):
    return "green" if v >= 60 else "yellow" if v >= 40 else "red"

def bar(label, v, right=None):
    html(bar_html(label, v, right))

def bar_html(label, v, right=None, color=None):
    return (f'<div class="bar"><div class="top"><span>{label}</span><span>{right or str(v)+"/100"}</span></div>'
         f'<div class="track"><div class="fill {color or tone(v)}" style="width:{v}%"></div></div></div>')

def ring(v, light):
    col = {"green": "#2e9d4f", "yellow": "#e59a1c", "red": "#d64535"}[light]
    c = 2 * 3.14159 * 54
    return (f'<div class="ringwrap"><svg width="132" height="132" viewBox="0 0 132 132">'
            f'<circle cx="66" cy="66" r="54" fill="none" stroke="#e6ebe3" stroke-width="13"/>'
            f'<circle cx="66" cy="66" r="54" fill="none" stroke="{col}" stroke-width="13" stroke-linecap="round" '
            f'stroke-dasharray="{c:.1f}" stroke-dashoffset="{c*(1-v/100):.1f}" transform="rotate(-90 66 66)"/></svg>'
            f'<div class="num"><div><b>{v}</b><br><span>/ 100</span></div></div></div>')

def traffic(light):
    return ('<div class="light">' + "".join(f'<i class="{c} {"on" if c==light else ""}"></i>' for c in ("red", "yellow", "green")) + '</div>')

def comp_str(comp):
    return " · ".join(f"{int(p)}% {f}" for f, p in comp.items())

def item_card(it, extra="", show_grade=False):
    cond = it.get("condition", "New")
    tag = f'<span class="pill neutral">♻️ {cond.split(" /")[0]}</span>' if cond != "New" else ""
    sc = it.get("score")
    g = f'<div class="gpill {sc["light"]}">{sc["grade"]}</div>' if (show_grade and sc) else ""
    brand = f'<div class="brand">{it["brand"]}</div>' if it.get("brand") else ""
    price = f'Rs {it["price"]:,} · ' if it.get("price") else ""
    html(f'<div class="card"><div class="row"><div class="tile">{ICON.get(it["garment"], "👚")}</div>'
         f'<div class="grow">{brand}<div class="h">{it["name"]}</div><div class="mut">{price}{comp_str(it["comp"])}</div>{tag}</div>{g}</div>{extra}</div>')

def tiles(items):
    return '<div class="tiles">' + "".join(f'<div class="tilebox"><div class="k">{k}</div><div class="v">{v}</div><div class="s">{sub}</div></div>' for k, v, sub in items) + '</div>'

STACK_COL = {"Material": "#2e9d4f", "Fabric": "#8a6a45", "Dyeing": "#3b82c4", "Sewing": "#e59a1c", "Transport": "#9aa59c"}
def stack(parts):
    t = sum(parts.values()) or 1
    bar = "".join(f'<span style="width:{v/t*100:.1f}%;background:{STACK_COL[k]}"></span>' for k, v in parts.items() if v > 0)
    leg = "".join(f'<span><i style="background:{STACK_COL[k]}"></i>{k} {v/t*100:.0f}%</span>' for k, v in parts.items() if v > 0)
    return f'<div class="stack">{bar}</div><div class="legend">{leg}</div>'

def bullets(rows, icon):
    return "".join(f'<div class="li"><b>{icon}</b><span>{r}</span></div>' for r in rows)
