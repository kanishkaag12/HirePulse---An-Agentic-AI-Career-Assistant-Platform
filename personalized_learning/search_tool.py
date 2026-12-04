
import os
from dotenv import load_dotenv
from tavily import TavilyClient

load_dotenv()

api_key = os.getenv("TAVILY_API_KEY")

if not api_key:
    raise ValueError("TAVILY_API_KEY is missing from .env")

tavily_client = TavilyClient(api_key=api_key)


def search_learning_resources(skill: str) -> dict:
    """
    Search the web for learning resources related to a skill.
    """

    response = tavily_client.search(
        query=(
            f"{skill} official documentation, "
            "beginner tutorials, free courses and practical examples"
        ),
        search_depth="advanced",
        max_results=10,
        topic="general"
    )

    resources = []

    for result in response.get("results", []):
        resources.append({
            "title": result.get("title", ""),
            "url": result.get("url", ""),
            "content": result.get("content", "")[:500],
            "score": result.get("score", 0.0)
        })

    return {
        "skill": skill,
        "total_results": len(resources),
        "resources": resources
    }
