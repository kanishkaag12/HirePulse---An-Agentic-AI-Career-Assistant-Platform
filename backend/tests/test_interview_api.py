from fastapi.testclient import TestClient

from main import app
from interview.agent import AgentEvaluation
from interview.session_manager import session_store

client = TestClient(app)


class FakeAgent:
    def analyze_context(self, request, source_text):
        from interview.schemas import InterviewAnalysis
        return InterviewAnalysis(topic_areas=request.topics)

    def first_question(self, request, context, analysis=None):
        from interview.schemas import Difficulty, InterviewQuestion
        topic = request.topics[0] if request.topics else "General"
        return InterviewQuestion(question_text="Explain this topic", topic=topic, difficulty=Difficulty.INTERMEDIATE)

    def evaluate(self, request, context, question, answer):
        return AgentEvaluation(
            score=8.0,
            correctness="Correct",
            strengths=["Clear explanation"],
            missing_points=[],
            feedback="Strong answer",
            suggested_improvement="Add one practical example",
        )

    def next_question(self, request, context, history, previous_evaluation=None, follow_up=False):
        from interview.schemas import Difficulty, InterviewQuestion
        return InterviewQuestion(question_text="What tradeoff would you consider?", topic="General", difficulty=Difficulty.INTERMEDIATE)


def setup_module():
    import interview.service as service_module
    service_module.interview_service.agent = FakeAgent()
    session_store._sessions.clear()


def test_topic_interview_lifecycle():
    response = client.post("/api/interview/start", data={
        "interview_type": "topic",
        "topics": "Python, SQL",
        "difficulty": "intermediate",
        "number_of_questions": 2,
        "interview_mode": "practice",
    })
    assert response.status_code == 201
    session = response.json()
    session_id = session["session_id"]
    assert session["source_analysis"]["topic_areas"] == ["Python", "SQL"]

    answer = client.post(f"/api/interview/{session_id}/answer", json={"answer": "Python uses clear abstractions and strong libraries."})
    assert answer.status_code == 200
    feedback_turn = next(
        turn for turn in answer.json()["conversation_history"]
        if turn["evaluation"] is not None
    )
    assert "Strong answer" in feedback_turn["content"]
    assert "To strengthen your response: Add one practical example" in feedback_turn["content"]
    assert "Score:" not in feedback_turn["content"]
    assert "Correct answer:" not in feedback_turn["content"]

    answer = client.post(f"/api/interview/{session_id}/answer", json={"answer": "I would consider consistency and performance."})
    assert answer.status_code == 200
    assert answer.json()["session_status"] == "completed"

    report = client.get(f"/api/interview/{session_id}/report")
    assert report.status_code == 200
    assert report.json()["answered_questions"] == 2


def test_invalid_session():
    response = client.get("/api/interview/not-a-real-session")
    assert response.status_code == 404


def test_empty_answer():
    response = client.post("/api/interview/start", data={
        "interview_type": "topic", "topics": "Java", "number_of_questions": 1,
    })
    session_id = response.json()["session_id"]
    answer = client.post(f"/api/interview/{session_id}/answer", json={"answer": "   "})
    assert answer.status_code == 422
