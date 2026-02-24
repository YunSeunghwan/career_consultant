"""
데이터 모델 정의 (design.md의 JD 및 Persona 구조를 반영)
"""
from dataclasses import dataclass, field
from typing import List


@dataclass
class JobDescription:
    position: str
    domain: str
    company: str
    location: str
    salary_range: str
    role_overview: List[str]
    technical_requirements: List[str]
    domain_requirements: List[str]
    academic_requirements: List[str]
    mindset: List[str]

    @classmethod
    def from_dict(cls, data: dict) -> "JobDescription":
        req = data.get("requirements", {})
        return cls(
            position=data.get("position", ""),
            domain=data.get("domain", ""),
            company=data.get("company", ""),
            location=data.get("location", ""),
            salary_range=data.get("salary_range", ""),
            role_overview=data.get("role_overview", []),
            technical_requirements=req.get("technical", []),
            domain_requirements=req.get("domain", []),
            academic_requirements=req.get("academic", []),
            mindset=req.get("mindset", []),
        )


@dataclass
class Persona:
    name: str
    title: str
    years_of_experience: int
    company: str
    degree: str
    major: str
    university: str
    research: str
    tech_stack: List[str]
    core_values: List[str]
    pain_points: List[str]

    @classmethod
    def from_dict(cls, data: dict) -> "Persona":
        edu = data.get("education", {})
        return cls(
            name=data.get("name", ""),
            title=data.get("title", ""),
            years_of_experience=data.get("years_of_experience", 0),
            company=data.get("company", ""),
            degree=edu.get("degree", ""),
            major=edu.get("major", ""),
            university=edu.get("university", ""),
            research=edu.get("research", ""),
            tech_stack=data.get("tech_stack", []),
            core_values=data.get("core_values", []),
            pain_points=data.get("pain_points", []),
        )


@dataclass
class GapAnalysisResult:
    match_scores: dict = field(default_factory=dict)
    strengths: List[str] = field(default_factory=list)
    weaknesses: List[str] = field(default_factory=list)
    weapons: List[str] = field(default_factory=list)
    overall_score: float = 0.0
