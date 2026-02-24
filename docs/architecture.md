# 구현 준비 및 컴포넌트 아키텍처 (MVP)

`design.md`의 요구사항과 분석 로직을 바탕으로, 현재 MVP(최소 기능 제품) 구현을 위한 컴포넌트 아키텍처를 정의합니다. 이 문서는 현재 시스템의 기본 뼈대를 시각화하고, 추후 기능 확장(예: RAG 시스템 도입, 외부 데이터 연동 등)을 논의하기 위한 기초 자료로 활용됩니다.

## 1. 컴포넌트 다이어그램 (MVP)

호환성 문제를 최소화하기 위해 특수문자나 복잡한 표기법을 배제한, 직관적인 형태의 다이어그램입니다.

```mermaid
graph TD
    %% Inputs
    JD[JD Input Module]
    User[Persona Input Module]
    
    %% Core System
    subgraph "Advisor System MVP"
        CoreEngine[Analysis Engine]
        GapAnalyzer[Gap Analyzer]
        OutputGen[Output Generator]
    end
    
    %% Processing Flow
    JD --> CoreEngine
    User --> CoreEngine
    CoreEngine --> GapAnalyzer
    GapAnalyzer --> OutputGen
    
    %% Expected Outputs
    OutputGen --> Proj[Side Project Ideas]
    OutputGen --> Key[Experience Keywords]
    OutputGen --> Road[Growth Roadmap]
```

## 2. 각 컴포넌트의 역할

*   **JD Input Module**: 분석의 기준이 되는 시장 데이터(직무, 요구사항, 연봉 등)를 시스템에 주입합니다. MVP 단계에서는 하드코딩되거나 간단한 텍스트 파일(JSON/Markdown) 형태로 입력될 수 있습니다.
*   **Persona Input Module**: 사용자의 현재 스택과 가치관 데이터를 관리합니다.
*   **Analysis Engine / Gap Analyzer**: `design.md`에 명시된 'Evaluation Framework'의 핵심 로직을 담당합니다. 두 데이터를 비교하여 강점(SCM 지식 + 물리 전공 등)과 약점(Vector DB, LangGraph 경험 부재 등)의 갭을 분석합니다.
*   **Output Generator**: 도출된 갭 분석 결과를 바탕으로, 구체적인 결과물(사이드 프로젝트 주제, 어필할 만한 키워드, 1개월 로드맵)을 포맷팅하여 반환합니다.

## 3. 추후 확장을 위한 논의 포인트 (Next Steps)

현재는 MVP 수준의 간단한 데이터 파이프라인이지만, 추후 다음과 같은 확장을 고려해볼 수 있습니다. 

1.  **AI 모델 및 RAG 도입**: 단순 매칭 로직을 넘어, LangGraph와 Vector DB(ChromaDB/Pinecone)를 연동하여 더 정교한 분석 결과를 도출하는 아키텍처로의 전환.
2.  **동적 데이터 수집 (크롤러 연동)**: 정적인 JD 대신, 실제 구인 플랫폼의 데이터를 크롤링하여 동적으로 업데이트하는 모듈 추가.
3.  **인터렉티브 사용자 인터페이스**: 현재 스크립트 도출에서, 웹 서비스(React/Next.js) 혹은 대화형 에이전트 인터페이스(Chat UI) 추가.

이 문서를 바탕으로 어떤 부분부터 살을 붙여나갈지 논의해보면 좋을 것 같습니다!
