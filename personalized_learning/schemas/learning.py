from pydantic import BaseModel, Field
from typing import List


class LearningInput(BaseModel):
    missing_skills: List[str] = Field(
        description="List of skills the candidate needs to learn"
    )

class LearningNote(BaseModel):
    skill: str
    topic: str
    explanation: str
    key_points: List[str]
    examples: List[str]

class LearningResource(BaseModel):
    skill: str
    title: str
    resource_type: str
    url: str
    description: str

class QuizQuestion(BaseModel):
    skill: str
    question: str
    options: List[str]
    correct_answer: str
    explanation: str

class LearningOutput(BaseModel):
    notes: List[LearningNote]
    resources: List[LearningResource]
    quizzes: List[QuizQuestion]