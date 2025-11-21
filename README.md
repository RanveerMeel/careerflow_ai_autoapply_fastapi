# Careerflow.ai — AI Auto-apply Prototype (FastAPI)

This repository contains a lightweight prototype for the Careerflow.ai **AI Auto-apply** feature.
Backend: FastAPI (Python)
Frontend: React + TypeScript (minimal)
Database: Firebase Firestore (client usage shown; uses firebase-admin)
AI: OpenAI (example integration placeholder)

## Deliverables included
- Technical design (markdown): technical_design.md
- Project plan & roadmap: project_plan.md
- Risk assessment: risk_assessment.md
- Video walkthrough script: video_script.md
- Prototype code: /backend and /frontend
- README with setup & run instructions (this file)
- Zip package

## Quick start (development)
### Backend
1. `cd backend`
2. Create a virtualenv and activate it:
   - `python -m venv .venv && source .venv/bin/activate`
3. `pip install -r requirements.txt`
4. Set environment variables:
   - `GOOGLE_APPLICATION_CREDENTIALS` -> path to your Firebase service account JSON (optional if using emulator)
   - `OPENAI_API_KEY` -> OpenAI key (optional for demo)
5. Run: `uvicorn main:app --reload --port 8000`

### Frontend
1. `cd frontend`
2. `npm install`
3. `npm start` (runs on http://localhost:3000)

## Notes
- The prototype focuses on front/back interaction and streaming application status.
- Firestore usage is demonstrated; if you don't have Firebase credentials, the backend will run in "mock" mode (local memory).
- A Technical Design PDF is not included due to environment constraints, but technical_design.md is provided and can be converted to PDF using your preferred tool (pandoc, VS Code, etc).
