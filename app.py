"""
Pluto 🪐 — AI career companion
Run with:  streamlit run app.py

Flow:  Meet Pluto (voice / chat / resume)  ->  Discover careers  ->  Roadmap, gaps, projects, jobs  ->  Track & adapt
"""

import base64
import copy
import io
import json
import re
import urllib.parse
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

import auth
from demo_data import DEMO
from pluto_ai import (
    ANALYSIS_SYSTEM,
    LANGUAGES,
    MODE_INFO,
    PROVIDERS,
    PlutoAI,
    ask_system_prompt,
    friendly_error,
    gaps_prompt,
    greeting,
    interview_system_prompt,
    profile_and_careers_prompt,
    lang_rule,
    quiz_prompt,
    resume_match_prompt,
    roadmap_prompt,
)
from styles import CSS, DOG_SCENE, WALK_DOG, chips, esc, ring, score_color, steps_bar, tidy

ROOT = Path(__file__).parent
LOGO = ROOT / "assets" / "logo.png"
LOGO_HERO = ROOT / "assets" / "logo_hero.png"
ICON = ROOT / "assets" / "icon.png"
PLUTO_AVATAR = str(ICON) if ICON.exists() else "🪐"

st.set_page_config(
    page_title="Pluto · AI Career Companion",
    page_icon=str(ICON) if ICON.exists() else "🪐",
    layout="wide",
    initial_sidebar_state="expanded",
)
st.markdown(CSS, unsafe_allow_html=True)

# Custom HTML components (top bar + talking voice counsellor)
_nav = components.declare_component("pluto_nav", path=str(ROOT / "components" / "pluto_nav"))
_voice = components.declare_component("pluto_voice", path=str(ROOT / "components" / "pluto_voice"))


def html_block(markup: str):
    st.markdown(tidy(markup), unsafe_allow_html=True)


def num(value, default: int = 0) -> int:
    """AI numbers can come back as strings or floats; force a clean 0-100 integer."""
    try:
        return max(0, min(100, int(float(value))))
    except (TypeError, ValueError):
        return default


def q(text: str) -> str:
    return urllib.parse.quote_plus(str(text))


def clean(text: str) -> str:
    return (text or "").replace("[READY]", "").strip()


def md_safe(text: str) -> str:
    return clean(text).replace("$", "\\$")


@st.cache_data
def data_uri(path: str) -> str:
    return "data:image/png;base64," + base64.b64encode(Path(path).read_bytes()).decode()


# ---------------------------------------------------------------------------
# Session state
# ---------------------------------------------------------------------------
DEFAULTS = {
    "stage": "welcome",
    "connected": False,
    "cfg": {},
    "models": [],
    "models_for": None,
    "mode": None,
    "resume_text": "",
    "resume_name": "",
    "messages": [],
    "ready": False,
    "profile": None,
    "careers": [],
    "career": None,
    "plan": None,
    "ask": [],
    "loaded_id": None,
    "hours": 10,
    "weeks": 12,
    "demo": False,
    "quiz": None,
    "quiz_result": None,
    "last_nav": None,
    "last_voice": None,
    "voice_in": False,
    "voice_out": False,
    "lang": "English",
    "user": None,
    "last_saved": None,
    "activity": [],
    "resume_check": None,
}
for _k, _v in DEFAULTS.items():
    if _k not in st.session_state:
        st.session_state[_k] = copy.deepcopy(_v)
S = st.session_state


def ai() -> PlutoAI:
    if not S.connected or not S.cfg:
        raise RuntimeError("Connect your AI first: open the sidebar (› at the top left) → 🔑 Connect your AI.")
    c = S.cfg
    return PlutoAI(c["key"], c["base_url"], c["model"])


def sys_prompt() -> str:
    return ANALYSIS_SYSTEM + lang_rule(S.lang)


def go(stage: str):
    S.stage = stage
    st.rerun()


def task_keys() -> list:
    return [k for k in S.keys() if isinstance(k, str) and k.startswith("task_")]


def clear_quiz():
    for k in [k for k in S.keys() if isinstance(k, str) and k.startswith("quiz_q")]:
        del S[k]
    S.quiz, S.quiz_result = None, None


def reset_journey():
    for k in task_keys():
        del S[k]
    for k in ["mode", "messages", "ready", "profile", "careers", "career", "plan", "ask", "resume_text", "resume_name", "demo",
              "activity", "resume_check"]:
        S[k] = copy.deepcopy(DEFAULTS[k])
    clear_quiz()
    S.stage = "welcome"


# ---------------------------------------------------------------------------
# Save / load / report
# ---------------------------------------------------------------------------
def journey_json() -> str:
    data = {
        "app": "pluto",
        "version": 3,
        "saved": str(date.today()),
        "mode": S.mode,
        "hours": int(S.hours),
        "weeks": int(S.weeks),
        "resume_name": S.resume_name,
        "messages": S.messages,
        "profile": S.profile,
        "careers": S.careers,
        "career": S.career,
        "plan": S.plan,
        "ask": S.ask,
        "lang": S.lang,
        "activity": S.activity,
        "resume_check": S.resume_check,
        "done": [k for k in task_keys() if S.get(k)],
    }
    return json.dumps(data, ensure_ascii=False, indent=2)


def load_journey(raw: bytes):
    data = json.loads(raw.decode("utf-8"))
    if data.get("app") != "pluto":
        raise ValueError("This file isn't a Pluto journey.")
    for k in task_keys():
        del S[k]
    clear_quiz()
    for k in ("sl_hours", "sl_weeks"):
        if k in S:
            del S[k]
    for k in ["mode", "resume_name", "messages", "profile", "careers", "career", "plan", "ask", "hours", "weeks",
              "lang", "activity", "resume_check"]:
        S[k] = copy.deepcopy(data[k]) if data.get(k) is not None else copy.deepcopy(DEFAULTS[k])
    for k in data.get("done", []):
        S[k] = True
    S.stage = "plan" if S.plan else "careers" if S.careers else "chat" if S.messages else "welcome"


def report_markdown() -> str:
    p, c, plan = S.profile or {}, S.career or {}, S.plan or {}
    lines = [
        f"# 🪐 Pluto career plan: {c.get('title', '')}",
        f"_For {p.get('name', 'you')} · {p.get('stage', '')} · generated {date.today()}_",
        "",
        f"**Readiness:** {num(plan.get('readiness'))}%. {plan.get('readiness_note', '')}",
        f"**Time:** {S.hours} hours/week for {S.weeks} weeks",
        f"**You already have:** {plan.get('existing_strengths', '')}  ",
        f"**Main gap:** {plan.get('identified_gap', '')}",
        "",
        "## About you",
        p.get("summary", ""),
        "",
        "## This week",
    ]
    lines += [f"- [ ] {t}" for t in plan.get("next_7_days", [])]
    lines += ["", "## Skills & gaps", "| Skill | You | Needed | Priority |", "|---|---|---|---|"]
    for s in plan.get("skills", []):
        lines.append(f"| {s.get('name')} | {num(s.get('current'))} | {num(s.get('required'))} | {s.get('priority', '')} |")
    lines += ["", "## Roadmap"]
    for ph in plan.get("roadmap", []):
        lines += [f"### {ph.get('phase')}: {ph.get('title')}", ph.get("goal", "")]
        if ph.get("milestone"):
            lines.append(f"🏁 Milestone: {ph.get('milestone')}")
        lines += [f"- [ ] {t}" for t in ph.get("tasks", [])]
        res = ", ".join(r.get("name", "") for r in ph.get("resources", []) if isinstance(r, dict))
        if res:
            lines.append(f"_Resources:_ {res}")
        lines.append("")
    ip = plan.get("interview_prep") or {}
    if ip:
        lines += ["## Interview prep", "Topics: " + ", ".join(ip.get("topics", [])), ""]
        lines += [f"- **{x.get('q')}**: {x.get('tip')}" for x in ip.get("questions", []) if isinstance(x, dict)]
        lines.append("")
    lines.append("## Projects")
    for pr in plan.get("projects", []):
        lines += [f"### {pr.get('title')} ({pr.get('difficulty', '')})", pr.get("description", "")]
        lines += [f"{i + 1}. {s}" for i, s in enumerate(pr.get("steps", []))]
        lines.append("")
    lines.append("_Pluto's guidance is AI-generated. Confirm dates, fees and cutoffs on official websites._")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Resume reading
# ---------------------------------------------------------------------------
def read_resume(file) -> str:
    data = file.getvalue()
    if file.name.lower().endswith(".pdf"):
        try:
            from pypdf import PdfReader
        except ImportError:
            st.error("PDF support needs pypdf. Run: pip install pypdf")
            return ""
        reader = PdfReader(io.BytesIO(data))
        text = "\n".join((page.extract_text() or "") for page in reader.pages)
    else:
        text = data.decode("utf-8", errors="ignore")
    return text.strip()


# ---------------------------------------------------------------------------
# AI steps
# ---------------------------------------------------------------------------
def transcript() -> str:
    return "\n".join(f"{'Pluto' if m['role'] == 'assistant' else 'User'}: {clean(m['content'])}" for m in S.messages)


def run_analysis():
    ok = False
    with st.status("Pluto is analysing you…", expanded=True) as status:
        try:
            status.write("📖 Reading everything you told me…")
            status.write("🔭 Matching you with technology careers…")
            data = ai().ask_json(sys_prompt(), profile_and_careers_prompt(S.mode, transcript(), S.resume_text))
            careers = [c for c in data.get("careers", []) if isinstance(c, dict) and c.get("title")]
            if not isinstance(data.get("profile"), dict) or not careers:
                raise ValueError("json: missing profile or careers")
            S.profile, S.careers = data["profile"], careers[:3]
            status.update(label="Found your best-fit careers!", state="complete")
            ok = True
        except Exception as e:  # noqa: BLE001
            status.update(label="Pluto hit a snag", state="error")
            st.error(friendly_error(e))
    if ok:
        go("careers")


def run_plan(career: dict):
    ok = False
    with st.status(f"Building your {career.get('title')} plan…", expanded=True) as status:
        try:
            status.write("🧭 Assessing your skills and finding the gaps…")
            gaps = ai().ask_json(sys_prompt(), gaps_prompt(S.profile, career, S.mode))
            status.write(f"🗺️ Drawing a {S.weeks}-week roadmap for {S.hours} hours a week…")
            road = ai().ask_json(
                sys_prompt(),
                roadmap_prompt(S.profile, career, gaps.get("skills", []), S.mode, S.hours, S.weeks),
            )
            if not gaps.get("skills") or not road.get("roadmap"):
                raise ValueError("json: plan came back incomplete")
            for k in task_keys():
                del S[k]
            clear_quiz()
            S.career, S.plan, S.ask, S.demo = career, {**gaps, **road}, [], False
            status.update(label="Your plan is ready!", state="complete")
            ok = True
        except Exception as e:  # noqa: BLE001
            status.update(label="Pluto hit a snag", state="error")
            st.error(friendly_error(e))
    if ok:
        go("plan")


def run_adapt(progress: str, readiness_now: int):
    ok = False
    with st.status("Pluto is adapting your roadmap to your progress…", expanded=True) as status:
        try:
            status.write("📈 Looking at what you've finished and your latest skill levels…")
            road = ai().ask_json(
                sys_prompt(),
                roadmap_prompt(S.profile, S.career, S.plan.get("skills", []), S.mode, S.hours, S.weeks, progress),
            )
            if not road.get("roadmap"):
                raise ValueError("json: roadmap came back empty")
            for k in [k for k in task_keys() if k.startswith(("task_r_", "task_p_"))]:
                del S[k]
            S.plan["roadmap"], S.plan["projects"] = road["roadmap"], road.get("projects", S.plan.get("projects", []))
            S.plan["readiness"] = readiness_now
            S.plan["adapted"] = int(S.plan.get("adapted", 0)) + 1
            status.update(label="Roadmap adapted!", state="complete")
            ok = True
        except Exception as e:  # noqa: BLE001
            status.update(label="Pluto hit a snag", state="error")
            st.error(friendly_error(e))
    if ok:
        st.rerun()


def start_demo():
    load_journey(json.dumps(DEMO).encode("utf-8"))
    S.demo = True
    st.rerun()


def start_chat(mode: str):
    S.mode, S.demo = mode, False
    S.messages = [{"role": "assistant", "content": greeting(mode, bool(S.resume_text), S.lang)}]
    S.ready = False
    go("chat")


def handle_chat_message(text: str):
    """User said something to Pluto during the interview (typed or spoken)."""
    S.messages.append({"role": "user", "content": text})
    history = [{"role": "system", "content": interview_system_prompt(S.mode, S.resume_text) + lang_rule(S.lang)}]
    history += [{"role": m["role"], "content": clean(m["content"])} for m in S.messages]
    try:
        with st.spinner("Pluto is thinking…"):
            reply = ai().chat(history)
    except Exception as e:  # noqa: BLE001
        S.messages.pop()
        st.error(friendly_error(e))
        return
    if "[READY]" in reply:
        S.ready = True
    S.messages.append({"role": "assistant", "content": reply or "Got it! Tell me a bit more?"})
    st.rerun()


def handle_counsel_message(text: str, plan: dict):
    """User asked Pluto a follow-up about their plan (typed or spoken)."""
    history = [{"role": "system", "content": ask_system_prompt(S.profile or {}, S.career or {}, plan) + lang_rule(S.lang)}]
    history += S.ask + [{"role": "user", "content": text}]
    try:
        with st.spinner("Pluto is thinking…"):
            reply = ai().chat(history)
    except Exception as e:  # noqa: BLE001
        st.error(friendly_error(e))
        return
    S.ask += [{"role": "user", "content": text}, {"role": "assistant", "content": reply}]
    st.rerun()


def voice_controls(slot: str):
    """The user decides: talk with your voice, and/or hear Pluto's replies. Both off by default."""
    c1, c2 = st.columns(2)
    S.voice_in = c1.toggle("🎙️ Talk with my voice", value=S.voice_in, key=f"tg_in_{slot}",
                           help="Answer by speaking instead of typing (Chrome or Edge). Your browser will ask for mic permission.")
    S.voice_out = c2.toggle("🔊 Pluto reads replies aloud", value=S.voice_out, key=f"tg_out_{slot}",
                            help="Pluto speaks each new reply out loud.")
    return S.voice_in, S.voice_out


def voice_panel(text: str, speak_id, slot: str, hint: str = "", mic: bool = True, autospeak: bool = True):
    """Render the talking Pluto counsellor. Returns new spoken text from the user, if any."""
    value = _voice(text=clean(text), speak_id=str(speak_id), autospeak=autospeak, mic=mic, slot=slot,
                   lang=LANGUAGES.get(S.lang, "en-IN"), hint=hint, key=f"voice_{slot}", default=None)
    if isinstance(value, dict) and value.get("text") and value.get("id") != S.last_voice:
        S.last_voice = value.get("id")
        return str(value["text"]).strip()
    return None


# ---------------------------------------------------------------------------
# Top bar + sidebar
# ---------------------------------------------------------------------------
def top_nav():
    active = {"welcome": "home", "chat": "talk", "careers": "plan", "plan": "plan", "account": "account"}.get(S.stage, "home")
    if S.demo and S.stage != "welcome":
        active = "demo"
    value = _nav(active=active, has_plan=bool(S.plan or S.careers), connected=bool(S.connected),
                 user_name=(S.user or {}).get("name", ""), key="topnav", default=None)
    if isinstance(value, dict) and value.get("id") != S.last_nav:
        S.last_nav = value.get("id")
        target = value.get("nav")
        if target == "home":
            go("welcome")
        elif target == "account":
            go("account")
        elif target == "plan" and (S.plan or S.careers):
            go("plan" if S.plan else "careers")
        elif target == "demo":
            start_demo()
        elif target == "talk":
            if S.messages and not S.demo:
                S.voice_in = True
                go("chat")
            else:
                S.stage = "welcome"
                S["want_talk"] = True
                st.rerun()


def sidebar():
    with st.sidebar:
        if LOGO.exists():
            st.image(str(LOGO), width=170)
        st.caption("Your AI career companion")

        if S.connected:
            html_block(f'<span class="p-chip ok">● Connected</span> <span class="p-muted">{esc(S.cfg.get("model"))}</span>')
        else:
            html_block('<span class="p-chip bad">● Not connected</span>')

        with st.expander("🔑 Connect your AI", expanded=not S.connected):
            st.caption("Pluto runs on **your own API key**. It stays in this browser session only and is never saved.")
            provider = st.selectbox("Provider", list(PROVIDERS), key="provider")
            preset = PROVIDERS[provider]
            if preset["key_url"]:
                st.markdown(f"[Get a free key here ↗]({preset['key_url']})")
            if provider.startswith("FreeLLMAPI"):
                st.caption("Only works when Pluto runs on the same computer as FreeLLMAPI.")

            api_key = st.text_input("API key", type="password", key=f"key_{provider}")
            base_url = st.text_input("Base URL", value=preset["base_url"], key=f"base_{provider}")

            if S.models and S.models_for == provider:
                matches = [m for m in S.models if preset["model"] and preset["model"] in m]
                default = matches[0] if matches else S.models[0]
                model = st.selectbox("Model", S.models, index=S.models.index(default), key=f"msel_{provider}")
            else:
                model = st.text_input("Model", value=preset["model"], key=f"model_{provider}")

            c1, c2 = st.columns(2)
            connect = c1.button("Connect", type="primary", key="btn_connect")
            load = c2.button("Load models", key="btn_models")

            if connect or load:
                if not api_key.strip() or not base_url.strip():
                    st.warning("Add your API key and base URL first.")
                else:
                    changed = False
                    try:
                        client = PlutoAI(api_key.strip(), base_url.strip(), model.strip())
                        if load:
                            S.models, S.models_for = client.list_models(), provider
                        else:
                            if not model.strip():
                                raise ValueError("404 model not found")
                            with st.spinner("Saying hi to the model…"):
                                client.test()
                            S.cfg = {"key": api_key.strip(), "base_url": base_url.strip(), "model": model.strip()}
                            S.connected = True
                        changed = True
                    except Exception as e:  # noqa: BLE001
                        if connect:
                            S.connected = False
                        st.error(friendly_error(e))
                    if changed:
                        st.rerun()

        with st.expander("💾 Save / continue later"):
            if S.profile:
                st.download_button("Download my journey", journey_json(), file_name="pluto-journey.json", mime="application/json")
            else:
                st.caption("Once Pluto knows you, you can download your journey here.")
            up = st.file_uploader("Continue a saved journey", type=["json"], key="journey_upload")
            if up is not None and S.loaded_id != f"{up.name}-{up.size}":
                loaded = False
                try:
                    load_journey(up.getvalue())
                    S.loaded_id = f"{up.name}-{up.size}"
                    loaded = True
                except Exception as e:  # noqa: BLE001
                    st.error(f"Couldn't load that file: {e}")
                if loaded:
                    st.rerun()

        if S.messages or S.plan:
            if st.button("🔄 Start a new journey", key="btn_restart"):
                reset_journey()
                st.rerun()

        st.caption("Pluto gives AI guidance. Always confirm dates, fees and cutoffs on official websites.")


# ---------------------------------------------------------------------------
# Page 1: home
# ---------------------------------------------------------------------------
MODES = [
    ("school", "🎒", "School student", "Class 8–12. Pick a stream, entrance exams, colleges, or a no-college path.",
     ["Colleges: safe / match / reach", "Entrance exams", "No-college routes"], "rgba(125,211,252,.14)"),
    ("college", "🎓", "College student", "Degree students. Skills, internships, portfolio projects and your first job.",
     ["Skill-gap analysis", "Week-by-week roadmap", "Internship finder"], "rgba(185,167,255,.16)"),
    ("job", "💼", "Job seeker", "Graduates and professionals. Resume check, career switch, upskilling and job search.",
     ["Resume analysis", "Job finder with filters", "Interview prep"], "rgba(251,191,36,.13)"),
]


def connect_card():
    html_block(
        """
        <div class="p-banner info"><b>🔑 Step 1: connect your AI (1 minute, free).</b>
        Open the sidebar with the <b>›</b> arrow at the top left → <b>Connect your AI</b>.
        A free Google Gemini key from <a href="https://aistudio.google.com/apikey" target="_blank" rel="noopener">aistudio.google.com</a> works great.
        Want to look first? Open a <b>sample plan</b>, no key needed.</div>
        """
    )


def page_welcome():
    brand = f'<img class="p-brand" src="{data_uri(str(LOGO_HERO))}" alt="Pluto">' if LOGO_HERO.exists() else ""
    html_block(
        f"""
        <div class="p-hero2">
          <div>
            {brand}
            <span class="p-eyebrow">🐾 AI career companion · free · made in India</span>
            <div class="p-h1">From career confusion<br>to a <span class="p-grad">clear path</span>.</div>
            <p class="p-lead">Talk to Pluto like a friend, with your voice or by typing. Tell it your marks, interests and dreams,
            or just drop your resume. Pluto learns who you are, finds tech careers that fit you, shows your skill gaps,
            and builds a week-by-week roadmap with projects, colleges, jobs and interview prep.</p>
            <div class="p-stats">
              <div class="p-stat"><b>~5 min</b><span>to your plan</span></div>
              <div class="p-stat"><b>10-in-1</b><span>career tools</span></div>
              <div class="p-stat"><b>🎙️ Voice</b><span>talk, don't type</span></div>
              <div class="p-stat"><b>₹0</b><span>free to use</span></div>
            </div>
          </div>
          <div>{DOG_SCENE}</div>
        </div>
        """
    )

    if S.get("want_talk"):
        S["want_talk"] = False
        st.info("🎙️ Pick who you are below and Pluto will start talking with you.")

    if S.plan or S.careers:
        with st.container(border=True):
            c1, c2 = st.columns([3, 1])
            p = S.profile or {}
            c1.markdown(f"**Welcome back{', ' + esc(p.get('name')) if p.get('name') else ''}!** Your journey is saved in this session.")
            if c2.button("Continue my plan →", type="primary", key="btn_continue"):
                go("plan" if S.plan else "careers")

    if not S.connected:
        connect_card()

    html_block('<div class="p-section">Who are you today?</div><p class="p-sub">Pick your profile. Pluto adapts its questions and advice to you.</p>')
    lc, _ = st.columns([1, 2])
    langs = list(LANGUAGES)
    S.lang = lc.selectbox("🌐 Pluto's language", langs, index=langs.index(S.lang) if S.lang in langs else 0, key="sel_lang",
                          help="Pluto chats, writes your plan and speaks in this language.")
    cols = st.columns(3, gap="medium")
    for col, (mode, emoji, title, desc, gets, tint) in zip(cols, MODES):
        with col:
            with st.container(border=True):
                html_block(
                    f'<div class="p-mode-tile" style="background:{tint}">{emoji}</div>'
                    f'<div class="p-mode-title">{title}</div><div class="p-mode-desc">{desc}</div>'
                    f'<div class="p-mode-gets">{chips(gets, "lav")}</div>'
                )
                if st.button("🎙️ Talk to Pluto →", key=f"mode_{mode}", type="primary", disabled=not S.connected):
                    start_chat(mode)

    c1, c2 = st.columns([1.3, 1], gap="medium")
    with c1:
        with st.container(border=True):
            st.markdown("**📄 Have a resume?** Upload it first and Pluto skips the questions it already knows.")
            file = st.file_uploader("Resume (PDF or TXT)", type=["pdf", "txt", "md"], label_visibility="collapsed")
            if file is not None and file.name != S.resume_name:
                text = read_resume(file)
                if text:
                    S.resume_text, S.resume_name = text, file.name
                else:
                    st.warning("Couldn't read any text from that file. Is it a scanned image? Try a text-based PDF.")
            if S.resume_text:
                html_block(f'<span class="p-chip ok">✓ Pluto read {esc(S.resume_name)} ({len(S.resume_text.split())} words)</span>')
    with c2:
        with st.container(border=True):
            st.markdown("**✨ See what Pluto makes.** Open a complete sample plan for Arjun, a 2nd-year B.Tech CSE student into AI.")
            if st.button("See a sample plan →", key="btn_demo"):
                start_demo()

    html_block(
        """
        <div class="p-section">How Pluto works</div><p class="p-sub">From "I don't know" to "I know exactly what to do this week".</p>
        <div class="p-how">
          <div class="p-how-step"><em>1</em><b>🎙️ Talk</b><span>Pluto interviews you by voice or chat, or reads your resume.</span></div>
          <div class="p-how-step"><em>2</em><b>🔭 Discover</b><span>3 tech careers matched to you, with a match score and why.</span></div>
          <div class="p-how-step"><em>3</em><b>🗺️ Plan</b><span>Skill gaps, a week-by-week roadmap, projects, colleges and jobs.</span></div>
          <div class="p-how-step"><em>4</em><b>📈 Grow</b><span>Tick tasks, take skill checks, and Pluto adapts your plan.</span></div>
        </div>
        <div class="p-section">Everything in one place</div><p class="p-sub">Eight career tools, all personalised to you.</p>
        <div class="p-tiles">
          <div class="p-tile"><i>🔭</i><b>Career discovery</b><span>Tech careers that fit your interests, marks and skills.</span></div>
          <div class="p-tile"><i>🧪</i><b>Skill check</b><span>A quick AI quiz measures what you actually know.</span></div>
          <div class="p-tile"><i>🧭</i><b>Gap analysis</b><span>Where you are vs. what the role needs, by priority.</span></div>
          <div class="p-tile"><i>🗺️</i><b>Roadmap</b><span>Week-by-week plan sized to your hours and deadline.</span></div>
          <div class="p-tile"><i>🛠️</i><b>Projects</b><span>Beginner → advanced projects for your portfolio.</span></div>
          <div class="p-tile"><i>🎓</i><b>Colleges & exams</b><span>Safe, match and reach options based on your marks.</span></div>
          <div class="p-tile"><i>🔎</i><b>Job finder</b><span>One-click filtered searches on LinkedIn, Naukri, Indeed and more.</span></div>
          <div class="p-tile"><i>🎤</i><b>Interview prep</b><span>Practice questions, tips and voice mock interviews.</span></div>
        </div>
        <div class="p-section">Meet the creator</div><p class="p-sub">The human behind Pluto (and its name).</p>
        <div class="p-creator">
          <div class="p-avatar">S</div>
          <div>
            <div class="p-label" style="margin:0">Creator of Pluto</div>
            <h3>Sashank Viswanatham</h3>
            <p style="margin:0 0 .6rem;color:#dde4ff">A student builder who loves AI, electronics, PCs and anything with an engine.
            I made Pluto because choosing a career shouldn't feel like guessing. Every student deserves a friendly guide that
            actually knows them, and tells them exactly what to do next.</p>
            <div class="p-link-row"><a href="https://github.com/sashank-sas" target="_blank" rel="noopener">🐙 GitHub · sashank-sas ↗</a></div>
          </div>
        </div>
        """
    )


# ---------------------------------------------------------------------------
# Page 2: talk to Pluto (interview)
# ---------------------------------------------------------------------------
def page_chat():
    html_block(steps_bar(0))
    answers = sum(1 for m in S.messages if m["role"] == "user")
    _, mid, _ = st.columns([1, 6, 1])
    with mid:
        badges = chips([MODE_INFO[S.mode]["label"]], "lav") + (chips([f"📄 {S.resume_name}"], "ok") if S.resume_name else "")
        html_block(f'<h2 style="margin:0 0 .35rem">Pluto is getting to know you</h2><div style="margin-bottom:.6rem">{badges}</div>')
        target = 8 if not S.resume_text else 4
        st.progress(min(answers / target, 1.0), text=f"{answers} answers so far" + (" · ready to build your plan ✨" if S.ready else ""))

        vin, vout = voice_controls("chat")
        last_reply = next((m["content"] for m in reversed(S.messages) if m["role"] == "assistant"), "")
        spoken = None
        if vin or vout:
            spoken = voice_panel(last_reply, len(S.messages), "chat",
                                 "Press the mic, answer out loud, then pause. Works best in Chrome or Edge.", mic=vin, autospeak=vout)

        for m in S.messages:
            with st.chat_message(m["role"], avatar=PLUTO_AVATAR if m["role"] == "assistant" else "🧑‍🚀"):
                st.markdown(md_safe(m["content"]))

        can_build = S.ready or answers >= 3 or (S.resume_text and answers >= 1)
        c1, c2 = st.columns([2, 1])
        if c1.button(
            "✨ Build my plan" if can_build else f"✨ Build my plan (answer {max(0, 3 - answers)} more)",
            type="primary", disabled=not can_build, key="btn_build",
        ):
            run_analysis()
        if c2.button("↩ Change profile", key="btn_back_welcome"):
            go("welcome")

    typed = st.chat_input(
        "Type your answer to Pluto…" if S.connected else "Connect your AI in the sidebar to chat",
        disabled=not S.connected,
    )
    text = spoken or typed
    if text:
        if not S.connected:
            st.warning("Connect your AI in the sidebar first.")
        else:
            handle_chat_message(text)


# ---------------------------------------------------------------------------
# Page 3: discover careers
# ---------------------------------------------------------------------------
def profile_card(p: dict):
    with st.container(border=True):
        skills = [s for s in p.get("current_skills", []) if isinstance(s, dict)]
        rows = "".join(
            f'<div class="p-bar-row" style="margin:.5rem 0"><div class="p-bar-top"><span>{esc(s.get("name"))}</span>'
            f'<span class="p-muted">{num(s.get("level"))}</span></div><div class="p-track" style="height:8px">'
            f'<div class="p-fill" style="width:{num(s.get("level"))}%"></div></div></div>'
            for s in skills
        )
        html_block(
            f"""
            <div class="p-label">🪐 Your career twin</div>
            <div class="p-career-title" style="margin-top:.1rem">{esc(p.get('name', 'Explorer'))}</div>
            <div class="p-muted">{esc(p.get('stage', ''))} · 📍 {esc(p.get('location', ''))}</div>
            <p style="margin:.8rem 0">{esc(p.get('summary', ''))}</p>
            <div class="p-label">Strengths</div><div>{chips(p.get('strengths'))}</div>
            <div class="p-label">Interests</div><div>{chips(p.get('interests'), 'lav')}</div>
            {('<div class="p-label">Current skills</div>' + rows) if rows else ''}
            {('<div class="p-label">Keep in mind</div><div>' + chips(p.get('constraints'), 'sun') + '</div>') if p.get('constraints') else ''}
            """
        )


def page_careers():
    html_block(steps_bar(1))
    p = S.profile or {}
    html_block(
        f'<h2 style="margin:0">{esc(p.get("name", "Explorer"))}, here\'s where you could go 🔭</h2>'
        f'<p class="p-sub">Pluto matched you with these technology careers. Pick one and Pluto builds your full plan.</p>'
    )
    left, right = st.columns([1, 2], gap="large")
    with left:
        profile_card(p)
        if not S.demo and st.button("💬 Tell Pluto more", key="btn_more"):
            go("chat")

    with right:
        with st.container(border=True):
            st.markdown("**⏱ Your time.** Pluto sizes the roadmap to fit it.")
            t1, t2 = st.columns(2)
            S.hours = t1.slider("Hours per week", 2, 40, int(S.hours), key="sl_hours")
            S.weeks = t2.slider("Target timeline (weeks)", 4, 52, int(S.weeks), key="sl_weeks")
        for i, c in enumerate(S.careers):
            fit = num(c.get("fit"))
            with st.container(border=True):
                html_block(
                    f"""
                    <div class="p-career-head">
                      <div><div class="p-emoji">{esc(c.get('emoji', '✨'))}</div>
                        <div class="p-career-title">{esc(c.get('title'))}</div>
                        <div class="p-muted">{esc(c.get('day_in_life', ''))}</div></div>
                      <div style="text-align:center">{ring(fit, 80, score_color(fit))}<div class="p-muted" style="margin-top:.35rem">match</div></div>
                    </div>
                    <p style="margin:.8rem 0 .3rem">{esc(c.get('why', ''))}</p>
                    <div class="p-label">Recommended skills</div><div>{chips(c.get('key_skills'))}</div>
                    <div class="p-label">Try this first</div><div style="color:#dde4ff">👉 {esc(c.get('first_step', ''))}</div>
                    <div style="margin-top:.7rem">{chips(['📈 ' + str(c.get('outlook', ''))], 'lav')}{chips(['💰 ' + str(c.get('salary', '')), '🎓 ' + str(c.get('path', ''))], 'sun')}</div>
                    """
                )
                if st.button(f"Build my {c.get('title')} plan →", key=f"choose_{i}", type="primary"):
                    run_plan(c)

        with st.container(border=True):
            st.markdown("**Have a specific dream career?** e.g. aerospace engineer, game designer, cybersecurity analyst")
            c1, c2 = st.columns([3, 1])
            custom = c1.text_input("Your dream career", label_visibility="collapsed", placeholder="Type any career…")
            if c2.button("Plan it →", key="btn_custom") and custom.strip():
                run_plan({"title": custom.strip(), "emoji": "🚀", "fit": None})
        if not S.demo and st.button("🔄 Show me different careers", key="btn_regen"):
            run_analysis()


# ---------------------------------------------------------------------------
# Page 4: the plan
# ---------------------------------------------------------------------------
def progress_items(plan: dict) -> list:
    """Every trackable task, as (key, group, label)."""
    items = [(f"task_w_{i}", "This week", t) for i, t in enumerate(plan.get("next_7_days", []))]
    for pi, ph in enumerate(plan.get("roadmap", [])):
        group = f"{ph.get('phase', '')}: {ph.get('title', '')}"
        items += [(f"task_r_{pi}_{ti}", group, t) for ti, t in enumerate(ph.get("tasks", []))]
    items += [(f"task_p_{i}", "Projects", f"Build: {pr.get('title')}") for i, pr in enumerate(plan.get("projects", []))]
    return items


def readiness_now(plan: dict) -> tuple:
    items = progress_items(plan)
    done = sum(1 for k, _, _ in items if S.get(k))
    pct = done / max(len(items), 1)
    base = num(plan.get("readiness"))
    return base, round(base + (100 - base) * pct), done, len(items), pct


def resource_link(r, career: str) -> str:
    name = r.get("name", "") if isinstance(r, dict) else str(r)
    kind = (r.get("type", "") if isinstance(r, dict) else "").lower()
    if kind == "video":
        url, icon = f"https://www.youtube.com/results?search_query={q(name)}", "▶"
    else:
        url, icon = f"https://www.google.com/search?q={q(name + ' ' + career + ' free')}", {"course": "🎓", "docs": "📘", "book": "📚", "practice": "🧩"}.get(kind, "🔎")
    return f'<a class="p-res" href="{url}" target="_blank" rel="noopener"><span class="p-chip">{icon} {esc(name)}</span></a>'


RES_GROUPS = [
    ("video", "▶ Watch", "Videos & playlists"),
    ("course", "🎓 Learn", "Free courses"),
    ("docs", "📘 Read", "Docs & guides"),
    ("book", "📘 Read", "Docs & guides"),
    ("practice", "🧩 Practice", "Hands-on practice"),
]


def resources_block(resources: list, career: str) -> str:
    groups = {}
    for r in resources or []:
        name = r.get("name", "") if isinstance(r, dict) else str(r)
        kind = (r.get("type", "") if isinstance(r, dict) else "").lower()
        label = next((g[1] for g in RES_GROUPS if g[0] == kind), "🔎 Explore")
        if kind == "video":
            url = f"https://www.youtube.com/results?search_query={q(name)}"
            where = "YouTube"
        else:
            url = f"https://www.google.com/search?q={q(name + ' ' + career + ' free')}"
            where = "Google"
        groups.setdefault(label, []).append((name, url, where))
    if not groups:
        return ""
    order = ["▶ Watch", "🎓 Learn", "📘 Read", "🧩 Practice", "🔎 Explore"]
    cols = []
    for label in [o for o in order if o in groups]:
        items = "".join(
            f'<a class="p-rcard" href="{u}" target="_blank" rel="noopener"><span>{esc(n)}</span><small>Open on {w} ↗</small></a>'
            for n, u, w in groups[label]
        )
        cols.append(f'<div class="p-rcol"><div class="p-rhead">{label}</div>{items}</div>')
    return f'<div class="p-label">📚 Resources for this phase</div><div class="p-rgrid">{"".join(cols)}</div>'


def tab_roadmap(plan: dict, career: str):
    st.caption(f"Your {S.weeks}-week plan at {S.hours} hours a week. Tick tasks as you go. Resources open live YouTube or Google searches, so they're always real.")
    for pi, ph in enumerate(plan.get("roadmap", [])):
        tasks = ph.get("tasks", [])
        done = sum(1 for ti in range(len(tasks)) if S.get(f"task_r_{pi}_{ti}"))
        pct = round(done / max(len(tasks), 1) * 100)
        phase = str(ph.get("phase", f"Phase {pi + 1}"))
        with st.container(border=True):
            html_block(
                f'<div class="p-phase-head"><div class="p-week"><small>Phase {pi + 1}</small>{esc(phase)}</div>'
                f'<div style="flex:1"><div class="p-phase-title">{esc(ph.get("title"))}</div>'
                f'<div class="p-muted">{esc(ph.get("goal", ""))}</div>'
                f'<div class="p-mini"><div style="width:{pct}%"></div></div>'
                f'<div class="p-muted" style="font-size:.8rem;margin-top:.3rem">{done}/{len(tasks)} tasks done{" · ✅ milestone reached!" if tasks and done == len(tasks) else ""}</div></div></div>'
            )
            if ph.get("milestone"):
                html_block(f'<div style="margin:.5rem 0 .2rem">{chips(["🏁 Milestone: " + str(ph.get("milestone"))], "ok")}</div>')
            left, right = st.columns([1, 1.25], gap="large")
            with left:
                html_block('<div class="p-label">✅ Tasks (+10 XP each)</div>')
                for ti, t in enumerate(tasks):
                    st.checkbox(str(t), key=f"task_r_{pi}_{ti}", on_change=mark_activity)
            with right:
                block = resources_block(ph.get("resources", []), career)
                if block:
                    html_block(block)


def tab_skills(plan: dict):
    skills = [s for s in plan.get("skills", []) if isinstance(s, dict)]
    skills.sort(key=lambda s: num(s.get("required")) - num(s.get("current")), reverse=True)
    left, right = st.columns([2, 1], gap="large")
    colors = {"high": "#fb7185", "medium": "#fbbf24", "low": "#34d399"}
    with left:
        rows = []
        for s in skills:
            cur, req = num(s.get("current")), num(s.get("required"))
            pr = str(s.get("priority", "medium")).lower()
            color = colors.get(pr, "#7dd3fc")
            status = "✓ on target" if cur >= req else f"gap {req - cur}"
            rows.append(
                f'<div class="p-bar-row"><div class="p-bar-top"><b>{esc(s.get("name"))}</b>'
                f'<span><span class="p-chip" style="border-color:{color};color:{color};background:transparent">{esc(pr)}</span>'
                f'<span class="p-muted">you {cur} · need {req} · {status}</span></span></div>'
                f'<div class="p-track"><div class="p-fill" style="width:{cur}%"></div><div class="p-need" style="left:calc({req}% - 1px)"></div></div>'
                f'<div class="p-why">{esc(s.get("why", ""))}</div></div>'
            )
        html_block('<div class="p-muted">Bar = you now · white line = what the career needs</div>' + "".join(rows))
    with right:
        biggest = skills[:3]
        cards = "".join(
            f'<div style="margin:.55rem 0"><b style="color:#fff">{i + 1}. {esc(s.get("name"))}</b>'
            f'<div class="p-muted">{num(s.get("current"))} → {num(s.get("required"))}</div></div>'
            for i, s in enumerate(biggest)
        )
        html_block(
            f'<div class="p-dcard"><h4>Focus on these first</h4>{cards}'
            f'<h4 style="margin-top:1rem">Tip</h4><div class="p-muted">Take the <b>🧪 Skill check</b> tab to measure these properly. '
            f"Pluto updates the bars from your score.</div></div>"
        )


def match_skill(name: str, skills: list):
    n = str(name).strip().lower()
    for s in skills:
        if str(s.get("name", "")).strip().lower() == n:
            return s
    for s in skills:
        sn = str(s.get("name", "")).strip().lower()
        if sn and (sn in n or n in sn):
            return s
    return None


def tab_quiz(plan: dict):
    st.markdown("#### 🧪 Skill check")
    st.caption("Pluto writes a short quiz for your career. Your answers update your skill levels, gaps and readiness, so the plan is based on what you actually know.")
    if not S.quiz:
        if st.button("Generate my skill check", type="primary", key="btn_quiz"):
            try:
                with st.spinner("Pluto is writing your questions…"):
                    data = ai().ask_json(sys_prompt(), quiz_prompt(S.career or {}, plan.get("skills", [])))
                qs = [
                    x for x in data.get("questions", [])
                    if isinstance(x, dict) and len(x.get("options", [])) >= 2
                    and isinstance(x.get("answer"), int) and 0 <= x["answer"] < len(x["options"])
                ]
                if not qs:
                    raise ValueError("json: no usable questions")
            except Exception as e:  # noqa: BLE001
                st.error(friendly_error(e))
                return
            S.quiz, S.quiz_result = qs, None
            st.rerun()
        return

    result = S.quiz_result
    for i, item in enumerate(S.quiz):
        with st.container(border=True):
            st.markdown(f"**Q{i + 1}. {md_safe(str(item.get('question')))}**")
            st.caption(f"Skill: {item.get('skill', '')}")
            options = [str(o) for o in item["options"]]
            st.radio("Your answer", options, index=None, key=f"quiz_q{i}", label_visibility="collapsed", disabled=result is not None)
            if result is not None:
                right = options[item["answer"]]
                if S.get(f"quiz_q{i}") == right:
                    st.success(f"Correct! {item.get('explain', '')}")
                else:
                    st.error(f"Answer: {right}. {item.get('explain', '')}")

    if result is None:
        if st.button("Check my answers", type="primary", key="btn_check"):
            answers = [S.get(f"quiz_q{i}") for i in range(len(S.quiz))]
            if any(x is None for x in answers):
                st.warning("Answer every question first. Guessing is fine!")
                return
            per_skill = {}
            for i, item in enumerate(S.quiz):
                ok = answers[i] == [str(o) for o in item["options"]][item["answer"]]
                key = str(item.get("skill", "General"))
                got, tot = per_skill.get(key, (0, 0))
                per_skill[key] = (got + int(ok), tot + 1)
            skills = [s for s in plan.get("skills", []) if isinstance(s, dict)]
            changes = []
            for name, (got, tot) in per_skill.items():
                s = match_skill(name, skills)
                if s is None:
                    continue
                old = num(s.get("current"))
                new = round(0.4 * old + 0.6 * (got / tot * 100))
                s["current"] = new
                changes.append((s.get("name"), old, new))
            fits = [min(num(s.get("current")) / max(num(s.get("required")), 1), 1) for s in skills]
            old_ready = num(plan.get("readiness"))
            if fits:
                plan["readiness"] = round(0.5 * old_ready + 0.5 * (sum(fits) / len(fits) * 100))
            plan["assessed"] = True
            mark_activity()
            score = sum(g for g, _ in per_skill.values())
            S.quiz_result = {"score": score, "total": len(S.quiz), "changes": changes, "ready": (old_ready, num(plan.get("readiness")))}
            st.rerun()
    else:
        r = result
        rows = "".join(f'<div style="margin:.25rem 0">{esc(n)}: <span class="p-muted">{o}</span> → <b>{nw}</b></div>' for n, o, nw in r["changes"])
        html_block(
            f'<div class="p-banner info"><b>You scored {r["score"]}/{r["total"]}.</b> Pluto updated your skill levels and readiness '
            f'({r["ready"][0]}% → <b>{r["ready"][1]}%</b>). See <b>Skills & gaps</b>, then press <b>Adapt my roadmap</b> in Progress.'
            f'<div style="margin-top:.5rem">{rows}</div></div>'
        )
        if st.button("🔁 New skill check", key="btn_requiz"):
            clear_quiz()
            st.rerun()


def tab_projects(plan: dict):
    cols = st.columns(2, gap="medium")
    diff_kind = {"beginner": "ok", "intermediate": "sun", "advanced": "bad"}
    for i, pr in enumerate(plan.get("projects", [])):
        with cols[i % 2]:
            with st.container(border=True):
                d = str(pr.get("difficulty", ""))
                steps = "".join(f"<li>{esc(s)}</li>" for s in pr.get("steps", []))
                yt = f"https://www.youtube.com/results?search_query={q(str(pr.get('title', '')) + ' project tutorial')}"
                gh = f"https://github.com/search?q={q(str(pr.get('title', '')))}&type=repositories"
                html_block(
                    f"""
                    <div>{chips([d], diff_kind.get(d.lower(), ''))}</div>
                    <div class="p-career-title" style="margin-top:.35rem">{esc(pr.get('title'))}</div>
                    <p style="margin:.3rem 0 .5rem">{esc(pr.get('description', ''))}</p>
                    <div>{chips(pr.get('skills'), 'lav')}</div>
                    <div class="p-label">Build steps</div><ol style="margin:.2rem 0 .5rem 1.15rem;padding:0">{steps}</ol>
                    <div class="p-muted">💡 {esc(pr.get('portfolio_tip', ''))}</div>
                    <div class="p-link-row" style="margin-top:.6rem"><a href="{yt}" target="_blank" rel="noopener">▶ Tutorials</a><a href="{gh}" target="_blank" rel="noopener">🐙 Example repos</a></div>
                    """
                )
                st.checkbox("I built this ✅ (+40 XP)", key=f"task_p_{i}", on_change=mark_activity)


# ---- Job finder (AutoTempest-style) -----------------------------------------
EXPERIENCE = ["Internship", "Fresher (0–1 yrs)", "1–3 yrs", "3–5 yrs", "5+ yrs"]
WORK = ["Any", "Remote", "On-site", "Hybrid"]
POSTED = ["Any time", "Last 24 hours", "Last week", "Last month"]


def job_sites(role: str, location: str, exp: str, work: str, posted: str) -> list:
    role, location, exp, work, posted = (str(x) for x in (role, location, exp, work, posted))
    loc = location.strip()
    city = loc.split(",")[0].strip()
    li_exp = {"Internship": "1", "Fresher (0–1 yrs)": "2", "1–3 yrs": "2,3", "3–5 yrs": "3,4", "5+ yrs": "4"}.get(exp, "2")
    li_tpr = {"Any time": "", "Last 24 hours": "r86400", "Last week": "r604800", "Last month": "r2592000"}.get(posted, "")
    li_wt = {"Any": "", "Remote": "2", "On-site": "1", "Hybrid": "3"}.get(work, "")
    linkedin = f"https://www.linkedin.com/jobs/search/?keywords={q(role)}&location={q(loc or 'India')}&f_E={q(li_exp)}"
    linkedin += (f"&f_TPR={li_tpr}" if li_tpr else "") + (f"&f_WT={li_wt}" if li_wt else "")
    years = {"Internship": 0, "Fresher (0–1 yrs)": 0, "1–3 yrs": 2, "3–5 yrs": 4, "5+ yrs": 6}.get(exp, 0)
    slug = "-".join(role.lower().split())
    naukri = f"https://www.naukri.com/{q(slug)}-jobs" + (f"-in-{q('-'.join(city.lower().split()))}" if city else "") + f"?experience={years}"
    age = {"Any time": "", "Last 24 hours": "1", "Last week": "7", "Last month": "30"}.get(posted, "")
    indeed_q = role + (" remote" if work == "Remote" else "") + (" internship" if exp == "Internship" else "")
    indeed = f"https://in.indeed.com/jobs?q={q(indeed_q)}&l={q(city)}" + (f"&fromage={age}" if age else "")
    gq = f"{role} {'internship' if exp == 'Internship' else 'jobs'} {('remote' if work == 'Remote' else 'in ' + loc) if (loc or work == 'Remote') else ''}"
    gq += {"Any time": "", "Last 24 hours": " since yesterday", "Last week": " in the last week", "Last month": " in the last month"}.get(posted, "")
    google = f"https://www.google.com/search?q={q(gq.strip())}&ibp=htl;jobs"
    site = lambda domain, extra="": f"https://www.google.com/search?q={q(f'site:{domain} {role} {extra} {city}'.strip())}"  # noqa: E731
    sites = [
        ("LinkedIn", "Biggest network · exp, date & remote filters applied", linkedin),
        ("Naukri", "India's #1 job site · experience filter applied", naukri),
        ("Indeed", "Lots of listings · date filter applied", indeed),
        ("Google Jobs", "Pulls listings from across the web", google),
        ("Internshala", "Internships & fresher jobs in India", site("internshala.com", "internship" if exp == "Internship" else "job")),
        ("Wellfound", "Startup jobs (formerly AngelList)", site("wellfound.com", "")),
        ("Foundit", "Formerly Monster India", site("foundit.in", "")),
    ]
    if exp != "Internship":
        sites = [s for s in sites if s[0] != "Internshala"] + [s for s in sites if s[0] == "Internshala"]
    return sites


def job_finder(plan: dict, profile: dict):
    opp = plan.get("opportunities", {}) or {}
    jf = plan.get("job_filters", {}) or {}
    titles = [str(t) for t in opp.get("job_titles", []) if t] or [str((S.career or {}).get("title", "Software developer"))]
    st.markdown("#### 🔎 Job finder")
    st.caption("Like AutoTempest, but for jobs: set your filters once and Pluto builds the right search on every big job site.")
    with st.container(border=True):
        c1, c2 = st.columns(2)
        role = c1.selectbox("Role (Pluto's picks for you)", titles + ["✏️ Type my own…"], key="jf_role")
        if role.startswith("✏️"):
            role = c1.text_input("Your role", value=str((S.career or {}).get("title", "")), key="jf_custom") or titles[0]
        loc_default = str(jf.get("location") or profile.get("location") or "India")
        if loc_default.lower().startswith("not shared"):
            loc_default = "India"
        location = c2.text_input("City / location", value=loc_default, key="jf_loc")
        c3, c4, c5 = st.columns(3)
        exp_map = {"internship": 0, "fresher": 1, "1-3": 2, "3-5": 3, "5+": 4}
        default_exp = exp_map.get(str(jf.get("experience", "")).lower(), 0 if S.mode != "job" else 1)
        exp = c3.selectbox("Experience", EXPERIENCE, index=default_exp, key="jf_exp")
        work = c4.selectbox("Work type", WORK, index=1 if jf.get("remote_ok") and S.mode == "job" else 0, key="jf_work")
        posted = c5.selectbox("Posted", POSTED, index=2, key="jf_posted")
    cards = "".join(
        f'<a class="p-site" href="{url}" target="_blank" rel="noopener"><b>{name}</b><span>{desc}</span><em>Open results ↗</em></a>'
        for name, desc, url in job_sites(role, location, exp, work, posted)
    )
    html_block(f'<div class="p-sites">{cards}</div>')
    st.caption("Searches open on each site in a new tab, so listings are always live and real. Pluto never makes up jobs.")


def colleges_section(plan: dict):
    opp = plan.get("opportunities", {}) or {}
    adm = [a for a in plan.get("admissions", []) or [] if isinstance(a, dict)]
    if adm:
        st.markdown("#### 🎓 Where your marks can take you")
        rows = "".join(
            f'<div class="p-adm"><span class="p-fit {esc(str(a.get("fit", "match")).lower())}">{esc(a.get("fit", "match"))}</span>'
            f'<div style="flex:1"><b style="color:#fff">{esc(a.get("target"))}</b> <span class="p-chip sun">{esc(a.get("exam", ""))}</span>'
            f'<div class="p-muted">{esc(a.get("note", ""))}</div>'
            f'<div class="p-link-row"><a href="https://www.google.com/search?q={q(str(a.get("target")) + " reviews placements")}" target="_blank" rel="noopener">⭐ Reviews</a>'
            f'<a href="https://www.google.com/search?q={q(str(a.get("target")) + " admission " + str(a.get("exam", "")) + " official")}" target="_blank" rel="noopener">📝 How to apply</a></div></div></div>'
            for a in adm
        )
        with st.container(border=True):
            html_block('<div class="p-muted" style="margin-bottom:.3rem">Safe = very likely · Match = good chance · Reach = aim high</div>' + rows)
    if opp.get("exams"):
        st.markdown("#### 📝 Entrance exams")
        cols = st.columns(2)
        for i, e in enumerate([x for x in opp["exams"] if isinstance(x, dict)]):
            with cols[i % 2]:
                html_block(
                    f'<div class="p-dcard" style="margin-bottom:.8rem"><b style="color:#fff;font-size:1.05rem">{esc(e.get("name"))}</b> '
                    f'<span class="p-chip sun">{esc(e.get("when", ""))}</span><div class="p-muted" style="margin:.35rem 0">{esc(e.get("why", ""))}</div>'
                    f'<div class="p-link-row"><a href="https://www.google.com/search?q={q(str(e.get("name")) + " official website")}" target="_blank" rel="noopener">📅 Official dates</a>'
                    f'<a href="https://www.youtube.com/results?search_query={q(str(e.get("name")) + " preparation strategy")}" target="_blank" rel="noopener">▶ Prep strategy</a></div></div>'
                )
    if opp.get("education"):
        st.markdown("#### 🏫 Courses & programmes")
        html_block("".join(
            f'<div style="margin:.5rem 0"><b style="color:#fff">{esc(e.get("name"))}</b> <span class="p-chip lav">{esc(e.get("type", ""))}</span>'
            f'<div class="p-muted">{esc(e.get("note", ""))}</div></div>'
            for e in opp["education"] if isinstance(e, dict)
        ))


def tab_opportunities(plan: dict, profile: dict):
    opp = plan.get("opportunities", {}) or {}
    if S.mode == "school":
        colleges_section(plan)
        if opp.get("alternative_paths"):
            st.markdown("#### 🔀 Don't want college? Other routes")
            html_block(chips(opp["alternative_paths"], "lav"))
        st.divider()
        job_finder(plan, profile)
    else:
        job_finder(plan, profile)
        st.divider()
        colleges_section(plan)
        if opp.get("alternative_paths"):
            st.markdown("#### 🔀 Other routes to the same goal")
            html_block(chips(opp["alternative_paths"], "lav"))
    if opp.get("certifications"):
        st.markdown("#### 🏅 Certifications")
        html_block("".join(
            f'<a class="p-res" href="https://www.google.com/search?q={q(str(c.get("name")) + " " + str(c.get("provider", "")))}" target="_blank" rel="noopener">'
            f'<span class="p-chip {"ok" if c.get("free") else ""}">{esc(c.get("name"))} · {esc(c.get("provider", ""))}{" · free" if c.get("free") else ""}</span></a>'
            for c in opp["certifications"] if isinstance(c, dict)
        ))
    st.caption("Pluto's suggestions are AI-generated. Always confirm exam dates, fees, cutoffs and job details on official websites.")


def tab_interview(plan: dict, career: str):
    ip = plan.get("interview_prep") or {}
    st.markdown("#### 🎤 Get interview-ready")
    if ip.get("topics"):
        html_block(f'<div class="p-label">Topics to revise</div><div>{chips(ip.get("topics"), "lav")}</div>')
    qs = [x for x in ip.get("questions", []) if isinstance(x, dict)]
    if qs:
        st.markdown("**Practice questions.** Answer out loud first, then open the tip.")
        for i, x in enumerate(qs):
            with st.expander(f"Q{i + 1}. {x.get('q', '')}"):
                st.markdown(f"💡 {md_safe(str(x.get('tip', '')))}")
    links = [
        ("▶ Mock interviews", f"https://www.youtube.com/results?search_query={q(career + ' mock interview')}"),
        ("🔎 Common questions", f"https://www.google.com/search?q={q(career + ' interview questions for freshers')}"),
        ("📄 Resume tips", f"https://www.google.com/search?q={q(career + ' resume tips for freshers')}"),
    ]
    html_block('<div class="p-link-row" style="margin-top:.6rem">' + "".join(f'<a href="{u}" target="_blank" rel="noopener">{n} ↗</a>' for n, u in links) + "</div>")
    html_block('<div class="p-banner info" style="margin-top:1rem"><b>🎙️ Voice mock interview:</b> open the <b>Talk to Pluto</b> tab and say '
               '<i>"Give me a mock interview question"</i>. Answer out loud and Pluto gives you feedback.</div>')


def tab_progress(plan: dict):
    base, now, done, total, pct = readiness_now(plan)
    phases = plan.get("roadmap", [])
    milestones = sum(
        1 for pi, ph in enumerate(phases)
        if ph.get("tasks") and all(S.get(f"task_r_{pi}_{ti}") for ti in range(len(ph.get("tasks", []))))
    )
    skills = [s for s in plan.get("skills", []) if isinstance(s, dict)]
    closed = sum(1 for s in skills if num(s.get("current")) >= num(s.get("required")))

    c1, c2 = st.columns([1, 3])
    with c1:
        html_block(f'<div style="display:grid;place-items:center">{ring(now, 130, score_color(now))}<div class="p-muted" style="margin-top:.45rem">readiness now</div></div>')
    with c2:
        m1, m2, m3 = st.columns(3)
        m1.metric("Tasks done", f"{done}/{total}")
        m2.metric("Milestones", f"{milestones}/{len(phases)}")
        m3.metric("Skills on target", f"{closed}/{len(skills)}")
        st.progress(pct, text=f"Started at {base}% ready → now {now}% (estimate)")

    bars = "".join(
        f'<div style="margin:.45rem 0"><div class="p-bar-top"><span>{esc(ph.get("phase"))}: {esc(ph.get("title"))}</span>'
        f'<span class="p-muted">{sum(1 for ti in range(len(ph.get("tasks", []))) if S.get(f"task_r_{pi}_{ti}"))}/{len(ph.get("tasks", []))}</span></div>'
        f'<div class="p-mini" style="margin:0"><div style="width:{round(sum(1 for ti in range(len(ph.get("tasks", []))) if S.get(f"task_r_{pi}_{ti}")) / max(len(ph.get("tasks", [])), 1) * 100)}%"></div></div></div>'
        for pi, ph in enumerate(phases)
    )
    left, right = st.columns([1, 1], gap="large")
    with left:
        with st.container(border=True):
            st.markdown("**✅ This week**")
            for i, t in enumerate(plan.get("next_7_days", [])):
                st.checkbox(str(t), key=f"task_w_{i}", on_change=mark_activity)
    with right:
        html_block(f'<div class="p-dcard"><h4>Roadmap progress</h4>{bars}<div class="p-muted" style="margin-top:.6rem">Tick roadmap tasks in the 🗺️ Roadmap tab and projects in 🛠️ Projects.</div></div>')

    with st.container(border=True):
        st.markdown("**🔁 Adapt my roadmap.** Made progress or took the skill check? Pluto rebuilds the rest of your plan around what you've actually done.")
        if plan.get("adapted"):
            st.caption(f"Adapted {plan.get('adapted')} time(s) so far.")
        disabled = done == 0 and not plan.get("assessed")
        if st.button("Adapt my roadmap", type="primary", key="btn_adapt", disabled=disabled):
            items = progress_items(plan)
            finished = [label for k, _, label in items if S.get(k)]
            todo = [label for k, _, label in items if not S.get(k)]
            progress = (
                "Finished tasks: " + "; ".join(finished or ["none"]) + "\n"
                "Not finished yet: " + "; ".join(todo[:20] or ["none"]) + "\n"
                "Latest skill levels: " + "; ".join(f"{s.get('name')} {num(s.get('current'))}/{num(s.get('required'))}" for s in skills)
            )
            run_adapt(progress, now)
        if disabled:
            st.caption("Tick at least one task or take the skill check first.")

    x = xp_info(plan)
    badges = "".join(
        f'<div class="p-badge {"on" if got else ""}"><i>{ic}</i><b>{esc(n)}</b><span>{esc(d)}</span></div>'
        for ic, n, d, got in x["badges"]
    )
    nxt = f'{x["next"] - x["xp"]} XP to next level' if x["next"] else "Max level reached!"
    html_block(
        f'<div class="p-dcard" style="margin-top:.6rem"><h4>Level & badges</h4>'
        f'<div style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:.5rem;align-items:baseline">'
        f'<div class="p-big" style="font-size:1.7rem">{esc(x["level"])}</div>'
        f'<div class="p-muted">⚡ {x["xp"]} XP · 🔥 {streak()}-day streak · {nxt}</div></div>'
        f'<div class="p-mini" style="height:9px"><div style="width:{round(x["pct"] * 100)}%"></div></div>'
        f'<div class="p-badges">{badges}</div></div>'
    )

    st.markdown("**📤 Take your plan with you**")
    d1, d2, d3 = st.columns(3)
    d1.download_button("📅 Add to my calendar", calendar_ics(plan), file_name="pluto-study-plan.ics", mime="text/calendar",
                       help="Opens in Google Calendar, Outlook or your phone: 3 study sessions a week for every phase.")
    d2.download_button("📄 Download plan", report_markdown(), file_name="pluto-plan.md", mime="text/markdown")
    d3.download_button("💾 Save journey file", journey_json(), file_name="pluto-journey.json", mime="application/json")
    if not S.user:
        st.caption("Tip: 👤 Log in (top right) and Pluto saves all of this automatically.")


def tab_resume(plan: dict, career: str):
    st.markdown("#### 📄 Resume vs. job match")
    st.caption("Paste a job description (or leave it empty) and Pluto checks your resume like an ATS and a recruiter would.")
    if not S.resume_text:
        file = st.file_uploader("Upload your resume (PDF or TXT)", type=["pdf", "txt", "md"], key="resume_tab_up")
        if file is not None:
            text = read_resume(file)
            if text:
                S.resume_text, S.resume_name = text, file.name
                st.rerun()
            else:
                st.warning("Couldn't read text from that file. Try a text-based PDF.")
        if not S.resume_text:
            st.info("Upload your resume to get a match score, missing keywords and better bullet points.")
            return
    html_block(f'<span class="p-chip ok">📄 {esc(S.resume_name)}</span>')
    jd = st.text_area("Job description (optional)", height=140, key="jd_text",
                      placeholder=f"Paste a {career} job post here, e.g. from LinkedIn or Naukri…")
    if st.button("🔍 Check my resume", type="primary", key="btn_resume"):
        try:
            with st.spinner("Pluto is reading your resume like a recruiter…"):
                S.resume_check = ai().ask_json(sys_prompt(), resume_match_prompt(S.resume_text, career, jd or ""))
            mark_activity()
        except Exception as e:  # noqa: BLE001
            st.error(friendly_error(e))
    r = S.resume_check
    if not r:
        return
    m = num(r.get("match"))
    c1, c2 = st.columns([1, 3])
    with c1:
        html_block(f'<div style="display:grid;place-items:center">{ring(m, 120, score_color(m))}<div class="p-muted" style="margin-top:.4rem">match</div></div>')
    with c2:
        html_block(
            f'<div class="p-dcard"><h4>Verdict</h4><div style="color:#dde4ff">{esc(r.get("verdict", ""))}</div>'
            f'<h4 style="margin-top:.9rem">Already strong</h4>{chips(r.get("strengths"), "ok")}'
            f'<h4 style="margin-top:.9rem">Missing keywords: add these if they\'re true for you</h4>{chips(r.get("missing_keywords"), "bad")}</div>'
        )
    bullets = [b for b in r.get("improved_bullets", []) if isinstance(b, dict)]
    if bullets:
        st.markdown("**✍️ Stronger bullet points**")
        for b in bullets:
            html_block(
                f'<div class="p-ba"><div><small>Before</small>{esc(b.get("before", ""))}</div>'
                f'<div class="after"><small>After</small>{esc(b.get("after", ""))}</div></div>'
            )
    if r.get("quick_fixes"):
        st.markdown("**🔧 Quick fixes**")
        html_block("<ul>" + "".join(f"<li>{esc(x)}</li>" for x in r.get("quick_fixes", [])) + "</ul>")


def tab_talk(plan: dict):
    st.markdown("#### 🎙️ Talk to Pluto, your career counsellor")
    st.caption("Ask anything about your plan, out loud or by typing. Pluto knows your profile and your roadmap.")
    last = next((m["content"] for m in reversed(S.ask) if m["role"] == "assistant"), "")
    intro = f"Hi {(S.profile or {}).get('name', 'there')}! I'm here to help with your {(S.career or {}).get('title', 'career')} plan. Ask me anything."
    vin, vout = voice_controls("ask")
    spoken = None
    if vin or vout:
        spoken = voice_panel(last or intro, f"ask{len(S.ask)}", "ask",
                             'Try: "What should I do today?" or "Give me a mock interview question".', mic=vin, autospeak=vout)

    for m in S.ask:
        with st.chat_message(m["role"], avatar=PLUTO_AVATAR if m["role"] == "assistant" else "🧑‍🚀"):
            st.markdown(md_safe(m["content"]))

    question = spoken
    ideas = ["What should I do today?", "Explain my biggest gap simply", "Give me a mock interview question"]
    cols = st.columns(len(ideas))
    for col, idea in zip(cols, ideas):
        if col.button(idea, key=f"idea_{idea}"):
            question = idea
    with st.form("ask_form", clear_on_submit=True):
        text = st.text_input("Ask Pluto anything about your plan", placeholder="e.g. Do I need a degree for this?")
        if st.form_submit_button("Ask Pluto →", type="primary") and text.strip():
            question = text.strip()
    if question:
        handle_counsel_message(question, plan)


def page_plan():
    plan, career, profile = S.plan or {}, S.career or {}, S.profile or {}
    base, now, done, total, _ = readiness_now(plan)
    xp = xp_info(plan)
    html_block(steps_bar(2 if done == 0 else 3))

    week = "".join(f"<li>{esc(t)}</li>" for t in plan.get("next_7_days", [])[:4])
    html_block(
        f"""
        <div style="display:flex;justify-content:space-between;align-items:flex-end;gap:1rem;flex-wrap:wrap;margin-bottom:.6rem">
          <div><div class="p-label" style="margin:0">Your path · {esc(profile.get('name', ''))}</div>
          <h1 style="margin:.15rem 0 0;font-size:clamp(2rem,4vw,2.9rem)">{esc(career.get('emoji', '🚀'))} {esc(career.get('title'))}</h1></div>
          <div>{chips([f"⏱ {S.hours} h/week · {S.weeks} weeks"], 'lav')}{chips([f"✅ {done}/{total} tasks"], 'ok')}{chips([f"{xp['level']} · ⚡ {xp['xp']} XP · 🔥 {streak()}"], 'sun')}</div>
        </div>
        <div class="p-dash">
          <div class="p-dcard" style="display:grid;place-items:center;text-align:center">
            {ring(now, 132, score_color(now))}<div class="p-muted" style="margin-top:.55rem">career readiness</div>
          </div>
          <div class="p-dcard"><h4>Where you stand</h4>
            <div style="margin:.2rem 0 .6rem;color:#dde4ff">{esc(plan.get('readiness_note', ''))}</div>
            <div>{chips(["✅ You have: " + str(plan.get('existing_strengths', '—'))], 'ok')}</div>
            <div>{chips(["⚠️ Main gap: " + str(plan.get('identified_gap', '—'))], 'bad')}</div>
          </div>
          <div class="p-dcard"><h4>Start this week</h4><ul>{week}</ul></div>
        </div>
        """
    )
    b1, b2, b3, _ = st.columns([1, 1, 1, 1.4])
    if b1.button("← Other careers", key="btn_other"):
        go("careers")
    if not S.demo and b2.button("🔄 Rebuild plan", key="btn_rebuild"):
        run_plan(career)
    b3.download_button("📄 Download plan", report_markdown(), file_name="pluto-plan.md", mime="text/markdown", key="dl_top")

    opp_label = "🎓 Colleges & jobs" if S.mode == "school" else "🔎 Jobs & opportunities"
    tabs = st.tabs(["🗺️ Roadmap", "🧭 Skills & gaps", "🧪 Skill check", "🛠️ Projects", opp_label, "📄 Resume check",
                    "🎤 Interview prep", "📈 Progress & badges", "🎙️ Talk to Pluto"])
    title = str(career.get("title", ""))
    with tabs[0]:
        tab_roadmap(plan, title)
    with tabs[1]:
        tab_skills(plan)
    with tabs[2]:
        tab_quiz(plan)
    with tabs[3]:
        tab_projects(plan)
    with tabs[4]:
        tab_opportunities(plan, profile)
    with tabs[5]:
        tab_resume(plan, title)
    with tabs[6]:
        tab_interview(plan, title)
    with tabs[7]:
        tab_progress(plan)
    with tabs[8]:
        tab_talk(plan)


# ---------------------------------------------------------------------------
# Activity, XP, levels & badges
# ---------------------------------------------------------------------------
def mark_activity():
    today = str(date.today())
    if today not in S.activity:
        S.activity = (S.activity or []) + [today]


def streak() -> int:
    days = set(S.activity or [])
    n, d = 0, date.today()
    if str(d) not in days:
        d -= timedelta(days=1)
    while str(d) in days:
        n += 1
        d -= timedelta(days=1)
    return n


LEVELS = [(0, "🌱 Rookie"), (60, "🔭 Explorer"), (150, "🛠️ Builder"), (300, "🚀 Pro"), (500, "🏆 Industry-Ready")]


def xp_info(plan: dict) -> dict:
    phases = plan.get("roadmap", [])
    tasks = sum(1 for k in task_keys() if S.get(k) and not k.startswith("task_p_"))
    projects = sum(1 for k in task_keys() if S.get(k) and k.startswith("task_p_"))
    milestones = sum(
        1 for pi, ph in enumerate(phases)
        if ph.get("tasks") and all(S.get(f"task_r_{pi}_{ti}") for ti in range(len(ph.get("tasks", []))))
    )
    xp = tasks * 10 + projects * 40 + milestones * 50 + (30 if plan.get("assessed") else 0) + 20 * int(plan.get("adapted", 0))
    xp += 25 if S.resume_check else 0
    level_i = max(i for i, (need, _) in enumerate(LEVELS) if xp >= need)
    nxt = LEVELS[level_i + 1][0] if level_i + 1 < len(LEVELS) else None
    lo = LEVELS[level_i][0]
    badges = [
        ("👣", "First step", "Finish your first task", tasks + projects >= 1),
        ("🔥", "On a roll", "3-day streak", streak() >= 3),
        ("🧪", "Skill checked", "Take the skill check", bool(plan.get("assessed"))),
        ("🏁", "Milestone master", "Complete a roadmap phase", milestones >= 1),
        ("🛠️", "Project builder", "Build a project", projects >= 1),
        ("📄", "Resume ready", "Run the resume check", bool(S.resume_check)),
        ("🔁", "Adapter", "Adapt your roadmap", int(plan.get("adapted", 0)) >= 1),
        ("🏆", "Industry-ready", "Reach 500 XP", xp >= 500),
    ]
    return {"xp": xp, "level": LEVELS[level_i][1], "next": nxt, "pct": 1.0 if nxt is None else (xp - lo) / (nxt - lo),
            "badges": badges, "milestones": milestones}


# ---------------------------------------------------------------------------
# Calendar export (.ics)
# ---------------------------------------------------------------------------
def _ics_text(s: str) -> str:
    return str(s).replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def _fold(line: str) -> str:
    out, b = [], line.encode("utf-8")
    while len(b) > 73:
        cut = 73
        while (b[cut] & 0xC0) == 0x80:
            cut -= 1
        out.append(b[:cut].decode("utf-8"))
        b = b[cut:]
    out.append(b.decode("utf-8"))
    return "\r\n ".join(out)


def calendar_ics(plan: dict) -> str:
    phases = plan.get("roadmap", [])
    start = date.today() + timedelta(days=(7 - date.today().weekday()) % 7 or 7)  # next Monday
    per_session = max(1, round(S.hours / 3))
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Pluto//Career Roadmap//EN", "CALSCALE:GREGORIAN"]
    cursor = 1
    for i, ph in enumerate(phases):
        nums = [int(x) for x in re.findall(r"\d+", str(ph.get("phase", "")))]
        first = nums[0] if nums else cursor
        last = nums[1] if len(nums) > 1 else (first if nums else cursor + max(1, S.weeks // max(len(phases), 1)) - 1)
        weeks = max(1, last - first + 1)
        cursor = last + 1
        day = start + timedelta(weeks=first - 1)
        dt = datetime(day.year, day.month, day.day, 18, 0)
        desc = f"{ph.get('goal', '')}\n\nTasks:\n" + "\n".join(f"- {t}" for t in ph.get("tasks", []))
        if ph.get("milestone"):
            desc += f"\n\nMilestone: {ph.get('milestone')}"
        lines += [
            "BEGIN:VEVENT",
            f"UID:pluto-{i}-{dt.strftime('%Y%m%d')}@pluto.app",
            f"DTSTAMP:{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}",
            f"DTSTART:{dt.strftime('%Y%m%dT%H%M%S')}",
            f"DTEND:{(dt + timedelta(hours=per_session)).strftime('%Y%m%dT%H%M%S')}",
            f"RRULE:FREQ=WEEKLY;BYDAY=MO,WE,SA;COUNT={weeks * 3}",
            _fold("SUMMARY:" + _ics_text(f"🪐 Pluto study: {ph.get('title', '')} ({ph.get('phase', '')})")),
            _fold("DESCRIPTION:" + _ics_text(desc)),
            "END:VEVENT",
        ]
    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n"


# ---------------------------------------------------------------------------
# Accounts
# ---------------------------------------------------------------------------
def after_login(user: dict):
    S.user = user
    saved, _ = auth.load_saved(user["id"])
    if saved:
        load_journey(saved.encode("utf-8"))
        S.demo = False
    elif S.profile and not S.demo:
        auth.save_journey(user["id"], journey_json())
    S.last_saved = None
    go("plan" if S.plan else "careers" if S.careers else "welcome")


def page_account():
    _, mid, _ = st.columns([1, 2, 1])
    with mid:
        if S.user:
            u = S.user
            saved, updated = auth.load_saved(u["id"])
            with st.container(border=True):
                html_block(
                    f'<div class="p-label">Your account</div><h2 style="margin:.1rem 0">👤 {esc(u["name"])}</h2>'
                    f'<div class="p-muted">{esc(u["email"])}</div>'
                    f'<div style="margin-top:.8rem">{chips(["✅ Journey auto-saved" + (f" · last saved {updated[:16].replace(chr(84), " ")}" if updated else "")], "ok")}</div>'
                    f'<p class="p-muted" style="margin-top:.8rem">Your roadmap, ticks, skill checks and chats save automatically while you\'re logged in. '
                    f"Your API key is never saved.</p>"
                )
                c1, c2 = st.columns(2)
                if c1.button("Go to my plan →", type="primary", key="acc_plan", disabled=not (S.plan or S.careers)):
                    go("plan" if S.plan else "careers")
                if c2.button("Log out", key="acc_logout"):
                    S.user = None
                    reset_journey()
                    st.rerun()
            return

        html_block('<h2 style="margin:0 0 .2rem">Save your journey 🪐</h2><p class="p-sub">Log in and your roadmap, progress and badges are waiting for you every time.</p>')
        t1, t2 = st.tabs(["Log in", "Create account"])
        with t1:
            with st.form("login_form"):
                email = st.text_input("Email", key="li_email")
                pw = st.text_input("Password", type="password", key="li_pw")
                if st.form_submit_button("Log in →", type="primary"):
                    user, err = auth.log_in(email, pw)
                    if err:
                        st.error(err)
                    else:
                        after_login(user)
        with t2:
            with st.form("signup_form"):
                name = st.text_input("First name", key="su_name")
                email = st.text_input("Email", key="su_email")
                pw = st.text_input("Password (8+ characters)", type="password", key="su_pw")
                pw2 = st.text_input("Confirm password", type="password", key="su_pw2")
                if st.form_submit_button("Create my account →", type="primary"):
                    if pw != pw2:
                        st.error("Passwords don't match.")
                    else:
                        user, err = auth.sign_up(email, name, pw)
                        if err:
                            st.error(err)
                        else:
                            after_login(user)
        st.caption("🔒 Passwords are stored only as a salted hash (PBKDF2-SHA256), never as plain text. Pluto never saves your API key.")


def autosave():
    if S.user and S.profile and not S.demo:
        try:
            data = journey_json()
            if data != S.last_saved:
                auth.save_journey(S.user["id"], data)
                S.last_saved = data
        except Exception:  # noqa: BLE001
            pass


# ---------------------------------------------------------------------------
# Router
# ---------------------------------------------------------------------------
sidebar()
top_nav()

if S.demo and S.stage != "welcome":
    html_block(
        '<div class="p-banner info"><b>✨ Sample plan</b>: this is what Pluto builds (for Arjun, B.Tech CSE 2nd year). '
        "Ready for <b>yours</b>? Go to <b>Home</b> and pick your profile.</div>"
    )
elif S.stage != "welcome" and not S.connected:
    html_block(
        '<div class="p-banner"><b>Reconnect your AI to continue.</b> Your key isn\'t saved, so add it again under '
        "<b>🔑 Connect your AI</b> in the sidebar (› at the top left).</div>"
    )

if S.stage == "account":
    page_account()
elif S.stage == "chat" and S.mode:
    page_chat()
elif S.stage == "careers" and S.profile:
    page_careers()
elif S.stage == "plan" and S.plan:
    page_plan()
else:
    page_welcome()

autosave()

html_block(
    WALK_DOG + '<div class="p-foot">Made with 🐾 by <b>Sashank Viswanatham</b> · Pluto, your AI career companion · '
    "Built for the UnsaidTalks Build Your Career AI Hackathon · Bring your own key</div>"
)
