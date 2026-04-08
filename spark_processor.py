"""
spark_processor.py
Scores resumes sequentially (Ollama handles one at a time reliably),
then uses PySpark for sorting and top-N selection.
"""

from typing import List, Dict, Any
from pyspark.sql import SparkSession, Row
from pyspark.sql.functions import col
import re

def _extract_email(text: str) -> str:
    match = re.search(r'[\w.+-]+@[\w-]+\.[a-zA-Z]{2,}', text)
    return match.group(0) if match else ""

def _extract_phone(text: str) -> str:
    match = re.search(r'(\+?1[\s.-]?)?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}', text)
    return match.group(0).strip() if match else ""


def get_spark() -> SparkSession:
    return (
        SparkSession.builder
        .appName("ResumeFilter")
        .master("local[*]")
        .config("spark.driver.memory", "2g")
        .config("spark.ui.enabled", "false")
        .getOrCreate()
    )


def rank_resumes_with_spark(
    job_description: str,
    resumes: List[Dict[str, Any]],
    top_n: int = 5,
) -> List[Dict[str, Any]]:

    from ai_scorer import score_resume_against_job

    scored = []
    for r in resumes:
        print(f"  Scoring: {r.get('candidate_name', '?')}")
        result = score_resume_against_job(job_description, r.get("content", ""))

        # Prefer email from resume content over stored email
        content = r.get("content", "")
        extracted_email = _extract_email(content) or r.get("email", "")
        extracted_phone = _extract_phone(content)

        

        scored.append({
            "resume_id":      r["_id"],
            "candidate_name": r.get("candidate_name", "Unknown"),
            "email":          extracted_email,
            "phone":          extracted_phone,
            "score":          int(result.get("score", 0)),
            "reasoning":      result.get("reasoning", ""),
            "skills":         result.get("skills", []),
            "pros":           result.get("pros", []),
            "cons":           result.get("cons", []),
            "resume_snippet": (r.get("content", ""))[:300] + "…",
        })

    # Use Spark to sort and take top-N
    spark = get_spark()
    df = spark.createDataFrame([
        Row(
            resume_id=s["resume_id"],
            candidate_name=s["candidate_name"],
            score=s["score"],
        )
        for s in scored
    ])

    top_ids = [
        row["resume_id"]
        for row in df.orderBy(col("score").desc()).limit(top_n).collect()
    ]

    # Return full data in ranked order
    scored_map = {s["resume_id"]: s for s in scored}
    return [scored_map[rid] for rid in top_ids if rid in scored_map]