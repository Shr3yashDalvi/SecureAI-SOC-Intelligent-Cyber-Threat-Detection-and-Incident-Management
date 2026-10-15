"""Generate professional PDF guide for SecureAI SOC Attack Simulation.

Uses reportlab to generate:
docs/SecureAI_SOC_Live_Attack_Simulation_Guide.pdf
"""

from __future__ import annotations

import os
from pathlib import Path
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    HRFlowable,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

DOCS_DIR = Path(__file__).resolve().parents[1] / "docs"
DOCS_DIR.mkdir(parents=True, exist_ok=True)
PDF_OUTPUT = DOCS_DIR / "SecureAI_SOC_Live_Attack_Simulation_Guide.pdf"

# Palette
PRIMARY = HexColor("#0f172a")      # Slate 900
SECONDARY = HexColor("#2563eb")    # Blue 600
ACCENT = HexColor("#dc2626")       # Red 600
BG_LIGHT = HexColor("#f8fafc")     # Slate 50
TEXT_MAIN = HexColor("#1e293b")    # Slate 800
TEXT_MUTED = HexColor("#64748b")   # Slate 500
BORDER_COLOR = HexColor("#cbd5e1") # Slate 300


def build_pdf() -> None:
    doc = SimpleDocTemplate(
        str(PDF_OUTPUT),
        pagesize=letter,
        leftMargin=40,
        rightMargin=40,
        topMargin=40,
        bottomMargin=40,
    )

    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        "CoverTitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=24,
        leading=28,
        textColor=PRIMARY,
        alignment=1,  # Center
    )

    subtitle_style = ParagraphStyle(
        "CoverSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=13,
        leading=16,
        textColor=SECONDARY,
        alignment=1,
    )

    h1_style = ParagraphStyle(
        "Heading1_Custom",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=16,
        leading=20,
        textColor=PRIMARY,
        spaceAfter=8,
        spaceBefore=14,
    )

    h2_style = ParagraphStyle(
        "Heading2_Custom",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=16,
        textColor=SECONDARY,
        spaceAfter=6,
        spaceBefore=10,
    )

    body_style = ParagraphStyle(
        "Body_Custom",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9.5,
        leading=13.5,
        textColor=TEXT_MAIN,
        spaceAfter=6,
    )

    body_bold = ParagraphStyle(
        "BodyBold_Custom",
        parent=body_style,
        fontName="Helvetica-Bold",
    )

    callout_style = ParagraphStyle(
        "Callout",
        parent=styles["Normal"],
        fontName="Helvetica-Oblique",
        fontSize=9,
        leading=13,
        textColor=PRIMARY,
    )

    code_style = ParagraphStyle(
        "CodeStyle",
        parent=styles["Normal"],
        fontName="Courier",
        fontSize=8.5,
        leading=11,
        textColor=PRIMARY,
    )

    story = []

    # ==================== COVER / HEADER ====================
    story.append(Spacer(1, 15))
    story.append(Paragraph("SECUREAI SOC", title_style))
    story.append(Spacer(1, 4))
    story.append(Paragraph("INTELLIGENT CYBER THREAT DETECTION & INCIDENT MANAGEMENT", subtitle_style))
    story.append(Spacer(1, 8))
    story.append(Paragraph("Live Attack Simulation & Red-Team Demonstration Guide", ParagraphStyle("SubSub", fontName="Helvetica", fontSize=11, alignment=1, textColor=TEXT_MUTED)))
    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="100%", thickness=1.5, color=SECONDARY, spaceAfter=15))

    # Meta Table
    meta_data = [
        [Paragraph("<b>Target System:</b>", body_style), Paragraph("FastAPI + PostgreSQL 16 + React SOC", body_style), Paragraph("<b>Status:</b>", body_style), Paragraph("Phase 11 Validated", body_style)],
        [Paragraph("<b>Backend API:</b>", body_style), Paragraph("http://127.0.0.1:8000", body_style), Paragraph("<b>SOC Dashboard:</b>", body_style), Paragraph("http://localhost:5173", body_style)],
        [Paragraph("<b>Simulation Scope:</b>", body_style), Paragraph("Real-Time Red vs. Blue Team", body_style), Paragraph("<b>Evaluation:</b>", body_style), Paragraph("Rule Engine + ML + SHAP", body_style)],
    ]
    meta_table = Table(meta_data, colWidths=[110, 170, 90, 160])
    meta_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), BG_LIGHT),
        ("BOX", (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 15))

    # ==================== 1. EXECUTIVE SUMMARY ====================
    story.append(Paragraph("1. Executive Summary: Live Attack Simulation Concept", h1_style))
    story.append(Paragraph(
        "Most academic security projects rely on hardcoded database records to demonstrate alerts. In contrast, "
        "<b>SecureAI SOC</b> implements authentic <b>live attack simulation</b>. In this paradigm, an external red-team "
        "client transmits real HTTP requests over the network against the live FastAPI application endpoints. The backend "
        "validates input, tracks state, evaluates deterministic threat rules, executes machine learning inference (Random Forest and "
        "Isolation Forest), computes hybrid risk scores, and updates the SOC Analyst interface in real time.",
        body_style,
    ))
    story.append(Paragraph(
        "This guide details the two premier attack scenarios selected for maximum academic impact, real-world relevance, "
        "and clear visual demonstration on the React SOC dashboard.",
        body_style,
    ))
    story.append(Spacer(1, 10))

    # ==================== 2. THE TWO PREMIER ATTACKS ====================
    story.append(Paragraph("2. Selected Real-World Attack Scenarios", h1_style))

    overview_table_data = [
        [
            Paragraph("<b>Attack Scenario</b>", body_bold),
            Paragraph("<b>MITRE / OWASP</b>", body_bold),
            Paragraph("<b>Real-World Problem Solved</b>", body_bold),
            Paragraph("<b>Detection Technology</b>", body_bold),
        ],
        [
            Paragraph("<b>Attack 1: Distributed Credential Spraying</b>", body_style),
            Paragraph("MITRE T1110.003 (Password Spraying)", body_style),
            Paragraph("Evades traditional single-account lockouts by attempting 1 password across multiple users.", body_style),
            Paragraph("Cross-user authentication failure correlation + IP clustering.", body_style),
        ],
        [
            Paragraph("<b>Attack 2: Layer-7 Firewall Bypass & API Recon</b>", body_style),
            Paragraph("MITRE T1595.002 / OWASP API10:2023", body_style),
            Paragraph("Perimeter firewalls permit port 80/443; attackers quietly probe admin endpoints and API routes.", body_style),
            Paragraph("ADMIN_ACCESS_ATTEMPT detection + Isolation Forest velocity scoring.", body_style),
        ],
    ]
    ov_table = Table(overview_table_data, colWidths=[130, 110, 160, 130])
    ov_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), HexColor("#e2e8f0")),
        ("BOX", (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(ov_table)
    story.append(Spacer(1, 15))

    # ==================== 3. DEEP DIVE: ATTACK 1 ====================
    story.append(Paragraph("3. Deep Dive — Attack 1: Distributed Credential Spraying", h1_style))
    story.append(Paragraph("<b>The Threat:</b> Attackers avoid triggering single-account thresholds (e.g. 10 failed logins on EMP-104) by testing a single common password across 10–20 corporate emails (EMP-104, Admin, Analyst, Auditor). Standard per-user lockouts stay blind to the attack.", body_style))
    story.append(Paragraph("<b>How SecureAI SOC Catches It:</b> The system monitors incoming authentication attempts per IP address in a 5-minute sliding window. When multiple distinct accounts fail from the same origin, the risk score spikes, logging an authentication anomaly alert and preventing unauthorized entry.", body_style))
    story.append(Paragraph("<b>Execution Command:</b>", body_bold))
    story.append(Paragraph("<font face='Courier'>python scripts/red_team/run_live_demonstration.py --attack 1</font>", code_style))
    story.append(Spacer(1, 4))
    story.append(Paragraph("<b>What Evaluators Will See:</b>", body_bold))
    story.append(Paragraph(
        "• Terminal: Displays spray rounds cycling through employee rosters with HTTP 401 rejected responses.<br/>"
        "• SOC UI (http://localhost:5173): Alerts dashboard registers real-time authentication failure spikes and flags source IP 198.51.100.44.<br/>"
        "• Security Value: Proves the system catches sophisticated low-and-slow attackers that dumb lockout rules miss.",
        body_style,
    ))
    story.append(Spacer(1, 12))

    # ==================== 4. DEEP DIVE: ATTACK 2 ====================
    story.append(Paragraph("4. Deep Dive — Attack 2: Application-Layer Firewall Bypass & Reconnaissance", h1_style))
    story.append(Paragraph("<b>The Threat:</b> Traditional network firewalls only inspect layer 3/4 ports and permit all HTTP/HTTPS traffic. Attackers take advantage of this by running automated reconnaissance tools (Nikto, ffuf) to map sensitive endpoints (e.g. /api/v1/admin/probe, /config, /backup). Once a low-privilege employee token is compromised, they probe admin paths.", body_style))
    story.append(Paragraph("<b>How SecureAI SOC Catches It:</b> The backend enforces strict RBAC guards. When an employee token queries /api/v1/admin/probe, the system immediately generates an <font face='Courier'>ADMIN_ACCESS_ATTEMPT</font> security event. The ML anomaly detector flags the velocity, producing a HIGH risk alert (Score: 82.0) with UNAUTHORIZED_ACCESS threat classification.", body_style))
    story.append(Paragraph("<b>Execution Command:</b>", body_bold))
    story.append(Paragraph("<font face='Courier'>python scripts/red_team/run_live_demonstration.py --attack 2</font>", code_style))
    story.append(Spacer(1, 4))
    story.append(Paragraph("<b>What Evaluators Will See:</b>", body_bold))
    story.append(Paragraph(
        "• Terminal: Shows unauthenticated discovery sweeps receiving HTTP 401/404, followed by employee token privilege escalation receiving HTTP 403 Forbidden.<br/>"
        "• SOC UI: An immediate HIGH severity Alert appears (Alert #2). The analyst can view the SHAP graph explaining why the AI flagged unauthorized admin probing.<br/>"
        "• Security Value: Demonstrates active application defense against attacks that slip past standard network firewalls.",
        body_style,
    ))
    story.append(Spacer(1, 15))

    # ==================== 5. DEMO PROTOCOL & VIVA SCRIPT ====================
    story.append(Paragraph("5. Step-by-Step Live Demonstration Protocol (Viva Script)", h1_style))
    story.append(Paragraph(
        "Follow this exact script during academic presentations and client demonstrations:",
        body_style,
    ))

    script_table_data = [
        [Paragraph("<b>Step</b>", body_bold), Paragraph("<b>Screen / View</b>", body_bold), Paragraph("<b>Action & Presenter Script</b>", body_bold)],
        [
            Paragraph("1. Baseline", body_style),
            Paragraph("React SOC UI (:5173)", body_style),
            Paragraph("<i>'Notice our SOC Dashboard is calm. System health is normal and no unhandled critical alerts are pending.'</i>", body_style),
        ],
        [
            Paragraph("2. Launch Attack", body_style),
            Paragraph("Split Terminal", body_style),
            Paragraph("Run: <font face='Courier'>python ..\\scripts\\red_team\\run_live_demonstration.py</font><br/>Select Option [1] for Credential Spraying, or [2] for API Reconnaissance.", body_style),
        ],
        [
            Paragraph("3. Real-Time Detection", body_style),
            Paragraph("FastAPI Logs & Database", body_style),
            Paragraph("<i>'Watch the live request traffic. The backend receives the real HTTP calls and feeds each event into the feature engineering and ML pipeline.'</i>", body_style),
        ],
        [
            Paragraph("4. Explainability", body_style),
            Paragraph("SOC Alerts / Incident Modal", body_style),
            Paragraph("<i>'Click the new Alert. The SHAP explainability chart shows exactly which features drove the AI decision (e.g. admin access attempt, failed login velocity).'</i>", body_style),
        ],
        [
            Paragraph("5. Mitigation", body_style),
            Paragraph("Incident Actions", body_style),
            Paragraph("<i>'The analyst marks the incident CONTAINED or locks the source IP. An immutable audit record is saved in PostgreSQL.'</i>", body_style),
        ],
    ]
    script_table = Table(script_table_data, colWidths=[65, 125, 340])
    script_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), HexColor("#e2e8f0")),
        ("BOX", (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(script_table)
    story.append(Spacer(1, 15))

    # ==================== 6. QUICK COMMAND REFERENCE ====================
    story.append(Paragraph("6. Quick Command Reference", h1_style))
    ref_data = [
        [Paragraph("<b>Task</b>", body_bold), Paragraph("<b>Command</b>", body_bold)],
        [Paragraph("Launch Master Demo Menu", body_style), Paragraph("<font face='Courier'>python scripts/red_team/run_live_demonstration.py</font>", code_style)],
        [Paragraph("Run Attack 1 Directly", body_style), Paragraph("<font face='Courier'>python scripts/red_team/run_live_demonstration.py --attack 1</font>", code_style)],
        [Paragraph("Run Attack 2 Directly", body_style), Paragraph("<font face='Courier'>python scripts/red_team/run_live_demonstration.py --attack 2</font>", code_style)],
        [Paragraph("Run EMP-104 Scenario", body_style), Paragraph("<font face='Courier'>python scripts/red_team/run_live_demonstration.py --attack 3</font>", code_style)],
        [Paragraph("Start Backend Server", body_style), Paragraph("<font face='Courier'>uvicorn app.main:app --host 127.0.0.1 --port 8000</font>", code_style)],
        [Paragraph("Start Frontend Server", body_style), Paragraph("<font face='Courier'>npm run dev</font> (in frontend directory)", code_style)],
    ]
    ref_table = Table(ref_data, colWidths=[180, 350])
    ref_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), HexColor("#e2e8f0")),
        ("BOX", (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(ref_table)

    # Build PDF
    doc.build(story)
    print(f"PDF successfully generated at: {PDF_OUTPUT}")


if __name__ == "__main__":
    build_pdf()
