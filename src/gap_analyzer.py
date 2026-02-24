"""
Gap Analyzer (design.md Evaluation Framework 기반)

[Gap Analysis Rules]
1. Match Score: SCM 도메인 지식 + 물리 전공 조합을 가장 높은 가점으로 평가
2. Weakness Trace: LangGraph, Vector DB 경험 부재를 약점으로 도출
3. Reality Check: 단순 "공부하세요"가 아닌, 현재 업무에서 추출할 수 있는 '무기'를 먼저 정의
"""
from src.models import JobDescription, Persona, GapAnalysisResult


# ──────────────────────────────────────────────
# 매칭 가중치 (design.md Rule 1 반영)
# ──────────────────────────────────────────────
MATCH_WEIGHTS = {
    "scm_domain": 0.35,       # SCM 도메인 경험 (최고 가중치)
    "stem_academic": 0.25,    # 이공계 학문적 배경 (물리 전공)
    "python": 0.15,           # Python 기술 스택
    "ml_basics": 0.10,        # ML 기초
    "agent_tech": 0.10,       # LangGraph 등 에이전트 기술
    "vector_db": 0.05,        # Vector DB 경험
}

# 보완이 필요한 기술 목록 (JD 필수 기술 vs. 현재 스택 비교용)
ADVANCED_TECH_REQUIRED = ["LangGraph", "ChromaDB", "Pinecone", "Vector Database", "PyTorch"]


def analyze(jd: JobDescription, persona: Persona) -> GapAnalysisResult:
    result = GapAnalysisResult()

    # ── 1. 각 항목별 매칭 점수 계산 ──
    scores = {}

    # SCM 도메인 경험
    scm_overlap = _check_overlap(jd.domain_requirements, persona.tech_stack + [persona.title])
    scores["scm_domain"] = 1.0 if scm_overlap else 0.3

    # STEM 학문적 배경
    stem_overlap = _check_overlap(jd.academic_requirements, [persona.major, persona.research])
    scores["stem_academic"] = 1.0 if stem_overlap else 0.2

    # Python 스택
    scores["python"] = 1.0 if _has_skill("Python", persona.tech_stack) else 0.0

    # ML 기초
    scores["ml_basics"] = 0.7 if _has_skill("Machine Learning", persona.tech_stack) else 0.0

    # 에이전트 기술 (LangGraph 등) – 현재 없음
    agent_skills = [s for s in ADVANCED_TECH_REQUIRED if "Lang" in s or "Graph" in s]
    scores["agent_tech"] = 1.0 if _check_overlap(agent_skills, persona.tech_stack) else 0.0

    # Vector DB – 현재 없음
    vdb_skills = [s for s in ADVANCED_TECH_REQUIRED if "DB" in s or "Pinecone" in s or "Chroma" in s]
    scores["vector_db"] = 1.0 if _check_overlap(vdb_skills, persona.tech_stack) else 0.0

    result.match_scores = scores

    # ── 2. 종합 점수 ──
    result.overall_score = sum(
        scores[k] * MATCH_WEIGHTS[k] for k in scores
    )

    # ── 3. 강점 도출 (Rule 1) ──
    if scores["scm_domain"] >= 0.9:
        result.strengths.append(
            f"SCM 도메인 실무 경험({persona.years_of_experience}년차): "
            f"JD의 핵심 도메인 요구사항과 직접 매칭"
        )
    if scores["stem_academic"] >= 0.9:
        result.strengths.append(
            f"{persona.university} {persona.major} 석사 (연구: {persona.research}): "
            f"Complex System 이해도 필수 조건 충족 – JD 최고 가점 요소"
        )
    if scores["python"] >= 0.9:
        result.strengths.append("Python 메인 언어: 기술 스택 핵심 일치")
    if scores["ml_basics"] >= 0.5:
        result.strengths.append("ML 기초 보유: 에이전트 아키텍처 학습 진입장벽 낮음")

    # ── 4. 약점 도출 (Rule 2) ──
    if scores["agent_tech"] == 0.0:
        result.weaknesses.append(
            "LangGraph / AI Agent 아키텍처 경험 부재: "
            "JD의 핵심 기술 요구사항 – 최우선 보완 과제"
        )
    if scores["vector_db"] == 0.0:
        result.weaknesses.append(
            "Vector DB (ChromaDB / Pinecone) 경험 없음: "
            "RAG 시스템 구축을 위한 필수 요소"
        )

    # ── 5. 현재 무기 정의 (Rule 3) ──
    result.weapons = [
        f"현재 업무의 자동화 스크립트/데이터 파이프라인 → "
        f"'SCM 도메인 LLM 학습 데이터셋' 제작 능력으로 재포지셔닝",
        f"{persona.research} 연구 경험 → "
        f"AI 모델의 수학적 원리 이해 능력으로 어필 가능",
        "2년간 축적된 SCM 도메인 지식 → "
        "에이전트가 풀어야 할 실제 비즈니스 문제를 직접 정의할 수 있는 능력",
    ]

    return result


# ── 유틸 함수 ──
def _has_skill(skill: str, stack: list) -> bool:
    return any(skill.lower() in s.lower() for s in stack)


def _check_overlap(required: list, available: list) -> bool:
    avail_lower = [a.lower() for a in available]
    return any(r.lower() in avail_lower or any(r.lower() in a for a in avail_lower)
               for r in required)
