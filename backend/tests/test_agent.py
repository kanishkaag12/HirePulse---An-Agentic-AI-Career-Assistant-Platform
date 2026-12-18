from interview.agent import InterviewAgent
from interview.schemas import Difficulty, InterviewAnalysis, InterviewRequest, InterviewType, InterviewMode


def test_resume_request_supports_resume_text():
    request = InterviewRequest(
        interview_type=InterviewType.RESUME,
        resume_text="Built a React application",
        difficulty=Difficulty.BEGINNER,
        number_of_questions=3,
        interview_mode=InterviewMode.PRACTICE,
    )
    assert request.resume_text == "Built a React application"


def test_combined_request_accepts_all_context():
    request = InterviewRequest(
        interview_type=InterviewType.COMBINED,
        resume_text="Java and Spring Boot",
        job_description="Java backend role",
        topics=["System Design"],
    )
    assert request.topics == ["System Design"]


def test_fallback_analysis_extracts_resume_and_job_evidence():
    request = InterviewRequest(
        interview_type=InterviewType.COMBINED,
        resume_text="Projects\nBuilt a React dashboard with a Python FastAPI service.\nEducation\nBSc Computer Science",
        job_description="Backend Engineer\nRequired: Python, SQL, Docker",
        topics=["API Design"],
    )
    agent = InterviewAgent()
    agent._agent = None

    analysis = agent.analyze_context(request, "source text")
    question = agent.first_question(request, "source text", analysis)

    assert "Python" in analysis.candidate_skills
    assert "SQL" in analysis.required_skills
    assert any("React dashboard" in project for project in analysis.resume_projects)
    assert "not found in resume" in " ".join(analysis.skill_gaps)
    assert "React dashboard" in question.question_text
