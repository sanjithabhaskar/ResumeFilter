"""
ai_scorer.py
Scores a resume against a job description using Ollama.
Returns rich candidate profile data.
"""

import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

PROVIDER       = os.getenv("AI_PROVIDER", "ollama")
OLLAMA_MODEL   = os.getenv("OLLAMA_MODEL", "llama3.2")
OLLAMA_BASE    = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")


SCORING_PROMPT = """You are an expert technical recruiter.
Given a job description and a candidate resume, evaluate the match and extract key details.

Respond ONLY with a valid JSON object — no prose, no markdown fences — in this exact shape:
{{
  "score": <integer 0-100>,
  "reasoning": "<one sentence summary of overall fit>",
  "phone": "<phone number extracted from resume, or empty string if not found>",
  "email": "<email extracted from resume, or empty string if not found>",
  "skills": ["<most relevant skill>", "<second most relevant>", "<third>", "<fourth>", "<fifth>"],
  "pros": ["<strength 1 relevant to this role>", "<strength 2>", "<strength 3>"],
  "cons": ["<gap or weakness 1 relevant to this role>", "<gap or weakness 2>"]
}}

Skills must be ordered from most to least relevant to the job description.
Pros and cons must be specific to how this candidate fits THIS role.

JOB DESCRIPTION:
{job_description}

RESUME:
{resume_text}
"""


def score_resume_against_job(job_description: str, resume_text: str) -> dict:
    prompt = SCORING_PROMPT.format(
        job_description=job_description,
        resume_text=resume_text,
    )
    if PROVIDER == "ollama":
        return _score_ollama(prompt)
    elif PROVIDER == "anthropic":
        return _score_anthropic(prompt)
    else:
        raise ValueError(f"Unknown AI_PROVIDER: {PROVIDER}")


def _score_ollama(prompt: str) -> dict:
    url = f"{OLLAMA_BASE}/api/generate"
    if len(prompt) > 3000:
        prompt = prompt[:3000] + "\n...[truncated]"
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
        "format": "json",
    }
    try:
        resp = requests.post(url, json=payload, timeout=300)
        resp.raise_for_status()
        raw = resp.json().get("response", "{}")
        print(f"[RAW AI RESPONSE] {raw[:500]}")
        return _parse_score(raw)
        #raw = resp.json().get("response", "{}")
        #return _parse_score(raw)
    
    except Exception as e:
        print(f"[Ollama error] {e}")
        return _fallback_score()


def _score_anthropic(prompt: str) -> dict:
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        msg = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}],
        )
        return _parse_score(msg.content[0].text)
    except Exception as e:
        print(f"[Anthropic error] {e}")
        return _fallback_score()


def _parse_score(raw: str) -> dict:
    try:
        data = json.loads(raw)
        return {
            "score":     int(data.get("score", 0)),
            "reasoning": str(data.get("reasoning", "")),
            "phone":     str(data.get("phone", "")),
            "email":     str(data.get("email", "")),
            "skills":    list(data.get("skills", [])),
            "pros":      list(data.get("pros", [])),
            "cons":      list(data.get("cons", [])),
        }
    except Exception:
        import re
        m = re.search(r'"score"\s*:\s*(\d+)', raw)
        score = int(m.group(1)) if m else 0
        return _fallback_score(score)


def _fallback_score(score=0) -> dict:
    return {
        "score": score, "reasoning": "AI scoring failed",
        "phone": "", "email": "", "skills": [], "pros": [], "cons": [],
    }