"""The public research catalogue. Each entry maps to a reviewed, bundled file."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAPER_TITLE = "Personalized AI Voice Assistant for Desktop Automation"

def catalogue():
    entries = [
        ("ieee-manuscript.pdf", "IEEE-format manuscript", "Paper", "Architecture, speech interface and evaluation in the authors’ IEEE-format manuscript."),
        ("journal-manuscript.pdf", "Journal-format manuscript", "Paper", "Journal layout of the research paper, with Srishti listed second."),
        ("journal-manuscript-alternate.pdf", "Journal manuscript · alternate", "Paper", "Alternate supplied author ordering, with Amirthavalli listed second."),
        ("project-report.pdf", "Phase II project report", "Report", "Academic project report covering requirements, implementation and testing."),
        ("project-report-alternate.pdf", "Project report · alternate", "Report", "Separately supplied Phase II report PDF."),
        ("presentation.pptx", "Project presentation", "Slides", "Original presentation deck for the desktop assistant."),
        ("ieee-manuscript.doc", "IEEE manuscript source", "Source", "Editable document supplied with the IEEE-format paper."),
        ("journal-manuscript.doc", "Journal manuscript source", "Source", "Editable journal-format document."),
        ("manuscript-draft.doc", "Manuscript draft", "Source", "Additional supplied editable manuscript."),
        ("project-report.docx", "Project report source", "Source", "Editable source for the project report."),
    ]
    docs = [dict(id=slug, title=title, kind=kind, description=desc,
                 path="papers/nova-" + slug) for slug, title, kind, desc in entries]
    for slug, name in [("srishti-jaiswal-s", "Srishti Jaiswal S"),
                       ("amirthavalli-s", "Amirthavalli S"), ("yuvashree-p", "Yuvashree P"),
                       ("joncy-p", "Joncy P")]:
        docs.append(dict(id=slug, title=name, kind="Certificate",
                         description="ICCET 2026 · Certificate of presentation, 22–23 March 2026.",
                         path=f"certificates/nova-iccet-2026-{slug}.png"))
    return docs

DOCUMENTS = catalogue()
