#!/usr/bin/env python3
"""
MVP Career Advisor - Entry Point

usage:
    python main.py
    python main.py --jd data/jd.json --persona data/persona.json
"""
import json
import argparse
from pathlib import Path

from src.models import JobDescription, Persona
from src import gap_analyzer, output_generator


def load_json(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    parser = argparse.ArgumentParser(description="Career Advisor MVP")
    parser.add_argument(
        "--jd",
        default="data/jd.json",
        help="JD 데이터 경로 (default: data/jd.json)",
    )
    parser.add_argument(
        "--persona",
        default="data/persona.json",
        help="Persona 데이터 경로 (default: data/persona.json)",
    )
    args = parser.parse_args()

    # 1. 데이터 로드
    jd = JobDescription.from_dict(load_json(args.jd))
    persona = Persona.from_dict(load_json(args.persona))

    # 2. 갭 분석
    result = gap_analyzer.analyze(jd, persona)

    # 3. 리포트 출력
    report = output_generator.generate_report(jd, persona, result)
    print(report)


if __name__ == "__main__":
    main()
