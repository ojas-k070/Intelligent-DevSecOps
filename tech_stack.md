# 🛠️ Technology Stack Overview: Intelligent DevSecOps

This document outlines the technologies, libraries, and frameworks powering the **Intelligent DevSecOps** platform, divided into the **Frontend** and **Backend** tiers.

## 🚀 Core Stack At A Glance
* **Frontend**: HTML5, Vanilla JavaScript, CSS3, Tailwind CSS
* **Backend**: Python (Flask, Flask-SocketIO)
* **Database**: SQLite
* **AI Analysis Engine**: OpenRouter API (LLM Integration)

---

## 🎨 Frontend Stack

The user interface is designed as an interactive, high-performance, glassmorphic terminal dashboard. It is implemented using vanilla web technologies enhanced with utility styling and interactive graphic engines.

### 1. Core Web Standards
* **HTML5**: Semantic document structure.
* **Vanilla JavaScript (ES6+)**: Core client-side execution, handling user interactions, DOM updates, network fetches, and canvas rendering.

### 2. Styling & Layout
* **Tailwind CSS v3** (via CDN): Utility-first styling framework for grid layouts, flexboxes, margins, padding, and responsive screen scaling.
* **Vanilla CSS3**: 
  * Custom layout variables defining modern glassmorphic designs (translucent cards, heavy background blur, glow colors).
  * Keyframe animations for telemetry dashboard states (scanlines, text-glitch effects, pulsing state-indicators, fade-up cards).
  * Webkit scrollbar customization for themed styling.

### 3. Typography & Icons
* **Google Fonts API**:
  * *Space Grotesk*: Futuristic typography used for headers and structural labels.
  * *Outfit*: Clean sans-serif typography used for readability in descriptions and paragraphs.
  * *JetBrains Mono*: Monospace font for logs, code panels, and terminal outputs.
* **Font Awesome v6.4.0** (via CDN): Icon graphics used throughout buttons, tabs, modal dialogs, and vulnerability cards.

### 4. Interactive Graphic Engines
* **HTML5 Canvas API**:
  * **Dynamic Particle System**: Floating, interactive particle background running on the landing screen, supporting mouse tracking, hover animations, and mobile touch events.
  * **Score Progression Graph**: Custom-rendered vector graph illustrating real-time historical risk progression using custom line segments, linear gradient fills, color-coded node points, and dynamically calculated axes.

### 5. Client-Side Authorization
* **Web LocalStorage API**: Persistent, client-side caching of stateless JSON Web Tokens (JWT) for user sessions.

---

## ⚙️ Backend Stack

The backend handles multi-modal input processing, static file scanning, real-time status streaming, database storage, and AI-driven vulnerability classification.

### 1. Language & Execution Environment
* **Python 3.9+**: Primary language runtime.
* **Standard Python Packages**:
  * `uuid` (unique ID generation for scans and sessions)
  * `re` (regex patterns for static vulnerability checks)
  * `json` (data serializing and API parsing)
  * `threading` (local thread context isolation)
  * `datetime` (UTC logging and timestamps)

### 2. Core Server & API Layer
* **Flask**: Micro WSGI web application framework defining router paths, API controllers, and template loading.
* **Flask-CORS**: Cross-Origin Resource Sharing handling, allowing endpoints to be consumed by external client runtimes (e.g. Flutter mobile app).

### 3. Real-Time Telemetry Pipeline
* **Flask-SocketIO**: WebSocket abstraction library providing bidirectional, real-time message exchange between client interfaces and execution processes.
* **Eventlet**: Concurrent, asynchronous networking library providing production-ready green threading for high-concurrency event loops (streaming scan progress character-by-character).

### 4. Auditing & AI Engines
* **OpenRouter API** (`"openrouter/auto"` LLM model): Deep-neural processing layer queried via Python's HTTP `requests` library to classify complex logic flows, OWASP taxonomy mapping, and write fixed-code remediation diffs.
* **StaticVulnerabilityScanner**: Custom static analysis (SAST) regex engine executing rapid initial vulnerability syntax checks.
* **GitPython**: Git repository management wrapper to handle cloning of target repositories from GitHub/GitLab.
* **Pygments**: Syntax highlighting library used for code parsing.

### 5. Persistence Database
* **SQLite 3**: Local, serverless relational database managed via Python's built-in `sqlite3` library.
* **Database Optimization**:
  * **Write-Ahead Logging (WAL)**: Enabled via `PRAGMA journal_mode=WAL` for concurrent write-and-read database actions.
  * **Referential Integrity**: Enabled via `PRAGMA foreign_keys=ON` for relational scan/user mappings.

### 6. Authentication & Security
* **PyJWT**: Python JSON Web Token generator and encoder for stateless authorization.
* **Werkzeug Security Utilities**: Password hashing and verification algorithms (`generate_password_hash` and `check_password_hash`).

### 7. Utilities & Infrastructure
* **python-dotenv**: Configuration loader to ingest security credentials and API keys from `.env`.
* **pandas**: Tabular data manipulation and structure engine.
* **rich**: Terminal formatting library for rich backend console debugging.
* **pytest**: Testing suite framework.
* **gunicorn**: Production-ready WSGI HTTP server configuration for cloud deployment.
