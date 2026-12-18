import logging
import re
from typing import Optional

from pydantic import BaseModel, Field

from .config import INTERVIEW_MODEL, OPENAI_API_KEY, OPENROUTER_API_KEY
from .prompts import INTERVIEWER_SYSTEM_PROMPT
from .schemas import AnswerEvaluation, Difficulty, InterviewAnalysis, InterviewQuestion, InterviewRequest


logger = logging.getLogger("hirepulse.interview.agent")


class AgentQuestion(BaseModel):
    question_text: str
    topic: str
    difficulty: Difficulty
    question_type: str = "technical"


class AgentEvaluation(BaseModel):
    score: float = Field(ge=0, le=10)
    correctness: str
    strengths: list[str] = Field(default_factory=list)
    missing_points: list[str] = Field(default_factory=list)
    feedback: str
    suggested_improvement: str
    correct_answer: str = ""


class InterviewAgent:
    def __init__(self) -> None:
        self._agent = None
        try:
            from pydantic_ai import Agent

            model = INTERVIEW_MODEL
            model_settings = None
            if OPENROUTER_API_KEY:
                try:
                    from pydantic_ai.models.openai import OpenAIChatModel
                    from pydantic_ai.providers.openrouter import OpenRouterProvider
                    model = OpenAIChatModel("openai/gpt-4o-mini", provider=OpenRouterProvider(api_key=OPENROUTER_API_KEY))
                except Exception:
                    pass
            elif not OPENAI_API_KEY:
                return

            self._agent = Agent(model=model, system_prompt=INTERVIEWER_SYSTEM_PROMPT)
        except Exception as exc:
            logger.exception("Could not initialize PydanticAI interview agent: %s", exc)
            self._agent = None

    def analyze_context(self, request: InterviewRequest, source_text: str) -> InterviewAnalysis:
        prompt = f"""
Analyze the supplied interview material before the interview starts.
Return a structured profile with role, seniority, skills, projects, experience, education,
job requirements and responsibilities, topic areas, potential strengths, requirements not
found in the resume, and the most relevant interview focus areas.

Evidence rules:
- Only report resume experience, projects, tools, and education that are explicitly present.
- Do not infer a candidate's skill level from a keyword alone.
- For a JD/resume comparison, label requirements absent from the resume as 'not found in resume',
  not as skills the candidate definitely lacks.
- Keep project details and responsibilities grounded in the source.
- For topic interviews, derive useful subtopics from the user's requested topic.

SOURCE MATERIAL:\n{source_text}
"""
        result = self._run(prompt, InterviewAnalysis)
        if result:
            return result
        return self._fallback_analysis(request)

    def _fallback_analysis(self, request: InterviewRequest) -> InterviewAnalysis:
        resume = request.resume_text or ""
        job_description = request.job_description or ""
        known_skills = [
            "Python", "Java", "JavaScript", "TypeScript", "React", "FastAPI", "Django", "Flask",
            "SQL", "PostgreSQL", "MySQL", "MongoDB", "AWS", "Azure", "Docker", "Kubernetes",
            "Spring Boot", "Node.js", "HTML", "CSS", "Machine Learning", "Pandas", "NumPy", "Git",
            "Linux", "Data Structures", "System Design", "REST APIs",
        ]
        resume_lower = resume.lower()
        jd_lower = job_description.lower()
        candidate_skills = [skill for skill in known_skills if skill.lower() in resume_lower]
        required_skills = [skill for skill in known_skills if skill.lower() in jd_lower]
        project_lines = [
            line.strip()[:260]
            for line in resume.splitlines()
            if line.strip()
            and line.strip().lower().rstrip(":") not in {"project", "projects"}
            and re.search(r"project|built|developed|implemented|created", line, re.IGNORECASE)
        ][:8]
        education_lines = [
            line.strip()[:220]
            for line in resume.splitlines()
            if line.strip() and re.search(r"education|university|college|degree|bachelor|master", line, re.IGNORECASE)
        ][:5]
        role_title = next((line.strip()[:120] for line in job_description.splitlines() if line.strip()), "")
        topic_areas = list(request.topics)
        for skill in candidate_skills + required_skills:
            if skill not in topic_areas:
                topic_areas.append(skill)
        focus_areas = list(dict.fromkeys(topic_areas + project_lines[:3] + required_skills))[:10]
        missing_from_resume = [skill for skill in required_skills if skill.lower() not in resume_lower]

        return InterviewAnalysis(
            role_title=role_title,
            candidate_skills=candidate_skills,
            experience_summary=resume[:500].strip(),
            education=education_lines,
            resume_projects=project_lines,
            required_skills=required_skills,
            job_responsibilities=[
                line.strip()[:220]
                for line in job_description.splitlines()
                if line.strip() and re.search(r"responsibilit|you will|duties|build|design|maintain", line, re.IGNORECASE)
            ][:8],
            topic_areas=topic_areas[:15],
            skill_gaps=[f"{skill} (not found in resume)" for skill in missing_from_resume],
            focus_areas=focus_areas,
            evidence_notes=["Local extraction only; configure an LLM provider for semantic source analysis."],
        )

    def first_question(
        self,
        request: InterviewRequest,
        context: str,
        analysis: Optional[InterviewAnalysis] = None,
    ) -> InterviewQuestion:
        prompt = f"Generate the first interview question. Prioritize a specific evidence-backed resume project, an explicit JD requirement, or the user's selected topic. Ask one question only.\n\nCONTEXT:\n{context}"
        result = self._run(prompt, AgentQuestion)
        if result:
            return InterviewQuestion(**result.model_dump())
        topic = request.topics[0] if request.topics else {
            "resume": "Resume and projects",
            "job_description": "Role requirements",
            "topic": "Selected topic",
            "combined": "Combined role profile",
        }[request.interview_type.value]
        if analysis:
            topic = next(iter(analysis.topic_areas or analysis.candidate_skills or analysis.required_skills), topic)
            if analysis.resume_projects and request.interview_type.value in {"resume", "combined"}:
                project = analysis.resume_projects[0][:110]
                return InterviewQuestion(
                    question_text=f"Your resume mentions: '{project}'. What was your specific contribution, and how did you decide on the approach?",
                    topic=topic,
                    difficulty=request.difficulty,
                    question_type="project",
                )
            if analysis.required_skills and request.interview_type.value in {"job_description", "combined"}:
                skill = analysis.required_skills[0]
                return InterviewQuestion(
                    question_text=f"This role explicitly asks for {skill}. Can you explain how you would apply it to a realistic engineering task?",
                    topic=skill,
                    difficulty=request.difficulty,
                    question_type="technical",
                )
        first_questions = {
            "python": "Explain Python memory management and when you would use generators.",
            "sql": "Explain how you would design indexes for a high-read SQL query.",
            "java": "Explain the difference between an interface and an abstract class in Java.",
            "react": "Explain how React state and component rendering work together.",
            "system design": "How would you break down a large system into reliable services?",
        }
        question_text = first_questions.get(topic.lower())
        if not question_text:
            question_text = f"Please introduce your relevant experience and explain one practical problem you solved using {topic}."
        return InterviewQuestion(
            question_text=question_text,
            topic=topic,
            difficulty=request.difficulty,
            question_type="mixed",
        )

    def next_question(self, request: InterviewRequest, context: str, history: str,
                     previous_evaluation: Optional[AnswerEvaluation] = None,
                     follow_up: bool = False) -> InterviewQuestion:
        performance = ""
        if previous_evaluation:
            performance = f"Previous score: {previous_evaluation.score}/10. Missing concepts: {', '.join(previous_evaluation.missing_points) or 'none'}."
        instruction = "Generate a relevant follow-up question on the same topic." if follow_up else "Generate the next distinct question, preferably on a new relevant topic."
        prompt = f"{instruction}\n{performance}\n\nCONTEXT:\n{context}\n\nHISTORY:\n{history[-12000:]}"
        result = self._run(prompt, AgentQuestion)
        if result:
            proposed = InterviewQuestion(**result.model_dump())
            prior_text = "\n".join(re.findall(r"(?:interviewer): ([^\n]+)", history, re.IGNORECASE)).lower()
            if proposed.question_text.strip().lower() not in prior_text:
                return proposed
        topic = request.topics[0] if request.topics else "Interview domain"
        asked = [text.strip().lower() for text in re.findall(r"(?:interviewer): ([^\n]+)", history, re.IGNORECASE)]
        candidate_answer = ""
        candidate_matches = re.findall(r"candidate: ([^\n]+)", history, re.IGNORECASE)
        if candidate_matches:
            candidate_answer = candidate_matches[-1]

        if follow_up:
            templates = [
                f"Can you expand on your answer about {topic} and explain a concrete example that demonstrates it?",
                f"Which limitation or edge case would you consider in the {topic} approach you just described?",
                f"How would you verify or test the {topic} solution you proposed?",
            ]
            question_text = next((template for template in templates if template.lower() not in asked), templates[-1])
            question_type = "technical"
        else:
            templates = [
                f"In a real {topic} project, what tradeoff would you evaluate before choosing an approach?",
                f"Describe a challenge you encountered in {topic} and how you would solve it differently today.",
                f"How would you explain {topic} to a teammate who is new to the concept?",
            ]
            question_text = next((template for template in templates if template.lower() not in asked), templates[-1])
            question_type = "mixed"

        return InterviewQuestion(
            question_text=question_text,
            topic=topic,
            difficulty=request.difficulty,
            question_type=question_type,
        )

    def evaluate(self, request: InterviewRequest, context: str, question: InterviewQuestion, answer: str) -> AgentEvaluation:
        prompt = f"Evaluate this answer using a 0-10 rubric: technical accuracy, conceptual understanding, completeness, and clarity.\n\nCONTEXT:\n{context}\n\nQUESTION: {question.question_text}\nCANDIDATE ANSWER: {answer}\n\nDo not repeat the question. Include correct_answer: an accurate, concise explanation of the correct answer suitable for a learner. Identify only concepts genuinely missing from the candidate's response."
        result = self._run(prompt, AgentEvaluation)
        if result:
            return result
        words = re.findall(r"\b\w+[\w.+-]*\b", answer)
        unique_words = set(word.lower() for word in words)
        expected_terms = re.findall(r"\b[a-zA-Z][a-zA-Z0-9+#.-]{2,}\b", question.question_text)
        matched_terms = [term for term in expected_terms if term.lower() in unique_words]

        technical_terms = [word for word in unique_words if len(word) >= 5]
        if len(words) >= 45 and matched_terms:
            score = 8.5
        elif len(words) >= 35:
            score = 7.5
        elif len(words) >= 25:
            score = 7.0
        elif len(words) >= 12:
            score = 6.0 if technical_terms else 5.5
        elif len(words) >= 6:
            score = 4.5
        else:
            score = 3.0

        strengths = ["The answer directly addresses the question"] if len(words) >= 12 else ["The response identifies a starting point"]
        missing = []
        if len(words) < 25:
            missing.append("More detail, reasoning, and a concrete example")
        if not matched_terms:
            missing.append("Key concepts and terminology from the question")

        correct_answer = self.correct_answer(question, answer)
        return AgentEvaluation(
            score=score,
            correctness="Relevant and technically meaningful" if score >= 6 else "Incomplete or technically unclear",
            strengths=strengths,
            missing_points=missing or ["Consider discussing tradeoffs and limitations"],
            feedback=f"Your answer mentioned {', '.join(sorted(unique_words)[:8]) or 'no relevant technical terms'}. It needs to connect concepts to reasoning and an example.",
            suggested_improvement="Directly define the concept, explain how it works, give one concrete example, and mention a tradeoff or limitation.",
            correct_answer=correct_answer,
        )

    def correct_answer(self, question: InterviewQuestion, answer: str) -> str:
        text = (question.question_text + " " + question.topic).lower()
        if "interface" in text and "abstract class" in text:
            return ("An interface defines an implementation contract and Java 8+ interfaces can also provide default/static methods. "
                    "A class can implement multiple interfaces. An abstract class represents a partially implemented base type, "
                    "can contain state and constructors, and is inherited with single-class inheritance. Use interfaces for capabilities "
                    "and abstract classes for shared implementation/state.")
        if "memory management" in text and "generators" in text:
            return ("Python uses reference counting plus a cyclic garbage collector. Garbage collection reclaims objects that are no longer reachable. "
                    "Generators are lazy iterator functions; yield produces values one at a time and preserves state, reducing memory use for large sequences.")
        if "index" in text and "sql" in text:
            return ("Choose indexes based on real query patterns and WHERE/JOIN/ORDER BY columns. A suitable composite index follows selectivity and column order, "
                    "while too many indexes add write and storage costs. Use an execution plan to verify the selected index and avoid indexing every column.")
        if "react state" in text or "component rendering" in text:
            return ("React state stores data that changes over time. Updating state schedules a render, and React compares the new virtual representation with the previous one. "
                    "useState initializes/manages local state; useEffect runs after specified changes and is used for side effects.")
        if "large system" in text or "services" in text:
            return ("Start by identifying domains and user-facing workflows, then split services around clear ownership and data boundaries. "
                    "Use explicit APIs or events, define failure and retry behavior, and add observability, idempotency, and monitoring.")
        return (f"A strong answer should explain the core concept of {question.topic}, describe how it works, and support it with a concrete example. "
                "Include one limitation or tradeoff rather than only listing definitions.")

    def _run(self, prompt: str, output_type):
        if self._agent is None:
            return None
        try:
            response = self._agent.run_sync(prompt, output_type=output_type)
            return response.output
        except Exception as exc:
            logger.warning("PydanticAI call failed; using a contextual fallback: %s", exc)
            return None
