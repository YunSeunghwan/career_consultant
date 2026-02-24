"""
Output Generator: 갭 분석 결과를 design.md의 [Expected Output Action]에 맞게 포맷팅
"""
from src.models import JobDescription, Persona, GapAnalysisResult


def generate_report(jd: JobDescription, persona: Persona, result: GapAnalysisResult) -> str:
    bar = "=" * 60
    section = "-" * 60

    lines = [
        bar,
        f"  Career Gap Analysis Report",
        f"  {persona.name} → {jd.position} @ {jd.company}",
        bar,
        "",
        f"  종합 적합도 점수: {result.overall_score * 100:.1f} / 100",
        "",
        section,
        "  [강점 - 지금 당장 어필할 수 있는 카드]",
        section,
    ]
    for i, s in enumerate(result.strengths, 1):
        lines.append(f"  {i}. {s}")

    lines += [
        "",
        section,
        "  [약점 - 최우선 보완 과제]",
        section,
    ]
    for i, w in enumerate(result.weaknesses, 1):
        lines.append(f"  {i}. {w}")

    lines += [
        "",
        section,
        "  [현재 무기 재정의] (단순 '공부하세요'를 넘어서)",
        section,
    ]
    for i, weapon in enumerate(result.weapons, 1):
        lines.append(f"  {i}. {weapon}")

    lines += [
        "",
        bar,
        "  [Output 1] 지금 당장 시작할 수 있는 사이드 프로젝트 제안",
        bar,
        _side_project_proposal(persona, jd),
        "",
        bar,
        "  [Output 2] 이직 시 가장 팔릴 만한 경험 키워드",
        bar,
        _experience_keywords(persona, jd),
        "",
        bar,
        "  [Output 3] 기술적 도태를 막기 위한 1개월 단위 로드맵",
        bar,
        _growth_roadmap(result),
        "",
        bar,
    ]
    return "\n".join(lines)


def _side_project_proposal(persona: Persona, jd: JobDescription) -> str:
    return (
        f"\n"
        f"  프로젝트명: SCM-Agent (LangGraph 기반 공급망 최적화 AI 에이전트)\n"
        f"\n"
        f"  개요:\n"
        f"    {persona.company}에서 다루는 SCM 데이터(재고/발주/납기 등)를\n"
        f"    LangGraph로 모델링한 간단한 에이전트에게 '공급망 이상 감지'\n"
        f"    태스크를 수행시키는 토이 프로젝트.\n"
        f"\n"
        f"  사용 스택: Python + LangGraph + ChromaDB (로컬 RAG) + Streamlit(UI)\n"
        f"\n"
        f"  핵심 포인트:\n"
        f"    - JD에서 요구하는 기술({', '.join(jd.technical_requirements[:4])})을\n"
        f"      {persona.major} 출신의 도메인 전문가가 직접 구현한다는 스토리\n"
        f"    - 주말 2-3회, 각 2-3시간 투자면 한 달 내 v0.1 완성 가능"
    )


def _experience_keywords(persona: Persona, jd: JobDescription) -> str:
    return (
        f"\n"
        f"  1. '{persona.university} 물리학 석사 + SCM 자동화' 조합\n"
        f"     → JD가 명시한 '기초 과학 전공 + SCM 도메인 지식'을 동시에 충족하는\n"
        f"       희소한 프로필. 이 조합 자체가 채용 차별화 포인트.\n"
        f"\n"
        f"  2. '복잡계 모델링 → 공급망 최적화' 경험\n"
        f"     → 텐서 네트워크 연구 경험을 AI 에이전트의 상태 공간 설계 능력으로 포지셔닝.\n"
        f"\n"
        f"  3. 'DX 자동화 스크립트' → '도메인 특화 AI 데이터셋 제작 능력'\n"
        f"     → 현업 자동화 경험을 단순 코딩이 아닌,\n"
        f"       LLM이 학습할 수 있는 고품질 도메인 데이터 생성 역량으로 재해석."
    )


def _growth_roadmap(result: GapAnalysisResult) -> str:
    return (
        f"\n"
        f"  Month 1: LangGraph 기초 및 첫 에이전트 구현\n"
        f"    - LangGraph 공식 튜토리얼 완주 (GitHub: langchain-ai/langgraph)\n"
        f"    - 간단한 ReAct 에이전트 직접 구현 (SCM 규칙 기반 판단 로직)\n"
        f"    - 목표: '에이전트가 뭔지 코드로 안다' 수준\n"
        f"\n"
        f"  Month 2: RAG 시스템 연동\n"
        f"    - ChromaDB 로컬 설치 + 사내 문서/규정 임베딩\n"
        f"    - 에이전트에 검색 도구(Retrieval Tool) 연결\n"
        f"    - 목표: 사이드 프로젝트 v0.1 배포 (GitHub + Streamlit Cloud)\n"
        f"\n"
        f"  Month 3: 포트폴리오 완성 + 지원 준비\n"
        f"    - GitHub README 한영 작성, 데모 영상 제작\n"
        f"    - 이력서에 '무기 키워드' 반영 (Output 2 기반)\n"
        f"    - 목표: 최소 3개 JD에 맞춤 지원서 작성 완료"
    )
