live site available.....
https://vin-ai-8thr.onrender.com/


# Exam-Assistant
Standalone local Flask/Gemini software help assistant. Python 3.10+ recommended.

Windows PowerShell, from this folder:

    py -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    Copy-Item .env.example .env
    notepad .env
    .\.venv\Scripts\python.exe app.py

Get an API key at https://aistudio.google.com/apikey and set GEMINI_API_KEY in .env. If the default model is unavailable, set GEMINI_MODEL to a supported model in your account. Open http://127.0.0.1:5000 in Chrome or Edge. Never publish .env. Stop with Ctrl+C.

Edit knowledge_base.json to reflect verified project behavior. The current data is based on project requirements, not an audit. The UI displays history for the current page only; each question is independently answered. Browser voice availability varies; Hinglish pronunciation may be imperfect. Speech recognition may use browser vendor online services. Questions and project knowledge are sent to Gemini; do not submit sensitive student information. Model-based scope filtering reduces but does not eliminate hallucinations or prompt injection. Local demo only; public deployment needs authentication or abuse protection, rate limits and a privacy review. Gemini API usage may incur charges.
