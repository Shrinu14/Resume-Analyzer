# Fitmark

Fitmark checks how well a resume matches a job description. It scores the match, lists skill gaps, checks structure and language, and suggests improvements.

## Repository layout

```
backend/    FastAPI service: resume parsing, matching, scoring, LLM feedback
frontend/   Static web app (deploy to Vercel)
render.yaml Render blueprint for the backend
```

## Backend

### Requirements
- Python 3.11
- Docker (recommended), or uv for a local virtualenv
- Java (LanguageTool grammar checks) and Tesseract (OCR) if running without Docker

### Run with Docker
```bash
cd backend
cp .env.example .env        # fill in values; never commit .env
docker build -t fitmark-backend .
docker run --env-file .env -p 8001:8001 fitmark-backend
```
API docs: http://localhost:8001/docs · Health check: `GET /ping`

### Run tests
```bash
cd backend
uv pip install --system -r requirements.txt pytest
pytest
```
`tests/test_ats.py` runs without the AI services. `tests/test_health.py` imports the full API, so it needs the complete install.

### Configuration

| Variable | Purpose |
|---|---|
| `BEDROCK_MODEL_ID` | AWS Bedrock model used for feedback (checked first) |
| `AWS_REGION`, `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` | AWS credentials for Bedrock (read from environment only) |
| `OPENAI_API_KEY`, `OPENAI_MODEL` | OpenAI fallback for feedback |
| `OLLAMA_BASE_URL`, `OLLAMA_MODEL` | Local Ollama fallback for feedback |

Secrets belong in your host's secret settings, never in code or in Git.

### Endpoints
- `GET /ping`: health check
- `POST /analyze/`: match score. Multipart form with `file` (PDF, DOCX, JPG, PNG) and `jd_text`
- `POST /ats/score`: ATS-style checklist with score, tips, font check and keyword gaps. Multipart form with `file` and optional `jd_text`
- `POST /resume/extract`: returns the resume text and fonts so the client can reuse them
- `GET /gaps/roles`: roles for the role-based gap analysis, grouped into 14 categories (technology, sales, marketing, finance, HR, operations, customer support, healthcare, education, legal, design, project and administration, real estate and construction, hospitality and retail). `roles` is the flat list.
- `POST /gaps/role`: resume file + `role`. Compares the resume with a benchmark skill profile for that role (no job description). Profiles live in `backend/src/app/roles.py`; the skill vocabulary lives in `backend/src/app/skills.py`.
- `GET /careers/qualifications`: qualifications the career guide covers.
- `GET /careers/search?q=&priority=`: qualifications matching a course name or keyword, best match first.
- `GET /careers/guide/{id}?priority=`: jobs for one qualification, sorted by `balanced`, `wealth` (earning potential) or `balance` (work-life balance), with entry path and further study.
- `GET /careers/rank?priority=&limit=`: top careers across all qualifications.
Career ratings are general tiers, not salary figures. The knowledge base is in `backend/src/app/careers.py`.
- `POST /gaps/jd`: resume file + `jd_text`. Compares the resume with the skills named in a job description; repeated terms are marked high priority.
- `POST /chat`: stateless resume coach. JSON body with `resume_text`, optional `jd_text`, and `messages` (alternating user and assistant turns). Nothing is stored on the server

The ATS score is a practical checklist, not the score of any specific company's applicant tracking system.

## Frontend

The frontend is a single static page in `frontend/index.html`. Locally it calls `http://localhost:8001`. A deployed page calls `PRODUCTION_API` in its script, which is set to the Render backend URL (`https://fitmark-backend.onrender.com` by default). Change that constant if Render assigns a different URL, then deploy the `frontend/` folder to Vercel.

## Deployment

- **Backend (Render):** connect this repo and use `render.yaml`. Add the secret variables in the Render dashboard.
- **Frontend (Vercel):** import the repo, set the root directory to `frontend`, and deploy. No build step is needed.

## License

See LICENSE.

## Deployment notes

- `ALLOWED_ORIGINS`: comma-separated frontend URLs allowed to call the API (for example the Vercel URL).
- `MATCH_ENABLED`: set to `false` on hosts without enough memory for the Match models (the free Render plan). Match then shows a message; gap analysis, career guide, ATS check and resume coach keep working. Set to `true` on a plan with at least 2 GB RAM.
