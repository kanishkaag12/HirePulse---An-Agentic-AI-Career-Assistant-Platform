from datetime import datetime
from enum import Enum
from typing import List, Literal, Optional
from uuid import uuid4

from pydantic import BaseModel, Field, field_validator


class InterviewType(str, Enum):
    RESUME = "resume"
    JOB_DESCRIPTION = "job_description"
    TOPIC = "topic"
    COMBINED = "combined"


class Difficulty(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class InterviewMode(str, Enum):
    PRACTICE = "practice"
    REALISTIC = "realistic"


class InterviewRequest(BaseModel):
    interview_type: InterviewType
    resume_text: Optional[str] = None
    job_description: Optional[str] = None
    topics: List[str] = Field(default_factory=list)
    difficulty: Difficulty = Difficulty.INTERMEDIATE
    number_of_questions: int = Field(default=5, ge=1, le=20)
    interview_mode: InterviewMode = InterviewMode.PRACTICE

    @field_validator("topics")
    @classmethod
    def clean_topics(cls, value: List[str]) -> List[str]:
        return [topic.strip() for topic in value if topic.strip()][:10]

    @field_validator("resume_text", "job_description")
    @classmethod
    def normalize_optional_text(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        value = value.strip()
        return value or None


class InterviewQuestion(BaseModel):
    question_id: str = Field(default_factory=lambda: str(uuid4()))
    question_text: str
    topic: str
    difficulty: Difficulty
    question_type: Literal["technical", "behavioral", "project", "mixed"] = "technical"


class InterviewAnalysis(BaseModel):
    role_title: str = ""
    seniority: str = ""
    candidate_skills: List[str] = Field(default_factory=list)
    experience_summary: str = ""
    education: List[str] = Field(default_factory=list)
    resume_projects: List[str] = Field(default_factory=list)
    required_skills: List[str] = Field(default_factory=list)
    preferred_skills: List[str] = Field(default_factory=list)
    job_responsibilities: List[str] = Field(default_factory=list)
    topic_areas: List[str] = Field(default_factory=list)
    candidate_strengths: List[str] = Field(default_factory=list)
    skill_gaps: List[str] = Field(default_factory=list)
    focus_areas: List[str] = Field(default_factory=list)
    evidence_notes: List[str] = Field(default_factory=list)


class AnswerEvaluation(BaseModel):
    score: float = Field(ge=0, le=10)
    correctness: str
    strengths: List[str] = Field(default_factory=list)
    missing_points: List[str] = Field(default_factory=list)
    feedback: str
    suggested_improvement: str
    correct_answer: str = ""


class ConversationTurn(BaseModel):
    role: Literal["interviewer", "candidate"]
    content: str
    question_id: Optional[str] = None
    evaluation: Optional[AnswerEvaluation] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


class InterviewSession(BaseModel):
    session_id: str = Field(default_factory=lambda: str(uuid4()))
    request: InterviewRequest
    interview_context: str
    source_analysis: InterviewAnalysis = Field(default_factory=InterviewAnalysis)
    conversation_history: List[ConversationTurn] = Field(default_factory=list)
    current_question: Optional[InterviewQuestion] = None
    completed_questions: List[InterviewQuestion] = Field(default_factory=list)
    answered_evaluations: List[AnswerEvaluation] = Field(default_factory=list)
    session_status: Literal["active", "completed"] = "active"
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class InterviewReport(BaseModel):
    overall_score: float = Field(ge=0, le=10)
    total_questions: int
    answered_questions: int
    strengths: List[str] = Field(default_factory=list)
    weaknesses: List[str] = Field(default_factory=list)
    topic_wise_performance: dict[str, float] = Field(default_factory=dict)
    improvement_suggestions: List[str] = Field(default_factory=list)
    recommended_topics: List[str] = Field(default_factory=list)


class AnswerRequest(BaseModel):
    answer: str

    @field_validator("answer")
    @classmethod
    def answer_must_not_be_empty(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Answer cannot be empty")
        return value


class EndInterviewResponse(BaseModel):
    report: InterviewReport
