from src.app.llm import llm_chat

FALLBACK_MESSAGE = (
    "AI-generated suggestions are unavailable right now (no LLM backend is "
    "configured or reachable). Set BEDROCK_MODEL_ID, OPENAI_API_KEY, or run "
    "Ollama and set OLLAMA_BASE_URL, to enable this feature."
)


def _prompt(text: str) -> str:
    return f"""
You are a resume expert. Analyze this resume and give 3 suggestions for improvement in tone, structure, or content.

Resume:
{text}
"""


def get_resume_feedback(text: str) -> str:
    """Returns LLM-based resume feedback, or a fallback message. Never raises."""
    reply = llm_chat([{"role": "user", "content": _prompt(text)}])
    return reply or FALLBACK_MESSAGE
