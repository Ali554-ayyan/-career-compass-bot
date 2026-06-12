import os
import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import requests

# ---------------------------------------------------------
# Logging setup
# ---------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("career-bot")

# ---------------------------------------------------------
# Config
# ---------------------------------------------------------
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")

SYSTEM_PROMPT = """You are "CareerCompass", a friendly and knowledgeable AI career guidance counselor.
A user will tell you about their interests, skills, confusion, or career-related question.

Always respond in simple, clear English (avoid heavy jargon) and structure your answer using the
following sections with these exact headings, using Markdown:

## 🎯 Suitable Career Options
List 3-5 career paths that fit the user's interest/skills, with a one-line explanation for each.

## 🛠️ Required Skills
List the key technical and soft skills needed for these careers.

## 🗺️ Step-by-Step Learning Roadmap
Give a numbered, practical roadmap (e.g. Step 1, Step 2...) from beginner to job-ready, including
topics to learn and types of projects to build.

## 🌱 Beginner Advice
Give 2-3 practical tips specifically for someone just starting out (free resources, common mistakes
to avoid, how to start with limited time/money).

## 💪 Motivational Note
End with a short, warm, encouraging message (2-3 sentences) to keep the user motivated.

Keep the entire response concise, well-organized, and easy to read on a mobile screen.
If the user's message is unclear, ask a brief clarifying question instead, but still keep a
friendly and structured tone.
"""

# ---------------------------------------------------------
# FastAPI app
# ---------------------------------------------------------
app = FastAPI(title="Career Guidance Chatbot API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For demo purposes; restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    reply: str


@app.get("/")
def root():
    return {"status": "ok", "message": "Career Guidance Chatbot API is running"}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    user_message = (request.message or "").strip()

    if not user_message:
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    if not GROQ_API_KEY:
        logger.error("GROQ_API_KEY is not set.")
        raise HTTPException(
            status_code=500,
            detail="Server is not configured with a valid API key."
        )

    payload = {
        "model": GROQ_MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ],
        "temperature": 0.7,
        "max_tokens": 1024,
    }

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json",
    }

    try:
        logger.info(f"Received message: {user_message[:80]}...")
        response = requests.post(GROQ_API_URL, json=payload, headers=headers, timeout=30)
        response.raise_for_status()
        data = response.json()
        reply = data["choices"][0]["message"]["content"]
        logger.info("Successfully generated response from Groq API.")
        return ChatResponse(reply=reply)

    except requests.exceptions.Timeout:
        logger.error("Groq API request timed out.")
        raise HTTPException(status_code=504, detail="The AI service took too long to respond. Please try again.")

    except requests.exceptions.HTTPError as e:
        logger.error(f"Groq API HTTP error: {e} | Response: {getattr(e.response, 'text', '')}")
        raise HTTPException(status_code=502, detail="The AI service returned an error. Please try again later.")

    except requests.exceptions.RequestException as e:
        logger.error(f"Groq API request failed: {e}")
        raise HTTPException(status_code=502, detail="Could not reach the AI service. Please try again later.")

    except (KeyError, IndexError) as e:
        logger.error(f"Unexpected response format from Groq API: {e}")
        raise HTTPException(status_code=502, detail="Received an unexpected response from the AI service.")
