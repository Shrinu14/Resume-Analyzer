"""
Resume coach: answers tailoring, gap and improvement questions in a chat.
Stateless: the client sends the resume text and recent messages each turn, and
nothing is stored on the server.
"""
from typing import Optional

from src.app.llm import llm_chat

FALLBACK = (
    "The resume coach is unavailable right now because no AI model is configured. "
    "Please try again later."
)

SYSTEM_RULES = """You are Fitmark's resume coach. Help the candidate tailor their resume to a specific role.

Rules you must follow:
- Use only experience, skills, tools and results that appear in the resume. Never invent roles, employers, metrics, certifications or skills.
- When a job requirement is missing from the resume, say so. Ask the candidate whether they have that experience before suggesting any wording for it.
- When rewording a bullet, keep every fact the candidate stated and make the wording clearer or stronger.
- Be specific and brief. Prefer short lists and concrete rewrites over general advice.
- When you list gaps, separate them into: requirements the resume shows weakly, and requirements it does not show at all.
- If no job description is given, ask for one before tailoring."""


def _normalize(messages: list) -> list:
    """Bedrock needs alternating user/assistant turns that start with user."""
    out = []
    for m in messages:
        role, content = m["role"], m["content"].strip()
        if not content:
            continue
        if out and out[-1]["role"] == role:
            out[-1]["content"] += "\n\n" + content
        else:
            out.append({"role": role, "content": content})
    while out and out[0]["role"] != "user":
        out.pop(0)
    return out


def answer_chat(resume_text: str, jd_text: Optional[str], messages: list) -> str:
    context = f"RESUME:\n{resume_text[:12000]}\n\n"
    if jd_text and jd_text.strip():
        context += f"JOB DESCRIPTION:\n{jd_text.strip()[:6000]}"
    else:
        context += "JOB DESCRIPTION: not provided yet."
    system = SYSTEM_RULES + "\n\n" + context

    history = _normalize(messages)[-12:]
    if not history or history[-1]["role"] != "user":
        raise ValueError("The conversation must end with a user message.")
    reply = llm_chat(history, system=system)
    return reply or FALLBACK
