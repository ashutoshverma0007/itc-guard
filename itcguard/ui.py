"""Look and motion only. No matching logic here."""
from html import escape

FONTS = "@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=Fraunces:opsz,wght@9..144,500;9..144,700&display=swap');"

PAGE_CSS = "<style>" + FONTS + """
html, body, .stApp, .stApp p, .stApp label, .stApp button, .stApp input, .stApp textarea {font-family:'DM Sans',sans-serif;}
.stApp h1, .stApp h2, .stApp h3 {font-family:'Fraunces',serif !important; letter-spacing:-.01em; color:#3B2F26;}
.stApp h1 {font-size:3.4rem; animation:rise .9s cubic-bezier(.2,.9,.2,1.2) both;}
.stApp {background:radial-gradient(900px 500px at 90% -5%,#E9D3B5 0,transparent 70%),
  radial-gradient(700px 500px at -5% 60%,#DDE0CB 0,transparent 70%),#F6F1E7;}
header[data-testid="stHeader"] {background:transparent;}
section[data-testid="stSidebar"] {border-right:1px solid #D8CBB4;}

/* buttons: lift on hover, ripple on click */
.stButton button, .stDownloadButton button {border-radius:999px; border:1px solid #B5573A; background:#FBF8F1;
  position:relative; overflow:hidden; transition:transform .25s cubic-bezier(.2,.9,.2,1.6), box-shadow .25s, background .25s, color .25s;}
.stButton button:hover, .stDownloadButton button:hover {transform:translateY(-4px) scale(1.03);
  background:#B5573A; color:#FBF8F1; box-shadow:0 12px 24px -10px #7a3a2699;}
.stButton button:active, .stDownloadButton button:active {transform:scale(.93);}
.stButton button::after, .stDownloadButton button::after {content:""; position:absolute; inset:0; border-radius:inherit;
  background:radial-gradient(circle,#F6E3C5 12%,transparent 13%) center/1500% 1500%; opacity:0; transition:background-size .6s, opacity 1s;}
.stButton button:active::after, .stDownloadButton button:active::after {background-size:0 0; opacity:.8; transition:0s;}

div[data-testid="stDataFrame"], div[data-testid="stTable"] {border-radius:16px; transition:transform .3s, box-shadow .3s;}
div[data-testid="stTable"]:hover {transform:translateY(-4px); box-shadow:0 18px 30px -18px #5b463388;}
.stApp textarea:focus {box-shadow:0 0 0 4px #B5573A33;}
[data-testid="stSlider"] [role="slider"] {transition:transform .2s; }
[data-testid="stSlider"] [role="slider"]:hover, [data-testid="stSlider"] [role="slider"]:active {transform:scale(1.7) rotate(45deg); border-radius:35%;}

@keyframes rise {from {opacity:0; transform:translateY(40px) scale(.96);} to {opacity:1; transform:none;}}
@keyframes grow {from {transform:scaleX(0);} to {transform:scaleX(1);}}
@keyframes fall {0% {transform:translateY(-10vh) rotate(0); opacity:1;} 100% {transform:translateY(110vh) rotate(720deg); opacity:.2;}}
.leaf {position:fixed; top:0; z-index:99999; width:16px; height:16px; border-radius:0 80% 0 80%; pointer-events:none;
  animation:fall 2.6s ease-in forwards;}

/* scroll effects, where the browser supports them */
@supports (animation-timeline: view()) {
  [data-testid="stMain"] [data-testid="stElementContainer"] {animation:rise linear both; animation-timeline:view(); animation-range:entry 0% entry 90px;}
  .progress {position:fixed; top:0; left:0; right:0; height:4px; z-index:999999; transform-origin:left;
    background:linear-gradient(90deg,#6E7B52,#C9973F,#B5573A); animation:grow linear; animation-timeline:scroll(nearest);}
}
@media (prefers-reduced-motion: reduce) {.stApp *, .leaf {animation:none !important; transition:none !important;} .leaf {display:none;}}
</style>"""

COLOURS = {
    "Matched": "#6E7B52", "Amount mismatch": "#B5573A", "Missing in 2B": "#8C3F2B", "Duplicate": "#C9973F",
    "Missing in books": "#7A6652", "Tax head mismatch": "#A8763E", "Possible match": "#55705F",
}


def leaves():
    colours = ["#6E7B52", "#C9973F", "#B5573A"]
    return "".join(f'<i class="leaf" style="left:{(i * 37) % 100}vw;background:{colours[i % 3]};'
                   f'animation-delay:{(i % 9) * 0.12:.2f}s"></i>' for i in range(36))


def _money(value):
    return "not found" if value is None else f"Rs {value:,.2f}"


def board(totals, exceptions):
    """Count-up totals plus a draggable row of flip cards, as one HTML page."""
    stats = [("Results", totals["invoices"], 0), ("Exceptions", totals["exceptions"], 0),
             ("ITC at risk (Rs)", totals["at_risk"], 2), ("Other to review (Rs)", totals["review"], 2)]
    tiles = "".join(
        f'<div class="tile" style="animation-delay:{i * 0.1}s"><small>{label}</small>'
        f'<b data-to="{value}" data-dp="{places}">{value:,.{places}f}</b></div>'
        for i, (label, value, places) in enumerate(stats))
    cards = "".join(
        f'<div class="card" tabindex="0" style="--c:{COLOURS.get(r["category"], "#7A6652")};animation-delay:{0.3 + i * 0.07:.2f}s">'
        f'<div class="inner"><div class="face"><span>{escape(r["category"])}</span><h3>{escape(r["invoice_no"])}</h3>'
        f'<p>{escape(r["supplier_name"])}</p><b>{_money(r["itc_at_risk"])}</b><small>at risk</small></div>'
        f'<div class="face back"><p>{escape(r["reason"])}</p><p>Books GST: {_money(r["books_gst"])}<br>'
        f'GSTR-2B GST: {_money(r["portal_gst"])}</p></div></div></div>'
        for i, r in enumerate(exceptions[:60]))
    note = "Drag or swipe the cards. Click one to flip it." if cards else "No exceptions to show."
    if len(exceptions) > 60:
        note += " First 60 shown; the table below has all of them."
    return f"""<!doctype html><meta charset="utf-8"><style>{FONTS}
*{{box-sizing:border-box;margin:0}} body{{font-family:'DM Sans',sans-serif;color:#3B2F26;overflow:hidden}}
.tiles{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;padding:6px 2px}}
.tile{{background:#FBF8F1;border:1px solid #D8CBB4;border-radius:18px;padding:14px 16px;animation:pop .7s cubic-bezier(.2,.9,.2,1.4) both}}
small{{display:block;opacity:.7;font-size:12px}} .tile b{{font:700 28px 'Fraunces',serif;font-variant-numeric:tabular-nums}}
.note{{font-size:13px;opacity:.7;margin:12px 2px 0}}
.rail{{display:flex;gap:16px;overflow-x:auto;padding:16px 8px 22px;cursor:grab;user-select:none;scrollbar-width:thin;scrollbar-color:#B5573A transparent}}
.rail.drag{{cursor:grabbing}} .rail.drag .card{{transform:scale(.95)}}
.card{{flex:0 0 220px;height:220px;perspective:900px;cursor:pointer;transition:transform .2s;animation:deal .8s cubic-bezier(.2,.9,.2,1.3) both}}
.inner{{position:relative;width:100%;height:100%;transform-style:preserve-3d;transition:transform .7s cubic-bezier(.3,1.5,.4,1)}}
.card.flip .inner{{transform:rotateY(180deg)!important}}
.face{{position:absolute;inset:0;backface-visibility:hidden;background:#FBF8F1;border-radius:20px;border:1px solid #D8CBB4;
 border-top:8px solid var(--c);padding:16px;box-shadow:0 14px 22px -18px #3b2f26}}
.face span{{font-size:11px;text-transform:uppercase;letter-spacing:.08em;color:var(--c);font-weight:700}}
.face h3{{font:700 20px 'Fraunces',serif;margin:8px 0 2px;overflow-wrap:anywhere}} .face p{{font-size:13px;margin-bottom:12px}}
.face b{{font:700 23px 'Fraunces',serif}} .back{{transform:rotateY(180deg);background:var(--c);color:#FBF8F1}}
@keyframes pop{{from{{opacity:0;transform:translateY(24px) scale(.85)}}}}
@keyframes deal{{from{{opacity:0;transform:translateX(120px) rotate(14deg)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important;transition:none!important}}}}
</style>
<div class="tiles">{tiles}</div><div class="note">{note}</div><div class="rail">{cards}</div>
<script>
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
document.querySelectorAll('[data-to]').forEach(el => {{
  if (calm) return;
  const to = +el.dataset.to, dp = +el.dataset.dp; let start;
  const step = t => {{ start ??= t; const k = Math.min((t - start) / 1100, 1);
    el.textContent = (to * (1 - Math.pow(1 - k, 3))).toLocaleString('en-US', {{minimumFractionDigits: dp, maximumFractionDigits: dp}});
    if (k < 1) requestAnimationFrame(step); }};
  requestAnimationFrame(step);
}});
const rail = document.querySelector('.rail'); let down = false, x = 0, left = 0, moved = 0, speed = 0, last = 0;
rail.addEventListener('pointerdown', e => {{ if (e.pointerType !== 'mouse') {{ moved = 0; return; }}
  down = true; x = last = e.clientX; left = rail.scrollLeft; moved = speed = 0; }});
addEventListener('pointermove', e => {{ if (!down) return; moved = Math.abs(e.clientX - x);
  if (moved > 5) rail.classList.add('drag'); rail.scrollLeft = left - (e.clientX - x); speed = last - e.clientX; last = e.clientX; }});
addEventListener('pointerup', () => {{ if (!down) return; down = false; rail.classList.remove('drag');
  const glide = () => {{ if (down || Math.abs(speed) < .5) return; rail.scrollLeft += speed; speed *= .93; requestAnimationFrame(glide); }};
  if (!calm) glide(); }});
document.querySelectorAll('.card').forEach(card => {{
  const inner = card.firstElementChild;
  card.addEventListener('click', () => {{ if (moved < 6) card.classList.toggle('flip'); }});
  card.addEventListener('keydown', e => {{ if (e.key === 'Enter') card.classList.toggle('flip'); }});
  card.addEventListener('pointermove', e => {{ if (down || calm) return; const b = card.getBoundingClientRect();
    inner.style.transform = `rotateY(${{((e.clientX - b.left) / b.width - .5) * 22}}deg) rotateX(${{(.5 - (e.clientY - b.top) / b.height) * 22}}deg)`; }});
  card.addEventListener('pointerleave', () => inner.style.transform = '');
}});
</script>"""
