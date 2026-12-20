"""
One place for LLM calls. Providers are tried in order and credentials are
read only from environment variables:

1. AWS Bedrock (BEDROCK_MODEL_ID, AWS_REGION, AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY)
2. OpenAI (OPENAI_API_KEY, OPENAI_MODEL)
3. Local Ollama (OLLAMA_BASE_URL, OLLAMA_MODEL)

Returns None when no provider is configured or every provider fails, so callers
can show a friendly fallback instead of crashing the request.
"""
import logging
import os
from typing import Optional

logger = logging.getLogger(__name__)

BEDROCK_MODEL_ID = os.getenv("BEDROCK_MODEL_ID")
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://host.docker.internal:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1")


def _bedrock(messages, system):
    import boto3

    client = boto3.client("bedrock-runtime", region_name=AWS_REGION)
    kwargs = {
        "modelId": BEDROCK_MODEL_ID,
        "messages": [{"role": m["role"], "content": [{"text": m["content"]}]} for m in messages],
        "inferenceConfig": {"maxTokens": 1200, "temperature": 0.3},
    }
    if system:
        kwargs["system"] = [{"text": system}]
    response = client.converse(**kwargs)
    return response["output"]["message"]["content"][0]["text"]


def _openai(messages, system):
    from openai import OpenAI

    client = OpenAI(api_key=OPENAI_API_KEY)
    msgs = ([{"role": "system", "content": system}] if system else []) + messages
    response = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        messages=msgs,
        temperature=0.3,
    )
    return response.choices[0].message.content


def _ollama(messages, system):
    from langchain_ollama import OllamaLLM

    transcript = "\n".join(
        f"{'User' if m['role'] == 'user' else 'Assistant'}: {m['content']}" for m in messages
    )
    prompt = (f"{system}\n\n" if system else "") + transcript + "\nAssistant:"
    return OllamaLLM(model=OLLAMA_MODEL, base_url=OLLAMA_BASE_URL).invoke(prompt)


def llm_chat(messages: list, system: Optional[str] = None) -> Optional[str]:
    """messages: [{"role": "user"|"assistant", "content": str}], alternating, ending with user."""
    if BEDROCK_MODEL_ID:
        try:
            return _bedrock(messages, system)
        except Exception as e:
            logger.warning(f"Bedrock call failed: {e}")
    if OPENAI_API_KEY:
        try:
            return _openai(messages, system)
        except Exception as e:
            logger.warning(f"OpenAI call failed: {e}")
    try:
        return _ollama(messages, system)
    except Exception as e:
        logger.warning(f"Ollama call failed: {e}")
    return None
