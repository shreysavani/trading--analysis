Quick start (Windows PowerShell)

Create .env
```powershell
NEWS_MAX_ITEMS=
NEWS_API_TIMEOUT=


APP_SECRET=
JWT_ALGO=

GEMINI_API_KEY=
GEMINI_MODEL=

```


1. Create and activate a virtual environment (recommended):

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r "your\path\trading analysis\requirements.txt"
```

3. Start the FastAPI server (from the repository root):

```powershell
uvicorn "app.main:app" --reload --host 127.0.0.1 --port 8000
```

4. SStart the frontend by simply executing the index.html in web browser

 
