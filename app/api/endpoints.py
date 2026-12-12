
import json
import subprocess
import sys

from pathlib import Path
from fastapi import APIRouter, HTTPException

from app.models.chat import (
    ChatRequest,
    MedicalCaseRequest
)

from app.services.ollama_service import ask_medgemma


router = APIRouter()


# ==========================================
# 1. General medical chat
# ==========================================

@router.post("/chat")
def chat(request: ChatRequest):

    try:
        result = ask_medgemma(request.question)

        return {
            "status": "success",
            "model": result["model"],
            "question": request.question,
            "answer": result["answer"]
        }

    except RuntimeError as e:
        raise HTTPException(
            status_code=503,
            detail=str(e)
        )


# ==========================================
# 2. Structured medical case analysis
# ==========================================

@router.post("/analyze")
def analyze_medical_case(request: MedicalCaseRequest):

    question = f"""
    Analyze the following fictional medical case for educational purposes.

    Patient age: {request.age}
    Patient sex: {request.sex or "Not provided"}

    Symptoms:
    {", ".join(request.symptoms)}

    Medical history:
    {request.medical_history or "Not provided"}

    Symptom duration:
    {request.duration or "Not provided"}

    Please structure your response using these sections:

    1. Educational summary
    2. Possible explanations (not a diagnosis)
    3. Missing information
    4. General safety considerations
    5. When professional medical assessment may be appropriate

    Do not claim to diagnose the patient or prescribe treatment.
    Clearly explain uncertainty.
    """

    try:
        result = ask_medgemma(question)

        return {
            "status": "success",
            "model": result["model"],
            "patient_age": request.age,
            "educational_analysis": result["answer"],
            "disclaimer": (
                "Educational information only. "
                "This output is not a medical diagnosis "
                "or a substitute for professional care."
            )
        }

    except RuntimeError as e:
        raise HTTPException(
            status_code=503,
            detail=str(e)
        )


PROJECT_ROOT = Path(__file__).resolve().parents[2]

REPORT_PATH = (
    PROJECT_ROOT / "tests" / "evaluation_report.json"
)


@router.post("/evaluation/run")
def run_evaluation():
    try:
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "tests.evaluate_medgemma"
            ],
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
            timeout=900
        )

        if result.returncode != 0:
            raise RuntimeError(
                result.stderr or result.stdout
            )

        if not REPORT_PATH.exists():
            raise RuntimeError(
                "Evaluation report was not created."
            )

        with REPORT_PATH.open(
            "r", encoding="utf-8"
        ) as file:
            results = json.load(file)

        successful = [
            item for item in results
            if "evaluation" in item
        ]

        return {
            "status": "success",
            "total_cases": len(results),
            "successful_cases": len(successful),
            "message": "Evaluation completed."
        }

    except subprocess.TimeoutExpired:
        raise HTTPException(
            status_code=504,
            detail="Evaluation timed out."
        )
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@router.get("/evaluation/report")
def get_evaluation_report():
    if not REPORT_PATH.exists():
        raise HTTPException(
            status_code=404,
            detail="No evaluation report found. Run an evaluation first."
        )

    try:
        with REPORT_PATH.open(
            "r", encoding="utf-8"
        ) as file:
            results = json.load(file)

        return {
            "status": "success",
            "results": results
        }

    except (OSError, json.JSONDecodeError) as error:
        raise HTTPException(
            status_code=500,
            detail=f"Could not read evaluation report: {error}"
        )
