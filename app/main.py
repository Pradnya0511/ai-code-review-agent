import json
import os
import subprocess
import tempfile
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(
    title="AI Code Review Agent",
    description="Static analysis of Python code using Pylint and Bandit.",
    version="1.0.0",
)


class ReviewRequest(BaseModel):
    code: str = Field(min_length=1, max_length=50000)
    filename: str = Field(default="submitted_code.py", max_length=100)


def run_tool(command: list[str], timeout: int = 20) -> tuple[str, str, int]:
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        return result.stdout, result.stderr, result.returncode
    except subprocess.TimeoutExpired:
        return "", "Analysis tool timed out.", -1
    except FileNotFoundError:
        return "", f"Tool not found: {command[0]}. Install requirements.", -1


def priority_for(severity: str, confidence: str = "HIGH") -> str:
    if severity.upper() == "HIGH" and confidence.upper() != "LOW":
        return "high"
    if severity.upper() == "MEDIUM":
        return "medium"
    return "low"


def analyze_with_bandit(file_path: str) -> list[dict]:
    output, error, _ = run_tool(["bandit", "-f", "json", file_path])
    if not output.strip():
        return [
            {
                "tool": "bandit",
                "type": "tool_error",
                "severity": "unknown",
                "priority": "low",
                "message": error or "Bandit did not return a report.",
                "line": None,
                "suggestion": "Check that Bandit is installed and rerun the review.",
            }
        ]
    try:
        report = json.loads(output)
    except json.JSONDecodeError:
        return [
            {
                "tool": "bandit",
                "type": "tool_error",
                "severity": "unknown",
                "priority": "low",
                "message": "Could not parse Bandit output.",
                "line": None,
                "suggestion": "Check the Bandit version and output.",
            }
        ]
    findings = []
    for item in report.get("results", []):
        severity = item.get("issue_severity", "LOW").upper()
        confidence = item.get("issue_confidence", "LOW").upper()
        findings.append(
            {
                "tool": "bandit",
                "type": item.get("test_id", "security"),
                "severity": severity.lower(),
                "confidence": confidence.lower(),
                "priority": priority_for(severity, confidence),
                "message": item.get("issue_text", "Security pattern detected."),
                "line": item.get("line_number"),
                "suggestion": item.get(
                    "more_info", "Review this pattern and use a safer alternative."
                ),
            }
        )
    return findings


def analyze_with_pylint(file_path: str) -> list[dict]:
    output, error, _ = run_tool(
        ["pylint", "--output-format=json", "--score=n", file_path]
    )
    try:
        messages = json.loads(output or "[]")
    except json.JSONDecodeError:
        return [
            {
                "tool": "pylint",
                "type": "tool_error",
                "severity": "unknown",
                "priority": "low",
                "message": error or "Could not parse Pylint output.",
                "line": None,
                "suggestion": "Check the Pylint installation and rerun the review.",
            }
        ]
    findings = []
    for item in messages:
        msg_type = item.get("type", "info")
        severity = (
            "high"
            if msg_type == "error"
            else ("medium" if msg_type in ("warning", "fatal") else "low")
        )
        findings.append(
            {
                "tool": "pylint",
                "type": item.get("message-id", msg_type),
                "severity": severity,
                "priority": severity,
                "message": item.get("message", "Code quality issue."),
                "line": item.get("line"),
                "suggestion": item.get("message", "Review the reported code."),
            }
        )
    return findings


@app.get("/")
def home():
    return {"message": "AI Code Review Agent is running"}


@app.post("/review")
def review_code(request: ReviewRequest):
    safe_name = Path(request.filename).name
    if not safe_name.endswith(".py"):
        raise HTTPException(
            status_code=400, detail="Only .py filenames are accepted."
        )

    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".py", encoding="utf-8", newline="", delete=False
        ) as temp_file:
            temp_file.write(request.code)
            temp_path = temp_file.name

        findings = analyze_with_bandit(temp_path) + analyze_with_pylint(temp_path)
        order = {"high": 0, "medium": 1, "low": 2}
        findings.sort(key=lambda item: order.get(item["priority"], 3))

        return {
            "filename": safe_name,
            "findings_count": len(findings),
            "summary": {
                "high": sum(f["priority"] == "high" for f in findings),
                "medium": sum(f["priority"] == "medium" for f in findings),
                "low": sum(f["priority"] == "low" for f in findings),
            },
            "findings": findings,
            "note": "Static analysis only. Submitted code was not executed.",
        }
    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)