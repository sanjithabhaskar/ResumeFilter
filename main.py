from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional
import uvicorn, os, pathlib

from db import get_db
from spark_processor import rank_resumes_with_spark

app = FastAPI(title="ResumeFilter")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

FRONTEND_DIR = pathlib.Path(__file__).parent.parent / "frontend"
if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")

class JobDescription(BaseModel):
    title: str
    description: str

class ResumeText(BaseModel):
    candidate_name: str
    email: Optional[str] = ""
    content: str

class FilterRequest(BaseModel):
    job_id: str
    top_n: Optional[int] = 5

@app.get("/", response_class=HTMLResponse)
def serve_frontend():
    index = FRONTEND_DIR / "index.html"
    if index.exists():
        return HTMLResponse(content=index.read_text())
    return HTMLResponse("<h1>Frontend not found</h1>", status_code=404)

@app.get("/api/health")
def health():
    return {"status": "ok"}

@app.post("/api/jobs", status_code=201)
def create_job(job: JobDescription):
    db = get_db()
    result = db.jobs.insert_one(job.dict())
    return {"job_id": str(result.inserted_id)}

@app.get("/api/jobs")
def list_jobs():
    db = get_db()
    jobs = []
    for j in db.jobs.find():
        j["_id"] = str(j["_id"])
        jobs.append(j)
    return jobs

@app.delete("/api/jobs/{job_id}")
def delete_job(job_id: str):
    from bson import ObjectId
    db = get_db()
    db.jobs.delete_one({"_id": ObjectId(job_id)})
    return {"deleted": job_id}

@app.get("/api/resumes")
def list_resumes():
    db = get_db()
    resumes = []
    for r in db.resumes.find({}, {"content": 0}):
        r["_id"] = str(r["_id"])
        resumes.append(r)
    return resumes

@app.get("/api/resumes/{resume_id}")
def get_resume(resume_id: str):
    from bson import ObjectId
    db = get_db()
    r = db.resumes.find_one({"_id": ObjectId(resume_id)})
    if not r:
        raise HTTPException(404, "Resume not found")
    r["_id"] = str(r["_id"])
    return r

@app.post("/api/resumes/text", status_code=201)
def upload_resume_text(resume: ResumeText):
    db = get_db()
    result = db.resumes.insert_one(resume.dict())
    return {"resume_id": str(result.inserted_id)}

@app.post("/api/resumes/file", status_code=201)
async def upload_resume_file(file: UploadFile = File(...)):
    filename = file.filename or "unknown"
    raw = await file.read()
    name = filename.rsplit(".", 1)[0].replace("_", " ").replace("-", " ")
    if filename.endswith(".txt"):
        content = raw.decode("utf-8", errors="ignore")
    elif filename.endswith(".docx"):
        content = _extract_docx(raw)
    elif filename.endswith(".pdf"):
        content = _extract_pdf(raw)
    else:
        raise HTTPException(400, "Only .txt, .docx, and .pdf files are supported")
    if not content.strip():
        raise HTTPException(400, "File appears to be empty")
    db = get_db()
    result = db.resumes.insert_one({"candidate_name": name, "email": "", "content": content})
    return {"resume_id": str(result.inserted_id), "candidate_name": name}

@app.delete("/api/resumes/{resume_id}")
def delete_resume(resume_id: str):
    from bson import ObjectId
    db = get_db()
    db.resumes.delete_one({"_id": ObjectId(resume_id)})
    return {"deleted": resume_id}

@app.post("/api/filter")
def filter_resumes(req: FilterRequest):
    from bson import ObjectId
    db = get_db()
    job = db.jobs.find_one({"_id": ObjectId(req.job_id)})
    if not job:
        raise HTTPException(404, "Job not found")
    resumes = list(db.resumes.find())
    if not resumes:
        raise HTTPException(400, "No resumes in database")
    for r in resumes:
        r["_id"] = str(r["_id"])
    job_text = f"{job['title']}\n\n{job['description']}"
    ranked = rank_resumes_with_spark(job_text, resumes, top_n=req.top_n)
    db.filter_results.insert_one({"job_id": req.job_id, "job_title": job["title"], "results": ranked})
    return {"job_id": req.job_id, "job_title": job["title"], "top_candidates": ranked}

@app.get("/api/results/{job_id}")
def get_results(job_id: str):
    db = get_db()
    doc = db.filter_results.find_one({"job_id": job_id}, sort=[("_id", -1)])
    if not doc:
        raise HTTPException(404, "No results found")
    doc["_id"] = str(doc["_id"])
    return doc

def _extract_docx(raw: bytes) -> str:
    import io
    from docx import Document
    doc = Document(io.BytesIO(raw))
    return "\n".join(p.text for p in doc.paragraphs if p.text.strip())

def _extract_pdf(raw: bytes) -> str:
    import io, fitz  # pymupdf
    doc = fitz.open(stream=raw, filetype="pdf")
    return "\n".join(page.get_text() for page in doc).strip()

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
