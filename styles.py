"""
styles.py
Pluto's premium look: deep-space theme, glass cards, brand stripe from the logo,
and the small HTML building blocks (chips, rings, bars, tiles) used across the app.
"""

import html

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600;700&display=swap');

:root{
  --ink:#eef2ff; --mut:#9aa6cf; --dim:#6f7ba8; --ice:#7dd3fc; --lav:#b9a7ff; --sun:#fbbf24;
  --ok:#34d399; --bad:#fb7185;
  --card:linear-gradient(180deg,rgba(255,255,255,.065),rgba(255,255,255,.02));
  --line:rgba(170,190,255,.13); --shadow:0 18px 50px rgba(0,0,0,.38);
  --brand:linear-gradient(90deg,#1f6fe5,#8a8f99,#e0002a,#22d35b,#c9a300,#9b0057);
  --grad:linear-gradient(135deg,#7dd3fc 0%,#b9a7ff 100%);
}

/* ---------- page ---------- */
.stApp{
  background:
    radial-gradient(1px 1px at 12% 18%, rgba(255,255,255,.75) 50%, transparent 51%),
    radial-gradient(1px 1px at 68% 8%, rgba(255,255,255,.55) 50%, transparent 51%),
    radial-gradient(1.5px 1.5px at 85% 42%, rgba(255,255,255,.6) 50%, transparent 51%),
    radial-gradient(1px 1px at 32% 72%, rgba(255,255,255,.45) 50%, transparent 51%),
    radial-gradient(1.5px 1.5px at 6% 88%, rgba(255,255,255,.5) 50%, transparent 51%),
    url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='260' height='260' viewBox='0 0 260 260'><g fill='%237dd3fc' fill-opacity='0.055' transform='translate(40 60) rotate(-18)'><ellipse cx='20' cy='30' rx='13' ry='11'/><circle cx='6' cy='12' r='5'/><circle cx='16' cy='5' r='5'/><circle cx='27' cy='5' r='5'/><circle cx='36' cy='13' r='5'/></g><g fill='%23b9a7ff' fill-opacity='0.05' transform='translate(170 175) rotate(22)'><ellipse cx='20' cy='30' rx='13' ry='11'/><circle cx='6' cy='12' r='5'/><circle cx='16' cy='5' r='5'/><circle cx='27' cy='5' r='5'/><circle cx='36' cy='13' r='5'/></g></svg>"),
    linear-gradient(rgba(125,211,252,.045) 1px, transparent 1px),
    linear-gradient(90deg, rgba(125,211,252,.045) 1px, transparent 1px),
    radial-gradient(1000px 650px at 90% -10%, rgba(125,211,252,.14), transparent 60%),
    radial-gradient(900px 650px at -10% 105%, rgba(185,167,255,.14), transparent 60%),
    #060a1c;
  background-size: auto, auto, auto, auto, auto, 260px 260px, 44px 44px, 44px 44px, auto, auto, auto;
  background-attachment: fixed;
  color:var(--ink);
}
[data-testid="stHeader"]{background:transparent;}
[data-testid="stAppDeployButton"], #MainMenu, [data-testid="stMainMenu"], footer, [data-testid="stDecoration"]{display:none !important;}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#0b1030,#080c22); border-right:1px solid var(--line);}
.block-container{padding-top:1.2rem; padding-bottom:4rem; max-width:1180px;}

html, body, .stMarkdown, p, li, label, input, textarea, button{font-family:Inter, system-ui, sans-serif;}
h1,h2,h3,h4,.p-title{font-family:'Space Grotesk', Inter, sans-serif !important; letter-spacing:-.015em; color:#fff;}
a{color:var(--ice);}

/* ---------- native widgets ---------- */
.stButton>button, .stDownloadButton>button, .stFormSubmitButton>button, .stLinkButton>a{
  border-radius:14px; border:1px solid rgba(125,211,252,.28); background:rgba(255,255,255,.04);
  color:var(--ink); font-weight:600; min-height:44px; transition:transform .15s ease, border-color .15s ease, background .15s ease, box-shadow .15s ease;
}
.stButton>button:hover, .stDownloadButton>button:hover, .stFormSubmitButton>button:hover{
  border-color:var(--ice); background:rgba(125,211,252,.08); color:#fff; transform:translateY(-1px);
}
.stButton>button[kind="primary"], [data-testid="stBaseButton-primary"], .stFormSubmitButton>button[kind="primaryFormSubmit"], [data-testid="stBaseButton-primaryFormSubmit"]{
  background:var(--grad) !important; color:#081033 !important; border:0 !important; font-weight:700 !important;
  box-shadow:0 10px 30px rgba(125,211,252,.25);
}
.stButton>button[kind="primary"]:hover, [data-testid="stBaseButton-primary"]:hover{filter:brightness(1.07); box-shadow:0 14px 36px rgba(185,167,255,.35);}
.stButton>button:disabled{opacity:.45; transform:none;}
[data-testid="stColumn"] .stButton>button, [data-testid="column"] .stButton>button,
[data-testid="stSidebar"] .stButton>button, [data-testid="stSidebar"] .stDownloadButton>button,
[data-testid="stColumn"] .stDownloadButton>button, [data-testid="column"] .stDownloadButton>button{width:100%;}

[data-testid="stVerticalBlockBorderWrapper"]{
  background:var(--card); border:1px solid var(--line) !important; border-radius:22px !important; box-shadow:var(--shadow);
}
[data-testid="stChatMessage"]{background:rgba(255,255,255,.04); border:1px solid var(--line); border-radius:18px; padding:1rem 1.1rem;}
[data-testid="stChatInput"] textarea{font-size:16px;}
[data-testid="stExpander"] details{border:1px solid var(--line); border-radius:14px; background:rgba(255,255,255,.03);}
[data-testid="stMetric"]{background:rgba(255,255,255,.035); border:1px solid var(--line); border-radius:16px; padding:.7rem .9rem;}
[data-testid="stMetricValue"]{font-family:'Space Grotesk',sans-serif;}
[data-testid="stFileUploaderDropzone"]{background:rgba(255,255,255,.03); border:1.5px dashed rgba(125,211,252,.35); border-radius:16px;}
.stTabs [data-baseweb="tab-list"]{gap:.25rem; border-bottom:1px solid var(--line); flex-wrap:wrap;}
.stTabs [data-baseweb="tab"]{font-family:'Space Grotesk',sans-serif; font-weight:600; padding:.6rem .85rem; border-radius:12px 12px 0 0;}
.stTabs [aria-selected="true"]{color:var(--ice) !important; background:rgba(125,211,252,.07);}
.stProgress > div > div > div > div{background:var(--grad);}
.stCheckbox label p{font-size:15px;}

/* ---------- shared pieces ---------- */
.p-stripe{height:3px; border-radius:3px; background:var(--brand); opacity:.9;}
.p-eyebrow{display:inline-flex; gap:.5rem; align-items:center; padding:.35rem .8rem; border-radius:999px; font-size:.85rem; font-weight:600;
  color:#d6f1ff; background:rgba(125,211,252,.08); border:1px solid rgba(125,211,252,.25);}
.p-h1{font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:clamp(2.3rem,5.2vw,3.9rem); line-height:1.02; margin:.9rem 0 .8rem; color:#fff; text-wrap:balance;}
.p-grad{background:var(--grad); -webkit-background-clip:text; background-clip:text; color:transparent;}
.p-lead{font-size:1.13rem; color:#c9d2f5; line-height:1.6; max-width:640px;}
.p-muted{color:var(--mut); font-size:.92rem;}
.p-label{color:var(--dim); font-size:.74rem; font-weight:700; letter-spacing:.06em; text-transform:uppercase; margin:.75rem 0 .3rem;}
.p-section{font-family:'Space Grotesk',sans-serif; font-size:1.55rem; font-weight:700; color:#fff; margin:2.2rem 0 .3rem;}
.p-sub{color:var(--mut); margin:0 0 1rem;}

/* hero */
.p-hero{display:grid; grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr); gap:2rem; align-items:center; margin:1.2rem 0 1rem;}
.p-orbit{position:relative; aspect-ratio:1.25; display:grid; place-items:center;}
.p-orbit img{position:relative; width:88%; z-index:2; filter:drop-shadow(0 18px 40px rgba(125,211,252,.25));}
.p-orbit .o{position:absolute; inset:6% 2%; border-radius:50%; border:1.5px solid rgba(125,211,252,.28); transform:rotate(-14deg) scaleY(.42);}
.p-orbit .o2{inset:0% -4%; border-color:rgba(185,167,255,.22);}
.p-orbit .glow{position:absolute; width:70%; aspect-ratio:1; border-radius:50%; background:radial-gradient(circle,rgba(125,211,252,.22),transparent 65%); filter:blur(10px);}
.p-orbit .moon{position:absolute; width:14px; height:14px; border-radius:50%; background:#dfe6ff; box-shadow:0 0 18px #b9c6ff; top:16%; right:12%;}
@media (prefers-reduced-motion:no-preference){
  .p-orbit img{animation:p-float 6s ease-in-out infinite;}
  .p-orbit .moon{animation:p-moon 9s linear infinite;}
}
@keyframes p-float{0%,100%{transform:translateY(0)}50%{transform:translateY(-10px)}}
@keyframes p-moon{0%{transform:translate(0,0)}25%{transform:translate(-120px,40px)}50%{transform:translate(-260px,110px)}75%{transform:translate(-120px,60px)}100%{transform:translate(0,0)}}
.p-stats{display:flex; gap:1.6rem; flex-wrap:wrap; margin-top:1.3rem;}
.p-stat b{display:block; font-family:'Space Grotesk',sans-serif; font-size:1.6rem; color:#fff;}
.p-stat span{color:var(--mut); font-size:.88rem;}
@media (max-width:820px){.p-hero{grid-template-columns:1fr}.p-orbit{max-width:420px; margin:auto}}

/* profile (mode) cards */
.p-mode-tile{width:56px; height:56px; border-radius:16px; display:grid; place-items:center; font-size:1.7rem; margin-bottom:.8rem;}
.p-mode-title{font-family:'Space Grotesk',sans-serif; font-size:1.3rem; font-weight:700; color:#fff;}
.p-mode-desc{color:var(--mut); font-size:.94rem; margin:.3rem 0 .7rem; min-height:3em;}
.p-mode-gets{min-height:4.4em;}

/* feature tiles */
.p-tiles{display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:.9rem;}
.p-tile{padding:1.1rem 1.1rem 1.2rem; border-radius:20px; background:var(--card); border:1px solid var(--line); min-height:150px;
  transition:transform .18s ease, border-color .18s ease;}
.p-tile:hover{transform:translateY(-3px); border-color:rgba(125,211,252,.35);}
.p-tile i{display:grid; place-items:center; width:42px; height:42px; border-radius:12px; font-style:normal; font-size:1.25rem; margin-bottom:.7rem;
  background:rgba(125,211,252,.1); border:1px solid rgba(125,211,252,.25);}
.p-tile b{display:block; font-family:'Space Grotesk',sans-serif; font-size:1.05rem; color:#fff; margin-bottom:.25rem;}
.p-tile span{color:var(--mut); font-size:.9rem; line-height:1.45;}
@media (max-width:900px){.p-tiles{grid-template-columns:repeat(2,minmax(0,1fr));}}

/* how it works */
.p-how{display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:1rem; position:relative;}
.p-how-step{position:relative; padding:1.1rem; border-radius:20px; background:var(--card); border:1px solid var(--line);}
.p-how-step em{font-style:normal; font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:.85rem; color:#081033;
  background:var(--grad); border-radius:999px; padding:.2rem .6rem;}
.p-how-step b{display:block; margin:.7rem 0 .25rem; font-family:'Space Grotesk',sans-serif; color:#fff; font-size:1.08rem;}
.p-how-step span{color:var(--mut); font-size:.9rem;}
@media (max-width:900px){.p-how{grid-template-columns:repeat(2,minmax(0,1fr));}}

/* steps bar */
.p-steps{display:flex; flex-wrap:wrap; gap:.45rem; margin:.4rem 0 1.2rem;}
.p-step{display:flex; align-items:center; gap:.5rem; padding:.42rem .85rem; border-radius:999px; border:1px solid var(--line);
  color:var(--mut); font-size:.86rem; background:rgba(255,255,255,.02);}
.p-step b{font-family:'Space Grotesk',sans-serif; width:20px; height:20px; border-radius:50%; display:grid; place-items:center; font-size:.75rem;
  background:rgba(255,255,255,.08);}
.p-step.on{color:#081033; background:var(--grad); border-color:transparent; font-weight:700;}
.p-step.on b{background:rgba(8,16,51,.15);}
.p-step.done{color:var(--ok); border-color:rgba(52,211,153,.35);}

/* chips */
.p-chip{display:inline-block; padding:.24rem .65rem; margin:.16rem .28rem .16rem 0; border-radius:999px; font-size:.82rem; font-weight:500;
  background:rgba(125,211,252,.09); border:1px solid rgba(125,211,252,.26); color:#d6f1ff;}
.p-chip.lav{background:rgba(185,167,255,.09); border-color:rgba(185,167,255,.3); color:#e6e0ff;}
.p-chip.sun{background:rgba(251,191,36,.09); border-color:rgba(251,191,36,.32); color:#ffe9b3;}
.p-chip.ok{background:rgba(52,211,153,.09); border-color:rgba(52,211,153,.33); color:#c9f7e6;}
.p-chip.bad{background:rgba(251,113,133,.09); border-color:rgba(251,113,133,.33); color:#ffd5dc;}

/* rings */
.p-ring{--v:50; --c:#7dd3fc; width:var(--s,78px); height:var(--s,78px); border-radius:50%; display:grid; place-items:center;
  background:conic-gradient(var(--c) calc(var(--v)*1%), rgba(255,255,255,.08) 0); box-shadow:0 0 30px rgba(125,211,252,.12);}
.p-ring > div{width:calc(100% - 13px); height:calc(100% - 13px); border-radius:50%; background:#0b1130; display:grid; place-items:center;
  font-family:'Space Grotesk',sans-serif; font-weight:700; color:#fff; font-size:calc(var(--s,78px)/4.1);}

/* dashboard cards */
.p-dash{display:grid; grid-template-columns:minmax(0,.8fr) minmax(0,1.2fr) minmax(0,1.2fr); gap:1rem; margin:.4rem 0 1rem;}
.p-dcard{padding:1.15rem 1.2rem; border-radius:22px; background:var(--card); border:1px solid var(--line); box-shadow:var(--shadow);}
.p-dcard h4{margin:0 0 .5rem; font-size:.78rem !important; letter-spacing:.06em; text-transform:uppercase; color:var(--dim) !important; font-family:Inter,sans-serif !important;}
.p-dcard ul{margin:.2rem 0 0 1.05rem; padding:0;} .p-dcard li{margin:.28rem 0; color:#dde4ff;}
.p-big{font-family:'Space Grotesk',sans-serif; font-size:clamp(1.8rem,3.6vw,2.6rem); font-weight:700; color:#fff; line-height:1.1; margin:.1rem 0 .4rem;}
@media (max-width:900px){.p-dash{grid-template-columns:1fr}}

/* career cards */
.p-career-head{display:flex; justify-content:space-between; gap:.9rem; align-items:flex-start;}
.p-emoji{width:52px; height:52px; border-radius:15px; display:grid; place-items:center; font-size:1.6rem; background:rgba(125,211,252,.1); border:1px solid rgba(125,211,252,.25);}
.p-career-title{font-family:'Space Grotesk',sans-serif; font-size:1.3rem; font-weight:700; color:#fff; margin:.55rem 0 .15rem;}

/* skill bars */
.p-bar-row{margin:.85rem 0 1.05rem;}
.p-bar-top{display:flex; justify-content:space-between; gap:.6rem; font-size:.95rem; margin-bottom:.4rem; flex-wrap:wrap; align-items:center;}
.p-bar-top b{color:#fff; font-weight:600;}
.p-track{position:relative; height:12px; border-radius:999px; background:rgba(255,255,255,.07);}
.p-fill{position:absolute; left:0; top:0; bottom:0; border-radius:999px; background:var(--grad);}
.p-need{position:absolute; top:-5px; width:3px; height:22px; border-radius:2px; background:#fff; box-shadow:0 0 0 2px rgba(6,10,28,.9);}
.p-why{color:var(--mut); font-size:.85rem; margin-top:.4rem;}

/* roadmap phase header */
.p-phase-head{display:flex; gap:1rem; align-items:flex-start;}
.p-week{flex:0 0 auto; min-width:92px; text-align:center; padding:.6rem .5rem; border-radius:16px; background:var(--grad); color:#081033;
  font-family:'Space Grotesk',sans-serif; font-weight:700; line-height:1.15;}
.p-week small{display:block; font-size:.7rem; font-weight:600; opacity:.75; letter-spacing:.05em; text-transform:uppercase;}
.p-phase-title{font-family:'Space Grotesk',sans-serif; font-size:1.25rem; font-weight:700; color:#fff; margin:.05rem 0 .2rem;}
.p-mini{height:6px; border-radius:999px; background:rgba(255,255,255,.08); margin-top:.6rem; overflow:hidden;}
.p-mini > div{height:100%; background:linear-gradient(90deg,#34d399,#7dd3fc);}

a.p-res{text-decoration:none;}
a.p-res:hover .p-chip{border-color:var(--ice); color:#fff;}
.p-link-row a{display:inline-block; margin:.22rem .35rem .22rem 0; padding:.4rem .8rem; border-radius:12px; font-size:.86rem; font-weight:600;
  text-decoration:none; color:#e8ecff; border:1px solid var(--line); background:rgba(255,255,255,.045);}
.p-link-row a:hover{border-color:var(--ice); color:#fff;}

/* job finder site cards */
.p-sites{display:grid; grid-template-columns:repeat(auto-fill,minmax(210px,1fr)); gap:.8rem; margin-top:.6rem;}
.p-site{display:block; text-decoration:none !important; padding:1rem 1.05rem; border-radius:18px; background:var(--card); border:1px solid var(--line);
  transition:transform .15s ease, border-color .15s ease;}
.p-site:hover{transform:translateY(-2px); border-color:rgba(125,211,252,.45);}
.p-site b{display:block; color:#fff; font-family:'Space Grotesk',sans-serif; font-size:1.05rem;}
.p-site span{color:var(--mut); font-size:.85rem;}
.p-site em{display:inline-block; margin-top:.55rem; font-style:normal; font-weight:700; font-size:.85rem; color:var(--ice);}

/* admissions */
.p-adm{display:flex; gap:.8rem; align-items:flex-start; padding:.85rem 0; border-bottom:1px solid var(--line);}
.p-adm:last-child{border-bottom:0;}
.p-fit{flex:0 0 auto; font-size:.75rem; font-weight:800; letter-spacing:.05em; text-transform:uppercase; padding:.3rem .6rem; border-radius:10px;}
.p-fit.safe{background:rgba(52,211,153,.15); color:#9ff0cf;} .p-fit.match{background:rgba(125,211,252,.15); color:#bfe9ff;} .p-fit.reach{background:rgba(251,113,133,.15); color:#ffc2cd;}

.p-banner{padding:1rem 1.15rem; border-radius:16px; border:1px solid rgba(251,191,36,.32); background:rgba(251,191,36,.07); color:#ffefc7; margin:.4rem 0 1rem;}
.p-banner b{color:#fff;}
.p-banner.info{border-color:rgba(125,211,252,.35); background:rgba(125,211,252,.07); color:#e8ecff;}
/* organised resources */
.p-rgrid{display:grid; grid-template-columns:repeat(auto-fit,minmax(170px,1fr)); gap:.7rem;}
.p-rhead{font-family:'Space Grotesk',sans-serif; font-weight:700; color:#fff; font-size:.92rem; margin-bottom:.4rem;}
.p-rcard{display:block; text-decoration:none !important; padding:.65rem .75rem; margin-bottom:.45rem; border-radius:12px;
  background:rgba(255,255,255,.04); border:1px solid var(--line); transition:border-color .15s ease, transform .15s ease;}
.p-rcard:hover{border-color:rgba(125,211,252,.5); transform:translateY(-1px);}
.p-rcard span{display:block; color:#eef2ff; font-size:.9rem; line-height:1.35;}
.p-rcard small{display:block; color:var(--ice); font-size:.76rem; margin-top:.25rem; font-weight:600;}

/* badges */
.p-badges{display:grid; grid-template-columns:repeat(auto-fill,minmax(150px,1fr)); gap:.6rem; margin-top:.9rem;}
.p-badge{padding:.75rem; border-radius:14px; border:1px dashed rgba(170,190,255,.2); opacity:.45; filter:grayscale(1);}
.p-badge.on{opacity:1; filter:none; border-style:solid; border-color:rgba(251,191,36,.45); background:rgba(251,191,36,.06);}
.p-badge i{font-style:normal; font-size:1.4rem;}
.p-badge b{display:block; color:#fff; font-size:.9rem; margin-top:.2rem;}
.p-badge span{color:var(--mut); font-size:.78rem;}

/* resume before / after */
.p-ba{display:grid; grid-template-columns:1fr 1fr; gap:.7rem; margin:.5rem 0;}
.p-ba > div{padding:.8rem .9rem; border-radius:14px; background:rgba(251,113,133,.06); border:1px solid rgba(251,113,133,.25); color:#e6e9f8; font-size:.92rem;}
.p-ba > div.after{background:rgba(52,211,153,.07); border-color:rgba(52,211,153,.3);}
.p-ba small{display:block; font-size:.7rem; font-weight:700; letter-spacing:.06em; text-transform:uppercase; color:var(--mut); margin-bottom:.25rem;}
@media (max-width:700px){.p-ba{grid-template-columns:1fr}}

/* ---------- Pluto the robo-dog playground ---------- */
.p-hero2{display:grid; grid-template-columns:minmax(0,1.05fr) minmax(0,.95fr); gap:2rem; align-items:center; margin:1rem 0 .6rem;}
.p-hero2 .p-brand{width:min(340px,80%); display:block; margin:.2rem 0 .4rem; filter:drop-shadow(0 14px 30px rgba(125,211,252,.22));}
@media (max-width:860px){.p-hero2{grid-template-columns:1fr}}
.pd-scene{width:100%; height:auto; display:block; overflow:visible;}
.pd-scene text{font-family:'Space Grotesk',sans-serif;}
@media (prefers-reduced-motion:no-preference){
  .pd-dog{animation:pd-hop 1.6s ease-in-out infinite; transform-box:fill-box; transform-origin:center bottom;}
  .pd-tail{animation:pd-wag .35s ease-in-out infinite alternate; transform-box:fill-box; transform-origin:0% 100%;}
  .pd-ear{animation:pd-ear 1.6s ease-in-out infinite; transform-box:fill-box; transform-origin:50% 100%;}
  .pd-legA{animation:pd-leg .4s ease-in-out infinite alternate; transform-box:fill-box; transform-origin:50% 0%;}
  .pd-legB{animation:pd-leg .4s ease-in-out infinite alternate-reverse; transform-box:fill-box; transform-origin:50% 0%;}
  .pd-eye{animation:pd-blink 4s infinite; transform-box:fill-box; transform-origin:center;}
  .pd-ball{animation:pd-ball 1.6s cubic-bezier(.3,0,.7,1) infinite;}
  .pd-shadow{animation:pd-shadow 1.6s ease-in-out infinite; transform-box:fill-box; transform-origin:center;}
  .pd-chip{animation:pd-float 5s ease-in-out infinite;}
  .pd-chip.c2{animation-delay:-1.6s;} .pd-chip.c3{animation-delay:-3.1s;} .pd-chip.c4{animation-delay:-2.2s;}
  .pd-scan{animation:pd-scan 3.5s linear infinite;}
  .pd-paw{animation:pd-paw 3.2s ease-in-out infinite;}
  .pd-paw.p2{animation-delay:.4s;} .pd-paw.p3{animation-delay:.8s;} .pd-paw.p4{animation-delay:1.2s;} .pd-paw.p5{animation-delay:1.6s;}
}
@keyframes pd-hop{0%,100%{transform:translateY(0)}50%{transform:translateY(-10px)}}
@keyframes pd-wag{from{transform:rotate(-14deg)}to{transform:rotate(22deg)}}
@keyframes pd-ear{0%,100%{transform:rotate(0)}50%{transform:rotate(-12deg)}}
@keyframes pd-leg{from{transform:rotate(-14deg)}to{transform:rotate(14deg)}}
@keyframes pd-blink{0%,92%,100%{transform:scaleY(1)}95%{transform:scaleY(.1)}}
@keyframes pd-ball{0%,100%{transform:translateY(0)}50%{transform:translateY(-70px)}}
@keyframes pd-shadow{0%,100%{transform:scale(1);opacity:.55}50%{transform:scale(.55);opacity:.25}}
@keyframes pd-float{0%,100%{transform:translateY(0)}50%{transform:translateY(-12px)}}
@keyframes pd-scan{from{transform:translateY(0)}to{transform:translateY(120px)}}
@keyframes pd-paw{0%,100%{opacity:.15}50%{opacity:.7}}

/* walking dog strip */
.p-walk{position:relative; height:64px; overflow:hidden; margin-top:2.4rem; border-top:1px solid var(--line);}
.p-walk svg{position:absolute; top:8px; width:70px; height:auto;}
@media (prefers-reduced-motion:no-preference){ .p-walk svg{animation:p-walk 16s linear infinite;} }
@keyframes p-walk{from{left:-90px}to{left:100%}}

/* creator */
.p-creator{display:grid; grid-template-columns:auto 1fr; gap:1.4rem; align-items:center; padding:1.4rem 1.5rem; border-radius:24px;
  background:radial-gradient(500px 200px at 0% 0%,rgba(125,211,252,.12),transparent 70%),var(--card); border:1px solid var(--line); box-shadow:var(--shadow);}
.p-avatar{width:96px; height:96px; border-radius:28px; display:grid; place-items:center; font-family:'Space Grotesk',sans-serif; font-weight:700;
  font-size:2.6rem; color:#081033; background:var(--grad); box-shadow:0 12px 30px rgba(125,211,252,.3); position:relative;}
.p-avatar:after{content:"🐾"; position:absolute; right:-10px; bottom:-8px; font-size:1.3rem;}
.p-creator h3{margin:.1rem 0 .3rem; font-size:1.5rem;}
@media (max-width:600px){.p-creator{grid-template-columns:1fr}}

.p-foot{color:var(--dim); font-size:.8rem; text-align:center; margin-top:3rem;}
</style>
"""


def esc(value) -> str:
    """Escape anything from the AI or the user before it goes into HTML ($ too, so Streamlit doesn't render maths)."""
    return html.escape(str(value if value is not None else "")).replace("$", "&#36;")


def tidy(markup: str) -> str:
    """Streamlit's markdown turns indented lines into code blocks, so flatten the HTML first."""
    return " ".join(line.strip() for line in markup.splitlines() if line.strip())


def chips(items, kind: str = "") -> str:
    return "".join(f'<span class="p-chip {kind}">{esc(i)}</span>' for i in (items or []) if i)


def ring(value, size: int = 78, color: str = "#7dd3fc") -> str:
    try:
        v = max(0, min(100, int(float(value))))
    except (TypeError, ValueError):
        v = 0
    return f'<div class="p-ring" style="--v:{v}; --s:{size}px; --c:{color}"><div>{v}%</div></div>'


def score_color(v) -> str:
    try:
        v = int(float(v))
    except (TypeError, ValueError):
        return "#7dd3fc"
    if v >= 70:
        return "#34d399"
    if v >= 45:
        return "#fbbf24"
    return "#fb7185"


def steps_bar(current: int) -> str:
    names = ["Meet Pluto", "Discover", "Your plan", "Track & grow"]
    out = []
    for i, n in enumerate(names):
        cls = "on" if i == current else ("done" if i < current else "")
        mark = "✓" if i < current else str(i + 1)
        out.append(f'<div class="p-step {cls}"><b>{mark}</b>{n}</div>')
    return '<div class="p-steps">' + "".join(out) + "</div>"


DOG_SCENE = """
<svg class="pd-scene" viewBox="0 0 520 380" role="img" aria-label="Pluto the robo-dog playing in a techy playground">
<defs>
<linearGradient id="pdBody" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f3f6ff"/><stop offset="1" stop-color="#a9b6e6"/></linearGradient>
<linearGradient id="pdNeon" x1="0" x2="1"><stop offset="0" stop-color="#7dd3fc"/><stop offset="1" stop-color="#b9a7ff"/></linearGradient>
<radialGradient id="pdBall" cx="35%" cy="30%" r="70%"><stop offset="0" stop-color="#fff3c4"/><stop offset="1" stop-color="#f59e0b"/></radialGradient>
<radialGradient id="pdPlanet" cx="35%" cy="30%" r="70%"><stop offset="0" stop-color="#f4e3d3"/><stop offset="1" stop-color="#8a6a62"/></radialGradient>
<radialGradient id="pdGlow" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#7dd3fc" stop-opacity=".35"/><stop offset="1" stop-color="#7dd3fc" stop-opacity="0"/></radialGradient>
<clipPath id="pdFloor"><rect x="0" y="250" width="520" height="130"/></clipPath>
</defs>
<ellipse cx="260" cy="250" rx="250" ry="120" fill="url(#pdGlow)"/>
<g clip-path="url(#pdFloor)" stroke="url(#pdNeon)" stroke-opacity=".45" stroke-width="1.2" fill="none">
<line x1="260" y1="235" x2="-160" y2="380"/><line x1="260" y1="235" x2="-20" y2="380"/><line x1="260" y1="235" x2="120" y2="380"/>
<line x1="260" y1="235" x2="260" y2="380"/><line x1="260" y1="235" x2="400" y2="380"/><line x1="260" y1="235" x2="540" y2="380"/>
<line x1="260" y1="235" x2="680" y2="380"/>
<line x1="0" y1="262" x2="520" y2="262"/><line x1="0" y1="282" x2="520" y2="282"/><line x1="0" y1="310" x2="520" y2="310"/><line x1="0" y1="348" x2="520" y2="348"/>
<rect class="pd-scan" x="0" y="250" width="520" height="3" fill="#7dd3fc" fill-opacity=".35" stroke="none"/>
</g>
<g fill="#7dd3fc">
<g class="pd-paw" transform="translate(60 330) rotate(-20) scale(.55)"><ellipse cx="20" cy="30" rx="13" ry="11"/><circle cx="6" cy="12" r="5"/><circle cx="16" cy="5" r="5"/><circle cx="27" cy="5" r="5"/><circle cx="36" cy="13" r="5"/></g>
<g class="pd-paw p2" transform="translate(100 305) rotate(-10) scale(.5)"><ellipse cx="20" cy="30" rx="13" ry="11"/><circle cx="6" cy="12" r="5"/><circle cx="16" cy="5" r="5"/><circle cx="27" cy="5" r="5"/><circle cx="36" cy="13" r="5"/></g>
<g class="pd-paw p3" transform="translate(140 326) rotate(-20) scale(.48)"><ellipse cx="20" cy="30" rx="13" ry="11"/><circle cx="6" cy="12" r="5"/><circle cx="16" cy="5" r="5"/><circle cx="27" cy="5" r="5"/><circle cx="36" cy="13" r="5"/></g>
<g class="pd-paw p4" transform="translate(178 300) rotate(-10) scale(.45)"><ellipse cx="20" cy="30" rx="13" ry="11"/><circle cx="6" cy="12" r="5"/><circle cx="16" cy="5" r="5"/><circle cx="27" cy="5" r="5"/><circle cx="36" cy="13" r="5"/></g>
</g>
<g class="pd-chip"><rect x="34" y="70" width="64" height="34" rx="10" fill="rgba(125,211,252,.12)" stroke="#7dd3fc" stroke-opacity=".6"/><text x="66" y="93" fill="#bfe9ff" font-size="16" text-anchor="middle">&lt;/&gt;</text></g>
<g class="pd-chip c2"><rect x="420" y="58" width="56" height="34" rx="10" fill="rgba(185,167,255,.12)" stroke="#b9a7ff" stroke-opacity=".6"/><text x="448" y="81" fill="#e6e0ff" font-size="15" text-anchor="middle">AI</text></g>
<g class="pd-chip c3"><rect x="440" y="160" width="64" height="34" rx="10" fill="rgba(52,211,153,.12)" stroke="#34d399" stroke-opacity=".6"/><text x="472" y="183" fill="#c9f7e6" font-size="15" text-anchor="middle">{ }</text></g>
<g class="pd-chip c4"><rect x="20" y="168" width="60" height="34" rx="10" fill="rgba(251,191,36,.12)" stroke="#fbbf24" stroke-opacity=".6"/><text x="50" y="191" fill="#ffe9b3" font-size="14" text-anchor="middle">0101</text></g>
<ellipse class="pd-shadow" cx="380" cy="300" rx="20" ry="6" fill="#000"/>
<circle class="pd-ball" cx="380" cy="276" r="19" fill="url(#pdBall)"/>
<ellipse cx="236" cy="306" rx="96" ry="13" fill="#000" opacity=".35"/>
<g class="pd-dog">
<path class="pd-tail" d="M160 220 q-26 -12 -30 -44" stroke="url(#pdBody)" stroke-width="12" stroke-linecap="round" fill="none"/>
<rect class="pd-legA" x="176" y="246" width="16" height="46" rx="8" fill="#a9b6e6"/>
<rect class="pd-legB" x="200" y="246" width="16" height="46" rx="8" fill="#c3cdf2"/>
<rect class="pd-legB" x="262" y="246" width="16" height="46" rx="8" fill="#a9b6e6"/>
<rect class="pd-legA" x="286" y="246" width="16" height="46" rx="8" fill="#c3cdf2"/>
<rect x="158" y="196" width="158" height="66" rx="33" fill="url(#pdBody)"/>
<rect x="186" y="214" width="70" height="8" rx="4" fill="#7dd3fc" opacity=".55"/>
<rect x="186" y="230" width="46" height="8" rx="4" fill="#b9a7ff" opacity=".55"/>
<g>
<path class="pd-ear" d="M286 132 l-6 -38 l26 26 z" fill="#b9a7ff"/>
<path class="pd-ear" d="M346 128 l14 -36 l8 38 z" fill="#b9a7ff"/>
<line x1="322" y1="120" x2="322" y2="98" stroke="#a9b6e6" stroke-width="3"/>
<circle cx="322" cy="94" r="8" fill="url(#pdPlanet)"/>
<path d="M324 93 c-1 -2 -4 -2 -4 0 c0 2 2 3 4 4 c2 -1 4 -2 4 -4 c0 -2 -3 -2 -4 0z" fill="#fff" opacity=".9"/>
<rect x="276" y="120" width="104" height="88" rx="34" fill="url(#pdBody)"/>
<rect x="288" y="136" width="80" height="44" rx="18" fill="#0c1446"/>
<ellipse class="pd-eye" cx="311" cy="157" rx="7" ry="9" fill="#7dd3fc"/>
<ellipse class="pd-eye" cx="345" cy="157" rx="7" ry="9" fill="#7dd3fc"/>
<ellipse cx="370" cy="192" rx="13" ry="10" fill="#cfd8ff"/>
<circle cx="378" cy="188" r="5" fill="#1b2766"/>
<path d="M318 192 q10 8 20 0" stroke="#5b6aa8" stroke-width="3" fill="none" stroke-linecap="round"/>
</g>
<rect x="266" y="200" width="60" height="10" rx="5" fill="#e0002a"/>
<circle cx="296" cy="216" r="9" fill="#fbbf24"/><text x="296" y="220" font-size="10" text-anchor="middle" fill="#081033" font-weight="700">P</text>
</g>
<text x="260" y="374" fill="#9aa6cf" font-size="13" text-anchor="middle">Pluto the robo-dog · fetching your future 🐾</text>
</svg>
"""

WALK_DOG = """
<div class="p-walk" aria-hidden="true"><svg viewBox="0 0 120 70"><g>
<rect x="18" y="26" width="62" height="26" rx="13" fill="#c3cdf2"/>
<rect x="22" y="48" width="7" height="16" rx="3.5" fill="#a9b6e6"/><rect x="36" y="48" width="7" height="16" rx="3.5" fill="#c3cdf2"/>
<rect x="56" y="48" width="7" height="16" rx="3.5" fill="#a9b6e6"/><rect x="68" y="48" width="7" height="16" rx="3.5" fill="#c3cdf2"/>
<path d="M18 32 q-12 -4 -14 -18" stroke="#c3cdf2" stroke-width="5" stroke-linecap="round" fill="none"/>
<rect x="70" y="8" width="40" height="34" rx="14" fill="#e8ecff"/><rect x="75" y="14" width="30" height="16" rx="7" fill="#0c1446"/>
<circle cx="84" cy="22" r="3" fill="#7dd3fc"/><circle cx="96" cy="22" r="3" fill="#7dd3fc"/>
<path d="M74 10 l-2 -10 l9 7 z" fill="#b9a7ff"/><path d="M104 9 l5 -9 l2 10 z" fill="#b9a7ff"/>
<rect x="66" y="40" width="22" height="4" rx="2" fill="#e0002a"/></g></svg></div>
"""
