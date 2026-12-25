import os
from fastapi import FastAPI, UploadFile, Form, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from tempfile import NamedTemporaryFile
from typing import List, Literal, Optional
from pydantic import BaseModel, Field
from src.app.utils import infer_file_type, clean_text
from src.app.parser import extract_text
from src.app.ats import analyze_ats, pdf_fonts, docx_fonts
from src.app.assistant import answer_chat
from src.app.gaps import role_gaps, jd_gaps
from src.app.roles import ROLE_CATEGORIES, ROLE_PROFILES
from src.app import careers

# The Match score needs large ML models (torch, spaCy, LanguageTool). Set
# MATCH_ENABLED=false on hosts without enough memory (e.g. Render free); the
# other features do not need these models and keep working.
MATCH_ENABLED = os.getenv("MATCH_ENABLED", "true").lower() == "true"

app = FastAPI(
    title="Resume Analyzer API",
    version="1.0.0",
    description="Analyze resumes and match them to job descriptions"
)

# Allow frontend to connect (CORS)
# Origins allowed to call the API. Set ALLOWED_ORIGINS in production to the
# Vercel frontend URL, comma separated, for example https://fitmark.vercel.app.
# Requests carry no cookies, so credentials are not allowed.
_allowed = [
    o.strip() for o in os.getenv("ALLOWED_ORIGINS", "*").split(",") if o.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=_allowed or ["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


@app.get("/ping")
async def ping():
    """Health check endpoint (referenced in the README, previously missing)."""
    return {"status": "ok"}


@app.post("/analyze/")
async def analyze_resume(file: UploadFile = File(...), jd_text: str = Form(...)):
    """
    Accepts a resume file and a job description (text), returns analysis result.
    """
    if not MATCH_ENABLED:
        raise HTTPException(
            status_code=503,
            detail="Match score is not available on this deployment. The other checks still work.",
        )
    # Imported here, not at startup, so the models load only when Match is used.
    from main import analyze_resume_pipeline

    file_type = infer_file_type(file.filename)

    tmp_path = None
    try:
        with NamedTemporaryFile(delete=False, suffix=f".{file_type}") as tmp:
            tmp.write(await file.read())
            tmp_path = tmp.name

        result = analyze_resume_pipeline(tmp_path, file_type, jd_text)
        return result
    finally:
        # Previously the temp file was never removed, leaking a file per
        # request. Clean it up regardless of success/failure.
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)


async def _with_upload(file: UploadFile):
    """Saves an upload to a temp file and returns (path, file_type)."""
    file_type = infer_file_type(file.filename)
    with NamedTemporaryFile(delete=False, suffix=f".{file_type}") as tmp:
        tmp.write(await file.read())
        return tmp.name, file_type


def _remove(path):
    if path and os.path.exists(path):
        os.remove(path)


@app.post("/resume/extract")
async def extract_resume(file: UploadFile = File(...)):
    """Returns the resume text and fonts so the client can reuse them without re-uploading."""
    try:
        path, file_type = await _with_upload(file)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc) or "Unsupported file type.")
    try:
        text = clean_text(extract_text(path, file_type) or "")
        if file_type == "pdf":
            fonts = pdf_fonts(path)
        elif file_type == "docx":
            fonts = docx_fonts(path)
        else:
            fonts = []
        return {"text": text, "fonts": fonts, "file_type": file_type}
    except (RuntimeError, ValueError):
        raise HTTPException(
            status_code=400,
            detail="Could not read this file. Upload a PDF, DOCX or image of your resume.",
        )
    finally:
        _remove(path)


@app.post("/ats/score")
async def ats_score(file: UploadFile = File(...), jd_text: str = Form("")):
    """ATS-style checklist with score, tips, and keyword gaps against the job description."""
    path, file_type = await _with_upload(file)
    try:
        text = clean_text(extract_text(path, file_type) or "")
        if file_type == "pdf":
            fonts = pdf_fonts(path)
        elif file_type == "docx":
            fonts = docx_fonts(path)
        else:
            fonts = []
        return analyze_ats(text, fonts, file_type, jd_text or None)
    finally:
        _remove(path)


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=4000)


class ChatRequest(BaseModel):
    resume_text: str = Field(min_length=50, max_length=30000)
    jd_text: Optional[str] = Field(default=None, max_length=12000)
    messages: List[ChatMessage] = Field(min_length=1, max_length=30)


@app.post("/chat")
async def chat(req: ChatRequest):
    """Stateless resume coach turn. The client sends the resume and recent messages each time."""
    if req.messages[-1].role != "user":
        raise HTTPException(status_code=400, detail="The last message must be from the user.")
    reply = answer_chat(req.resume_text, req.jd_text, [m.model_dump() for m in req.messages])
    return {"reply": reply}


@app.get("/gaps/roles")
async def list_roles():
    """Roles for the role-based gap analysis, grouped by category.

    `roles` is the flat list of names, kept for older clients.
    """
    return {"categories": ROLE_CATEGORIES, "roles": list(ROLE_PROFILES.keys())}


async def _document_text(file: UploadFile, what: str):
    """Text of an uploaded document. Unsupported or unreadable files give a 400."""
    try:
        path, file_type = await _with_upload(file)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc) or "Unsupported file type.")
    try:
        return clean_text(extract_text(path, file_type) or "")
    except (RuntimeError, ValueError):
        raise HTTPException(
            status_code=400,
            detail=f"Could not read this file. Upload a PDF, DOCX or image of your {what}.",
        )
    finally:
        _remove(path)


async def _resume_text(file: UploadFile):
    """Text of an uploaded resume. Unsupported or unreadable files give a 400."""
    return await _document_text(file, "resume")


@app.post("/jd/extract")
async def extract_job_description(file: UploadFile = File(...)):
    """Text of a job description uploaded as PDF, DOCX or image."""
    text = await _document_text(file, "job description")
    if len(text.strip()) < 40:
        raise HTTPException(
            status_code=400,
            detail="No readable text found in this file. Try a text-based PDF or DOCX, or paste the text.",
        )
    if len(text) > 20000:
        raise HTTPException(status_code=400, detail="Job description is too long (20,000 characters maximum).")
    return {"text": text}


@app.post("/gaps/role")
async def gaps_for_role(file: UploadFile = File(...), role: str = Form(...)):
    """Gaps against a benchmark skill profile for a role (no job description needed)."""
    text = await _resume_text(file)
    try:
        return role_gaps(text, role)
    except ValueError:
        raise HTTPException(status_code=400, detail="Unknown role. Call GET /gaps/roles for the list.")


@app.post("/gaps/jd")
async def gaps_for_job(file: UploadFile = File(...), jd_text: str = Form(...)):
    """Gaps against the skills named in a specific job description."""
    if len(jd_text.strip()) < 40:
        raise HTTPException(status_code=400, detail="Paste the full job description.")
    if len(jd_text) > 20000:
        raise HTTPException(status_code=400, detail="Job description is too long (20,000 characters maximum).")
    text = await _resume_text(file)
    return jd_gaps(text, jd_text)


@app.get("/careers/qualifications")
async def career_qualifications():
    """Qualifications the career guide covers."""
    return {"qualifications": careers.list_qualifications()}


@app.get("/careers/search")
async def career_search(q: str = "", priority: str = "balanced"):
    """Qualifications matching a course name or keyword, best match first."""
    try:
        return {"query": q, "results": careers.search(q, priority)}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.get("/careers/guide/{qualification_id}")
async def career_guide(qualification_id: str, priority: str = "balanced"):
    """Jobs for one qualification, sorted by the chosen priority."""
    try:
        return careers.guide(qualification_id, priority)
    except KeyError:
        raise HTTPException(status_code=404, detail="Unknown qualification. See GET /careers/qualifications.")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.get("/careers/rank")
async def career_rank(priority: str = "wealth", limit: int = 10):
    """Top careers across all qualifications for the chosen priority."""
    try:
        return {"priority": priority, "results": careers.rank_careers(priority, min(max(limit, 1), 30))}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

