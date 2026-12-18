import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from interview.exceptions import InterviewError
from interview.router import router

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger("hirepulse.interview")

app = FastAPI(title="HirePulse AI Interview API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(router)


@app.get("/")
async def root():
    return JSONResponse({"status": "ok", "service": "HirePulse AI Interview", "docs": "/docs", "health": "/api/health"})


@app.exception_handler(InterviewError)
async def interview_error_handler(request: Request, exc: InterviewError):
    logger.warning("Interview request failed: %s", exc.detail)
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


@app.get("/api/health")
async def health():
    return {"status": "ok", "module": "interview"}
