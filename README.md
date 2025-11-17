## AI Job Recommender (No Node.js / No Flask)

This project pairs a static HTML/CSS/JS frontend with a pure-stdlib Python backend that stores curated AI job openings in SQLite and serves personalized matches.

### Project structure
- `frontend/` — static assets (`index.html`, `styles.css`, `app.js`)
- `backend/` — SQLite helpers, rule-based recommender, and custom `http.server` backend
- `start_server.bat` — Windows helper to boot the backend with the bundled virtualenv interpreter

### Getting started
1. Ensure you are inside the project folder: `C:\Users\sagar\Desktop\AI_job`.
2. Double-click `start_server.bat` **or** run the commands below in PowerShell:
   ```powershell
   cd C:\Users\sagar\Desktop\AI_job
   .\backend\venv\Scripts\python.exe backend\app.py
   ```
3. Wait for `AI Job Recommendation server running at http://0.0.0.0:8000` to appear and keep the console open.
4. Open `http://127.0.0.1:8000/` in your browser.

### Skills or resume intake
- You can type skills manually (comma separated) **or** paste/upload a plain-text resume in the sidebar form.
- When a resume is supplied, the browser highlights detected skills locally and the backend auto-extracts skills/experience to feed the recommender.
- Supported uploads: `.txt`, `.md`, `.rtf`, `.json` (anything readable as plain text). For PDFs, export to text first.

### API quick-checks
```powershell
Invoke-WebRequest -Uri http://127.0.0.1:8000/api/health
Invoke-WebRequest -Uri http://127.0.0.1:8000/api/jobs
```

### Deploy
The backend is a single Python file and the frontend is static, so you can deploy by:
- Running `backend/app.py` behind a process manager (systemd, supervisord, etc.), or
- Serving `frontend/` via any static host and pointing it at the API origin (update `API_BASE` in `frontend/app.js`).

