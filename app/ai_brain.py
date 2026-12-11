
import httpx

from app.config import OLLAMA_URL, MODEL_NAME
from app.prompts import SYSTEM_PROMPT


async def get_ai_response(user_message: str, history=None) -> str:

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

    if history:
        messages.extend(history)

    messages.append({
        "role": "user",
        "content": user_message
    })

    payload = {
        "model": MODEL_NAME,
        "messages": messages,
        "stream": False,
        "options": {
            "temperature": 0.2,
            "top_p": 0.8,
            "num_predict": 120
        }
    }

    try:
        async with httpx.AsyncClient(timeout=120.0) as client:

            response = await client.post(
                OLLAMA_URL,
                json=payload
            )

            response.raise_for_status()

            result = response.json()

            return result["message"]["content"]

    except httpx.ConnectError:
        return "Ollama connect aagala bro. Please check Ollama."

    except httpx.TimeoutException:
        return "Sorry, response vara konjam time aagudhu. Please try again."

    except Exception as error:
        print("AI Error:", error)
        return "Sorry, technical issue. Please try again."
