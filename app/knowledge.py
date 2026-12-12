
import re
from pathlib import Path

DATA_FILE = Path("data/vec_website.txt")


def get_relevant_context(question: str) -> str:

    if not DATA_FILE.exists():
        return "Official website data is not available."

    content = DATA_FILE.read_text(encoding="utf-8")
    pages = re.split(r"(?=PAGE: )", content)

    q = question.lower()

    ug_keywords = [
        "b.tech", "btech", "b.e", "be ",
        "lateral", "diploma", "ug", "undergraduate",
        "government quota", "govt quota",
        "management quota", "tnea", "consortium",
        "quota", "fees", "fee", "cutoff",
        "cut off", "counselling", "counseling"
    ]

    if any(word in q for word in ug_keywords):
        preferred = ["UG Admission", "Programs VEC"]

    elif any(word in q for word in ["mba", "management"]):
        preferred = ["MBA Admission"]

    elif any(word in q for word in [
        "m.e", "mtech", "postgraduate", "pg"
    ]):
        preferred = ["M.E Admission"]

    elif any(word in q for word in ["phd", "research"]):
        preferred = ["Ph.D Admission"]

    else:
        preferred = []

    selected = []

    for page in pages:
        page_header = page[:200].lower()

        if any(name.lower() in page_header for name in preferred):
            selected.append(page)

    if not selected:
        selected = [
            page for page in pages
            if page.strip()
            and page.splitlines()[0] != "PAGE: Home VEC"
        ][:2]

    return (
        "\n\n".join(selected)[:6000]
        if selected
        else "No relevant official information found."
    )
