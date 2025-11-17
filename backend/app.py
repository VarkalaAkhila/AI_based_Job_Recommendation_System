from __future__ import annotations

import json
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, Tuple
from urllib.parse import urlparse

from database import get_job, init_db, insert_job, list_jobs, seed_jobs
from job_recommender import CandidateProfile, recommend_jobs
from resume_parser import parse_resume_text
from seed_data import SAMPLE_JOBS

BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR.parent / "frontend"


def bootstrap() -> None:
    init_db()
    seed_jobs(SAMPLE_JOBS)


def _json_response(handler: BaseHTTPRequestHandler, payload: Dict[str, Any], status: int = 200) -> None:
    body = json.dumps(payload).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json")
    handler.send_header("Content-Length", str(len(body)))
    handler.send_header("Access-Control-Allow-Origin", "*")
    handler.send_header("Access-Control-Allow-Headers", "Content-Type")
    handler.send_header("Access-Control-Allow-Methods", "GET,POST,OPTIONS")
    handler.end_headers()
    handler.wfile.write(body)


def _serve_static(handler: BaseHTTPRequestHandler, path: str) -> None:
    requested = FRONTEND_DIR / path.strip("/")
    if path == "/" or not requested.exists() or requested.is_dir():
        requested = FRONTEND_DIR / "index.html"

    if not requested.exists():
        handler.send_response(HTTPStatus.NOT_FOUND)
        handler.end_headers()
        handler.wfile.write(b"Not found")
        return

    mime = "text/html"
    if requested.suffix == ".css":
        mime = "text/css"
    elif requested.suffix == ".js":
        mime = "application/javascript"
    elif requested.suffix == ".json":
        mime = "application/json"

    data = requested.read_bytes()
    handler.send_response(HTTPStatus.OK)
    handler.send_header("Content-Type", mime)
    handler.send_header("Content-Length", str(len(data)))
    handler.end_headers()
    handler.wfile.write(data)


def _parse_json_body(handler: BaseHTTPRequestHandler) -> Tuple[Dict[str, Any], bool]:
    length = int(handler.headers.get("Content-Length") or 0)
    if length == 0:
        return {}, False
    raw = handler.rfile.read(length)
    try:
        return json.loads(raw.decode("utf-8")), True
    except json.JSONDecodeError:
        return {}, False


class JobRequestHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:
        # cleaner logs
        print(f"[{self.log_date_time_string()}] {self.command} {self.path} - {' '.join(map(str, args))}")

    def do_OPTIONS(self) -> None:  # noqa: N802
        self.send_response(HTTPStatus.NO_CONTENT)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET,POST,OPTIONS")
        self.end_headers()

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path.startswith("/api/"):
            self._handle_api_get(parsed.path)
            return
        _serve_static(self, parsed.path or "/")

    def do_POST(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if not parsed.path.startswith("/api/"):
            _json_response(self, {"error": "Unsupported path"}, HTTPStatus.NOT_FOUND)
            return
        self._handle_api_post(parsed.path)

    # API handlers -----------------------------------------------------
    def _handle_api_get(self, path: str) -> None:
        if path == "/api/health":
            _json_response(self, {"status": "ok"})
        elif path == "/api/jobs":
            _json_response(self, {"jobs": list_jobs()})
        elif path.startswith("/api/jobs/"):
            try:
                job_id = int(path.rsplit("/", 1)[1])
            except ValueError:
                _json_response(self, {"error": "Invalid job id"}, HTTPStatus.BAD_REQUEST)
                return
            job = get_job(job_id)
            if not job:
                _json_response(self, {"error": "Job not found"}, HTTPStatus.NOT_FOUND)
                return
            _json_response(self, job)
        else:
            _json_response(self, {"error": "Unknown endpoint"}, HTTPStatus.NOT_FOUND)

    def _handle_api_post(self, path: str) -> None:
        payload, ok = _parse_json_body(self)
        if not ok:
            _json_response(self, {"error": "Invalid JSON body"}, HTTPStatus.BAD_REQUEST)
            return

        if path == "/api/jobs":
            required = {"title", "company", "location", "skills"}
            if not required.issubset(payload):
                _json_response(self, {"error": "Missing required fields"}, HTTPStatus.BAD_REQUEST)
                return
            job_data = {
                "title": payload["title"],
                "company": payload["company"],
                "location": payload.get("location", "Remote"),
                "work_mode": payload.get("work_mode", "Hybrid"),
                "min_experience": payload.get("min_experience", 0),
                "max_experience": payload.get("max_experience", 10),
                "skills": ",".join(payload.get("skills", []))
                if isinstance(payload.get("skills"), list)
                else payload.get("skills", ""),
                "description": payload.get("description", ""),
                "salary_min": payload.get("salary_min", 0),
                "salary_max": payload.get("salary_max", 0),
                "remote": int(payload.get("remote", True)),
                "tags": ",".join(payload.get("tags", []))
                if isinstance(payload.get("tags"), list)
                else payload.get("tags"),
            }
            job_id = insert_job(job_data)
            _json_response(self, {"id": job_id, "message": "Job created"}, HTTPStatus.CREATED)
            return

        if path == "/api/recommendations":
            skills = payload.get("skills", [])
            if isinstance(skills, str):
                skills = [s.strip() for s in skills.split(",") if s.strip()]
            resume_text = payload.get("resume_text", "")
            parsed_resume = parse_resume_text(resume_text) if resume_text else {}
            if not skills:
                skills = parsed_resume.get("skills", [])
            experience_years = payload.get("experience_years", parsed_resume.get("experience_years", 0))
            preferred_role = payload.get("preferred_role") or parsed_resume.get("preferred_role", "")
            try:
                profile = CandidateProfile(
                    name=payload.get("name", "Anonymous"),
                    experience_years=float(experience_years or 0),
                    skills=skills,
                    preferred_location=payload.get("preferred_location", ""),
                    preferred_role=preferred_role,
                    salary_expectation=int(payload.get("salary_expectation", 0)),
                    remote_ok=bool(payload.get("remote_ok", True)),
                )
            except (TypeError, ValueError):
                _json_response(self, {"error": "Invalid candidate profile"}, HTTPStatus.BAD_REQUEST)
                return

            jobs = list_jobs()
            matches = recommend_jobs(profile, jobs, limit=payload.get("limit", 5))
            _json_response(self, {"matches": matches})
            return

        _json_response(self, {"error": "Unknown endpoint"}, HTTPStatus.NOT_FOUND)


def run_server(host: str = "0.0.0.0", port: int = 8000) -> None:
    bootstrap()
    server = ThreadingHTTPServer((host, port), JobRequestHandler)
    print(f"AI Job Recommendation server running at http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("Shutting down server...")
        server.server_close()


if __name__ == "__main__":
    run_server()

