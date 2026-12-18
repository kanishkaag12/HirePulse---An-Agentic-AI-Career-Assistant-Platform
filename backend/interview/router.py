from fastapi import APIRouter, File, Form, UploadFile, status

from .exceptions import InterviewError
from .resume_parser import extract_text
from .schemas import (
    AnswerRequest,
    EndInterviewResponse,
    InterviewReport,
    InterviewRequest,
    InterviewSession,
)
from .service import interview_service

router = APIRouter(prefix="/api/interview", tags=["interview"])


@router.post("/start", response_model=InterviewSession, status_code=status.HTTP_201_CREATED)
async def start_interview(
    interview_type: str = Form(...),
    difficulty: str = Form("intermediate"),
    number_of_questions: int = Form(5),
    interview_mode: str = Form("practice"),
    resume_text: str | None = Form(None),
    job_description: str | None = Form(None),
    topics: str = Form(""),
    resume: UploadFile | None = File(None),
):
    if resume is not None:
        parsed = extract_text(resume.filename or "resume", resume.content_type or "", await resume.read())
        resume_text = parsed if not resume_text else resume_text + "\n" + parsed

    try:
        request = InterviewRequest(
            interview_type=interview_type,
            difficulty=difficulty,
            number_of_questions=number_of_questions,
            interview_mode=interview_mode,
            resume_text=resume_text,
            job_description=job_description,
            topics=[topic.strip() for topic in topics.split(",") if topic.strip()],
        )
    except Exception as exc:
        raise InterviewError("Invalid interview configuration: " + str(exc))

    if request.interview_type.value == "resume" and not request.resume_text:
        raise InterviewError("Resume text or a resume upload is required")
    if request.interview_type.value == "job_description" and not request.job_description:
        raise InterviewError("A job description is required")
    if request.interview_type.value == "topic" and not request.topics:
        raise InterviewError("At least one topic is required")
    if request.interview_type.value == "combined" and not (
        request.resume_text or request.job_description or request.topics
    ):
        raise InterviewError("Combined interviews require resume, job description, or topics")

    return interview_service.start(request)


@router.post("/{session_id}/answer", response_model=InterviewSession)
async def submit_answer(session_id: str, payload: AnswerRequest):
    try:
        session, _ = interview_service.answer(session_id, payload)
        return session
    except ValueError as exc:
        raise InterviewError(str(exc))


@router.get("/{session_id}", response_model=InterviewSession)
async def get_session(session_id: str):
    return interview_service.get(session_id)


@router.post("/{session_id}/end", response_model=EndInterviewResponse)
async def end_interview(session_id: str):
    report = interview_service.end(session_id)
    return EndInterviewResponse(report=report)


@router.get("/{session_id}/report", response_model=InterviewReport)
async def get_report(session_id: str):
    session = interview_service.get(session_id)
    if session.session_status != "completed":
        raise InterviewError("The interview has not ended yet", status.HTTP_409_CONFLICT)
    from .evaluator import build_report
    return build_report(session)
