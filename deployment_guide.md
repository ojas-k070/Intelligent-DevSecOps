# 🚀 Deployment Handover Guide: Intelligent DevSecOps

This document contains all the necessary instructions, environment configurations, and exact dependency versions required to successfully deploy the **Intelligent DevSecOps** application to a production server (such as BigRock or other hosting environments).

---

## Run locally with Docker

Start Docker with Linux containers enabled and run these commands from the repository root.

```console
docker build -t intelligent-devsecops ./industry_project/cyber_vuln_system
docker run -d --name intelligent-devsecops -p 127.0.0.1:8080:5000 intelligent-devsecops
```

Open [the application](http://127.0.0.1:8080/) and [the health endpoint](http://127.0.0.1:8080/health). The health endpoint returns HTTP 200 with `{"status":"ok"}` once the app is serving requests.

To pass settings from a local file, add `--env-file ./industry_project/cyber_vuln_system/.env` before the image name in the run command. The UI and health endpoint work without an OpenRouter key. Set `OPENROUTER_API_KEY` to enable AI-assisted analysis and `CYBER_VULN_SECRET_KEY` to use a custom JWT signing secret. If you change `PORT`, update the container-side port in the port mapping.

The image starts with a fresh SQLite database. Database changes and generated reports survive stopping and restarting that container. Removing the container removes its writable data.

## Deploy to Render

GitHub Actions deploys the tested commit on `main` to the project's Render service. Render builds its Docker image from that commit. The workflow waits for Render to mark the deployment live and verifies that the public `/health` endpoint identifies the requested commit. If a live release fails verification, the workflow requests a rollback to the previous live deploy and verifies that the restored service responds.

1. Connect the repo to the Render Web Service. Use Docker, branch `main`, root directory `industry_project/cyber_vuln_system`, and health check path `/health`. Set Render's Auto-Deploy setting to **Off**.
2. In the service's **Environment** settings, set `CYBER_VULN_SECRET_KEY` to a random secret of at least 32 characters, `CYBER_VULN_ADMIN_PASSWORD` to an initial password of at least 16 characters, and `PIPELINE_GITHUB_REPOSITORY` to `ojas-k070/Intelligent-DevSecOps`.
3. Store the Render API key in GitHub Actions as the repository or `production` environment secret `RENDER_API_KEY`. Push to `main` or run **DevSecOps CI** manually on that branch.
4. Review the deployment and rollback steps and the `deploy-results` artifact. Open the public service and check the Pipeline tab.

SQLite and generated reports on Render Free can be lost when the service restarts or redeploys. CI and deployment reports remain in GitHub throughout their configured retention periods.

The web scanner can run static checks without an OpenRouter key. Set `OPENROUTER_API_KEY` in Render's Environment settings to enable AI-assisted analysis for Raw Code and File scans. The default model is `openrouter/free`. Set `OPENROUTER_MODEL` to choose a different model. GitHub scans use static checks across supported files to avoid waiting for a separate AI request for each file. Static-only reports contain rule findings without generated replacement code.

### Rehearse a live rollback

After a healthy release, run **DevSecOps CI** on `main` with **Rehearse rollback using the already-live commit** enabled. A tag beginning with `rollback-rehearsal-` on the current live `main` commit also triggers the rehearsal. The workflow verifies that the same commit is already healthy, redeploys it as a separate candidate, and deliberately rejects it after verification. It then calls Render's rollback API and checks which commit the restored service serves. The deployment step is expected to fail and the rollback step should pass. The dashboard identifies the run as a rollback rehearsal.

## Optional VM release rehearsal

The standalone `scripts/deploy.sh` can rehearse the deployment and rollback flow with Docker, Bash, and curl. Load the image as `intelligent-devsecops:<commit-sha>`, create `/etc/intelligent-devsecops/app.env` with the JWT secret and initial admin password, then run `bash scripts/deploy.sh <commit-sha>`. The script serves the container on `127.0.0.1:8080` by default.

The script stops the current container before starting the tested image on the same port. It checks Docker's health status and the VM's published health endpoint before accepting the release. If startup or health fails, it removes the candidate and restarts the previous container. Docker volumes preserve the SQLite database and generated reports across releases. This single-VM configuration has a brief interruption during deployment. Future database schema changes must remain compatible with the previous application version for rollback.

## Connect the pipeline dashboard

Set `PIPELINE_GITHUB_REPOSITORY=owner/repository` in the app's environment. For a private repository, also set `PIPELINE_GITHUB_TOKEN` to a fine-grained token scoped to that repository with **Actions: Read** permission. Keep the token in the server's environment file. Public repositories can use the dashboard without a token, subject to GitHub's unauthenticated rate limit.

After starting the app with those settings, sign in as an administrator and open **Pipeline**. Select one of the latest ten CI runs to see its commit, stage results, and links to GitHub logs and reports. **Refresh** reloads the run list and selected run. Rollback results appear for releases processed by the updated workflow.

---

## 📋 1. Prerequisites & Environment

### Python Runtime
* **Version**: Python 3.9+ (Python 3.10 or 3.11 is recommended).

### System Dependencies
* **Git CLI**: The host machine must have the Git executable installed and available in the system path (or configured via environment variables). This is required by `GitPython` to clone public repositories during scans.
  * In the codebase, it is configured to check for the Git executable at:
    * Custom path: `D:\hive\git\Git\bin\git.exe`
    * Default path: `C:\Program Files\Git\bin\git.exe`
    * Or fallback to the system `git` environment path variable.

---

## 🔒 2. Configuration & Environment Variables (`.env`)

Configure the following environment variables on the target hosting environment:

| Variable Name | Required | Default Value | Description |
| :--- | :--- | :--- | :--- |
| `OPENROUTER_API_KEY` | For AI-assisted analysis | *None* | API token for the OpenRouter auditing engine. |
| `CYBER_VULN_SECRET_KEY` | No (Recommended) | `cyber-vuln-secret-key-change-in-production` | Secret key used to sign and verify JWT authentication tokens. Set a strong random string in production. |
| `PORT` | No | `5000` | The network port the web server will bind to. |

---

## 📦 3. Library & Package Specifications

These are the exact python package versions currently installed in the virtual environment. Install them using `pip install -r requirements.txt`.

```text
Flask==3.1.3
Flask-SocketIO==5.6.1
flask-cors==6.0.5
eventlet==0.41.0
gunicorn==26.0.0
requests==2.34.2
python-dotenv==1.2.2
PyJWT==2.13.0
pandas==3.0.3
rich==15.0.0
pytest==9.1.1
GitPython==3.1.50
Pygments==2.20.0
Werkzeug==3.1.8
Jinja2==3.1.6
bidict==0.23.1
blinker==1.9.0
certifi==2026.6.17
charset-normalizer==3.4.7
click==8.4.2
colorama==0.4.6
dnspython==2.8.0
gitdb==4.0.12
greenlet==3.5.3
h11==0.16.0
idna==3.18
iniconfig==2.3.0
itsdangerous==2.2.0
markdown-it-py==4.2.0
MarkupSafe==3.0.3
mdurl==0.1.2
numpy==2.5.0
packaging==26.2
pluggy==1.6.0
python-dateutil==2.9.0.post0
python-engineio==4.13.3
python-socketio==5.16.3
simple-websocket==1.1.0
six==1.17.0
smmap==5.0.3
tzdata==2026.2
urllib3==2.7.0
wsproto==1.3.2
```

---

## 🗄️ 4. Database Setup & Initialization

* **Database Engine**: **SQLite 3**
* **Local Storage File**: `industry_project/cyber_vuln_system/cyber_vuln.db`
* **Initialization**: The schema is automatically created and initialized on application startup via `init_db()`.
* **Default Credentials**: On first run, a default administrator account is generated automatically:
  * **Username**: `admin`
  * **Password**: `admin123`

---

## 🏃 5. Execution & Running Commands

Navigate to the project directory:
```bash
cd industry_project/cyber_vuln_system/
```

### Option A: Standard Run (Development/Testing)
This runs the server using the built-in Flask evented server wrapper.
```bash
python app.py
```

### Option B: Production Run (High Concurrency with Gunicorn & Eventlet)
Run Gunicorn with one threaded worker and use Socket.IO's threading mode.
```bash
SOCKETIO_ASYNC_MODE=threading gunicorn --worker-class gthread --workers 1 --threads 4 --bind 0.0.0.0:5000 app:app
```
*Note: Due to how Socket.IO coordinates server events, standard deployments must run with a single worker thread (`-w 1`) unless a Redis-backed message queue is configured for coordination.*

---

## 📝 6. Post-Deployment Checks
1. Verify the web app is accessible at `http://<your-domain-or-ip>:<port>`.
2. Try logging in using the default admin account: `admin / admin123`.
3. Perform a test code paste or upload to ensure that:
   * The OpenRouter API connection executes correctly.
   * Dynamic websocket updates are printed character-by-character on the console screen.
