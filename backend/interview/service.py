from datetime import datetime

from .agent import InterviewAgent
from .evaluator import build_report
from .prompts import build_context
from .schemas import (
    AnswerEvaluation,
    AnswerRequest,
    ConversationTurn,
    InterviewRequest,
    InterviewReport,
    InterviewSession,
)
from .session_manager import session_store


class InterviewService:
    def __init__(self) -> None:
        self.agent = InterviewAgent()

    def start(self, request: InterviewRequest) -> InterviewSession:
        source_text = build_context(request)
        source_analysis = self.agent.analyze_context(request, source_text)
        context = build_context(request, source_analysis)
        session = InterviewSession(
            request=request,
            interview_context=context,
            source_analysis=source_analysis,
        )
        first_question = self.agent.first_question(request, context, source_analysis)
        session.current_question = first_question
        session.conversation_history.append(
            ConversationTurn(role="interviewer", content="Hello, and welcome to your mock interview. I’ll ask one question at a time.")
        )
        session.conversation_history.append(
            ConversationTurn(role="interviewer", content=first_question.question_text, question_id=first_question.question_id)
        )
        return session_store.create(session)

    def answer(self, session_id: str, payload: AnswerRequest) -> tuple[InterviewSession, object]:
        session = session_store.get(session_id)
        if session.session_status == "completed":
            raise ValueError("This interview has already ended")
        if session.current_question is None:
            raise ValueError("No active question is available")

        question = session.current_question
        session.conversation_history.append(
            ConversationTurn(role="candidate", content=payload.answer, question_id=question.question_id)
        )

        agent_evaluation = self.agent.evaluate(session.request, session.interview_context, question, payload.answer)
        evaluation = AnswerEvaluation(**agent_evaluation.model_dump())
        session.answered_evaluations.append(evaluation)
        session.completed_questions.append(question)

        if session.request.interview_mode.value == "practice":
            feedback_text = (
                f"{evaluation.feedback} "
                f"To strengthen your response: {evaluation.suggested_improvement}"
            )
            session.conversation_history.append(
                ConversationTurn(role="interviewer", content=feedback_text,
                                 question_id=question.question_id, evaluation=evaluation)
            )

        if len(session.completed_questions) >= session.request.number_of_questions:
            session.current_question = None
            session.session_status = "completed"
            session.updated_at = datetime.utcnow()
            session_store.save(session)
            return session, build_report(session)

        history = "\n".join(
            f"{turn.role}: {turn.content}" for turn in session.conversation_history
        )
        follow_up = evaluation.score < 7.0
        next_question = self.agent.next_question(
            session.request,
            session.interview_context,
            history,
            previous_evaluation=evaluation,
            follow_up=follow_up,
        )
        session.current_question = next_question
        session.conversation_history.append(
            ConversationTurn(role="interviewer", content=next_question.question_text,
                             question_id=next_question.question_id)
        )
        session.updated_at = datetime.utcnow()
        session_store.save(session)
        return session, evaluation

    def get(self, session_id: str) -> InterviewSession:
        return session_store.get(session_id)

    def end(self, session_id: str) -> InterviewReport:
        session = session_store.get(session_id)
        session.session_status = "completed"
        session.current_question = None
        session.updated_at = datetime.utcnow()
        session_store.save(session)
        return build_report(session)


interview_service = InterviewService()
