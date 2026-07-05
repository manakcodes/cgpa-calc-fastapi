from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse, HTMLResponse
from pydantic import BaseModel, Field, model_validator
from datetime import datetime, timezone
from typing import List, Dict, Any
import platform
import socket
import time
import uuid
import socket
import platform
import os

app = FastAPI()

# ============================================================================ #
# services/cgpa.py
# ============================================================================ #


class Student:
    def __init__(self, *, marks_list: List[int], credits_list: List[int]):

        validator = (
            len(marks_list) == len(credits_list)
            and all(0 <= mark <= 100 for mark in marks_list)
            and all(1 <= credit <= 10 for credit in credits_list)
        )

        if not validator:
            raise ValueError("INVALID INPUTS to class Student constructor")

        self.marks_list: List[int] = marks_list
        self.credits_list: List[int] = credits_list
        self.grade_point_list: List[int] = []
        self.grades_list: List[str] = []

        for marks in self.marks_list:

            if marks >= 90 and marks <= 100:
                self.grades_list.append("O")
                self.grade_point_list.append(10)

            elif marks >= 75 and marks <= 89:
                self.grades_list.append("A+")
                self.grade_point_list.append(9)

            elif marks >= 65 and marks <= 74:
                self.grades_list.append("A")
                self.grade_point_list.append(8)

            elif marks >= 55 and marks <= 64:
                self.grades_list.append("B+")
                self.grade_point_list.append(7)

            elif marks >= 50 and marks <= 54:
                self.grades_list.append("B")
                self.grade_point_list.append(6)

            elif marks >= 45 and marks <= 49:
                self.grades_list.append("C")
                self.grade_point_list.append(5)

            elif marks >= 40 and marks <= 44:
                self.grades_list.append("P")
                self.grade_point_list.append(4)

            else:
                self.grades_list.append("F")
                self.grade_point_list.append(0)

        self.sigma_gi_ci = sum(
            grade_point * credit_point
            for grade_point, credit_point in zip(
                self.grade_point_list, self.credits_list, strict=True
            )
        )

        self.sigma_ci = sum(self.credits_list)
        self.cgpa: int | float = round(self.sigma_gi_ci / self.sigma_ci, 2)
        self.percentage: int | float = round(self.cgpa * 10, 2)
        self.total_marks: int | float = sum(self.marks_list)
        self.total_subjects: int = len(self.marks_list)
        self.total_credits: int = sum(self.credits_list)
        self.avg_marks: int | float = self.total_marks / len(self.marks_list)

    def __repr__(self):
        return f"""
            "marks_list": {self.marks_list},
            "credits_list": {self.credits_list},
            "grades_list": {self.grades_list},
            "grade_point_list": {self.grade_point_list},
            "sigma_gi_ci": {self.sigma_gi_ci},
            "sigma_ci": {self.sigma_ci}
            "cgpa": {self.cgpa,}
            "percentage": {self.percentage},
            "total_marks": {self.total_marks,}
            "total_subjects": {self.total_subjects},
            "total_credits": {self.total_credits},
            "avg_marks": {self.avg_marks},
        """

    def to_dict(self) -> dict:
        return {
            "marks_list": self.marks_list,
            "credits_list": self.credits_list,
            "grades_list": self.grades_list,
            "grade_point_list": self.grade_point_list,
            "sigma_gi_ci": self.sigma_gi_ci,
            "sigma_ci": self.sigma_ci,
            "cgpa": self.cgpa,
            "percentage": self.percentage,
            "total_marks": self.total_marks,
            "total_subjects": self.total_subjects,
            "total_credits": self.total_credits,
            "avg_marks": self.avg_marks,
        }


# ============================================================================ #
# ============================================================================ #


# ============================================================================ #
# schemas/request.py
# ============================================================================ #


class RequestModel(BaseModel):
    request_model_marks_list: list[int] = Field(
        ..., min_length=1, description="marks obtained in each subject"
    )
    request_model_credits_list: list[int] = Field(
        ..., min_length=1, description="credits for each subject"
    )

    @model_validator(mode="after")
    def validate_input(self):
        if len(self.request_model_marks_list) != len(self.request_model_credits_list):
            raise ValueError("marks list and credits list must have the same length")

        if (
            len(self.request_model_marks_list) > 15
            or len(self.request_model_credits_list) > 15
        ):
            raise ValueError("marks list and credits list must have the same length")

        if any(not (0 <= mark <= 100) for mark in self.request_model_marks_list):
            raise ValueError("all marks must be between 0 and 100")

        if any(not (1 <= credit <= 10) for credit in self.request_model_credits_list):
            raise ValueError("all credits must be between 1 and 10")

        return self


# ============================================================================ #
# ============================================================================ #

# ============================================================================ #
# schemas/response.py
# ============================================================================ #


def api_response(
    *,
    success: bool,
    message: str,
    data: Dict[str, Any] = None,
    status_code: int = 200,
    errors: list[str] | None = None,
    meta: dict[str, Any] | None = None,
) -> JSONResponse:

    def response_meta() -> dict:
        now = datetime.now(timezone.utc)

        return {
            "request_id": str(uuid.uuid4()),
            "timestamp": now.isoformat(),
            "epoch": int(now.timestamp()),
            "epoch_ms": int(time.time() * 1000),
            "timezone": str(now.tzinfo),
            "hostname": socket.gethostname(),
            "python_version": platform.python_version(),
        }

    response = {
        "success": success,
        "status_code": status_code,
        "message": message,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "data": data,
        "errors": errors or [],
        "meta": response_meta() if meta is None else meta,
    }

    return JSONResponse(
        status_code=status_code,
        content=response,
    )


# ============================================================================ #
# ============================================================================ #


# ============================================================================ #
# routes/test.py
# ============================================================================ #


@app.get("/test", status_code=status.HTTP_200_OK)
async def test(request: Request):
    now = datetime.now(timezone.utc)
    return JSONResponse(
        status_code=200,
        content={
            "success": True,
            "message": "API is working.",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "request": {
                "method": request.method,
                "path": request.url.path,
                "url": str(request.url),
                "query_params": dict(request.query_params),
                "client_ip": request.client.host if request.client else None,
                "headers": {
                    "user-agent": request.headers.get("user-agent"),
                    "host": request.headers.get("host"),
                    "accept": request.headers.get("accept"),
                },
            },
            "server": {
                "hostname": socket.gethostname(),
                "platform": platform.system(),
                "python_version": platform.python_version(),
                "environment": os.getenv("ENV", "development"),
            },
            "meta": {
                "request_id": str(uuid.uuid4()),
                "timestamp": now.isoformat(),
                "epoch": int(now.timestamp()),
                "epoch_ms": int(time.time() * 1000),
                "timezone": str(now.tzinfo),
                "hostname": socket.gethostname(),
                "python_version": platform.python_version(),
            },
        },
    )


# ============================================================================ #
# ============================================================================ #

# ============================================================================ #
# routes/health.py
# ============================================================================ #


@app.get(
    "/health",
)
async def health():
    now = datetime.now(timezone.utc)
    return JSONResponse(
        status_code=200,
        content={
            "status": "healthy",
            "success": True,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "meta": {
                "request_id": str(uuid.uuid4()),
                "timestamp": now.isoformat(),
                "epoch": int(now.timestamp()),
                "epoch_ms": int(time.time() * 1000),
                "timezone": str(now.tzinfo),
                "hostname": socket.gethostname(),
                "python_version": platform.python_version(),
            },
        },
    )


# ============================================================================ #
# ============================================================================ #

# ============================================================================ #
# routes/api
# ============================================================================ #


@app.get("/api/test-success-response/", status_code=status.HTTP_200_OK)
async def test_api():
    return api_response(
        success=True,
        message="/api/test-success-response -> request SUCCESS",
        status_code=status.HTTP_200_OK,
        data={
            "success_response": None,
        },
        errors=[],
    )


@app.get("/api/test-failure-response", status_code=status.HTTP_200_OK)
async def test_api():
    return api_response(
        success=True,
        message="/api/test-success-response -> request SUCCESS",
        status_code=status.HTTP_200_OK,
        data={
            "failure_response": None,
        },
        errors=[],
    )


@app.post("/api/cgpa/", status_code=status.HTTP_200_OK)
async def api_cgpa(request: RequestModel):
    request_data = dict(RequestModel.model_dump(self=request))

    request_model_marks_list = request_data["request_model_marks_list"]
    request_model_credits_list = request_data["request_model_credits_list"]

    student_result = Student(
        marks_list=request_model_marks_list, credits_list=request_model_credits_list
    )

    return api_response(
        success=True,
        message="request SUCCESS",
        data=student_result.to_dict(),
        status_code=200,
    )


# ============================================================================ #
# ============================================================================ #

# ============================================================================ #
# FRONTEND
# ============================================================================ #

FRONTEND = {
    "home": """
  <!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>CGPA Calculator — API &amp; Overview</title>
    <meta name="description" content="FastAPI-powered CGPA calculator: weighted grade-point computation, live API, and reference documentation." />
    <style>
      :root {
        color-scheme: dark;
        --color-page: #050505;
        --color-surface: #111111;
        --color-surface-raised: #171717;
        --color-control: #0b0b0b;
        --color-border: #2a2a2a;
        --color-border-strong: #3a3a3a;
        --color-text: #f4f4f4;
        --color-muted: #a6a6a6;
        --color-subtle: #737373;
        --color-inverse: #050505;
        --color-white: #ffffff;
        --shadow-soft: 0 22px 70px rgba(0, 0, 0, 0.34);
        --radius-panel: 8px;
        --radius-control: 6px;
        --page-gutter: clamp(16px, 3vw, 40px);
        --font-sans:
          Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont,
          "Segoe UI", sans-serif;
        --font-mono:
          "SF Mono", "JetBrains Mono", ui-monospace, "Cascadia Code", Menlo,
          Consolas, monospace;
      }

      * { box-sizing: border-box; }

      html {
        min-width: 320px;
        background: var(--color-page);
        scroll-behavior: smooth;
      }

      body {
        min-height: 100vh;
        margin: 0;
        background: var(--color-page);
        color: var(--color-text);
        font-family: var(--font-sans);
        line-height: 1.5;
        -webkit-font-smoothing: antialiased;
      }

      a { color: inherit; }

      button, a.button {
        font: inherit;
        border: 0;
        cursor: pointer;
        text-decoration: none;
        display: inline-flex;
        align-items: center;
        justify-content: center;
      }

      .shell {
        width: min(1080px, calc(100% - (var(--page-gutter) * 2)));
        margin: 0 auto;
      }

      /* ── NAV ───────────────────────────────────────────── */
      .nav {
        border-bottom: 1px solid var(--color-border);
        position: sticky;
        top: 0;
        background: rgba(5, 5, 5, 0.85);
        backdrop-filter: blur(10px);
        z-index: 10;
      }

      .nav-inner {
        width: min(1080px, calc(100% - (var(--page-gutter) * 2)));
        margin: 0 auto;
        height: 60px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 20px;
      }

      .brand {
        display: flex;
        align-items: center;
        gap: 10px;
        font-weight: 700;
        font-size: 0.95rem;
        letter-spacing: -0.01em;
        color: var(--color-white);
      }

      .brand-mark {
        width: 28px;
        height: 28px;
        border: 1px solid var(--color-border-strong);
        border-radius: 7px;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-family: var(--font-mono);
        font-size: 0.7rem;
        color: var(--color-muted);
        background: var(--color-control);
        flex-shrink: 0;
      }

      .nav-links {
        display: flex;
        align-items: center;
        gap: 4px;
      }

      .nav-link {
        padding: 8px 12px;
        border-radius: var(--radius-control);
        font-size: 0.85rem;
        color: var(--color-muted);
        transition: color 140ms ease, background-color 140ms ease;
      }

      .nav-link:hover { color: var(--color-text); background: var(--color-control); }

      .nav-cta {
        padding: 8px 16px;
        border-radius: var(--radius-control);
        background: var(--color-white);
        color: var(--color-inverse);
        font-size: 0.85rem;
        font-weight: 650;
        transition: background-color 140ms ease;
      }
      .nav-cta:hover { background: #d9d9d9; }

      @media (max-width: 720px) {
        .nav-links .nav-link:not(.nav-cta) { display: none; }
      }

      /* ── HERO ─────────────────────────────────────────── */
      .hero {
        padding: clamp(56px, 10vw, 108px) 0 clamp(40px, 6vw, 64px);
        border-bottom: 1px solid var(--color-border);
      }

      .eyebrow {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        margin: 0 0 18px;
        padding: 5px 11px;
        border: 1px solid var(--color-border);
        border-radius: 999px;
        background: var(--color-control);
        color: var(--color-muted);
        font-size: 0.72rem;
        font-weight: 650;
        letter-spacing: 0.06em;
        text-transform: uppercase;
      }

      .status-dot {
        width: 6px;
        height: 6px;
        border-radius: 50%;
        background: #9a9a9a;
      }

      .hero h1 {
        max-width: 680px;
        margin: 0 0 16px;
        color: var(--color-white);
        font-size: clamp(2.3rem, 5.6vw, 3.6rem);
        font-weight: 680;
        letter-spacing: -0.02em;
        line-height: 1.05;
      }

      .hero p.lead {
        max-width: 560px;
        margin: 0 0 30px;
        color: var(--color-muted);
        font-size: clamp(1rem, 1.6vw, 1.125rem);
      }

      .hero-actions {
        display: flex;
        flex-wrap: wrap;
        gap: 10px;
        margin-bottom: 44px;
      }

      .btn {
        min-height: 46px;
        padding: 0 22px;
        border-radius: var(--radius-control);
        font-weight: 650;
        font-size: 0.925rem;
        transition: background-color 140ms ease, border-color 140ms ease, color 140ms ease;
      }

      .btn-primary { background: var(--color-white); color: var(--color-inverse); }
      .btn-primary:hover { background: #d9d9d9; }

      .btn-secondary {
        border: 1px solid var(--color-border);
        background: var(--color-control);
        color: var(--color-text);
      }
      .btn-secondary:hover { border-color: var(--color-border-strong); background: #1b1b1b; }

      .hero-stats {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 1px;
        background: var(--color-border);
        border: 1px solid var(--color-border);
        border-radius: var(--radius-panel);
        overflow: hidden;
      }

      .stat {
        background: var(--color-surface);
        padding: 18px 20px;
      }

      .stat-value {
        font-family: var(--font-mono);
        font-size: 1.4rem;
        font-weight: 700;
        color: var(--color-white);
        letter-spacing: -0.02em;
      }

      .stat-label {
        margin-top: 4px;
        font-size: 0.78rem;
        color: var(--color-subtle);
      }

      @media (max-width: 720px) {
        .hero-stats { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      }

      /* ── SECTION SHARED ───────────────────────────────── */
      section.block {
        padding: clamp(44px, 7vw, 72px) 0;
        border-bottom: 1px solid var(--color-border);
      }
      section.block:last-of-type { border-bottom: none; }

      .block-heading {
        display: flex;
        align-items: flex-end;
        justify-content: space-between;
        gap: 20px;
        margin-bottom: 26px;
        flex-wrap: wrap;
      }

      .block-heading h2 {
        margin: 0 0 6px;
        color: var(--color-white);
        font-size: clamp(1.3rem, 2.4vw, 1.65rem);
        font-weight: 660;
        letter-spacing: -0.01em;
      }

      .block-heading p {
        margin: 0;
        color: var(--color-muted);
        font-size: 0.925rem;
        max-width: 520px;
      }

      /* ── FEATURE CARDS ────────────────────────────────── */
      .feature-grid {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 14px;
      }

      .feature-card {
        border: 1px solid var(--color-border);
        border-radius: var(--radius-panel);
        background: var(--color-surface);
        padding: 22px;
      }

      .feature-icon {
        width: 34px;
        height: 34px;
        border: 1px solid var(--color-border-strong);
        border-radius: 8px;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        margin-bottom: 16px;
        color: var(--color-muted);
      }

      .feature-card h3 {
        margin: 0 0 8px;
        color: var(--color-white);
        font-size: 1rem;
        font-weight: 650;
      }

      .feature-card p {
        margin: 0;
        color: var(--color-muted);
        font-size: 0.875rem;
        line-height: 1.6;
      }

      @media (max-width: 860px) {
        .feature-grid { grid-template-columns: 1fr 1fr; }
      }
      @media (max-width: 560px) {
        .feature-grid { grid-template-columns: 1fr; }
      }

      /* ── ROUTES TABLE ─────────────────────────────────── */
      .routes-list {
        display: flex;
        flex-direction: column;
        gap: 10px;
      }

      .route-row {
        display: grid;
        grid-template-columns: 76px minmax(0, 1fr) auto;
        align-items: center;
        gap: 16px;
        padding: 14px 16px;
        border: 1px solid var(--color-border);
        border-radius: var(--radius-panel);
        background: var(--color-surface);
        transition: border-color 140ms ease, background-color 140ms ease;
      }

      a.route-row:hover {
        border-color: var(--color-border-strong);
        background: var(--color-surface-raised);
      }

      .method-chip {
        justify-self: start;
        font-family: var(--font-mono);
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.03em;
        padding: 4px 9px;
        border-radius: 5px;
        border: 1px solid var(--color-border-strong);
        color: var(--color-text);
        text-align: center;
      }

      .method-chip.get { color: var(--color-white); }
      .method-chip.post { color: var(--color-muted); }

      .route-main { min-width: 0; }

      .route-path {
        font-family: var(--font-mono);
        font-size: 0.9rem;
        color: var(--color-white);
        word-break: break-all;
      }

      .route-desc {
        margin-top: 3px;
        font-size: 0.82rem;
        color: var(--color-subtle);
      }

      .route-arrow {
        font-size: 0.78rem;
        color: var(--color-subtle);
        white-space: nowrap;
      }

      @media (max-width: 640px) {
        .route-row {
          grid-template-columns: 1fr;
          gap: 8px;
        }
        .route-arrow { display: none; }
      }

      /* ── GRADING SCALE ────────────────────────────────── */
      .scale-table {
        width: 100%;
        border-collapse: collapse;
        border: 1px solid var(--color-border);
        border-radius: var(--radius-panel);
        overflow: hidden;
      }

      .scale-table thead th {
        text-align: left;
        font-size: 0.72rem;
        font-weight: 650;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        color: var(--color-subtle);
        padding: 12px 16px;
        background: var(--color-control);
        border-bottom: 1px solid var(--color-border);
      }

      .scale-table tbody td {
        padding: 11px 16px;
        font-size: 0.875rem;
        color: var(--color-text);
        border-bottom: 1px solid var(--color-border);
        background: var(--color-surface);
      }

      .scale-table tbody tr:last-child td { border-bottom: none; }

      .scale-table td.grade-cell {
        font-family: var(--font-mono);
        font-weight: 700;
        color: var(--color-white);
      }

      .scale-table td.muted { color: var(--color-muted); }

      .scale-wrap { overflow-x: auto; }

      /* ── FOOTER ───────────────────────────────────────── */
      .footer {
        padding: 36px 0 48px;
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 16px;
      }

      .footer-left {
        display: flex;
        align-items: center;
        gap: 10px;
        color: var(--color-subtle);
        font-size: 0.82rem;
      }

      .tech-chip {
        font-family: var(--font-mono);
        font-size: 0.72rem;
        color: var(--color-muted);
        border: 1px solid var(--color-border);
        border-radius: 999px;
        padding: 4px 10px;
      }

      .footer-right {
        display: flex;
        gap: 16px;
        font-size: 0.82rem;
        color: var(--color-muted);
      }

      .footer-right a:hover { color: var(--color-text); }

      @media (prefers-reduced-motion: reduce) {
        html { scroll-behavior: auto; }
      }
    </style>
  </head>
  <body>

    <!-- ── NAV ─────────────────────────────────────────── -->
    <nav class="nav">
      <div class="nav-inner">
        <span class="brand">
          <span class="brand-mark">Σ</span>
          CGPA Calculator
        </span>
        <div class="nav-links">
          <a class="nav-link" href="#routes">API Routes</a>
          <a class="nav-link" href="#grading">Grading Scale</a>
          <a class="nav-link" href="/docs">Docs</a>
          <a class="nav-link nav-cta" href="/ui/">Open Calculator</a>
        </div>
      </div>
    </nav>

    <div class="shell">

      <!-- ── HERO ──────────────────────────────────────── -->
      <header class="hero">
        <span class="eyebrow"><span class="status-dot"></span> FastAPI · Live API</span>
        <h1>CGPA, calculated the way your university actually grades it.</h1>
        <p class="lead">
          Enter marks and credits per subject and get an exact weighted CGPA,
          percentage, and grade breakdown — computed server-side from a fixed
          10-point grading scale, not approximated in the browser.
        </p>

        <div class="hero-actions">
          <a class="btn btn-primary" href="/ui/">Open Calculator →</a>
          <a class="btn btn-secondary" href="/docs">View API Docs</a>
          <a class="btn btn-secondary" href="#routes">See all routes</a>
        </div>

        <div class="hero-stats">
          <div class="stat">
            <div class="stat-value">10-pt</div>
            <div class="stat-label">Grading scale</div>
          </div>
          <div class="stat">
            <div class="stat-value">15</div>
            <div class="stat-label">Max subjects / request</div>
          </div>
          <div class="stat">
            <div class="stat-value">1–10</div>
            <div class="stat-label">Credit range</div>
          </div>
          <div class="stat">
            <div class="stat-value">JSON</div>
            <div class="stat-label">Request &amp; response</div>
          </div>
        </div>
      </header>

      <!-- ── FEATURES ──────────────────────────────────── -->
      <section class="block">
        <div class="block-heading">
          <div>
            <h2>What it does</h2>
            <p>A small, focused API wrapped in a clean calculator UI — no accounts, no tracking, no clutter.</p>
          </div>
        </div>

        <div class="feature-grid">
          <div class="feature-card">
            <div class="feature-icon">Σ</div>
            <h3>Weighted CGPA</h3>
            <p>Credit-weighted grade points (Σ Gᵢ·Cᵢ / Σ Cᵢ) computed per request — the same formula your institution uses, not a rounded shortcut.</p>
          </div>
          <div class="feature-card">
            <div class="feature-icon">%</div>
            <h3>Percentage &amp; totals</h3>
            <p>Alongside CGPA, get percentage equivalent, total marks, total credits, and average marks in a single response.</p>
          </div>
          <div class="feature-card">
            <div class="feature-icon">✓</div>
            <h3>Validated input</h3>
            <p>Marks (0–100) and credits (1–10) are validated before any calculation runs, with clear error messages on bad input.</p>
          </div>
        </div>
      </section>

      <!-- ── ROUTES ────────────────────────────────────── -->
      <section class="block" id="routes">
        <div class="block-heading">
          <div>
            <h2>API Routes</h2>
            <p>Every endpoint this service exposes. GET routes are clickable — POST routes need a JSON body, see docs.</p>
          </div>
        </div>

        <div class="routes-list">

          <a class="route-row" href="/ui/">
            <span class="method-chip get">GET</span>
            <span class="route-main">
              <span class="route-path">/ui/</span>
              <span class="route-desc">The CGPA calculator interface — the frontend for this API.</span>
            </span>
            <span class="route-arrow">Open →</span>
          </a>

          <div class="route-row">
            <span class="method-chip post">POST</span>
            <span class="route-main">
              <span class="route-path">/api/cgpa/</span>
              <span class="route-desc">Calculates CGPA, percentage, grades, and totals from marks + credits lists.</span>
            </span>
            <span class="route-arrow">JSON body</span>
          </div>

          <a class="route-row" href="/health">
            <span class="method-chip get">GET</span>
            <span class="route-main">
              <span class="route-path">/health</span>
              <span class="route-desc">Minimal liveness check — returns status and a UTC timestamp.</span>
            </span>
            <span class="route-arrow">Open →</span>
          </a>

          <a class="route-row" href="/test">
            <span class="method-chip get">GET</span>
            <span class="route-main">
              <span class="route-path">/test</span>
              <span class="route-desc">Diagnostic endpoint — echoes request details and server/runtime info.</span>
            </span>
            <span class="route-arrow">Open →</span>
          </a>
          
          <a class="route-row" href="api/test-success-response">
            <span class="method-chip get">GET</span>
            <span class="route-main">
              <span class="route-path">/test/success-response/</span>
              <span class="route-desc">Diagnostic endpoint — echoes request details and server/runtime info.</span>
            </span>
            <span class="route-arrow">Open →</span>
          </a>
          
          <a class="route-row" href="api/test-failure-response/">
            <span class="method-chip get">GET</span>
            <span class="route-main">
              <span class="route-path">api/test-failure-response/</span>
              <span class="route-desc">Diagnostic endpoint — echoes request details and server/runtime info.</span>
            </span>
            <span class="route-arrow">Open →</span>
          </a>

          <a class="route-row" href="/docs">
            <span class="method-chip get">GET</span>
            <span class="route-main">
              <span class="route-path">/docs</span>
              <span class="route-desc">Interactive Swagger UI — try every endpoint directly in the browser.</span>
            </span>
            <span class="route-arrow">Open →</span>
          </a>

          <a class="route-row" href="/redoc">
            <span class="method-chip get">GET</span>
            <span class="route-main">
              <span class="route-path">/redoc</span>
              <span class="route-desc">Read-only API reference with full request/response schemas.</span>
            </span>
            <span class="route-arrow">Open →</span>
          </a>

        </div>
      </section>

      <!-- ── GRADING SCALE ─────────────────────────────── -->
      <section class="block" id="grading">
        <div class="block-heading">
          <div>
            <h2>Grading scale</h2>
            <p>The fixed marks-to-grade-point mapping used for every calculation.</p>
          </div>
        </div>

        <div class="scale-wrap">
          <table class="scale-table">
            <thead>
              <tr>
                <th>Marks range</th>
                <th>Grade</th>
                <th>Grade point</th>
              </tr>
            </thead>
            <tbody>
              <tr><td class="muted">90 – 100</td><td class="grade-cell">O</td><td>10</td></tr>
              <tr><td class="muted">75 – 89</td><td class="grade-cell">A+</td><td>9</td></tr>
              <tr><td class="muted">65 – 74</td><td class="grade-cell">A</td><td>8</td></tr>
              <tr><td class="muted">55 – 64</td><td class="grade-cell">B+</td><td>7</td></tr>
              <tr><td class="muted">50 – 54</td><td class="grade-cell">B</td><td>6</td></tr>
              <tr><td class="muted">45 – 49</td><td class="grade-cell">C</td><td>5</td></tr>
              <tr><td class="muted">40 – 44</td><td class="grade-cell">P</td><td>4</td></tr>
              <tr><td class="muted">Below 40</td><td class="grade-cell">F</td><td>0</td></tr>
            </tbody>
          </table>
        </div>
      </section>

      <!-- ── FOOTER ────────────────────────────────────── -->
      <footer class="footer">
        <div class="footer-left">
          <span>CGPA Calculator</span>
          <span class="tech-chip">FastAPI</span>
          <span class="tech-chip">Pydantic</span>
          <span class="tech-chip">Vanilla JS</span>
        </div>
        <div class="footer-right">
          <a href="/ui/">Calculator</a>
          <a href="/docs">API Docs</a>
          <a href="/health">Status</a>
        </div>
      </footer>

    </div>
  </body>
</html>
  """,
    "UI": """
<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>CGPA Calculator</title>
    <style>
      :root {
        color-scheme: dark;
        --color-page: #050505;
        --color-surface: #111111;
        --color-surface-raised: #171717;
        --color-control: #0b0b0b;
        --color-border: #2a2a2a;
        --color-border-strong: #3a3a3a;
        --color-text: #f4f4f4;
        --color-muted: #a6a6a6;
        --color-subtle: #737373;
        --color-inverse: #050505;
        --color-white: #ffffff;
        --shadow-soft: 0 22px 70px rgba(0, 0, 0, 0.34);
        --radius-panel: 8px;
        --radius-control: 6px;
        --page-gutter: clamp(16px, 3vw, 40px);
        --font-sans:
          Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont,
          "Segoe UI", sans-serif;
      }

      * {
        box-sizing: border-box;
      }

      html {
        min-width: 320px;
        background: var(--color-page);
      }

      body {
        min-height: 100vh;
        margin: 0;
        background: var(--color-page);
        color: var(--color-text);
        font-family: var(--font-sans);
        line-height: 1.5;
      }

      button,
      input {
        font: inherit;
      }

      button {
        border: 0;
      }

      .app-shell {
        width: min(1180px, calc(100% - (var(--page-gutter) * 2)));
        margin: 0 auto;
        padding: clamp(28px, 5vw, 64px) 0;
      }

      .app-header {
        display: flex;
        align-items: flex-end;
        justify-content: space-between;
        gap: 24px;
        margin-bottom: 22px;
      }

      .eyebrow {
        margin: 0 0 8px;
        color: var(--color-subtle);
        font-size: 0.75rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
      }

      h1,
      h2,
      p {
        margin-top: 0;
      }

      h1 {
        max-width: 720px;
        margin-bottom: 0;
        color: var(--color-white);
        font-size: clamp(2.1rem, 5vw, 4.4rem);
        font-weight: 650;
        letter-spacing: 0;
        line-height: 1;
      }

      h2 {
        margin-bottom: 4px;
        color: var(--color-white);
        font-size: 1rem;
        font-weight: 650;
        letter-spacing: 0;
      }

      .header-summary {
        display: flex;
        align-items: center;
        gap: 8px;
        flex-wrap: wrap;
        justify-content: flex-end;
        color: var(--color-muted);
        font-size: 0.875rem;
      }

      .header-summary span {
        min-height: 34px;
        display: inline-flex;
        align-items: center;
        border: 1px solid var(--color-border);
        border-radius: 999px;
        padding: 6px 12px;
        background: var(--color-control);
        white-space: nowrap;
      }

      .calculator-layout {
        display: grid;
        grid-template-columns: minmax(0, 1fr) minmax(280px, 360px);
        gap: 18px;
        align-items: start;
      }

      .calculator-panel,
      .results-panel {
        border: 1px solid var(--color-border);
        border-radius: var(--radius-panel);
        background: var(--color-surface);
        box-shadow: var(--shadow-soft);
      }

      .calculator-panel {
        overflow: hidden;
      }

      .control-section,
      .subjects-section {
        padding: clamp(18px, 3vw, 28px);
      }

      .control-section {
        border-bottom: 1px solid var(--color-border);
      }

      .section-heading {
        display: flex;
        align-items: flex-start;
        justify-content: space-between;
        gap: 18px;
        margin-bottom: 18px;
      }

      .section-heading p {
        margin-bottom: 0;
        color: var(--color-muted);
        font-size: 0.925rem;
      }

      .subject-count-output {
        min-width: 48px;
        min-height: 44px;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        border: 1px solid var(--color-border-strong);
        border-radius: var(--radius-control);
        background: var(--color-control);
        color: var(--color-white);
        font-size: 1.1rem;
        font-weight: 650;
      }

      .subject-count-controls {
        display: grid;
        grid-template-columns: minmax(0, 1fr) 112px;
        gap: 16px;
        align-items: end;
      }

      .slider-field,
      .number-field,
      .text-field {
        display: grid;
        gap: 8px;
      }

      .field-label {
        color: var(--color-muted);
        font-size: 0.8125rem;
        font-weight: 600;
      }

      input {
        width: 100%;
        min-height: 44px;
        border: 1px solid var(--color-border);
        border-radius: var(--radius-control);
        background: var(--color-control);
        color: var(--color-text);
        outline: none;
        transition:
          border-color 160ms ease,
          background-color 160ms ease;
      }

      input[type="text"],
      input[type="number"] {
        padding: 10px 12px;
      }

      input:hover {
        border-color: var(--color-border-strong);
      }

      input:focus,
      button:focus-visible {
        border-color: var(--color-white);
        outline: 2px solid transparent;
      }

      input[type="range"] {
        min-height: 44px;
        padding: 0;
        border: 0;
        background: transparent;
        accent-color: var(--color-white);
        cursor: pointer;
      }

      input[type="range"]:focus {
        outline: 2px solid var(--color-white);
        outline-offset: 4px;
      }

      .subjects-grid {
        display: grid;
        gap: 12px;
      }

      .subject-card {
        display: grid;
        grid-template-columns: 44px minmax(118px, 148px) minmax(94px, 120px);
        gap: 12px;
        align-items: end;
        border: 1px solid var(--color-border);
        border-radius: var(--radius-panel);
        background: var(--color-surface-raised);
        padding: 14px;
        transition:
          border-color 160ms ease,
          background-color 160ms ease;
      }

      .subject-card:hover {
        border-color: var(--color-border-strong);
        background: #1a1a1a;
      }

      .subject-card-header {
        display: flex;
        align-items: center;
        gap: 10px;
        min-width: 0;
      }

      .subject-index {
        width: 28px;
        height: 28px;
        flex: 0 0 auto;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        border: 1px solid var(--color-border);
        border-radius: 50%;
        color: var(--color-muted);
        font-size: 0.78rem;
        font-weight: 700;
      }

      .form-actions {
        display: flex;
        justify-content: flex-end;
        gap: 10px;
        border-top: 1px solid var(--color-border);
        padding: 18px clamp(18px, 3vw, 28px);
      }

      .button {
        min-height: 44px;
        border-radius: var(--radius-control);
        padding: 10px 16px;
        cursor: pointer;
        font-weight: 650;
        transition:
          background-color 160ms ease,
          color 160ms ease,
          border-color 160ms ease;
      }

      .button-primary {
        background: var(--color-white);
        color: var(--color-inverse);
      }

      .button-primary:hover {
        background: #d9d9d9;
      }

      .button-secondary {
        border: 1px solid var(--color-border);
        background: var(--color-control);
        color: var(--color-text);
      }

      .button-secondary:hover {
        border-color: var(--color-border-strong);
        background: #1b1b1b;
      }

      .results-panel {
        position: sticky;
        top: 20px;
        padding: 24px;
      }

      .results-header {
        margin-bottom: 20px;
      }

      .results-list {
        display: grid;
        gap: 10px;
        margin: 0;
      }

      .result-row {
        display: flex;
        align-items: baseline;
        justify-content: space-between;
        gap: 16px;
        border-bottom: 1px solid var(--color-border);
        padding: 0 0 12px;
      }

      .result-row dt {
        color: var(--color-muted);
        font-size: 0.9rem;
      }

      .result-row dd {
        margin: 0;
        color: var(--color-white);
        font-size: 1.35rem;
        font-weight: 700;
      }

      .results-note {
        margin: 20px 0 0;
        color: var(--color-subtle);
        font-size: 0.875rem;
      }

      .form-error {
        display: none;
        margin: 20px 0 0;
        padding: 12px 14px;
        border: 1px solid var(--color-border-strong);
        border-left: 2px solid var(--color-white);
        border-radius: var(--radius-control);
        background: var(--color-control);
        color: var(--color-text);
        font-size: 0.875rem;
        line-height: 1.5;
      }

      .form-error.is-visible {
        display: block;
      }

      .button-primary[disabled] {
        opacity: 0.5;
        cursor: not-allowed;
      }

      @media (max-width: 920px) {
        .app-header {
          align-items: flex-start;
          flex-direction: column;
        }

        .header-summary {
          justify-content: flex-start;
        }

        .calculator-layout {
          grid-template-columns: 1fr;
        }

        .results-panel {
          position: static;
        }
      }

      @media (max-width: 680px) {
        .app-shell {
          width: min(100% - 28px, 1180px);
          padding: 24px 0;
        }

        .section-heading,
        .subject-count-controls {
          grid-template-columns: 1fr;
        }

        .section-heading {
          display: grid;
        }

        .subject-count-output {
          justify-self: start;
        }

        .compact-number-field {
          max-width: 160px;
        }

        .subject-card {
          grid-template-columns: 1fr;
        }

        .form-actions {
          flex-direction: column;
        }

        .button {
          width: 100%;
        }
      }

      @media (prefers-reduced-motion: reduce) {
        *,
        *::before,
        *::after {
          scroll-behavior: auto !important;
          transition-duration: 0.01ms !important;
          animation-duration: 0.01ms !important;
          animation-iteration-count: 1 !important;
        }
      }
    </style>
  </head>
  <body>
    <main class="app-shell" id="cgpa-app">
      <header class="app-header" aria-labelledby="app-title">
        <div>
          <p class="eyebrow">Academic workspace</p>
          <h1 id="app-title">CGPA Calculator</h1>
        </div>
        <div class="header-summary" aria-label="Current form summary">
          <span id="summary-subject-count">5 subjects</span>
          <span id="summary-credit-count">15 credits</span>
        </div>
      </header>

      <section class="calculator-layout" aria-label="CGPA calculator form">
        <form class="calculator-panel" id="cgpa-form">
          <section
            class="control-section"
            aria-labelledby="subject-count-title"
          >
            <div class="section-heading">
              <div>
                <h2 id="subject-count-title">Subjects</h2>
                <p>Choose how many courses to include in this calculation.</p>
              </div>
              <output
                class="subject-count-output"
                id="subject-count-output"
                for="subject-count-slider subject-count-input"
                >5</output
              >
            </div>

            <div class="subject-count-controls">
              <label class="slider-field" for="subject-count-slider">
                <span class="field-label">Number of subjects</span>
                <input
                  type="range"
                  id="subject-count-slider"
                  class="subject-count-slider"
                  min="1"
                  max="15"
                  value="5"
                />
              </label>

              <label
                class="number-field compact-number-field"
                for="subject-count-input"
              >
                <span class="field-label">Count</span>
                <input
                  type="number"
                  id="subject-count-input"
                  class="subject-count-input"
                  min="1"
                  max="15"
                  value="5"
                  inputmode="numeric"
                />
              </label>
            </div>
          </section>

          <section
            class="subjects-section"
            aria-labelledby="subject-list-title"
          >
            <div class="section-heading">
              <div>
                <h2 id="subject-list-title">Course details</h2>
                <p>Edit marks and credits for each subject.</p>
              </div>
            </div>

            <div
              class="subjects-grid"
              id="subjects-container"
              aria-live="polite"
            ></div>
          </section>

          <div class="form-actions">
            <button
              type="button"
              class="button button-primary"
              id="calculate-button"
            >
              Calculate CGPA
            </button>
            <button
              type="button"
              class="button button-secondary"
              id="reset-button"
            >
              Reset
            </button>
          </div>
        </form>

        <aside
          class="results-panel"
          id="results-card"
          aria-labelledby="results-title"
        >
          <div class="results-header">
            <p class="eyebrow">Reserved output</p>
            <h2 id="results-title">Results</h2>
          </div>

          <dl class="results-list">
            <div class="result-row">
              <dt>CGPA</dt>
              <dd id="result-cgpa">--</dd>
            </div>
            <div class="result-row">
              <dt>Percentage</dt>
              <dd id="result-percentage">--</dd>
            </div>
            <div class="result-row">
              <dt>Total Marks</dt>
              <dd id="result-total-marks">--</dd>
            </div>
            <div class="result-row">
              <dt>Average Marks</dt>
              <dd id="result-avg-marks">--</dd>
            </div>
          </dl>

          <p class="results-note" id="results-note">
            Fill in your subjects and calculate to see results here.
          </p>

          <p class="form-error" id="form-error" role="alert"></p>
        </aside>
      </section>
    </main>
    <script>
      const API_BASE = "";
      const CGPA_ENDPOINT = `${API_BASE}/api/cgpa/`;

      const MIN_SUBJECTS = 1;
      const MAX_SUBJECTS = 15;
      const DEFAULT_SUBJECTS = 5;
      const DEFAULT_CREDITS = 3;
      const DEFAULT_MARKS = 90;

      const elements = {
        form: document.getElementById("cgpa-form"),
        subjectSlider: document.getElementById("subject-count-slider"),
        subjectInput: document.getElementById("subject-count-input"),
        subjectOutput: document.getElementById("subject-count-output"),
        subjectsContainer: document.getElementById("subjects-container"),
        calculateButton: document.getElementById("calculate-button"),
        resetButton: document.getElementById("reset-button"),
        summarySubjectCount: document.getElementById("summary-subject-count"),
        summaryCreditCount: document.getElementById("summary-credit-count"),
        resultCgpa: document.getElementById("result-cgpa"),
        resultPercentage: document.getElementById("result-percentage"),
        resultTotalMarks: document.getElementById("result-total-marks"),
        resultAvgMarks: document.getElementById("result-avg-marks"),
        resultsNote: document.getElementById("results-note"),
        formError: document.getElementById("form-error"),
      };

      let subjectCount = DEFAULT_SUBJECTS;

      function clampSubjectCount(value) {
        const numericValue = Number.parseInt(value, 10);

        if (Number.isNaN(numericValue)) {
          return MIN_SUBJECTS;
        }

        return Math.min(Math.max(numericValue, MIN_SUBJECTS), MAX_SUBJECTS);
      }

      function createSubjectCard(index, subject = {}) {
        const subjectNumber = index + 1;
        const subjectCredits = Number.isFinite(subject.credits)
          ? subject.credits
          : DEFAULT_CREDITS;
        const subjectMarks = Number.isFinite(subject.marks)
          ? subject.marks
          : DEFAULT_MARKS;

        return `
    <article class="subject-card" data-subject-index="${subjectNumber}" aria-label="Subject ${subjectNumber}">
      <div class="subject-card-header">
        <span class="subject-index" aria-hidden="true">${subjectNumber}</span>
      </div>

      <label class="number-field" for="subject-marks-${subjectNumber}">
        <span class="field-label">Marks</span>
        <input
          type="number"
          id="subject-marks-${subjectNumber}"
          name="subjects[${index}][marks]"
          class="subject-marks-input"
          min="0"
          max="100"
          value="${subjectMarks}"
          inputmode="numeric"
          step="1"
        />
      </label>

      <label class="number-field" for="subject-credits-${subjectNumber}">
        <span class="field-label">Credits</span>
        <input
          type="number"
          id="subject-credits-${subjectNumber}"
          name="subjects[${index}][credits]"
          class="subject-credits-input"
          min="1"
          max="10"
          value="${subjectCredits}"
          inputmode="numeric"
          step="1"
        />
      </label>
    </article>
  `;
      }

      function getSubjectData() {
        const cards = [
          ...elements.subjectsContainer.querySelectorAll(".subject-card"),
        ];

        return cards.map((card) => {
          const marksInput = card.querySelector(".subject-marks-input");
          const creditsInput = card.querySelector(".subject-credits-input");

          return {
            marks: Number.parseInt(marksInput.value, 10) || 0,
            credits: Number.parseInt(creditsInput.value, 10) || 0,
          };
        });
      }

      function updateSubjectCount(nextCount) {
        subjectCount = clampSubjectCount(nextCount);
        elements.subjectSlider.value = subjectCount;
        elements.subjectInput.value = subjectCount;
        elements.subjectOutput.value = subjectCount;
        elements.subjectOutput.textContent = subjectCount;
        renderSubjects(subjectCount);
      }

      function updateSummary() {
        const subjects = getSubjectData();
        const totalCredits = subjects.reduce(
          (sum, subject) => sum + subject.credits,
          0,
        );
        const subjectLabel = subjectCount === 1 ? "subject" : "subjects";
        const creditLabel = totalCredits === 1 ? "credit" : "credits";

        elements.summarySubjectCount.textContent = `${subjectCount} ${subjectLabel}`;
        elements.summaryCreditCount.textContent = `${formatNumber(totalCredits)} ${creditLabel}`;
      }

      function renderSubjects(count = subjectCount) {
        const nextCount = clampSubjectCount(count);
        const existingSubjects = getSubjectData();

        elements.subjectsContainer.innerHTML = Array.from(
          { length: nextCount },
          (_, index) => {
            const savedSubject = existingSubjects[index];

            return createSubjectCard(index, savedSubject);
          },
        ).join("");

        updateSummary();
      }

      function formatNumber(value) {
        return Number.isInteger(value) ? value.toString() : value.toFixed(1);
      }

      function setError(message) {
        if (!message) {
          elements.formError.textContent = "";
          elements.formError.classList.remove("is-visible");
          return;
        }
        elements.formError.textContent = message;
        elements.formError.classList.add("is-visible");
      }

      function setLoading(isLoading) {
        elements.calculateButton.disabled = isLoading;
        elements.calculateButton.textContent = isLoading
          ? "Calculating…"
          : "Calculate CGPA";
      }

      // Extracts a human-readable message regardless of which shape the
      // backend returned it in: the custom `errors` array from api_response,
      // FastAPI's default pydantic validation array (`detail`), or a plain
      // string `detail`.
      function extractErrorMessage(body, fallback) {
        if (!body) return fallback;
        if (Array.isArray(body.errors) && body.errors.length) {
          return body.errors.join(" ");
        }
        if (typeof body.message === "string" && body.message && !body.success) {
          return body.message;
        }
        if (Array.isArray(body.detail) && body.detail.length) {
          return body.detail
            .map((item) => item.msg || JSON.stringify(item))
            .join(" ");
        }
        if (typeof body.detail === "string") {
          return body.detail;
        }
        return fallback;
      }

      function clearResults() {
        elements.resultCgpa.textContent = "--";
        elements.resultPercentage.textContent = "--";
        elements.resultTotalMarks.textContent = "--";
        elements.resultAvgMarks.textContent = "--";
      }

      async function calculateCGPA() {
        setError(null);

        const subjects = getSubjectData();

        // Client-side guard so obviously invalid input never round-trips
        // to the server — mirrors RequestModel's own validation rules.
        const invalidCredit = subjects.some(
          (s) => s.credits < 1 || s.credits > 10,
        );
        const invalidMarks = subjects.some((s) => s.marks < 0 || s.marks > 100);

        if (subjects.length === 0) {
          setError("Add at least one subject.");
          return;
        }
        if (invalidMarks) {
          setError("Marks must be between 0 and 100 for every subject.");
          return;
        }
        if (invalidCredit) {
          setError("Credits must be between 1 and 10 for every subject.");
          return;
        }

        const payload = {
          request_model_marks_list: subjects.map((s) => s.marks),
          request_model_credits_list: subjects.map((s) => s.credits),
        };

        setLoading(true);
        elements.resultsNote.textContent = "Calculating…";

        try {
          const response = await fetch(CGPA_ENDPOINT, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
          });

          const body = await response.json().catch(() => null);

          if (!response.ok || !body?.success) {
            setError(
              extractErrorMessage(
                body,
                `Request failed (${response.status}). Please check your inputs.`,
              ),
            );
            clearResults();
            elements.resultsNote.textContent =
              "Fill in your subjects and calculate to see results here.";
            return;
          }

          const data = body.data || {};
          elements.resultCgpa.textContent = data.cgpa ?? "--";
          elements.resultPercentage.textContent =
            data.percentage != null ? `${data.percentage}%` : "--";
          elements.resultTotalMarks.textContent = data.total_marks ?? "--";
          elements.resultAvgMarks.textContent =
            data.avg_marks != null ? Number(data.avg_marks).toFixed(2) : "--";

          elements.resultsNote.textContent = body.message || "Calculated.";
        } catch (err) {
          setError(
            "Could not reach the server. Check your connection and confirm the API is running.",
          );
          clearResults();
          elements.resultsNote.textContent =
            "Fill in your subjects and calculate to see results here.";
        } finally {
          setLoading(false);
        }
      }

      function resetForm() {
        subjectCount = DEFAULT_SUBJECTS;
        setError(null);
        clearResults();
        elements.resultsNote.textContent =
          "Fill in your subjects and calculate to see results here.";
        updateSubjectCount(DEFAULT_SUBJECTS);
      }

      function bindEvents() {
        elements.subjectSlider.addEventListener("input", (event) => {
          updateSubjectCount(event.target.value);
        });

        elements.subjectInput.addEventListener("input", (event) => {
          updateSubjectCount(event.target.value);
        });

        elements.subjectInput.addEventListener("blur", (event) => {
          updateSubjectCount(event.target.value);
        });

        elements.subjectsContainer.addEventListener("input", updateSummary);
        elements.calculateButton.addEventListener("click", calculateCGPA);
        elements.resetButton.addEventListener("click", resetForm);

        elements.form.addEventListener("submit", (event) => {
          event.preventDefault();
          calculateCGPA();
        });
      }

      bindEvents();
      renderSubjects();
    </script>
  </body>
</html>
""",
}

# ============================================================================ #
# ============================================================================ #


@app.get("/", response_class=HTMLResponse)
def index():
    return HTMLResponse(content=FRONTEND["home"])


@app.get("/ui/", include_in_schema=False, status_code=status.HTTP_200_OK)
async def ui():
    return HTMLResponse(content=FRONTEND["UI"])


# ============================================================================ #
# HELPER FILES
# ============================================================================ #


"""
# ============================================================================ #
# pyproject.toml
# ============================================================================ #
[project]
name = "cgpa-calc-fastapi"
version = "0.1.0"
description = "Add your description here"
readme = "README.md"
requires-python = ">=3.13"
dependencies = ["fastapi", "uvicorn", "pydantic", "jinja2", "python-dotenv"]
# ============================================================================ #
# ============================================================================ #
"""


"""
# ============================================================================ #
# .python-version
# ============================================================================ #
3.13
# ============================================================================ #
# ============================================================================ #
"""


"""
# ============================================================================ #
# uv.lock
# ============================================================================ #
version = 1
revision = 3
requires-python = ">=3.13"

[[package]]
name = "annotated-doc"
version = "0.0.4"
source = { registry = "https://pypi.org/simple" }
sdist = { url = "https://files.pythonhosted.org/packages/57/ba/046ceea27344560984e26a590f90bc7f4a75b06701f653222458922b558c/annotated_doc-0.0.4.tar.gz", hash = "sha256:fbcda96e87e9c92ad167c2e53839e57503ecfda18804ea28102353485033faa4", size = 7288, upload-time = "2025-11-10T22:07:42.062Z" }
wheels = [
    { url = "https://files.pythonhosted.org/packages/1e/d3/26bf1008eb3d2daa8ef4cacc7f3bfdc11818d111f7e2d0201bc6e3b49d45/annotated_doc-0.0.4-py3-none-any.whl", hash = "sha256:571ac1dc6991c450b25a9c2d84a3705e2ae7a53467b5d111c24fa8baabbed320", size = 5303, upload-time = "2025-11-10T22:07:40.673Z" },
]

[[package]]
name = "annotated-types"
version = "0.7.0"
source = { registry = "https://pypi.org/simple" }
sdist = { url = "https://files.pythonhosted.org/packages/ee/67/531ea369ba64dcff5ec9c3402f9f51bf748cec26dde048a2f973a4eea7f5/annotated_types-0.7.0.tar.gz", hash = "sha256:aff07c09a53a08bc8cfccb9c85b05f1aa9a2a6f23728d790723543408344ce89", size = 16081, upload-time = "2024-05-20T21:33:25.928Z" }
wheels = [
    { url = "https://files.pythonhosted.org/packages/78/b6/6307fbef88d9b5ee7421e68d78a9f162e0da4900bc5f5793f6d3d0e34fb8/annotated_types-0.7.0-py3-none-any.whl", hash = "sha256:1f02e8b43a8fbbc3f3e0d4f0f4bfc8131bcb4eebe8849b8e5c773f3a1c582a53", size = 13643, upload-time = "2024-05-20T21:33:24.1Z" },
]

[[package]]
name = "anyio"
version = "4.14.1"
source = { registry = "https://pypi.org/simple" }
dependencies = [
    { name = "idna" },
]
sdist = { url = "https://files.pythonhosted.org/packages/3b/72/5562aabb8dd7181e8e860622a38bea08d17842b99ecd4c91f84ac95251b0/anyio-4.14.1.tar.gz", hash = "sha256:8d648a3544c1a700e3ff78615cd679e4c5c3f149904287e73687b2596963629e", size = 254831, upload-time = "2026-06-24T20:56:06.017Z" }
wheels = [
    { url = "https://files.pythonhosted.org/packages/b0/7b/90df4a0a816d98d6ea26f559d87836d494a2cf1fcf063be67df50a7bcc30/anyio-4.14.1-py3-none-any.whl", hash = "sha256:4e5533c5b8ff0a24f5d7a176cbe6877129cd183893f66b537f8f227d10527d72", size = 124875, upload-time = "2026-06-24T20:56:04.413Z" },
]

[[package]]
name = "cgpa-calc-fastapi"
version = "0.1.0"
source = { virtual = "." }
dependencies = [
    { name = "fastapi" },
    { name = "jinja2" },
    { name = "pydantic" },
    { name = "python-dotenv" },
    { name = "uvicorn" },
]

[package.metadata]
requires-dist = [
    { name = "fastapi" },
    { name = "jinja2" },
    { name = "pydantic" },
    { name = "python-dotenv" },
    { name = "uvicorn" },
]

[[package]]
name = "click"
version = "8.4.2"
source = { registry = "https://pypi.org/simple" }
dependencies = [
    { name = "colorama", marker = "sys_platform == 'win32'" },
]
sdist = { url = "https://files.pythonhosted.org/packages/76/d4/81420972a676e8ffea40450d8c8c92943e7218a78fe9b64359836cc9876b/click-8.4.2.tar.gz", hash = "sha256:9a6cea6e60b17ebe0a44c5cc636d94f09bd66142c1cd7d8b4cd731c4917a15f6", size = 338000, upload-time = "2026-06-24T17:45:15.148Z" }
wheels = [
    { url = "https://files.pythonhosted.org/packages/fb/e2/79c688af8b210d232694e31e59da9f6ec747bae31c3f5946e4e9b98860d5/click-8.4.2-py3-none-any.whl", hash = "sha256:e6f9f66136c816745b9d65817da91d61d957fb16e02e4dcd0552553c5a197b76", size = 119243, upload-time = "2026-06-24T17:45:13.73Z" },
]

[[package]]
name = "colorama"
version = "0.4.6"
source = { registry = "https://pypi.org/simple" }
sdist = { url = "https://files.pythonhosted.org/packages/d8/53/6f443c9a4a8358a93a6792e2acffb9d9d5cb0a5cfd8802644b7b1c9a02e4/colorama-0.4.6.tar.gz", hash = "sha256:08695f5cb7ed6e0531a20572697297273c47b8cae5a63ffc6d6ed5c201be6e44", size = 27697, upload-time = "2022-10-25T02:36:22.414Z" }
wheels = [
    { url = "https://files.pythonhosted.org/packages/d1/d6/3965ed04c63042e047cb6a3e6ed1a63a35087b6a609aa3a15ed8ac56c221/colorama-0.4.6-py2.py3-none-any.whl", hash = "sha256:4f1d9991f5acc0ca119f9d443620b77f9d6b33703e51011c16baf57afb285fc6", size = 25335, upload-time = "2022-10-25T02:36:20.889Z" },
]

[[package]]
name = "fastapi"
version = "0.139.0"
source = { registry = "https://pypi.org/simple" }
dependencies = [
    { name = "annotated-doc" },
    { name = "pydantic" },
    { name = "starlette" },
    { name = "typing-extensions" },
    { name = "typing-inspection" },
]
sdist = { url = "https://files.pythonhosted.org/packages/d3/af/a5f50ccfa659ec1802cb4ca842c23f06d906a8cc9aef6016a2caeea3d4ed/fastapi-0.139.0.tar.gz", hash = "sha256:99ab7b2d92223c76d6cf10757ab3f89d45b38267fc20b2a136cf02f6beac3145", size = 423016, upload-time = "2026-07-01T16:35:33.436Z" }
wheels = [
    { url = "https://files.pythonhosted.org/packages/9e/7c/8e3c6ad324ea5cb36604fc3f968554887891c316d9dfde57761611d907ad/fastapi-0.139.0-py3-none-any.whl", hash = "sha256:cf15e1e9e667ddb0ad63811e60bd11390d1aac838ca4a7a23f421807b2308189", size = 130339, upload-time = "2026-07-01T16:35:32.19Z" },
]

[[package]]
name = "h11"
version = "0.16.0"
source = { registry = "https://pypi.org/simple" }
sdist = { url = "https://files.pythonhosted.org/packages/01/ee/02a2c011bdab74c6fb3c75474d40b3052059d95df7e73351460c8588d963/h11-0.16.0.tar.gz", hash = "sha256:4e35b956cf45792e4caa5885e69fba00bdbc6ffafbfa020300e549b208ee5ff1", size = 101250, upload-time = "2025-04-24T03:35:25.427Z" }
wheels = [
    { url = "https://files.pythonhosted.org/packages/04/4b/29cac41a4d98d144bf5f6d33995617b185d14b22401f75ca86f384e87ff1/h11-0.16.0-py3-none-any.whl", hash = "sha256:63cf8bbe7522de3bf65932fda1d9c2772064ffb3dae62d55932da54b31cb6c86", size = 37515, upload-time = "2025-04-24T03:35:24.344Z" },
]

[[package]]
name = "idna"
version = "3.18"
source = { registry = "https://pypi.org/simple" }
sdist = { url = "https://files.pythonhosted.org/packages/cd/63/9496c57188a2ee585e0f1db071d75089a11e98aa86eb99d9d7618fc1edce/idna-3.18.tar.gz", hash = "sha256:ffb385a7e039654cef1ab9ef32c6fafe283c0c0467bba1d9029738ce4a14a848", size = 196711, upload-time = "2026-06-02T14:34:07.794Z" }
wheels = [
    { url = "https://files.pythonhosted.org/packages/1e/5e/d4e9f1a599fb8e573b7b87160658329fbf28d19eac2718f51fc3def3aa5a/idna-3.18-py3-none-any.whl", hash = "sha256:7f952cbe720b688055e3f87de14f5c3e5fdaa8bc3928985c4077ca689de849a2", size = 65455, upload-time = "2026-06-02T14:34:06.319Z" },
]

[[package]]
name = "jinja2"
version = "3.1.6"
source = { registry = "https://pypi.org/simple" }
dependencies = [
    { name = "markupsafe" },
]
sdist = { url = "https://files.pythonhosted.org/packages/df/bf/f7da0350254c0ed7c72f3e33cef02e048281fec7ecec5f032d4aac52226b/jinja2-3.1.6.tar.gz", hash = "sha256:0137fb05990d35f1275a587e9aee6d56da821fc83491a0fb838183be43f66d6d", size = 245115, upload-time = "2025-03-05T20:05:02.478Z" }
wheels = [
    { url = "https://files.pythonhosted.org/packages/62/a1/3d680cbfd5f4b8f15abc1d571870c5fc3e594bb582bc3b64ea099db13e56/jinja2-3.1.6-py3-none-any.whl", hash = "sha256:85ece4451f492d0c13c5dd7c13a64681a86afae63a5f347908daf103ce6d2f67", size = 134899, upload-time = "2025-03-05T20:05:00.369Z" },
]

[[package]]
name = "markupsafe"
version = "3.0.3"
source = { registry = "https://pypi.org/simple" }
sdist = { url = "https://files.pythonhosted.org/packages/7e/99/7690b6d4034fffd95959cbe0c02de8deb3098cc577c67bb6a24fe5d7caa7/markupsafe-3.0.3.tar.gz", hash = "sha256:722695808f4b6457b320fdc131280796bdceb04ab50fe1795cd540799ebe1698", size = 80313, upload-time = "2025-09-27T18:37:40.426Z" }
wheels = [
    { url = "https://files.pythonhosted.org/packages/38/2f/907b9c7bbba283e68f20259574b13d005c121a0fa4c175f9bed27c4597ff/markupsafe-3.0.3-cp313-cp313-macosx_10_13_x86_64.whl", hash = "sha256:e1cf1972137e83c5d4c136c43ced9ac51d0e124706ee1c8aa8532c1287fa8795", size = 11622, upload-time = "2025-09-27T18:36:41.777Z" },
    { url = "https://files.pythonhosted.org/packages/9c/d9/5f7756922cdd676869eca1c4e3c0cd0df60ed30199ffd775e319089cb3ed/markupsafe-3.0.3-cp313-cp313-macosx_11_0_arm64.whl", hash = "sha256:116bb52f642a37c115f517494ea5feb03889e04df47eeff5b130b1808ce7c219", size = 12029, upload-time = "2025-09-27T18:36:43.257Z" },
    { url = "https://files.pythonhosted.org/packages/00/07/575a68c754943058c78f30db02ee03a64b3c638586fba6a6dd56830b30a3/markupsafe-3.0.3-cp313-cp313-manylinux2014_aarch64.manylinux_2_17_aarch64.manylinux_2_28_aarch64.whl", hash = "sha256:133a43e73a802c5562be9bbcd03d090aa5a1fe899db609c29e8c8d815c5f6de6", size = 24374, upload-time = "2025-09-27T18:36:44.508Z" },
    { url = "https://files.pythonhosted.org/packages/a9/21/9b05698b46f218fc0e118e1f8168395c65c8a2c750ae2bab54fc4bd4e0e8/markupsafe-3.0.3-cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl", hash = "sha256:ccfcd093f13f0f0b7fdd0f198b90053bf7b2f02a3927a30e63f3ccc9df56b676", size = 22980, upload-time = "2025-09-27T18:36:45.385Z" },
    { url = "https://files.pythonhosted.org/packages/7f/71/544260864f893f18b6827315b988c146b559391e6e7e8f7252839b1b846a/markupsafe-3.0.3-cp313-cp313-manylinux_2_31_riscv64.manylinux_2_39_riscv64.whl", hash = "sha256:509fa21c6deb7a7a273d629cf5ec029bc209d1a51178615ddf718f5918992ab9", size = 21990, upload-time = "2025-09-27T18:36:46.916Z" },
    { url = "https://files.pythonhosted.org/packages/c2/28/b50fc2f74d1ad761af2f5dcce7492648b983d00a65b8c0e0cb457c82ebbe/markupsafe-3.0.3-cp313-cp313-musllinux_1_2_aarch64.whl", hash = "sha256:a4afe79fb3de0b7097d81da19090f4df4f8d3a2b3adaa8764138aac2e44f3af1", size = 23784, upload-time = "2025-09-27T18:36:47.884Z" },
    { url = "https://files.pythonhosted.org/packages/ed/76/104b2aa106a208da8b17a2fb72e033a5a9d7073c68f7e508b94916ed47a9/markupsafe-3.0.3-cp313-cp313-musllinux_1_2_riscv64.whl", hash = "sha256:795e7751525cae078558e679d646ae45574b47ed6e7771863fcc079a6171a0fc", size = 21588, upload-time = "2025-09-27T18:36:48.82Z" },
    { url = "https://files.pythonhosted.org/packages/b5/99/16a5eb2d140087ebd97180d95249b00a03aa87e29cc224056274f2e45fd6/markupsafe-3.0.3-cp313-cp313-musllinux_1_2_x86_64.whl", hash = "sha256:8485f406a96febb5140bfeca44a73e3ce5116b2501ac54fe953e488fb1d03b12", size = 23041, upload-time = "2025-09-27T18:36:49.797Z" },
    { url = "https://files.pythonhosted.org/packages/19/bc/e7140ed90c5d61d77cea142eed9f9c303f4c4806f60a1044c13e3f1471d0/markupsafe-3.0.3-cp313-cp313-win32.whl", hash = "sha256:bdd37121970bfd8be76c5fb069c7751683bdf373db1ed6c010162b2a130248ed", size = 14543, upload-time = "2025-09-27T18:36:51.584Z" },
    { url = "https://files.pythonhosted.org/packages/05/73/c4abe620b841b6b791f2edc248f556900667a5a1cf023a6646967ae98335/markupsafe-3.0.3-cp313-cp313-win_amd64.whl", hash = "sha256:9a1abfdc021a164803f4d485104931fb8f8c1efd55bc6b748d2f5774e78b62c5", size = 15113, upload-time = "2025-09-27T18:36:52.537Z" },
    { url = "https://files.pythonhosted.org/packages/f0/3a/fa34a0f7cfef23cf9500d68cb7c32dd64ffd58a12b09225fb03dd37d5b80/markupsafe-3.0.3-cp313-cp313-win_arm64.whl", hash = "sha256:7e68f88e5b8799aa49c85cd116c932a1ac15caaa3f5db09087854d218359e485", size = 13911, upload-time = "2025-09-27T18:36:53.513Z" },
    { url = "https://files.pythonhosted.org/packages/e4/d7/e05cd7efe43a88a17a37b3ae96e79a19e846f3f456fe79c57ca61356ef01/markupsafe-3.0.3-cp313-cp313t-macosx_10_13_x86_64.whl", hash = "sha256:218551f6df4868a8d527e3062d0fb968682fe92054e89978594c28e642c43a73", size = 11658, upload-time = "2025-09-27T18:36:54.819Z" },
    { url = "https://files.pythonhosted.org/packages/99/9e/e412117548182ce2148bdeacdda3bb494260c0b0184360fe0d56389b523b/markupsafe-3.0.3-cp313-cp313t-macosx_11_0_arm64.whl", hash = "sha256:3524b778fe5cfb3452a09d31e7b5adefeea8c5be1d43c4f810ba09f2ceb29d37", size = 12066, upload-time = "2025-09-27T18:36:55.714Z" },
    { url = "https://files.pythonhosted.org/packages/bc/e6/fa0ffcda717ef64a5108eaa7b4f5ed28d56122c9a6d70ab8b72f9f715c80/markupsafe-3.0.3-cp313-cp313t-manylinux2014_aarch64.manylinux_2_17_aarch64.manylinux_2_28_aarch64.whl", hash = "sha256:4e885a3d1efa2eadc93c894a21770e4bc67899e3543680313b09f139e149ab19", size = 25639, upload-time = "2025-09-27T18:36:56.908Z" },
    { url = "https://files.pythonhosted.org/packages/96/ec/2102e881fe9d25fc16cb4b25d5f5cde50970967ffa5dddafdb771237062d/markupsafe-3.0.3-cp313-cp313t-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl", hash = "sha256:8709b08f4a89aa7586de0aadc8da56180242ee0ada3999749b183aa23df95025", size = 23569, upload-time = "2025-09-27T18:36:57.913Z" },
    { url = "https://files.pythonhosted.org/packages/4b/30/6f2fce1f1f205fc9323255b216ca8a235b15860c34b6798f810f05828e32/markupsafe-3.0.3-cp313-cp313t-manylinux_2_31_riscv64.manylinux_2_39_riscv64.whl", hash = "sha256:b8512a91625c9b3da6f127803b166b629725e68af71f8184ae7e7d54686a56d6", size = 23284, upload-time = "2025-09-27T18:36:58.833Z" },
    { url = "https://files.pythonhosted.org/packages/58/47/4a0ccea4ab9f5dcb6f79c0236d954acb382202721e704223a8aafa38b5c8/markupsafe-3.0.3-cp313-cp313t-musllinux_1_2_aarch64.whl", hash = "sha256:9b79b7a16f7fedff2495d684f2b59b0457c3b493778c9eed31111be64d58279f", size = 24801, upload-time = "2025-09-27T18:36:59.739Z" },
    { url = "https://files.pythonhosted.org/packages/6a/70/3780e9b72180b6fecb83a4814d84c3bf4b4ae4bf0b19c27196104149734c/markupsafe-3.0.3-cp313-cp313t-musllinux_1_2_riscv64.whl", hash = "sha256:12c63dfb4a98206f045aa9563db46507995f7ef6d83b2f68eda65c307c6829eb", size = 22769, upload-time = "2025-09-27T18:37:00.719Z" },
    { url = "https://files.pythonhosted.org/packages/98/c5/c03c7f4125180fc215220c035beac6b9cb684bc7a067c84fc69414d315f5/markupsafe-3.0.3-cp313-cp313t-musllinux_1_2_x86_64.whl", hash = "sha256:8f71bc33915be5186016f675cd83a1e08523649b0e33efdb898db577ef5bb009", size = 23642, upload-time = "2025-09-27T18:37:01.673Z" },
    { url = "https://files.pythonhosted.org/packages/80/d6/2d1b89f6ca4bff1036499b1e29a1d02d282259f3681540e16563f27ebc23/markupsafe-3.0.3-cp313-cp313t-win32.whl", hash = "sha256:69c0b73548bc525c8cb9a251cddf1931d1db4d2258e9599c28c07ef3580ef354", size = 14612, upload-time = "2025-09-27T18:37:02.639Z" },
    { url = "https://files.pythonhosted.org/packages/2b/98/e48a4bfba0a0ffcf9925fe2d69240bfaa19c6f7507b8cd09c70684a53c1e/markupsafe-3.0.3-cp313-cp313t-win_amd64.whl", hash = "sha256:1b4b79e8ebf6b55351f0d91fe80f893b4743f104bff22e90697db1590e47a218", size = 15200, upload-time = "2025-09-27T18:37:03.582Z" },
    { url = "https://files.pythonhosted.org/packages/0e/72/e3cc540f351f316e9ed0f092757459afbc595824ca724cbc5a5d4263713f/markupsafe-3.0.3-cp313-cp313t-win_arm64.whl", hash = "sha256:ad2cf8aa28b8c020ab2fc8287b0f823d0a7d8630784c31e9ee5edea20f406287", size = 13973, upload-time = "2025-09-27T18:37:04.929Z" },
    { url = "https://files.pythonhosted.org/packages/33/8a/8e42d4838cd89b7dde187011e97fe6c3af66d8c044997d2183fbd6d31352/markupsafe-3.0.3-cp314-cp314-macosx_10_13_x86_64.whl", hash = "sha256:eaa9599de571d72e2daf60164784109f19978b327a3910d3e9de8c97b5b70cfe", size = 11619, upload-time = "2025-09-27T18:37:06.342Z" },
    { url = "https://files.pythonhosted.org/packages/b5/64/7660f8a4a8e53c924d0fa05dc3a55c9cee10bbd82b11c5afb27d44b096ce/markupsafe-3.0.3-cp314-cp314-macosx_11_0_arm64.whl", hash = "sha256:c47a551199eb8eb2121d4f0f15ae0f923d31350ab9280078d1e5f12b249e0026", size = 12029, upload-time = "2025-09-27T18:37:07.213Z" },
    { url = "https://files.pythonhosted.org/packages/da/ef/e648bfd021127bef5fa12e1720ffed0c6cbb8310c8d9bea7266337ff06de/markupsafe-3.0.3-cp314-cp314-manylinux2014_aarch64.manylinux_2_17_aarch64.manylinux_2_28_aarch64.whl", hash = "sha256:f34c41761022dd093b4b6896d4810782ffbabe30f2d443ff5f083e0cbbb8c737", size = 24408, upload-time = "2025-09-27T18:37:09.572Z" },
    { url = "https://files.pythonhosted.org/packages/41/3c/a36c2450754618e62008bf7435ccb0f88053e07592e6028a34776213d877/markupsafe-3.0.3-cp314-cp314-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl", hash = "sha256:457a69a9577064c05a97c41f4e65148652db078a3a509039e64d3467b9e7ef97", size = 23005, upload-time = "2025-09-27T18:37:10.58Z" },
    { url = "https://files.pythonhosted.org/packages/bc/20/b7fdf89a8456b099837cd1dc21974632a02a999ec9bf7ca3e490aacd98e7/markupsafe-3.0.3-cp314-cp314-manylinux_2_31_riscv64.manylinux_2_39_riscv64.whl", hash = "sha256:e8afc3f2ccfa24215f8cb28dcf43f0113ac3c37c2f0f0806d8c70e4228c5cf4d", size = 22048, upload-time = "2025-09-27T18:37:11.547Z" },
    { url = "https://files.pythonhosted.org/packages/9a/a7/591f592afdc734f47db08a75793a55d7fbcc6902a723ae4cfbab61010cc5/markupsafe-3.0.3-cp314-cp314-musllinux_1_2_aarch64.whl", hash = "sha256:ec15a59cf5af7be74194f7ab02d0f59a62bdcf1a537677ce67a2537c9b87fcda", size = 23821, upload-time = "2025-09-27T18:37:12.48Z" },
    { url = "https://files.pythonhosted.org/packages/7d/33/45b24e4f44195b26521bc6f1a82197118f74df348556594bd2262bda1038/markupsafe-3.0.3-cp314-cp314-musllinux_1_2_riscv64.whl", hash = "sha256:0eb9ff8191e8498cca014656ae6b8d61f39da5f95b488805da4bb029cccbfbaf", size = 21606, upload-time = "2025-09-27T18:37:13.485Z" },
    { url = "https://files.pythonhosted.org/packages/ff/0e/53dfaca23a69fbfbbf17a4b64072090e70717344c52eaaaa9c5ddff1e5f0/markupsafe-3.0.3-cp314-cp314-musllinux_1_2_x86_64.whl", hash = "sha256:2713baf880df847f2bece4230d4d094280f4e67b1e813eec43b4c0e144a34ffe", size = 23043, upload-time = "2025-09-27T18:37:14.408Z" },
    { url = "https://files.pythonhosted.org/packages/46/11/f333a06fc16236d5238bfe74daccbca41459dcd8d1fa952e8fbd5dccfb70/markupsafe-3.0.3-cp314-cp314-win32.whl", hash = "sha256:729586769a26dbceff69f7a7dbbf59ab6572b99d94576a5592625d5b411576b9", size = 14747, upload-time = "2025-09-27T18:37:15.36Z" },
    { url = "https://files.pythonhosted.org/packages/28/52/182836104b33b444e400b14f797212f720cbc9ed6ba34c800639d154e821/markupsafe-3.0.3-cp314-cp314-win_amd64.whl", hash = "sha256:bdc919ead48f234740ad807933cdf545180bfbe9342c2bb451556db2ed958581", size = 15341, upload-time = "2025-09-27T18:37:16.496Z" },
    { url = "https://files.pythonhosted.org/packages/6f/18/acf23e91bd94fd7b3031558b1f013adfa21a8e407a3fdb32745538730382/markupsafe-3.0.3-cp314-cp314-win_arm64.whl", hash = "sha256:5a7d5dc5140555cf21a6fefbdbf8723f06fcd2f63ef108f2854de715e4422cb4", size = 14073, upload-time = "2025-09-27T18:37:17.476Z" },
    { url = "https://files.pythonhosted.org/packages/3c/f0/57689aa4076e1b43b15fdfa646b04653969d50cf30c32a102762be2485da/markupsafe-3.0.3-cp314-cp314t-macosx_10_13_x86_64.whl", hash = "sha256:1353ef0c1b138e1907ae78e2f6c63ff67501122006b0f9abad68fda5f4ffc6ab", size = 11661, upload-time = "2025-09-27T18:37:18.453Z" },
    { url = "https://files.pythonhosted.org/packages/89/c3/2e67a7ca217c6912985ec766c6393b636fb0c2344443ff9d91404dc4c79f/markupsafe-3.0.3-cp314-cp314t-macosx_11_0_arm64.whl", hash = "sha256:1085e7fbddd3be5f89cc898938f42c0b3c711fdcb37d75221de2666af647c175", size = 12069, upload-time = "2025-09-27T18:37:19.332Z" },
    { url = "https://files.pythonhosted.org/packages/f0/00/be561dce4e6ca66b15276e184ce4b8aec61fe83662cce2f7d72bd3249d28/markupsafe-3.0.3-cp314-cp314t-manylinux2014_aarch64.manylinux_2_17_aarch64.manylinux_2_28_aarch64.whl", hash = "sha256:1b52b4fb9df4eb9ae465f8d0c228a00624de2334f216f178a995ccdcf82c4634", size = 25670, upload-time = "2025-09-27T18:37:20.245Z" },
    { url = "https://files.pythonhosted.org/packages/50/09/c419f6f5a92e5fadde27efd190eca90f05e1261b10dbd8cbcb39cd8ea1dc/markupsafe-3.0.3-cp314-cp314t-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl", hash = "sha256:fed51ac40f757d41b7c48425901843666a6677e3e8eb0abcff09e4ba6e664f50", size = 23598, upload-time = "2025-09-27T18:37:21.177Z" },
    { url = "https://files.pythonhosted.org/packages/22/44/a0681611106e0b2921b3033fc19bc53323e0b50bc70cffdd19f7d679bb66/markupsafe-3.0.3-cp314-cp314t-manylinux_2_31_riscv64.manylinux_2_39_riscv64.whl", hash = "sha256:f190daf01f13c72eac4efd5c430a8de82489d9cff23c364c3ea822545032993e", size = 23261, upload-time = "2025-09-27T18:37:22.167Z" },
    { url = "https://files.pythonhosted.org/packages/5f/57/1b0b3f100259dc9fffe780cfb60d4be71375510e435efec3d116b6436d43/markupsafe-3.0.3-cp314-cp314t-musllinux_1_2_aarch64.whl", hash = "sha256:e56b7d45a839a697b5eb268c82a71bd8c7f6c94d6fd50c3d577fa39a9f1409f5", size = 24835, upload-time = "2025-09-27T18:37:23.296Z" },
    { url = "https://files.pythonhosted.org/packages/26/6a/4bf6d0c97c4920f1597cc14dd720705eca0bf7c787aebc6bb4d1bead5388/markupsafe-3.0.3-cp314-cp314t-musllinux_1_2_riscv64.whl", hash = "sha256:f3e98bb3798ead92273dc0e5fd0f31ade220f59a266ffd8a4f6065e0a3ce0523", size = 22733, upload-time = "2025-09-27T18:37:24.237Z" },
    { url = "https://files.pythonhosted.org/packages/14/c7/ca723101509b518797fedc2fdf79ba57f886b4aca8a7d31857ba3ee8281f/markupsafe-3.0.3-cp314-cp314t-musllinux_1_2_x86_64.whl", hash = "sha256:5678211cb9333a6468fb8d8be0305520aa073f50d17f089b5b4b477ea6e67fdc", size = 23672, upload-time = "2025-09-27T18:37:25.271Z" },
    { url = "https://files.pythonhosted.org/packages/fb/df/5bd7a48c256faecd1d36edc13133e51397e41b73bb77e1a69deab746ebac/markupsafe-3.0.3-cp314-cp314t-win32.whl", hash = "sha256:915c04ba3851909ce68ccc2b8e2cd691618c4dc4c4232fb7982bca3f41fd8c3d", size = 14819, upload-time = "2025-09-27T18:37:26.285Z" },
    { url = "https://files.pythonhosted.org/packages/1a/8a/0402ba61a2f16038b48b39bccca271134be00c5c9f0f623208399333c448/markupsafe-3.0.3-cp314-cp314t-win_amd64.whl", hash = "sha256:4faffd047e07c38848ce017e8725090413cd80cbc23d86e55c587bf979e579c9", size = 15426, upload-time = "2025-09-27T18:37:27.316Z" },
    { url = "https://files.pythonhosted.org/packages/70/bc/6f1c2f612465f5fa89b95bead1f44dcb607670fd42891d8fdcd5d039f4f4/markupsafe-3.0.3-cp314-cp314t-win_arm64.whl", hash = "sha256:32001d6a8fc98c8cb5c947787c5d08b0a50663d139f1305bac5885d98d9b40fa", size = 14146, upload-time = "2025-09-27T18:37:28.327Z" },
]

[[package]]
name = "pydantic"
version = "2.13.4"
source = { registry = "https://pypi.org/simple" }
dependencies = [
    { name = "annotated-types" },
    { name = "pydantic-core" },
    { name = "typing-extensions" },
    { name = "typing-inspection" },
]
sdist = { url = "https://files.pythonhosted.org/packages/18/a5/b60d21ac674192f8ab0ba4e9fd860690f9b4a6e51ca5df118733b487d8d6/pydantic-2.13.4.tar.gz", hash = "sha256:c40756b57adaa8b1efeeced5c196f3f3b7c435f90e84ea7f443901bec8099ef6", size = 844775, upload-time = "2026-05-06T13:43:05.343Z" }
wheels = [
    { url = "https://files.pythonhosted.org/packages/fd/7b/122376b1fd3c62c1ed9dc80c931ace4844b3c55407b6fb2d199377c9736f/pydantic-2.13.4-py3-none-any.whl", hash = "sha256:45a282cde31d808236fd7ea9d919b128653c8b38b393d1c4ab335c62924d9aba", size = 472262, upload-time = "2026-05-06T13:43:02.641Z" },
]

[[package]]
name = "pydantic-core"
version = "2.46.4"
source = { registry = "https://pypi.org/simple" }
dependencies = [
    { name = "typing-extensions" },
]
sdist = { url = "https://files.pythonhosted.org/packages/9d/56/921726b776ace8d8f5db44c4ef961006580d91dc52b803c489fafd1aa249/pydantic_core-2.46.4.tar.gz", hash = "sha256:62f875393d7f270851f20523dd2e29f082bcc82292d66db2b64ea71f64b6e1c1", size = 471464, upload-time = "2026-05-06T13:37:06.98Z" }
wheels = [
    { url = "https://files.pythonhosted.org/packages/51/a2/5d30b469c5267a17b39dec53208222f76a8d351dfac4af661888c5aee77d/pydantic_core-2.46.4-cp313-cp313-macosx_10_12_x86_64.whl", hash = "sha256:5d5902252db0d3cedf8d4a1bc68f70eeb430f7e4c7104c8c476753519b423008", size = 2106306, upload-time = "2026-05-06T13:37:48.029Z" },
    { url = "https://files.pythonhosted.org/packages/c1/81/4fa520eaffa8bd7d1525e644cd6d39e7d60b1592bc5b516693c7340b50f1/pydantic_core-2.46.4-cp313-cp313-macosx_11_0_arm64.whl", hash = "sha256:c94f0688e7b8d0a67abf40e57a7eaaecd17cc9586706a31b76c031f63df052b4", size = 1951906, upload-time = "2026-05-06T13:37:17.012Z" },
    { url = "https://files.pythonhosted.org/packages/03/d5/fd02da45b659668b05923b17ba3a0100a0a3d5541e3bd8fcc4ecb711309e/pydantic_core-2.46.4-cp313-cp313-manylinux_2_17_aarch64.manylinux2014_aarch64.whl", hash = "sha256:f027324c56cd5406ca49c124b0db10e56c69064fec039acc571c29020cc87c76", size = 1976802, upload-time = "2026-05-06T13:37:35.113Z" },
    { url = "https://files.pythonhosted.org/packages/21/f2/95727e1368be3d3ed485eaab7adbd7dda408f33f7a36e8b48e0144002b91/pydantic_core-2.46.4-cp313-cp313-manylinux_2_17_armv7l.manylinux2014_armv7l.whl", hash = "sha256:e739fee756ba1010f8bcccb534252e85a35fe45ae92c295a06059ce58b74ccd3", size = 2052446, upload-time = "2026-05-06T13:37:12.313Z" },
    { url = "https://files.pythonhosted.org/packages/9c/86/5d99feea3f77c7234b8718075b23db11532773c1a0dbd9b9490215dc2eeb/pydantic_core-2.46.4-cp313-cp313-manylinux_2_17_ppc64le.manylinux2014_ppc64le.whl", hash = "sha256:9d56801be94b86a9da183e5f3766e6310752b99ff647e38b09a9500d88e46e76", size = 2232757, upload-time = "2026-05-06T13:39:01.149Z" },
    { url = "https://files.pythonhosted.org/packages/d2/3a/508ac615935ef7588cf6d9e9b91309fdc2da751af865e02a9098de88258c/pydantic_core-2.46.4-cp313-cp313-manylinux_2_17_s390x.manylinux2014_s390x.whl", hash = "sha256:2412e734dcb48da14d4e4006b82b46b74f2518b8a26ee7e58c6844a6cd6d03c4", size = 2309275, upload-time = "2026-05-06T13:37:41.406Z" },
    { url = "https://files.pythonhosted.org/packages/07/f8/41db9de19d7987d6b04715a02b3b40aea467000275d9d758ffaa31af7d50/pydantic_core-2.46.4-cp313-cp313-manylinux_2_17_x86_64.manylinux2014_x86_64.whl", hash = "sha256:9551187363ffc0de2a00b2e47c25aeaeb1020b69b668762966df15fc5659dd5a", size = 2094467, upload-time = "2026-05-06T13:39:18.847Z" },
    { url = "https://files.pythonhosted.org/packages/2c/e2/f35033184cb11d0052daf4416e8e10a502ea2ac006fc4f459aee872727d1/pydantic_core-2.46.4-cp313-cp313-manylinux_2_31_riscv64.whl", hash = "sha256:0186750b482eefa11d7f435892b09c5c606193ef3375bcf94aa00ae6bfb66262", size = 2134417, upload-time = "2026-05-06T13:40:17.944Z" },
    { url = "https://files.pythonhosted.org/packages/7e/7b/6ceeb1cc90e193862f444ebe373d8fdf613f0a82572dde03fb10734c6c71/pydantic_core-2.46.4-cp313-cp313-manylinux_2_5_i686.manylinux1_i686.whl", hash = "sha256:5855698a4856556d86e8e6cd8434bc3ac0314ee8e12089ae0e143f64c6256e4e", size = 2179782, upload-time = "2026-05-06T13:40:32.618Z" },
    { url = "https://files.pythonhosted.org/packages/5a/f2/c8d7773ede6af08036423a00ae0ceffce266c3c52a096c435d68c896083f/pydantic_core-2.46.4-cp313-cp313-musllinux_1_1_aarch64.whl", hash = "sha256:cbaf13819775b7f769bf4a1f066cb6df7a28d4480081a589828ef190226881cd", size = 2188782, upload-time = "2026-05-06T13:36:51.018Z" },
    { url = "https://files.pythonhosted.org/packages/59/31/0c864784e31f09f05cdd87606f08923b9c9e7f6e51dd27f20f62f975ce9f/pydantic_core-2.46.4-cp313-cp313-musllinux_1_1_armv7l.whl", hash = "sha256:633147d34cf4550417f12e2b1a0383973bdf5cdfde212cb09e9a581cf10820be", size = 2328334, upload-time = "2026-05-06T13:40:37.764Z" },
    { url = "https://files.pythonhosted.org/packages/c2/eb/4f6c8a41efa30baa755590f4141abf3a8c370fab610915733e74134a7270/pydantic_core-2.46.4-cp313-cp313-musllinux_1_1_x86_64.whl", hash = "sha256:82cf5301172168103724d49a1444d3378cb20cdee30b116a1bd6031236298a5d", size = 2372986, upload-time = "2026-05-06T13:39:34.152Z" },
    { url = "https://files.pythonhosted.org/packages/5b/24/b375a480d53113860c299764bfe9f349a3dc9108b3adc0d7f0d786492ebf/pydantic_core-2.46.4-cp313-cp313-win32.whl", hash = "sha256:9fa8ae11da9e2b3126c6426f147e0fba88d96d65921799bb30c6abd1cb2c97fb", size = 1973693, upload-time = "2026-05-06T13:37:55.072Z" },
    { url = "https://files.pythonhosted.org/packages/7e/e8/cff247591966f2d22ec8c003cd7587e27b7ba7b81ab2fb888e3ab75dc285/pydantic_core-2.46.4-cp313-cp313-win_amd64.whl", hash = "sha256:6b3ace8194b0e5204818c92802dcdca7fc6d88aabbb799d7c795540d9cd6d292", size = 2071819, upload-time = "2026-05-06T13:38:49.139Z" },
    { url = "https://files.pythonhosted.org/packages/c6/1a/f4aee670d5670e9e148e0c82c7db98d780be566c6e6a97ee8035528ca0b3/pydantic_core-2.46.4-cp313-cp313-win_arm64.whl", hash = "sha256:184c081504d17f1c1066e430e117142b2c77d9448a97f7b65c6ac9fd9aee238d", size = 2027411, upload-time = "2026-05-06T13:40:45.796Z" },
    { url = "https://files.pythonhosted.org/packages/8d/74/228a26ddad29c6672b805d9fd78e8d251cd04004fa7eed0e622096cd0250/pydantic_core-2.46.4-cp314-cp314-macosx_10_12_x86_64.whl", hash = "sha256:428e04521a40150c85216fc8b85e8d39fece235a9cf5e383761238c7fa9b96fb", size = 2102079, upload-time = "2026-05-06T13:38:41.019Z" },
    { url = "https://files.pythonhosted.org/packages/ad/1f/8970b150a4b4365623ae00fc88603491f763c627311ae8031e3111356d6e/pydantic_core-2.46.4-cp314-cp314-macosx_11_0_arm64.whl", hash = "sha256:23ace664830ee0bfe014a0c7bc248b1f7f25ed7ad103852c317624a1083af462", size = 1952179, upload-time = "2026-05-06T13:36:59.812Z" },
    { url = "https://files.pythonhosted.org/packages/95/30/5211a831ae054928054b2f79731661087a2bc5c01e825c672b3a4a8f1b3e/pydantic_core-2.46.4-cp314-cp314-manylinux_2_17_aarch64.manylinux2014_aarch64.whl", hash = "sha256:ce5c1d2a8b27468f433ca974829c44060b8097eedc39933e3c206a90ee49c4a9", size = 1978926, upload-time = "2026-05-06T13:37:39.933Z" },
    { url = "https://files.pythonhosted.org/packages/57/e9/689668733b1eb67adeef047db3c2e8788fcf65a7fd9c9e2b46b7744fe245/pydantic_core-2.46.4-cp314-cp314-manylinux_2_17_armv7l.manylinux2014_armv7l.whl", hash = "sha256:7283d57845ecf5a163403eb0702dfc220cc4fbdd18919cb5ccea4f95ee1cdab4", size = 2046785, upload-time = "2026-05-06T13:38:01.995Z" },
    { url = "https://files.pythonhosted.org/packages/60/d9/6715260422ff50a2109878fd24d948a6c3446bb2664f34ee78cd972b3acd/pydantic_core-2.46.4-cp314-cp314-manylinux_2_17_ppc64le.manylinux2014_ppc64le.whl", hash = "sha256:8daafc69c93ee8a0204506a3b6b30f586ef54028f52aeeeb5c4cfc5184fd5914", size = 2228733, upload-time = "2026-05-06T13:40:50.371Z" },
    { url = "https://files.pythonhosted.org/packages/18/ae/fdb2f64316afca925640f8e70bb1a564b0ec2721c1389e25b8eb4bf9a299/pydantic_core-2.46.4-cp314-cp314-manylinux_2_17_s390x.manylinux2014_s390x.whl", hash = "sha256:cd2213145bcc2ba85884d0ac63d222fece9209678f77b9b4d76f054c561adb28", size = 2307534, upload-time = "2026-05-06T13:37:21.531Z" },
    { url = "https://files.pythonhosted.org/packages/89/1d/8eff589b45bb8190a9d12c49cfad0f176a5cbd1534908a6b5125e2886239/pydantic_core-2.46.4-cp314-cp314-manylinux_2_17_x86_64.manylinux2014_x86_64.whl", hash = "sha256:7a5f930472650a82629163023e630d160863fce524c616f4e5186e5de9d9a49b", size = 2099732, upload-time = "2026-05-06T13:39:31.942Z" },
    { url = "https://files.pythonhosted.org/packages/06/d5/ee5a3366637fee41dee51a1fc91562dcf12ddbc68fda34e6b253da2324bb/pydantic_core-2.46.4-cp314-cp314-manylinux_2_31_riscv64.whl", hash = "sha256:c1b3f518abeca3aa13c712fd202306e145abf59a18b094a6bafb2d2bbf59192c", size = 2129627, upload-time = "2026-05-06T13:37:25.033Z" },
    { url = "https://files.pythonhosted.org/packages/94/33/2414be571d2c6a6c4d08be21f9292b6d3fdb08949a97b6dfe985017821db/pydantic_core-2.46.4-cp314-cp314-manylinux_2_5_i686.manylinux1_i686.whl", hash = "sha256:1a7dd0b3ee80d90150e3495a3a13ac34dbcbfd4f012996a6a1d8900e91b5c0fb", size = 2179141, upload-time = "2026-05-06T13:37:14.046Z" },
    { url = "https://files.pythonhosted.org/packages/7b/79/7daa95be995be0eecc4cf75064cb33f9bbbfe3fe0158caf2f0d4a996a5c7/pydantic_core-2.46.4-cp314-cp314-musllinux_1_1_aarch64.whl", hash = "sha256:3fb702cd90b0446a3a1c5e470bfa0dd23c0233b676a9099ddcc964fa6ca13898", size = 2184325, upload-time = "2026-05-06T13:36:53.615Z" },
    { url = "https://files.pythonhosted.org/packages/9f/cb/d0a382f5c0de8a222dc61c65348e0ce831b1f68e0a018450d31c2cace3a5/pydantic_core-2.46.4-cp314-cp314-musllinux_1_1_armv7l.whl", hash = "sha256:b8458003118a712e66286df6a707db01c52c0f52f7db8e4a38f0da1d3b94fc4e", size = 2323990, upload-time = "2026-05-06T13:40:29.971Z" },
    { url = "https://files.pythonhosted.org/packages/05/db/d9ba624cc4a5aced1598e88c04fdbd8310c8a69b9d38b9a3d39ce3a61ed7/pydantic_core-2.46.4-cp314-cp314-musllinux_1_1_x86_64.whl", hash = "sha256:372429a130e469c9cd698925ce5fc50940b7a1336b0d82038e63d5bbc4edc519", size = 2369978, upload-time = "2026-05-06T13:37:23.027Z" },
    { url = "https://files.pythonhosted.org/packages/f2/20/d15df15ba918c423461905802bfd2981c3af0bfa0e40d05e13edbfa48bc3/pydantic_core-2.46.4-cp314-cp314-win32.whl", hash = "sha256:85bb3611ff1802f3ee7fdd7dbff26b56f343fb432d57a4728fdd49b6ef35e2f4", size = 1966354, upload-time = "2026-05-06T13:38:03.499Z" },
    { url = "https://files.pythonhosted.org/packages/fc/b6/6b8de4c0a7d7ab3004c439c80c5c1e0a3e8d78bbae19379b01960383d9e5/pydantic_core-2.46.4-cp314-cp314-win_amd64.whl", hash = "sha256:811ff8e9c313ab425368bcbb36e5c4ebd7108c2bbf4e4089cfbb0b01eff63fac", size = 2072238, upload-time = "2026-05-06T13:39:40.807Z" },
    { url = "https://files.pythonhosted.org/packages/32/36/51eb763beec1f4cf59b1db243a7dcc39cbb41230f050a09b9d69faaf0a48/pydantic_core-2.46.4-cp314-cp314-win_arm64.whl", hash = "sha256:bfec22eab3c8cc2ceec0248aec886624116dc079afa027ecc8ad4a7e62010f8a", size = 2018251, upload-time = "2026-05-06T13:37:26.72Z" },
    { url = "https://files.pythonhosted.org/packages/e8/91/855af51d625b23aa987116a19e231d2aaef9c4a415273ddc189b79a45fee/pydantic_core-2.46.4-cp314-cp314t-macosx_10_12_x86_64.whl", hash = "sha256:af8244b2bef6aaad6d92cda81372de7f8c8d36c9f0c3ea36e827c60e7d9467a0", size = 2099593, upload-time = "2026-05-06T13:39:47.682Z" },
    { url = "https://files.pythonhosted.org/packages/fb/1b/8784a54c65edb5f49f0a14d6977cf1b209bba85a4c77445b255c2de58ab3/pydantic_core-2.46.4-cp314-cp314t-macosx_11_0_arm64.whl", hash = "sha256:5a4330cdbc57162e4b3aa303f588ba752257694c9c9be3e7ebb11b4aca659b5d", size = 1935226, upload-time = "2026-05-06T13:40:40.428Z" },
    { url = "https://files.pythonhosted.org/packages/e8/e7/1955d28d1afc56dd4b3ad7cc0cf39df1b9852964cf16e5d13912756d6d6b/pydantic_core-2.46.4-cp314-cp314t-manylinux_2_17_aarch64.manylinux2014_aarch64.whl", hash = "sha256:29c61fc04a3d840155ff08e475a04809278972fe6aef51e2720554e96367e34b", size = 1974605, upload-time = "2026-05-06T13:37:32.029Z" },
    { url = "https://files.pythonhosted.org/packages/93/e2/3fedbf0ba7a22850e6e9fd78117f1c0f10f950182344d8a6c535d468fdd8/pydantic_core-2.46.4-cp314-cp314t-manylinux_2_17_armv7l.manylinux2014_armv7l.whl", hash = "sha256:c50f2528cf200c5eed56faf3f4e22fcd5f38c157a8b78576e6ba3168ec35f000", size = 2030777, upload-time = "2026-05-06T13:38:55.239Z" },
    { url = "https://files.pythonhosted.org/packages/f8/61/46be275fcaaba0b4f5b9669dd852267ce1ff616592dccf7a7845588df091/pydantic_core-2.46.4-cp314-cp314t-manylinux_2_17_ppc64le.manylinux2014_ppc64le.whl", hash = "sha256:0cbe8b01f948de4286c74cdd6c667aceb38f5c1e26f0693b3983d9d74887c65e", size = 2236641, upload-time = "2026-05-06T13:37:08.096Z" },
    { url = "https://files.pythonhosted.org/packages/60/db/12e93e46a8bac9988be3c016860f83293daea8c716c029c9ace279036f2f/pydantic_core-2.46.4-cp314-cp314t-manylinux_2_17_s390x.manylinux2014_s390x.whl", hash = "sha256:617d7e2ca7dcb8c5cf6bcb8c59b8832c94b36196bbf1cbd1bfb56ed341905edd", size = 2286404, upload-time = "2026-05-06T13:40:20.221Z" },
    { url = "https://files.pythonhosted.org/packages/e2/4a/4d8b19008f38d31c53b8219cfedc2e3d5de5fe99d90076b7e767de29274f/pydantic_core-2.46.4-cp314-cp314t-manylinux_2_17_x86_64.manylinux2014_x86_64.whl", hash = "sha256:7027560ee92211647d0d34e3f7cd6f50da56399d26a9c8ad0da286d3869a53f3", size = 2109219, upload-time = "2026-05-06T13:38:12.153Z" },
    { url = "https://files.pythonhosted.org/packages/88/70/3cbc40978fefb7bb09c6708d40d4ad1a5d70fd7213c3d17f971de868ec1f/pydantic_core-2.46.4-cp314-cp314t-manylinux_2_31_riscv64.whl", hash = "sha256:f99626688942fb746e545232e7726926f3be91b5975f8b55327665fafda991c7", size = 2110594, upload-time = "2026-05-06T13:40:02.971Z" },
    { url = "https://files.pythonhosted.org/packages/9d/20/b8d36736216e29491125531685b2f9e61aa5b4b2599893f8268551da3338/pydantic_core-2.46.4-cp314-cp314t-manylinux_2_5_i686.manylinux1_i686.whl", hash = "sha256:fc3e9034a63de20e15e8ade85358bc6efc614008cab72898b4b4952bea0509ff", size = 2159542, upload-time = "2026-05-06T13:39:27.506Z" },
    { url = "https://files.pythonhosted.org/packages/1d/a2/367df868eb584dacf6bf82a389272406d7178e301c4ac82545ab98bc2dd9/pydantic_core-2.46.4-cp314-cp314t-musllinux_1_1_aarch64.whl", hash = "sha256:97e7cf2be5c77b7d1a9713a05605d49460d02c6078d38d8bef3cbe323c548424", size = 2168146, upload-time = "2026-05-06T13:38:31.93Z" },
    { url = "https://files.pythonhosted.org/packages/c1/b8/4460f77f7e201893f649a29ab355dddd3beee8a97bcb1a320db414f9a06e/pydantic_core-2.46.4-cp314-cp314t-musllinux_1_1_armv7l.whl", hash = "sha256:3bf92c5d0e00fefaab325a4d27828fe6b6e2a21848686b5b60d2d9eeb09d76c6", size = 2306309, upload-time = "2026-05-06T13:37:44.717Z" },
    { url = "https://files.pythonhosted.org/packages/64/c4/be2639293acd87dc8ddbcec41a73cee9b2ebf996fe6d892a1a74e88ad3f7/pydantic_core-2.46.4-cp314-cp314t-musllinux_1_1_x86_64.whl", hash = "sha256:3ecbc122d18468d06ca279dc26a8c2e2d5acb10943bb35e36ae92096dc3b5565", size = 2369736, upload-time = "2026-05-06T13:37:05.645Z" },
    { url = "https://files.pythonhosted.org/packages/30/a6/9f9f380dbb301f67023bf8f707aaa75daadf84f7152d95c410fd7e81d994/pydantic_core-2.46.4-cp314-cp314t-win32.whl", hash = "sha256:e846ae7835bf0703ae43f534ab79a867146dadd59dc9ca5c8b53d5c8f7c9ef02", size = 1955575, upload-time = "2026-05-06T13:38:51.116Z" },
    { url = "https://files.pythonhosted.org/packages/40/1f/f1eb9eb350e795d1af8586289746f5c5677d16043040d63710e22abc43c9/pydantic_core-2.46.4-cp314-cp314t-win_amd64.whl", hash = "sha256:2108ba5c1c1eca18030634489dc544844144ee36357f2f9f780b93e7ddbb44b5", size = 2051624, upload-time = "2026-05-06T13:38:21.672Z" },
    { url = "https://files.pythonhosted.org/packages/f6/d2/42dd53d0a85c27606f316d3aa5d2869c4e8470a5ed6dec30e4a1abe19192/pydantic_core-2.46.4-cp314-cp314t-win_arm64.whl", hash = "sha256:4fcbe087dbc2068af7eda3aa87634eba216dbda64d1ae73c8684b621d33f6596", size = 2017325, upload-time = "2026-05-06T13:40:52.723Z" },
]

[[package]]
name = "python-dotenv"
version = "1.2.2"
source = { registry = "https://pypi.org/simple" }
sdist = { url = "https://files.pythonhosted.org/packages/82/ed/0301aeeac3e5353ef3d94b6ec08bbcabd04a72018415dcb29e588514bba8/python_dotenv-1.2.2.tar.gz", hash = "sha256:2c371a91fbd7ba082c2c1dc1f8bf89ca22564a087c2c287cd9b662adde799cf3", size = 50135, upload-time = "2026-03-01T16:00:26.196Z" }
wheels = [
    { url = "https://files.pythonhosted.org/packages/0b/d7/1959b9648791274998a9c3526f6d0ec8fd2233e4d4acce81bbae76b44b2a/python_dotenv-1.2.2-py3-none-any.whl", hash = "sha256:1d8214789a24de455a8b8bd8ae6fe3c6b69a5e3d64aa8a8e5d68e694bbcb285a", size = 22101, upload-time = "2026-03-01T16:00:25.09Z" },
]

[[package]]
name = "starlette"
version = "1.3.1"
source = { registry = "https://pypi.org/simple" }
dependencies = [
    { name = "anyio" },
]
sdist = { url = "https://files.pythonhosted.org/packages/eb/e3/7c1dc7381d9f8ab7d854328ebfa884e62cb3f3d8549ddfd37c7814f42afa/starlette-1.3.1.tar.gz", hash = "sha256:05d0213193f2fbaae60e2ecb593b4add4262ad4e46536b54abe36f11a71724e0", size = 2703240, upload-time = "2026-06-12T09:23:11.602Z" }
wheels = [
    { url = "https://files.pythonhosted.org/packages/ec/bb/2799cc2ede3ed41131f8975621e7213dfc7ef4acbbaadfa440f32500c370/starlette-1.3.1-py3-none-any.whl", hash = "sha256:c7372aae11c3c3f26a42df7bd626cec2f47d03483d261d369516a615a53714c6", size = 73632, upload-time = "2026-06-12T09:23:10.017Z" },
]

[[package]]
name = "typing-extensions"
version = "4.16.0"
source = { registry = "https://pypi.org/simple" }
sdist = { url = "https://files.pythonhosted.org/packages/f6/cc/6253133b5bb138fc3306cebfbda2c520f545d36b5be2c7255cc528bb45d6/typing_extensions-4.16.0.tar.gz", hash = "sha256:dc983d19a509c94dba722ee6abd33940f7c05a89e243c47e907eb4db6f1a43e5", size = 113555, upload-time = "2026-07-02T08:40:05.92Z" }
wheels = [
    { url = "https://files.pythonhosted.org/packages/49/d3/b8441a820a491ddfc024b0b0cf0393375b75ea13866d9c66727e54c2fc80/typing_extensions-4.16.0-py3-none-any.whl", hash = "sha256:481caa481374e813c1b176ada14e97f1f67a4539ce9cfeb3f350d78d6370c2e8", size = 45571, upload-time = "2026-07-02T08:40:04.659Z" },
]

[[package]]
name = "typing-inspection"
version = "0.4.2"
source = { registry = "https://pypi.org/simple" }
dependencies = [
    { name = "typing-extensions" },
]
sdist = { url = "https://files.pythonhosted.org/packages/55/e3/70399cb7dd41c10ac53367ae42139cf4b1ca5f36bb3dc6c9d33acdb43655/typing_inspection-0.4.2.tar.gz", hash = "sha256:ba561c48a67c5958007083d386c3295464928b01faa735ab8547c5692e87f464", size = 75949, upload-time = "2025-10-01T02:14:41.687Z" }
wheels = [
    { url = "https://files.pythonhosted.org/packages/dc/9b/47798a6c91d8bdb567fe2698fe81e0c6b7cb7ef4d13da4114b41d239f65d/typing_inspection-0.4.2-py3-none-any.whl", hash = "sha256:4ed1cacbdc298c220f1bd249ed5287caa16f34d44ef4e9c3d0cbad5b521545e7", size = 14611, upload-time = "2025-10-01T02:14:40.154Z" },
]

[[package]]
name = "uvicorn"
version = "0.50.0"
source = { registry = "https://pypi.org/simple" }
dependencies = [
    { name = "click" },
    { name = "h11" },
]
sdist = { url = "https://files.pythonhosted.org/packages/2e/41/06cce5dbb9f77591512957710ac709e60b12e6216a2f2d0d607fd49706e8/uvicorn-0.50.0.tar.gz", hash = "sha256:0c92e1bc2259cb7faa4fcef774a5966588f2e88542744550b66799fba10b76f1", size = 93257, upload-time = "2026-07-04T05:03:26.33Z" }
wheels = [
    { url = "https://files.pythonhosted.org/packages/a0/3a/eb70620ca2bf8213603d5c731460687c49fee38b0072f0b4a637781f0a53/uvicorn-0.50.0-py3-none-any.whl", hash = "sha256:05f0eb19edf38208f79f43df8a63081b48df31b0cd1e5997be957a4dc97d1b19", size = 72716, upload-time = "2026-07-04T05:03:24.848Z" },
]

# ============================================================================ #
# ============================================================================ #
"""
# ============================================================================ #
# ============================================================================ #
