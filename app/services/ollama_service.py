
import os
import requests

from pathlib import Path
from dotenv import load_dotenv


# ==========================================
# 1. Load environment configuration
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ENV_FILE = PROJECT_ROOT / ".env"

load_dotenv(dotenv_path=ENV_FILE, override=True)


OLLAMA_BASE_URL = os.getenv(
    "OLLAMA_BASE_URL",
    "http://localhost:11434"
).rstrip("/")

OLLAMA_MODEL = (
    os.getenv("OLLAMA_MODEL") or "medgemma1.5:4b"
).strip()


# ==========================================
# 2. Configuration validation
# ==========================================

if not OLLAMA_MODEL:
    raise ValueError("OLLAMA_MODEL is not configured")


# ==========================================
# 3. Display configuration
# ==========================================

print("--------------------------------------")
print("MedGemma Ollama Configuration")
print("--------------------------------------")
print("Ollama URL:", OLLAMA_BASE_URL)
print("Ollama Model:", repr(OLLAMA_MODEL))
print("Environment file:", ENV_FILE)
print("Environment file exists:", ENV_FILE.exists())
print("--------------------------------------")


# ==========================================
# 4. Ask MedGemma
# ==========================================

def ask_medgemma(question: str):

    if not question or not question.strip():
        raise ValueError("Question cannot be empty")

    url = f"{OLLAMA_BASE_URL}/api/chat"

    payload = {
        "model": OLLAMA_MODEL,

        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a medical information assistant. "
                    "Provide educational, evidence-conscious answers. "
                    "Do not claim to diagnose patients or prescribe "
                    "treatment. Explain uncertainty and recommend "
                    "professional medical assessment when appropriate."
                )
            },
            {
                "role": "user",
                "content": question.strip()
            }
        ],

        "stream": False,

        "options": {
            "temperature": 0.2
        }
    }

    try:

        print(f"Sending question to model: {OLLAMA_MODEL}")

        response = requests.post(
            url,
            json=payload,
            timeout=180
        )

        # Check HTTP errors
        if response.status_code != 200:
            raise RuntimeError(
                f"Ollama returned {response.status_code}: "
                f"{response.text}"
            )

        # Convert response to JSON
        result = response.json()

        # Extract generated answer
        message = result.get("message", {})
        answer = message.get("content")

        if not answer:
            raise RuntimeError(
                "MedGemma returned an empty response"
            )

        print("MedGemma response received successfully")

        return {
            "model": result.get("model", OLLAMA_MODEL),
            "answer": answer
        }

    except requests.exceptions.Timeout:
        raise RuntimeError(
            "Ollama request timed out. "
            "The model may be taking too long to respond."
        )

    except requests.exceptions.ConnectionError:
        raise RuntimeError(
            "Cannot connect to Ollama. "
            "Check that Ollama is running on your Mac."
        )

    except requests.exceptions.RequestException as e:
        raise RuntimeError(
            f"Ollama communication error: {str(e)}"
        )

    except ValueError as e:
        raise RuntimeError(
            f"Invalid Ollama JSON response: {str(e)}"
        )
