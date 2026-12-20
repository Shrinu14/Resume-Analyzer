"""
ATS-style resume checks. This is a practical checklist, not the score of any
particular company's applicant tracking system: no public standard exists.
Each check reports pass / warn / fail with a concrete tip.
"""
import re
from collections import Counter

# Fonts widely supported by applicant tracking systems.
STANDARD_FONTS = {
    "calibri", "arial", "georgia", "helvetica", "times new roman", "cambria",
    "garamond", "verdana", "tahoma", "trebuchet ms",
}

STOPWORDS = set("""
a an and are as at be but by for from has have in into is it its of on or that the
their this to was we were will with you your our using use used able across per
experience years year work working role team teams strong good ability including
must should would may can plus etc such within other more about who what when
where which while also make made new help helps the and required requirements
senior junior engineer engineers engineering system systems design designing
responsibilities preferred candidate ideal knowledge understanding build building
ship excellent communication skills join opportunity looking hiring company
""".split())

WEIGHTS = {
    "contact": 2, "sections": 2, "text": 3, "fonts": 2, "dates": 1,
    "metrics": 2, "length": 1, "layout": 1, "keywords": 3,
}


def normalize_font(name: str) -> str:
    """'ABCDEF+Calibri-Bold' and 'Arial,Bold' both become 'calibri' / 'arial'."""
    name = name.split("+")[-1]
    name = re.split(r"[-,]", name)[0]
    return name.strip().lower()


def pdf_fonts(path: str) -> list:
    from pdfminer.high_level import extract_pages
    from pdfminer.layout import LTChar

    names = set()

    def walk(obj):
        if isinstance(obj, LTChar):
            names.add(obj.fontname)
        elif hasattr(obj, "__iter__"):
            for child in obj:
                walk(child)

    for page in extract_pages(path):
        walk(page)
    return sorted({normalize_font(n) for n in names})


def docx_fonts(path: str) -> list:
    from docx import Document

    doc = Document(path)
    names = set()
    normal = doc.styles["Normal"].font.name
    if normal:
        names.add(normal.lower())
    for para in doc.paragraphs:
        for run in para.runs:
            if run.font.name:
                names.add(run.font.name.lower())
    return sorted(names)


def _check(cid, category, label, status, tip):
    return {"id": cid, "category": category, "label": label, "status": status, "tip": tip}


def _jd_keywords(jd_text: str, top: int = 25) -> list:
    words = re.findall(r"[a-zA-Z][a-zA-Z+#.]{2,}", jd_text.lower())
    words = [w.strip(".") for w in words if w not in STOPWORDS]
    return [w for w, _ in Counter(words).most_common(top)]


def analyze_ats(text: str, fonts: list, file_type: str, jd_text: str = None) -> dict:
    lower = text.lower()
    checks = []

    # Readable text
    if len(text.strip()) < 300:
        checks.append(_check("text", "Readability", "Text can be read by software", "fail",
            "Very little text was extracted. If the file is a scan or an image, export a text-based PDF or DOCX."))
    else:
        checks.append(_check("text", "Readability", "Text can be read by software", "pass",
            "Your file has selectable text that parsers can read."))

    # Contact details
    has_email = re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", text)
    has_phone = re.search(r"\+?\d[\d\s-]{8,}\d", text)
    has_link = re.search(r"linkedin\.com|github\.com", lower)
    if has_email and has_phone:
        status, tip = "pass", "Email and phone are present."
        if not has_link:
            status, tip = "warn", "Add a LinkedIn or GitHub link next to your contact details."
    elif has_email or has_phone:
        status, tip = "warn", "Add both an email address and a phone number in the header."
    else:
        status, tip = "fail", "No email or phone number found. Put them in the header, as plain text."
    checks.append(_check("contact", "Contact", "Contact details in the header", status, tip))

    # Standard section headings
    found = {
        "experience": bool(re.search(r"\b(work|professional)?\s*experience\b", lower)),
        "education": bool(re.search(r"\beducation\b", lower)),
        "skills": bool(re.search(r"\b(technical\s+)?skills\b|core competencies", lower)),
    }
    count = sum(found.values())
    missing = [k.title() for k, v in found.items() if not v]
    if count == 3:
        status, tip = "pass", "Experience, Education and Skills use standard headings."
    elif count >= 1:
        status, tip = "warn", "Use standard headings. Add: " + ", ".join(missing) + "."
    else:
        status, tip = "fail", "No standard headings found. Use Experience, Education and Skills."
    checks.append(_check("sections", "Structure", "Standard section headings", status, tip))

    # Dates
    ranges = re.findall(r"(?:19|20)\d{2}\s*[-–—to]+\s*(?:(?:19|20)\d{2}|present|current)", lower)
    if len(ranges) >= 2:
        status, tip = "pass", "Dates are given as ranges for your roles."
    elif re.search(r"(?:19|20)\d{2}", lower):
        status, tip = "warn", "Show start and end dates for each role, for example Mar 2025 – Present."
    else:
        status, tip = "fail", "No dates found. Recruiters and ATS use dates to judge experience."
    checks.append(_check("dates", "Structure", "Dates for roles and education", status, tip))

    # Quantified results
    metrics = re.findall(r"\d+(?:\.\d+)?\s*(?:%|x\b|k\b|lakh|crore|million|billion|ms\b|users|requests|endpoints|tests|queries)", lower)
    if len(metrics) >= 3:
        status, tip = "pass", "Your bullets include measurable results."
    elif len(metrics) >= 1:
        status, tip = "warn", "Add numbers to more bullets: users, speed, cost, accuracy or volume."
    else:
        status, tip = "fail", "No measurable results found. Quantify impact, for example 'reduced latency by 40%'."
    checks.append(_check("metrics", "Impact", "Measurable results", status, tip))

    # Length
    words = len(text.split())
    if 300 <= words <= 1000:
        status, tip = "pass", "Length is appropriate for an experienced candidate."
    elif 150 <= words < 300 or 1000 < words <= 1300:
        status, tip = "warn", "Length is a little off. Aim for 1 to 2 pages."
    else:
        status, tip = "fail", "Length is far from typical. Aim for 1 to 2 pages."
    checks.append(_check("length", "Structure", "Length", status, tip))

    # Fonts
    if not fonts:
        status, tip = "warn", "Could not detect fonts. Use a standard font such as Calibri, Arial or Georgia."
    else:
        nonstandard = [f for f in fonts if f not in STANDARD_FONTS]
        if not nonstandard and len(fonts) <= 2:
            status, tip = "pass", "Standard fonts, used consistently."
        elif nonstandard:
            status, tip = "warn", "Replace these fonts with a standard one: " + ", ".join(nonstandard) + "."
        else:
            status, tip = "warn", "Use one or two font families only."
    checks.append(_check("fonts", "Formatting", "Standard, consistent fonts", status, tip))

    # Layout (tables, columns and separators confuse parsers)
    pipes = text.count("|")
    if pipes > 40:
        checks.append(_check("layout", "Formatting", "Simple layout", "warn",
            "Many separators detected, which can mean tables or columns. Use a single column."))
    else:
        checks.append(_check("layout", "Formatting", "Simple layout", "pass",
            "Layout looks simple and single-column."))

    # Keyword coverage against the job description
    keyword_gaps, coverage = [], None
    if jd_text and jd_text.strip():
        terms = _jd_keywords(jd_text)
        if terms:
            present = [t for t in terms if re.search(r"(?<![a-z])" + re.escape(t) + r"(?![a-z])", lower)]
            keyword_gaps = [t for t in terms if t not in present][:12]
            coverage = round(100 * len(present) / len(terms))
            if coverage >= 70:
                status, tip = "pass", "Your resume uses most of the job's key terms."
            elif coverage >= 40:
                status, tip = "warn", "Add the missing job terms where they truthfully apply to your work."
            else:
                status, tip = "fail", "Many of the job's key terms are missing. Tailor your skills and experience to this role."
            checks.append(_check("keywords", "Match", "Job keyword coverage", status, tip))

    total_weight = sum(WEIGHTS.get(c["id"], 1) for c in checks)
    earned = sum(
        WEIGHTS.get(c["id"], 1) * {"pass": 1.0, "warn": 0.5, "fail": 0.0}[c["status"]] for c in checks
    )
    score = round(100 * earned / total_weight) if total_weight else 0
    grade = "Strong" if score >= 80 else "Fair" if score >= 55 else "Needs work"

    return {
        "score": score,
        "grade": grade,
        "checks": checks,
        "fonts_detected": fonts,
        "keyword_coverage": coverage,
        "keyword_gaps": keyword_gaps,
    }
