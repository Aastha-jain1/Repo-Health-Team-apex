# Repo Health Checker

Repo Health Checker is a read-only first pass over a local project. Its original command-line scanner remains available, and a FastAPI backend exposes the existing checks to a frontend.

## Backend architecture

- `inventory.py`, `git_files.py`, `checks.py`, and `render.py` perform inventory, Git checks, findings, and human-readable reporting.
- `scan_service.py` calls those modules and converts findings to JSON.
- `main.py` contains FastAPI routes, validates requests, restricts paths, and stores scan results by scan ID in memory.
- `repocheck.py` remains the command-line entry point. `app.py` remains the existing Streamlit dashboard.

The API does not run repository scripts or write to scanned folders. Security findings include only a file and risk type, never secret values. Symlinked files and directories are skipped by the additional tree-walking checks.

## Installation

Python 3.10 or newer is required.

```sh
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Start the API server

Scans are limited to this project directory by default. Configure a trusted scan root if you want to scan other local folders:

```powershell
$env:REPOCHECK_ALLOWED_ROOT = "C:\Users\you\Repositories"
$env:REPOCHECK_CORS_ORIGINS = "http://localhost:3000"
python -m uvicorn main:app --reload
```

On macOS/Linux, set `REPOCHECK_ALLOWED_ROOT` and `REPOCHECK_CORS_ORIGINS` with `export` before starting Uvicorn. CORS defaults to common local origins on ports 3000 and 8501. Set `REPOCHECK_CORS_ORIGINS` to a comma-separated list for your frontend.

## API endpoints

- `GET /` — service status.
- `GET /health` — process health.
- `POST /scan` — scan a directory. JSON body: `{"path":"C:\\Users\\you\\Repositories\\my-project"}`.
- `GET /scan/{scan_id}` — retrieve the structured scan.
- `GET /scan/{scan_id}/report` — retrieve the report, including formatted text.

Example response shape (the report also includes empty and environment files, tests, dependencies, Git hygiene, security findings, duplicate groups, coverage, and formatted text):

```json
{
  "scan_id": "generated-uuid",
  "report": {
    "repository": {"name": "my-project", "path": "C:\\Users\\you\\Repositories\\my-project"},
    "root_files": {"readme": "README.md", "license": null, "gitignore": ".gitignore", "found_count": 2, "checked_count": 3},
    "file_statistics": {"files": 12, "entries": 14, "total_bytes": 8700, "largest_file_bytes": 3200, "oversized_count": 0, "oversized_files": []},
    "summary": {"status": "healthy", "message": "2/3 root files found; 12 files; 0 security findings; 0 read errors."}
  }
}
```

Invalid or missing directories return HTTP 400, paths outside the configured root return 403, malformed requests return 422, and unknown scan IDs return 404.

## Connect a frontend

POST JSON to `http://localhost:8000/scan` with the repository path. Keep the returned `scan_id`, then fetch `/scan/{scan_id}` or `/scan/{scan_id}/report`. Set `REPOCHECK_CORS_ORIGINS` to the frontend's exact origin. The API accepts local paths, so it must run on a machine that can access the repository.

## Command-line scanner and tests

```sh
python repocheck.py samples/good
python repocheck.py samples/bad
python -B -m unittest discover -s tests
```

Add `--full` to the CLI for complete path lists. Install requirements first to run the API tests.
