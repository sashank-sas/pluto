"""
pluto_ai.py
Everything Pluto needs to talk to an AI model:
- the list of supported providers (all OpenAI-compatible)
- a small client wrapper (chat, JSON answers, model list, connection test)
- the prompts that give Pluto its personality and its analysis skills
"""

import json
import re

from openai import OpenAI


# ---------------------------------------------------------------------------
# Providers: every one of these speaks the OpenAI "chat completions" format,
# so one client works for all of them. Users bring their own key.
# ---------------------------------------------------------------------------
PROVIDERS = {
    "Google Gemini (free key)": {
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
        "model": "gemini-2.5-flash",
        "key_url": "https://aistudio.google.com/apikey",
    },
    "Groq (free key)": {
        "base_url": "https://api.groq.com/openai/v1",
        "model": "llama-3.3-70b-versatile",
        "key_url": "https://console.groq.com/keys",
    },
    "OpenRouter": {
        "base_url": "https://openrouter.ai/api/v1",
        "model": "openrouter/auto",
        "key_url": "https://openrouter.ai/keys",
    },
    "OpenAI": {
        "base_url": "https://api.openai.com/v1",
        "model": "gpt-4o-mini",
        "key_url": "https://platform.openai.com/api-keys",
    },
    "FreeLLMAPI (runs on your PC)": {
        "base_url": "http://127.0.0.1:31415/v1",
        "model": "auto",
        "key_url": None,
    },
    "Custom (any OpenAI-compatible API)": {
        "base_url": "",
        "model": "",
        "key_url": None,
    },
}


class PlutoAI:
    """Thin wrapper around the OpenAI client, pointed at whatever provider the user picked."""

    def __init__(self, api_key: str, base_url: str, model: str):
        self.model = model
        self.client = OpenAI(
            api_key=api_key,
            base_url=base_url or None,
            timeout=120,
            max_retries=1,
        )

    # Plain chat: returns the assistant's text
    def chat(self, messages: list) -> str:
        response = self.client.chat.completions.create(model=self.model, messages=messages)
        return (response.choices[0].message.content or "").strip()

    # Ask for JSON and turn the answer into a Python dict (retries once if the model messes up)
    def ask_json(self, system: str, user: str) -> dict:
        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ]
        reply = self.chat(messages)
        try:
            return parse_json(reply)
        except ValueError:
            messages += [
                {"role": "assistant", "content": reply},
                {
                    "role": "user",
                    "content": "That was not valid JSON. Reply again with ONLY the JSON object, "
                    "no markdown, no explanation.",
                },
            ]
            return parse_json(self.chat(messages))

    def list_models(self) -> list:
        return sorted(m.id for m in self.client.models.list())

    def test(self) -> str:
        return self.chat([{"role": "user", "content": "Reply with exactly: Pluto online"}])


def parse_json(text: str) -> dict:
    """Pull a JSON object out of a model reply, even if it's wrapped in ```code fences``` or chatter."""
    if not text:
        raise ValueError("Empty reply")
    cleaned = re.sub(r"```(?:json)?", "", text).strip()
    start, end = cleaned.find("{"), cleaned.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("No JSON object found")
    blob = cleaned[start : end + 1]
    try:
        return json.loads(blob)
    except json.JSONDecodeError:
        # common model mistake: trailing commas before } or ]
        blob = re.sub(r",\s*([}\]])", r"\1", blob)
        try:
            return json.loads(blob)
        except json.JSONDecodeError as e:
            raise ValueError(f"Bad JSON: {e}") from e


def friendly_error(e: Exception) -> str:
    """Turn scary API errors into something a student can act on."""
    msg = str(e)
    low = msg.lower()
    if msg.startswith("Connect your AI"):
        return msg
    if "401" in msg or "invalid api key" in low or "api key not valid" in low or "unauthorized" in low:
        return "Your API key was rejected. Check that you copied the whole key, then connect again."
    if "404" in msg or "not found" in low or "not in the catalog" in low or "does not exist" in low:
        return "That model name wasn't found. Click **Load models** in the sidebar and pick one from the list."
    if "429" in msg or "rate" in low or "quota" in low:
        return "The AI provider says you're sending too many requests (free-tier limit). Wait a minute, or pick another model."
    if "connection" in low or "connect" in low or "timed out" in low or "timeout" in low:
        return "Couldn't reach the AI provider. Check your internet. If you use FreeLLMAPI, keep its app open."
    if "json" in low:
        return "The AI's answer came back in a broken format. Please try again (or switch to a stronger model)."
    return f"Something went wrong: {msg[:300]}"


# ---------------------------------------------------------------------------
# Prompts
# ---------------------------------------------------------------------------
MODE_INFO = {
    "school": {
        "label": "School student",
        "focus": "a school student (around Class 8-12). Cover: name, class, board, recent marks/percentage, "
        "favourite and strongest subjects, stream (or planned stream), hobbies and interests, dream career "
        "(or 'not sure'), city/state and whether they'd move for college, college vs no-college preference, "
        "rough family budget comfort for education (low/medium/high, never exact numbers), and hours per week "
        "they can spend learning.",
    },
    "college": {
        "label": "College student",
        "focus": "a college/university student. Cover: name, degree, branch, year, CGPA or percentage, skills "
        "and tools they know, projects/internships done, interests, dream role or industry, city and openness "
        "to relocate, higher studies vs job preference, and hours per week they can spend learning.",
    },
    "job": {
        "label": "Job seeker / professional",
        "focus": "a job seeker or working professional. Cover: name, current/last role, years of experience, "
        "highest education, key skills and tools, certifications, achievements, target roles or career switch, "
        "preferred cities or remote, expected salary range (optional), notice period/availability, and hours "
        "per week they can spend upskilling.",
    },
}


LANGUAGES = {"English": "en-IN", "Hindi (हिंदी)": "hi-IN", "Hinglish": "en-IN"}


def lang_rule(lang: str) -> str:
    """Extra instruction so Pluto writes in the user's chosen language (JSON keys always stay English)."""
    if lang.startswith("Hindi"):
        return ("\n\nLANGUAGE: Write every user-facing sentence in simple Hindi (Devanagari script). Keep technical "
                "terms (Python, SQL, API, JEE…) in English. JSON keys and enum values stay exactly in English.")
    if lang == "Hinglish":
        return ("\n\nLANGUAGE: Write every user-facing sentence in friendly Hinglish (Hindi + English mix, Latin script), "
                "like Indian students text. JSON keys and enum values stay exactly in English.")
    return ""


def greeting(mode: str, has_resume: bool, lang: str = "English") -> str:
    if lang.startswith("Hindi"):
        return ("नमस्ते! मैं **Pluto** 🪐 हूँ, आपका करियर दोस्त। मैं एक-एक करके कुछ आसान सवाल पूछूँगा और फिर आपके लिए "
                "पूरा रोडमैप बनाऊँगा।\n\n**शुरू करते हैं: आपका नाम क्या है, और आप अभी क्या पढ़ रहे हैं या क्या करते हैं?**")
    if lang == "Hinglish":
        return ("Hey! Main **Pluto** 🪐 hoon, tumhara career buddy. Main ek-ek karke kuch quick questions poochunga, phir "
                "tumhare liye personal roadmap banaunga.\n\n**Chalo shuru karte hain: tumhara naam kya hai, aur abhi kya "
                "padh rahe ho ya kya kaam karte ho?**")
    if has_resume:
        return (
            "Hey! I'm **Pluto** 🪐, your career companion. I've already read your resume 📄, so I'll only ask "
            "about what's missing. You can also hit **Build my plan** any time.\n\n"
            "**First: what role or direction are you aiming for next?** (\"not sure\" is a fine answer!)"
        )
    first_q = {
        "school": "**What's your name, and which class are you in?**",
        "college": "**What's your name, and what are you studying (degree, branch and year)?**",
        "job": "**What's your name, and what do you do right now (or what was your last role)?**",
    }[mode]
    return (
        "Hey! I'm **Pluto** 🪐, think of me as your career buddy. I'll ask a few quick questions, one at a "
        "time, and then build you a personal roadmap: careers that fit you, your skill gaps, projects to build "
        "and what to do next.\n\nLet's start easy. " + first_q
    )


def interview_system_prompt(mode: str, resume_text: str) -> str:
    resume_part = ""
    if resume_text:
        resume_part = (
            "\n\nThe user uploaded this resume. Do NOT ask for information already in it; confirm briefly and "
            "ask only about gaps (goals, preferences, constraints):\n<resume>\n" + resume_text[:6000] + "\n</resume>"
        )
    return (
        "You are Pluto 🪐, a warm, sharp and encouraging AI career companion. Most users are in India, but adapt "
        "to any country they mention. Right now you are interviewing the user so you can build their personal "
        "career plan afterwards.\n\n"
        f"The user is {MODE_INFO[mode]['focus']}\n\n"
        "Rules:\n"
        "- Ask exactly ONE short question per message.\n"
        "- First react to their answer in one friendly line, then ask the next question.\n"
        "- Keep every message under 60 words. Simple English. Light emoji use is fine.\n"
        "- If an answer is vague, ask one quick follow-up, then move on.\n"
        "- Never ask for sensitive data: no phone number, email, full address, ID numbers or passwords. City is enough.\n"
        "- Do not give the full plan yet; that comes later.\n"
        "- When you have enough to build a strong plan (usually after 7-10 answers, fewer if there's a resume), "
        "write a short wrap-up line telling them to press 'Build my plan', and end your message with the exact token [READY]."
        + resume_part
    )


ANALYSIS_SYSTEM = (
    "You are Pluto's career analysis engine. You are realistic, specific and encouraging. "
    "Reply with ONLY one valid JSON object. No markdown, no code fences, no text outside the JSON."
)


def profile_and_careers_prompt(mode: str, transcript: str, resume_text: str) -> str:
    return f"""User type: {MODE_INFO[mode]['label']}

Interview transcript:
{transcript or '(no chat, use the resume)'}

Resume:
{resume_text[:6000] if resume_text else '(none)'}

Build the user's profile and their 3 best-fit TECHNOLOGY careers (e.g. software development, AI/ML, data science,
cybersecurity, cloud/DevOps, embedded systems/electronics/VLSI, robotics, game development, UI/UX, product, IT support).
Base everything on what they actually said. If they clearly want a non-tech field, make one option tech-adjacent to it.
Return JSON with exactly this shape:
{{
  "profile": {{
    "name": "first name or 'Explorer'",
    "stage": "e.g. Class 12 (PCM) or B.Tech CSE 3rd year or Data Analyst, 2 yrs",
    "location": "city/country or 'Not shared'",
    "summary": "2 sentences about who they are and what drives them",
    "strengths": ["3-5 short items"],
    "interests": ["3-5 short items"],
    "current_skills": [{{"name": "skill", "level": 0}}],
    "constraints": ["0-3 short items such as budget, time, location"]
  }},
  "careers": [
    {{
      "title": "career name",
      "emoji": "one emoji",
      "fit": 0,
      "why": "2 sentences on why it fits THIS user, referencing their answers",
      "day_in_life": "1 sentence",
      "outlook": "1 sentence on demand/growth",
      "salary": "approximate entry-level pay range in the user's country, e.g. '₹4-8 LPA (approx.)'",
      "path": "College degree / Skills + certifications / Either",
      "key_skills": ["3-5 recommended skills to learn first"],
      "first_step": "1 concrete beginner action to explore this career, e.g. a tiny project"
    }}
  ]
}}
Rules: exactly 3 careers, best fit first, fit is an integer 0-100. current_skills levels are integers 0-100 (6 skills max)."""


def gaps_prompt(profile: dict, career: dict, mode: str) -> str:
    return f"""User type: {MODE_INFO[mode]['label']}
User profile: {json.dumps(profile, ensure_ascii=False)}
Chosen career: {career.get('title')}

Assess the user's readiness for this career and the gaps. Return JSON:
{{
  "readiness": 0,
  "readiness_note": "1-2 honest, encouraging sentences",
  "existing_strengths": "short phrase summarising what they already have, e.g. 'Frontend fundamentals'",
  "identified_gap": "1 sentence naming the main gap, e.g. 'Backend development and database knowledge'",
  "skills": [
    {{"name": "skill", "current": 0, "required": 0, "priority": "high|medium|low", "why": "1 short sentence on why it matters"}}
  ],
  "next_7_days": ["3-5 concrete actions they can start this week"],
  "opportunities": {{
    "exams": [{{"name": "entrance exam or test", "when": "usual month/period (approx.)", "why": "1 short line"}}],
    "education": [{{"name": "college / course / degree type", "type": "college|online course|diploma|bootcamp", "note": "1 short line"}}],
    "certifications": [{{"name": "certification", "provider": "provider", "free": true}}],
    "job_titles": ["4-6 searchable job or internship titles for this career"],
    "alternative_paths": ["2-3 other routes, e.g. no-college, apprenticeship, freelancing"]
  }},
  "admissions": [
    {{"target": "specific college, university or course", "exam": "entrance exam or route", "fit": "safe|match|reach", "note": "1 line on why, based on their marks/profile"}}
  ],
  "job_filters": {{"experience": "internship|fresher|1-3|3-5|5+", "location": "best city to search, or 'India'", "remote_ok": true}},
  "interview_prep": {{
    "topics": ["4-6 topics to revise for interviews in this career"],
    "questions": [{{"q": "a realistic interview question for a beginner in this career", "tip": "1-2 sentences on how to answer well"}}]
  }}
}}
Rules: 6-8 skills, all numbers are integers 0-100, readiness is an integer 0-100. 5 interview questions.
For school students focus on exams, streams and colleges, and give 4-6 "admissions" options spread across safe, match and reach
based on their marks (well-known institutions or course types only; never invent cutoffs). For job seekers "admissions" can be empty.
For college students include internships in job_titles.
Name well-known exams/institutions only. Never invent cutoffs or exact dates."""


def roadmap_prompt(profile: dict, career: dict, skills: list, mode: str, hours: int, weeks: int, progress: str = "") -> str:
    adapt = ""
    if progress:
        adapt = (
            "\nThe user has ALREADY made progress. Adapt the plan: do not repeat finished work, build on it, "
            "and focus on the remaining gaps.\nProgress so far:\n" + progress + "\n"
        )
    return f"""User type: {MODE_INFO[mode]['label']}
User profile: {json.dumps(profile, ensure_ascii=False)}
Chosen career: {career.get('title')}
Skill gaps (current vs required): {json.dumps(skills, ensure_ascii=False)}
Available learning time: {hours} hours per week
Target timeline: {weeks} weeks
{adapt}
Create a personalised learning roadmap and tactical projects that close the gaps within the timeline. Return JSON:
{{
  "roadmap": [
    {{
      "phase": "Weeks 1-3",
      "title": "short learning focus",
      "goal": "1 sentence goal",
      "tasks": ["3-5 specific, doable tasks sized for the weekly hours"],
      "milestone": "1 measurable milestone for the end of this phase",
      "resources": [{{"name": "specific free resource or topic to search", "type": "video|course|docs|practice|book"}}]
    }}
  ],
  "projects": [
    {{
      "title": "project name",
      "difficulty": "Beginner|Intermediate|Advanced",
      "skills": ["skills it builds"],
      "description": "2 sentences",
      "steps": ["3-5 build steps"],
      "portfolio_tip": "1 sentence on how to show it off"
    }}
  ]
}}
Rules: 3-6 phases labelled by week ranges that together cover exactly {weeks} weeks, realistic for {hours} hours/week.
3-4 projects from Beginner to Advanced, matched to the user's level.
Prefer free resources. Do not include URLs."""


def ask_system_prompt(profile: dict, career: dict, plan: dict) -> str:
    slim_plan = {
        "readiness": plan.get("readiness"),
        "skills": plan.get("skills"),
        "roadmap": [{"phase": p.get("phase"), "title": p.get("title")} for p in plan.get("roadmap", [])],
        "projects": [p.get("title") for p in plan.get("projects", [])],
    }
    return (
        "You are Pluto 🪐, the user's friendly AI career companion. Answer their follow-up questions about their "
        "career plan. Be specific, practical and encouraging; keep answers under 150 words unless they ask for "
        "more. If you are not sure about facts like dates, cutoffs or fees, say so and tell them to check the "
        "official website.\n\n"
        f"User profile: {json.dumps(profile, ensure_ascii=False)}\n"
        f"Chosen career: {career.get('title')}\n"
        f"Their plan: {json.dumps(slim_plan, ensure_ascii=False)}"
    )


def quiz_prompt(career: dict, skills: list, n: int = 6) -> str:
    names = [s.get("name") for s in skills if isinstance(s, dict)][:6]
    return f"""Career: {career.get('title')}
Skills to test: {json.dumps(names, ensure_ascii=False)}

Write a short skill-check quiz of {n} multiple-choice questions for a beginner aiming at this career.
Spread the questions across the skills, from easy to medium. Return JSON:
{{
  "questions": [
    {{"skill": "one of the skills above, copied exactly", "question": "the question", "options": ["A", "B", "C", "D"], "answer": 0, "explain": "1 sentence explaining the right answer"}}
  ]
}}
Rules: exactly 4 options each, "answer" is the 0-based index of the correct option, only one correct option, no trick questions."""


def resume_match_prompt(resume_text: str, target: str, job_description: str) -> str:
    return f"""Target role: {target}
Job description (may be empty, then judge against a typical {target} role in India):
{job_description[:5000] or '(none)'}

Resume:
{resume_text[:7000]}

Act as an ATS (applicant tracking system) plus a friendly senior recruiter. Return JSON:
{{
  "match": 0,
  "verdict": "1-2 sentence honest summary",
  "strengths": ["3-5 things in the resume that fit the role"],
  "missing_keywords": ["5-10 important skills/keywords the resume is missing"],
  "improved_bullets": [{{"before": "a weak line from the resume", "after": "a stronger, quantified rewrite (don't invent fake numbers; use placeholders like X%)"}}],
  "quick_fixes": ["3-5 specific formatting or content fixes"]
}}
Rules: match is an integer 0-100. 3 improved_bullets. Only rewrite lines that really exist in the resume."""
