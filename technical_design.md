# Technical Design Document — AI Auto-apply (Prototype)

## Feature Overview
The AI Auto-apply feature automates submitting job applications for users based on their profile, preferences, and an AI-driven matching process. Target users: active job-seekers wanting to scale applications while keeping relevance high.

**Expected outcomes**
- Reduce time-to-apply by automating repetitive tasks.
- Improve match quality using AI to tailor resumes/cover letters.
- Provide transparent application status updates and audit history.

## System Architecture (High level)
- Frontend (React+TS): single button to trigger auto-apply; displays SSE real-time status.
- Backend (FastAPI): orchestrates scraping simulation, AI scoring, application submission simulation; exposes SSE endpoint for real-time updates.
- Database (Firestore): stores user preferences and application history.
- AI (OpenAI or Claude): used to parse JD, extract required skills, and generate tailored application text.
- Worker / Queue (future): Celery/RabbitMQ or cloud tasks to handle scale.
- Monitoring & Observability: Prometheus + Grafana, Sentry for errors.

## Component details
1. **Frontend**
   - Minimal UI: button "Auto-apply", status log, list of past applications.
   - Initiates request to backend /autoapply and listens to SSE updates.

2. **Backend (FastAPI)**
   - `/autoapply` (POST): starts an application run (simulated scraping + AI scoring).
   - Streams progress via SSE.
   - `/preferences` (GET/POST): manage user preferences.
   - Firestore wrapper with fallback to in-memory store for local dev.

3. **AI Integration**
   - Use OpenAI to:
     a) Parse job description -> extract skills, seniority, must-have flags.
     b) Score match between user profile & JD.
     c) Generate a tailored cover letter/resume snippets.
   - Keep usage idempotent and cache costly model calls.
   - Example prompt templates included in backend.

4. **Security & Compliance**
   - All PII encrypted at rest via Firestore-managed keys or application-level encryption.
   - Auth: OAuth2 / Firebase Auth (future).
   - GDPR: data retention, user consent, export & delete endpoints.

5. **Scalability**
   - Stateless FastAPI app behind autoscaling (Kubernetes).
   - Firestore horizontal scalability for reads; use per-user sharding patterns for high-write workloads.
   - Use queues + worker pools for applying to many jobs; rate-limits & backoff for third-party APIs.
