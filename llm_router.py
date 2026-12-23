
import os
import logging
from memory import redis, SESSION_TTL

logger = logging.getLogger(__name__)

def normalize_llm_text(text):
    """Replace unusual Unicode spaces with regular spaces."""
    if not isinstance(text, str):
        return text

    return (
        text
        .replace("\u202f", " ")
        .replace("\u00a0", " ")
    )


# ----------------------------------
# Provider 1: GROQ
# ----------------------------------

def ask_groq(messages):
    from groq import Groq

    if os.getenv("SIMULATE_GROQ_FAILURE") == "true":
        raise ConnectionError("Simulated Groq outage")

    client = Groq(
        api_key=os.getenv("GROQ_API_KEY"),
        timeout=15,
        max_retries=0
    )

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=messages
        )

        answer = response.choices[0].message.content

        return answer

    finally:
        client.close()




# ----------------------------------
# Provider 2: GEMINI 
# ----------------------------------

def ask_gemini(messages):
    from google import genai
    from google.genai import types

    contents = []
    system_instructions = []

    for message in messages:

        role = message["role"]
        content = message["content"]

        # Handle system instructions separately
        if role == "system":
            system_instructions.append(content)
            continue

        # Convert OpenAI roles to Gemini roles
        gemini_role = (
            "model" if role == "assistant" else "user"
        )

        contents.append(
            types.Content(
                role=gemini_role,
                parts=[
                    types.Part.from_text(text=content)
                ]
            )
        )

    # Combine system instructions
    system_prompt = "\n\n".join(system_instructions)

    client = genai.Client(
        api_key=os.getenv("GEMINI_API_KEY"),
        http_options=types.HttpOptions(
            timeout=15000
        )
    )

    try:
        response = client.models.generate_content(
            model=os.getenv("GEMINI_MODEL"),
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt
            )
        )

        return response.text

    finally:
        client.close()

# ----------------------------------
# Provider 3: OPENROUTER
# ----------------------------------

def ask_openrouter(messages):
    import requests

    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": (
                f"Bearer {os.getenv('OPENROUTER_API_KEY')}"
            ),
            "Content-Type": "application/json"
        },
        json={
            "model": "openrouter/free",
            "messages": messages
        },
        timeout=20
    )

    response.raise_for_status()

    data = response.json()

    return data["choices"][0]["message"]["content"]


# ----------------------------------
# AUTOMATIC LLM ROUTER
# ----------------------------------

def ask_ai(messages, conversation_id):

    providers = {
        "Groq": ("GROQ_API_KEY", ask_groq),
        "Gemini": ("GEMINI_API_KEY", ask_gemini),
        "OpenRouter": ("OPENROUTER_API_KEY", ask_openrouter)
    }

    provider_key = f"chat:{conversation_id}:provider"
    try:
        active_provider = redis.get(provider_key)
    except Exception as error:
        logger.warning("Provider preference unavailable (%s).", type(error).__name__)
        active_provider = None

    if isinstance(active_provider, bytes):
        active_provider = active_provider.decode()

    order = list(providers.keys())

    if active_provider in providers:
        order.remove(active_provider)
        order.insert(0, active_provider)

    for name in order:
        key_name, handler = providers[name]

        if not os.getenv(key_name):
            continue

        try:
            answer = handler(messages)

            if not isinstance(answer, str) or not answer.strip():
                logger.warning("Provider %s returned an empty response.", name)
                continue

            # Normalize responses from all LLM providers.
            answer = normalize_llm_text(answer)

            try:
                redis.setex(provider_key, SESSION_TTL, name)
            except Exception as error:
                logger.warning("Could not store provider preference (%s).", type(error).__name__)

            return answer, name

        except Exception as error:
            logger.warning("Provider %s failed (%s).", name, type(error).__name__)
            continue

    return None, None
