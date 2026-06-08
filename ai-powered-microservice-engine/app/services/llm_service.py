from groq import Groq
from core.config import settings
from utils.logger import logger

client = Groq(api_key=settings.GROQ_API_KEY)


def get_completion(messages: list[dict]) -> str | None:
    """
    Pure LLM call (SYNC VERSION for simplicity in background tasks)
    Returns final string output.
    """

    try:
        response = client.chat.completions.create(
            model=settings.DEFAULT_LLM_MODEL,
            messages=messages,
            temperature=0.7,
            max_tokens=1024,
            stream=False,  # ✅ IMPORTANT FIX
        )

        result = response.choices[0].message.content
        return result

    except Exception as e:
        logger.exception(f"Error getting Groq completion: {e}")
        return None