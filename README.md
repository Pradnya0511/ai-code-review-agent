
AI Code Review Agent

A Python-based code review service using FastAPI, Pylint and Bandit.

1. Project Overview

AI Code Review Agent is an application that analyzes submitted Python source code and identifies potential programming errors, code-quality issues and common security risks.

The application uses static analysis to inspect source code without executing it. It generates a structured JSON report containing findings, severity, priority, line numbers and suggestions.

2. Project Objective

The main objective is to help developers:

- Identify potential code-quality issues.
- Detect common security vulnerabilities.
- Improve Python coding practices.
- Understand and prioritize detected issues.
- Receive useful suggestions for improvement.

3. Technologies Used

- Python: Main programming language.
- FastAPI: Framework for building REST APIs.
- Pylint: Checks Python code quality.
- Bandit: Detects common security-risk patterns.
- Uvicorn: Runs the FastAPI application.
- Pydantic: Validates incoming request data.
- JSON: Exchanges structured data.

4. Features

- Accepts Python source code through a REST API.
- Performs static code analysis using Pylint.
- Performs security scanning using Bandit.
- Identifies potential code-quality and security issues.
- Assigns priorities: High, Medium and Low.
- Provides issue descriptions and line numbers.
- Generates structured JSON reports.
- Includes error handling.
- Uses temporary files for code analysis and cleans them up afterward.

5. Project Structure

ai-code-review-agent/
│
├── app/
│   ├── __init__.py
│   └── main.py
│
├── examples/
│   └── sample_report.json
│
├── requirements.txt
│
└── README.md

6. Installation and Setup

Step 1: Clone the repository

https://github.com/Pradnya0511/ai-code-review-agent

Step 2: Open the project folder

cd ai-code-review-agent

Step 3: Create a virtual environment

python -m venv .venv

Step 4: Activate the virtual environment

Windows PowerShell:

.\.venv\Scripts\Activate.ps1

Step 5: Install dependencies

pip install -r requirements.txt

7. Run the Application

Start the FastAPI server:

uvicorn app.main:app --reload

Open the following URLs:

- Application: http://127.0.0.1:8000/
- API Documentation: http://127.0.0.1:8000/docs

8. API Endpoint

POST /review

This endpoint accepts Python source code and returns a code-review report.

Example Request:

{
  "filename": "example.py",
  "code": "print('Hello World')"
}

Example Response Structure:

{
  "filename": "example.py",
  "findings_count": 0,
  "summary": {
    "high": 0,
    "medium": 0,
    "low": 0
  },
  "findings": [],
  "note": "Static analysis only. Submitted code was not executed."
}

The actual results depend on the submitted code and installed analysis-tool versions.

9. How It Works

1. User submits Python source code.
2. FastAPI receives the request.
3. Pylint checks code quality.
4. Bandit scans for security risks.
5. The application combines the findings.
6. Findings are assigned priorities.
7. A JSON report is generated and returned.

10. Safety

- Submitted Python code is analyzed as text.
- The application does not execute submitted code.
- Temporary files are deleted after analysis.
- This project is a learning project and not a complete security audit.

11. Limitations

- Static analysis cannot guarantee that code is completely bug-free.
- False positives may occur.
- Priority assignment uses simplified rules.
- The current version does not automatically rewrite submitted code.

12. Future Improvements

- Add automated testing.
- Implement user authentication.
- Add API rate limiting.
- Improve security controls.
- Add optional LLM integration to explain findings in simple language.
- Improve report generation.

13. Conclusion

AI Code Review Agent provides an automated way to review Python source code using static analysis tools.

It combines Pylint and Bandit to identify potential code-quality issues and security risks and generates a structured report to help developers improve their code.

Project Status: Completed learning project.