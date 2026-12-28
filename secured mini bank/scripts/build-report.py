"""Render the seven report sections with a verification matrix on each page."""
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle

root = Path(__file__).resolve().parents[1]
sections = (root / "docs/report-draft.md").read_text(encoding="utf-8").split("\n## ")[1:]
matrices = [
    [("Asset", "Control / trust boundary"), ("Customer session", "RS256 cookie validation; role and ownership checks"), ("Ledger", "Parameterized SQL; separate PostgreSQL credentials"), ("Service boundary", "Short-lived JWT on ownership requests"), ("Host and daemon", "Trusted; Docker access grants extensive host control")],
    [("Comparison", "Evidence supplied"), ("Implicit network trust", "Conceptual baseline in the adjacent folder"), ("Secured service caller", "JWT unit tests and live successful transfer"), ("Baseline compromise", "Not executed; no exploit evidence claimed"), ("Architecture adaptation", "Atomic ledger transaction retained")],
    [("Claim / check", "Policy"), ("Signature", "HS256 with dedicated locally generated random secret"), ("Issuer / audience", "zero-trust-bank / bank-accounts"), ("Subject / role", "payments / payments-service"), ("Lifetime", "Positive and at most 60 seconds"), ("Invalid tokens", "401, then temporary per-process source lockout"), ("Residual risk", "Shared signing key; no token replay cache; internal HTTP")],
    [("Invariant", "Verification"), ("Money representation", "Strict integer cents; bool and float rejected"), ("Nonnegative balance", "Compte setter and debit checks"), ("Transfer conservation", "Hypothesis property test"), ("Concurrent updates", "Stable row lock order; single PostgreSQL transaction"), ("Permission separation", "All three role grant checks passed in containers")],
    [("Control", "Observed status"), ("API identity", "UID 10001"), ("Capabilities", "CapEff 0000000000000000"), ("Privilege escalation", "NoNewPrivs 1"), ("Seccomp", "Mode 2; custom profile services healthy"), ("Custom AppArmor", "Syntax checked; host load and enforcement pending")],
    [("Check", "Observed result / limitation"), ("Bandit", "No issues identified"), ("pip-audit", "No known vulnerabilities found at scan time"), ("Ruff", "Passed"), ("mypy", "Strict check of domain module passed"), ("YARA", "No heuristic matches in application sources"), ("Elastic / dashboard", "10 audit documents, 1 threshold alert; 7 objects imported"), ("Log durability", "Bounded memory queue and rotated stdout; not guaranteed delivery")],
    [("Acceptance item", "Result"), ("Automated suite", "33 passed, 3 skipped with integration enabled"), ("Skipped DB checks", "Equivalent checks passed separately inside containers"), ("Dependency warning", "Upstream TestClient deprecation"), ("Baseline folder", "Documentation only"), ("Host-specific proof", "AppArmor load and live enforcement remain pending"), ("Final submission", "Review STATUS.md and add genuine demonstration evidence")],
]
output = root / "output/pdf/minibank-verification-report.pdf"
output.parent.mkdir(parents=True, exist_ok=True)
styles = getSampleStyleSheet()
styles["BodyText"].fontSize = 11
styles["BodyText"].leading = 16
story = []
for index, section in enumerate(sections):
    heading, body = section.split("\n", 1)
    story += [Paragraph("MINIBANK / ZERO TRUST MICROSERVICES", styles["Heading3"]),
              Paragraph(f"{index + 1}. {escape(heading)}", styles["Title"]), Spacer(1, 16)]
    for paragraph in body.strip().split("\n\n"):
        story += [Paragraph(escape(" ".join(paragraph.splitlines())), styles["BodyText"]), Spacer(1, 12)]
    rows = [[Paragraph(escape(cell), styles["BodyText"]) for cell in row] for row in matrices[index]]
    table = Table(rows, colWidths=[145, 340], hAlign="LEFT")
    table.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dbeafe")),
                               ("VALIGN", (0, 0), (-1, -1), "TOP"),
                               ("GRID", (0, 0), (-1, -1), .4, colors.HexColor("#cbd5e1")),
                               ("LEFTPADDING", (0, 0), (-1, -1), 8),
                               ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                               ("TOPPADDING", (0, 0), (-1, -1), 7),
                               ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
    story.append(table)
    if index + 1 < len(sections):
        story.append(PageBreak())


def footer(canvas, doc):
    canvas.setFont("Helvetica", 9)
    canvas.drawString(42, 26, "Implementation evidence; unresolved items are stated explicitly")
    canvas.drawRightString(A4[0] - 42, 26, f"{doc.page}")


SimpleDocTemplate(str(output), pagesize=A4, rightMargin=42, leftMargin=42,
                  topMargin=36, bottomMargin=45).build(story, onFirstPage=footer,
                                                     onLaterPages=footer)
print(output)
