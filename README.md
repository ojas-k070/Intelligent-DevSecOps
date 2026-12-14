#  Intelligent DevSecOps
The Pipeline dashboard shows the live commit, the result of each release stage, and links to build and deployment reports.
<h3 align="center">CI/CD Automation for a Containerized Security Application</h3>

<p align="center">
Detect • Analyze • Remediate • Secure
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9+-blue"/>
  <img src="https://img.shields.io/badge/Flask-Backend-red"/>
  <img src="https://img.shields.io/badge/SocketIO-RealTime-green"/>
  <img src="https://img.shields.io/badge/TailwindCSS-Frontend-cyan"/>
  <img src="https://img.shields.io/badge/SQLite-Database-lightgrey"/>
  <img src="https://img.shields.io/badge/OpenRouter-LLM-orange"/>
</p>

---

##  Project Overview

Intelligent DevSecOps builds and tests each change in GitHub Actions, verifies the Docker image, and deploys tested commits from `main` to Render. The Pipeline dashboard displays the commit, build, security check, test, deployment, and rollback results. It links each run to its logs and reports.

Open the [live demo](https://intelligent-devsecops.onrender.com/) and select **Open pipeline**. The [deployment guide](deployment_guide.md) describes local Docker setup, cloud configuration, and rollback rehearsal.

Intelligent DevSecOps is an autonomous security intelligence platform that leverages Artificial Intelligence and Large Language Models to perform deep semantic code analysis, identify vulnerabilities, generate secure remediation code, and create interactive security reports.

Unlike traditional static analysis tools that rely on predefined rules and signatures, Intelligent DevSecOps understands the context of source code and can detect complex vulnerabilities that conventional scanners often miss.

---

# Application Preview

Run the app locally to view the landing page, scan dashboard, and reports.

---

#  Features

 AI-based semantic vulnerability detection
 Automated secure code remediation
 Real-time WebSocket terminal logs
 GitHub repository scanning
 File upload and code snippet analysis
 Interactive vulnerability reports
 CVSS severity analysis
 Secure code generation and diff comparison
 OWASP Top-10 vulnerability detection

---

#  Vulnerabilities Detected

* SQL Injection
* Command Injection
* Authentication Bypass
* Access Control Issues
* Hardcoded Secrets
* Credential Exposure
* Insecure Deserialization
* Buffer Overflows
* Race Conditions
* Cross-Site Scripting (XSS)
* Code Injection Vulnerabilities

---

# 🏗️ System Architecture

```text
User Input
     │
     ▼
Code Parser & Context Segmenter
     │
     ▼
AI Vulnerability Scanner
     │
     ▼
Remediation Engine
     │
     ▼
Report Generator
     │
     ▼
Dashboard & Terminal Logs
```

---

#  Tech Stack

| Category                | Technologies             |
| ----------------------- | ------------------------ |
| Backend                 | Python, Flask            |
| Real-Time Communication | Flask-SocketIO, Eventlet |
| AI Engine               | OpenRouter API           |
| Database                | SQLite                   |
| Frontend                | HTML, CSS, TailwindCSS   |
| Repository Management   | GitPython                |
| Reporting               | HTML Reports             |

---

# 📂 Project Structure

```bash
Codebase Vul analysis/ (Root Directory)
├── .gitignore                                 # Git rules ignoring caches, credentials, and logs
├── project_overview.md                        # Project documentation for ChatGPT
└── industry_project/
    ├── .env                                   # API Credentials & Config Keys (git-ignored)
    ├── sample_code/                           # Sample source scripts for evaluation
    │   ├── paste_169aea.py
    │   └── up_120a55_Assignmnet 11.cpp
    └── cyber_vuln_system/
        ├── __init__.py
        ├── app.py                             # Main Web Server entrypoint (SocketIO server)
        ├── api_routes.py                      # RESTful controller routing endpoints (API v2)
        ├── main.py                            # Core startup controller orchestration
        ├── database.py                        # DB initialization configuration
        ├── realtime.py                        # Real-time WebSocket event triggers
        ├── requirements.txt                   # Platform dependencies (Flask-SocketIO, Eventlet, etc.)
        ├── cyber_vuln.db                      # Local SQLite database engine (git-ignored)
        │
        ├── modules/                           # Custom analysis engines and SAST microservices
        │   ├── __init__.py
        │   ├── static_scanner.py              # Rule-based AST syntax and regex SAST engine
        │   ├── scan_service.py                # Orchestrator of code scanner sequences
        │   ├── ai_analyzer.py                 # LLM Integration and prompt builder service
        │   ├── risk_classifier.py             # Severity scorer and vulnerability impact analyzer
        │   ├── auth.py                        # User authentication and token validator module
        │   ├── audit_logger.py                # User activity and event logger module
        │   └── chart_formatter.py             # Format scan graphs & chart visualizations
        │
        ├── profile/                           # Core output formatting plugins
        │   ├── __init__.py
        │   ├── report_generator.py            # Generates compliance HTML audit reports
        │   └── code_generator.py              # Writes secure remediated file templates
        │
        │
        ├── templates/
        │   └── index.html                     # Full UI Frontend Dashboard with Canvas background
        │
        ├── sample_code/                       # Scoped sandbox for code uploads & git clones (git-ignored)
        └── reports/                           # Output directory for HTML audits & secure files (git-ignored)

```

---

# ⚙️ Installation & Setup

## Open the Local Project

```bash
# From the root of your local checkout
cd industry_project

```

## Create Virtual Environment

```bash
python -m venv venv
```

### Windows

```bash
venv\Scripts\activate
```

### Linux / macOS

```bash
source venv/bin/activate
```

---

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Configure Environment Variables

Create a `.env` file:

```env
OPENROUTER_API_KEY=your_openrouter_api_key
```

---

## Run Application

```bash
python app.py
```

Open:

```text
http://127.0.0.1:5000
```

Health check:

```text
http://127.0.0.1:5000/health
```

---

#  Workflow

1. User uploads source code or GitHub repository.
2. Repository is cloned and parsed.
3. Context segmenter extracts functions and variables.
4. AI engine scans for vulnerabilities.
5. Real-time logs are streamed to the dashboard.
6. Secure remediation code is generated.
7. Interactive HTML reports are created.
8. User downloads reports and fixed code.

---

#  Project Highlights

* Autonomous AI Security Auditor
* Real-Time Vulnerability Detection
* Automated Secure Code Generation
* Enterprise Security Reporting
* Developer-Friendly Interactive Dashboard
* Significantly Reduces Mean Time To Resolution (MTTR)

---

# 🚀 Future Enhancements


* Docker deployment
* Kubernetes integration
* CI/CD pipeline integration
* Email alert system
* Team collaboration dashboard
* Historical vulnerability analytics
* OWASP compliance scoring

---

#  Author

**Ojas Anand Kulkarni**

B.Tech Artificial Intelligence Student
VISHWAKARMA INSTITUTE OF TECHNOLOGY, PUNE-37, INDIA
GitHub: https://github.com/ojas-k070

---

# ⭐ Support

If you found this project useful:

⭐ Star this repository

🍴 Fork this repository

---


