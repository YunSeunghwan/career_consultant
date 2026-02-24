"""
Career Advisor - FastAPI Backend
POST /chat 에서 model 파라미터로 프로바이더 선택:
  - "gpt"    → OpenAI  (gpt-4o-mini)
  - "claude" → Anthropic (claude-3-5-haiku)
  - "gemini" → Google Gemini (gemini-2.0-flash)
"""
import json
import os
from pathlib import Path
from typing import Generator

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel
from dotenv import load_dotenv

from src.models import JobDescription, Persona
from src import gap_analyzer, output_generator

load_dotenv()

BASE_DIR = Path(__file__).parent
app = FastAPI(title="Career Advisor")

# ── 데이터 로드 & 갭 분석 (서버 시작 시 1회) ──
with open(BASE_DIR / "data" / "jd.json", encoding="utf-8") as f:
    jd = JobDescription.from_dict(json.load(f))
with open(BASE_DIR / "data" / "persona.json", encoding="utf-8") as f:
    persona = Persona.from_dict(json.load(f))

gap_result = gap_analyzer.analyze(jd, persona)
analysis_report = output_generator.generate_report(jd, persona, gap_result)

# ── 시스템 프롬프트 빌드 ──
SYSTEM_PROMPT = f"""당신은 커리어 전략 어드바이저입니다.
아래의 컨텍스트를 기반으로, 사용자에게 솔직하고 구체적인 커리어 조언을 제공하세요.

## Target JD
- Position: {jd.position} ({jd.domain} Domain)
- Company: {jd.company} | Location: {jd.location}
- Salary: {jd.salary_range}
- Technical Requirements: {', '.join(jd.technical_requirements)}
- Domain Requirements: {', '.join(jd.domain_requirements)}
- Academic Background Preferred: {', '.join(jd.academic_requirements)}

## User Persona: {persona.name}
- Current Role: {persona.title} at {persona.company} ({persona.years_of_experience}yr)
- Education: {persona.university} {persona.major} {persona.degree} (Research: {persona.research})
- Tech Stack: {', '.join(persona.tech_stack)}
- Core Values: {' / '.join(persona.core_values)}
- Pain Points: {' / '.join(persona.pain_points)}

## Pre-computed Gap Analysis
- Overall Match Score: {gap_result.overall_score * 100:.1f} / 100
- Strengths: {'; '.join(gap_result.strengths)}
- Weaknesses: {'; '.join(gap_result.weaknesses)}
- Current Weapons: {'; '.join(gap_result.weapons)}

## Advisor Rules
1. "공부하세요" 같은 추상적 조언 금지. 항상 구체적인 행동을 제시할 것.
2. 강점(SCM + 물리 전공 조합)을 먼저 인정하고, 약점 보완 전략을 현실적으로 제시할 것.
3. 단답형이 아닌, 논리적인 근거와 함께 조언할 것.
4. 답변은 한국어로 작성하되, 기술 용어는 원문 그대로 사용할 것.
"""


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 스트리밍 핸들러 (프로바이더별)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def stream_openai(messages: list, api_key: str) -> Generator:
    if not api_key:
        yield "⚠️ OpenAI API 키가 입력되지 않았습니다."
        return
    from openai import OpenAI
    client = OpenAI(api_key=api_key)
    with client.chat.completions.stream(
        model="gpt-4o-mini",
        messages=messages,
        max_tokens=1024,
    ) as s:
        for text in s.text_stream:
            yield text


def stream_claude(messages: list, api_key: str) -> Generator:
    if not api_key:
        yield "⚠️ Anthropic API 키가 입력되지 않았습니다."
        return
    import anthropic
    sys_msg = next((m["content"] for m in messages if m["role"] == "system"), "")
    chat_msgs = [m for m in messages if m["role"] != "system"]
    client = anthropic.Anthropic(api_key=api_key)
    with client.messages.stream(
        model="claude-3-5-haiku-20241022",
        system=sys_msg,
        messages=chat_msgs,
        max_tokens=1024,
    ) as s:
        for text in s.text_stream:
            yield text


def stream_gemini(messages: list, api_key: str) -> Generator:
    if not api_key:
        yield "⚠️ Google API 키가 입력되지 않았습니다."
        return
    import google.generativeai as genai
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(
        model_name="gemini-2.0-flash",
        system_instruction=next((m["content"] for m in messages if m["role"] == "system"), ""),
    )
    history = []
    chat_msgs = [m for m in messages if m["role"] != "system"]
    for m in chat_msgs[:-1]:
        history.append({
            "role": "model" if m["role"] == "assistant" else "user",
            "parts": [m["content"]],
        })
    last_user = chat_msgs[-1]["content"] if chat_msgs else ""
    chat = model.start_chat(history=history)
    response = chat.send_message(last_user, stream=True)
    for chunk in response:
        if chunk.text:
            yield chunk.text


PROVIDER_MAP = {
    "gpt": stream_openai,
    "claude": stream_claude,
    "gemini": stream_gemini,
}


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# API 엔드포인트
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class ChatRequest(BaseModel):
    message: str
    model: str = "gpt"
    api_key: str = ""          # UI에서 입력한 키 (없으면 env 폴백)
    history: list[dict] = []


@app.post("/chat")
async def chat(req: ChatRequest):
    # UI 입력 우선, 없으면 env 폴백
    key_env_map = {
        "gpt": "OPENAI_API_KEY",
        "claude": "ANTHROPIC_API_KEY",
        "gemini": "GOOGLE_API_KEY",
    }
    api_key = req.api_key or os.getenv(key_env_map.get(req.model, ""), "")

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend(req.history)
    messages.append({"role": "user", "content": req.message})

    provider = PROVIDER_MAP.get(req.model, stream_openai)

    return StreamingResponse(provider(messages, api_key), media_type="text/plain")


@app.get("/context")
async def get_context():
    return {
        "persona": persona.name,
        "position": jd.position,
        "company": jd.company,
        "salary": jd.salary_range,
        "score": round(gap_result.overall_score * 100, 1),
        "strengths": gap_result.strengths,
        "weaknesses": gap_result.weaknesses,
    }


# ── Static Files ──
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")


@app.get("/")
async def root():
    return FileResponse(BASE_DIR / "static" / "index.html")
