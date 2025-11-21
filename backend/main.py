from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import time, json, os
from typing import Dict, Any, Optional
from firebase_admin import credentials, initialize_app, firestore
import threading

# Simple Firestore wrapper with fallback
USE_FIRESTORE = False
db = None
try:
    # Try to init firebase admin if credentials present
    cred_path = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
    if cred_path and os.path.exists(cred_path):
        cred = credentials.Certificate(cred_path)
        initialize_app(cred)
        db = firestore.client()
        USE_FIRESTORE = True
except Exception as e:
    print("Firestore init failed:", e)

app = FastAPI(title="Careerflow.ai Autoapply Prototype")

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Preferences(BaseModel):
    user_id: str
    keywords: Optional[str] = "python, backend"
    min_salary: Optional[int] = 0

# in-memory store fallback
MEM_PREFS = {}
MEM_HISTORY = {}

@app.post("/preferences")
async def set_preferences(prefs: Preferences):
    if USE_FIRESTORE:
        doc_ref = db.collection("preferences").document(prefs.user_id)
        doc_ref.set(prefs.dict())
    else:
        MEM_PREFS[prefs.user_id] = prefs.dict()
    return {"status":"ok","prefs":prefs.dict()}

@app.get("/preferences/{user_id}")
async def get_preferences(user_id: str):
    if USE_FIRESTORE:
        doc = db.collection("preferences").document(user_id).get()
        if doc.exists:
            return doc.to_dict()
        return {}
    return MEM_PREFS.get(user_id, {})

def mock_find_jobs(keywords):
    # Simulate scraping: return a few job dicts
    return [
        {"id":"job-1","title":"Backend Engineer","company":"Acme","description":"Work with Python and FastAPI. Skills: python, api, sql"},
        {"id":"job-2","title":"Software Engineer","company":"Beta","description":"Frontend + React. Skills: react, ts"},
        {"id":"job-3","title":"Data Engineer","company":"Gamma","description":"Work with data pipelines. Skills: python, spark"}
    ]

def ai_score_job(user_profile: Dict[str,Any], job: Dict[str,Any]):
    # Placeholder scoring function (in production use OpenAI)
    text = (job.get("title","")+" "+job.get("description","")).lower()
    score = 0
    for kw in user_profile.get("keywords","").split(","):
        if kw.strip() and kw.strip().lower() in text:
            score += 1
    return score

def simulate_apply(job, out_fn):
    # simulate network calls and AI generation
    out_fn({"type":"status","msg":f"Preparing application for {job['id']}"})
    time.sleep(1.0)
    out_fn({"type":"status","msg":f"Generating tailored cover letter (simulated) for {job['id']}"})
    time.sleep(1.2)
    out_fn({"type":"status","msg":f"Submitting application to {job['company']} for {job['id']}"})
    time.sleep(1.0)
    out_fn({"type":"result","msg":"success","job_id":job["id"]})

@app.post("/autoapply")
async def autoapply(request: Request):
    body = await request.json()
    user_id = body.get("user_id","demo-user")
    # load preferences
    if USE_FIRESTORE:
        doc = db.collection("preferences").document(user_id).get()
        prefs = doc.to_dict() if doc.exists else {"keywords":"python"}
    else:
        prefs = MEM_PREFS.get(user_id, {"keywords":"python"})

    jobs = mock_find_jobs(prefs.get("keywords",""))
    # filter example: score >=1
    scored = []
    for j in jobs:
        s = ai_score_job(prefs,j)
        j["score"]=s
        if s>=1:
            scored.append(j)

    def event_stream():
        yield f"data: {json.dumps({'type':'start','msg':'Run started','count':len(scored)})}\n\n"
        for job in scored:
            def out(obj):
                yield_str = f"data: {json.dumps(obj)}\n\n"
                # send chunk
                nonlocal_stream.append(yield_str)
            # Because nested generator trick is hard, directly simulate streaming steps:
            yield f"data: {json.dumps({'type':'status','msg':f'Processing job {job["id"]}'})}\n\n"
            time.sleep(0.8)
            yield f"data: {json.dumps({'type':'status','msg':f'Generating cover letter for {job["id"]}'})}\n\n"
            time.sleep(0.9)
            yield f"data: {json.dumps({'type':'result','msg':'applied','job_id':job['id']})}\n\n"
        yield f"data: {json.dumps({'type':'done','msg':'Run finished'})}\n\n"

    # Workaround for closure variable; create list to allow inner function reference
    nonlocal_stream = []
    return StreamingResponse(event_stream(), media_type="text/event-stream")

@app.get("/history/{user_id}")
async def get_history(user_id: str):
    if USE_FIRESTORE:
        docs = db.collection("history").where("user_id","==",user_id).stream()
        return [d.to_dict() for d in docs]
    return MEM_HISTORY.get(user_id, [])
