import json
import logging
from typing import List

from app.core.config import get_settings
from app.models.models import Task
from app.schemas.schemas import (
    AIBreakdownResponse,
    AISubtaskSuggestion,
    AISummarizeResponse,
)

logger = logging.getLogger(__name__)
settings = get_settings()


def _demo_breakdown(goal: str, context: str) -> AIBreakdownResponse:
    lower = goal.lower()
    if "interview" in lower:
        subtasks = [
            AISubtaskSuggestion(
                title="Revise Python and backend fundamentals",
                description="Review core data structures, OOP, async I/O, and clean API design patterns.",
                priority="High",
            ),
            AISubtaskSuggestion(
                title="Practice REST API development with FastAPI",
                description="Build and test CRUD endpoints, request validation, and error handling.",
                priority="High",
            ),
            AISubtaskSuggestion(
                title="Review PostgreSQL queries and indexing",
                description="Practice JOINs, aggregations, foreign keys, and query optimization.",
                priority="Medium",
            ),
            AISubtaskSuggestion(
                title="Understand React components and state flow",
                description="Review hooks, routing, context state management, and API integration.",
                priority="Medium",
            ),
            AISubtaskSuggestion(
                title="Prepare project architecture explanation",
                description="Summarize TaskFlow AI request-response flow, auth, and database design.",
                priority="High",
            ),
            AISubtaskSuggestion(
                title="Practice behavioral and technical interview questions",
                description="Run a timed mock session covering system trade-offs and debugging stories.",
                priority="Low",
            ),
        ]
    else:
        subtasks = [
            AISubtaskSuggestion(
                title=f"Define scope and milestones for: {goal[:60]}",
                description="Clarify deliverables, acceptance criteria, and key dependencies.",
                priority="High",
            ),
            AISubtaskSuggestion(
                title="Gather required resources and setup environment",
                description="Collect references, credentials, or tools needed before execution.",
                priority="Medium",
            ),
            AISubtaskSuggestion(
                title="Execute core implementation or primary deliverable",
                description=f"Complete the main body of work for '{goal[:60]}'.",
                priority="High",
            ),
            AISubtaskSuggestion(
                title="Review, test, and refine final output",
                description="Verify quality against goals, fix edge cases, and finalize.",
                priority="Medium",
            ),
        ]

    plan = (
        f"Demo Mode Plan for '{goal}': Start with the High-priority foundational steps first, "
        "tackle Medium-priority execution tasks in focused 45-minute blocks, and finish with "
        "Low-priority review and polish."
    )
    if context:
        plan += f" Context noted: {context[:140]}."

    return AIBreakdownResponse(
        goal=goal,
        mode="demo",
        completion_plan=plan,
        subtasks=subtasks,
    )


def generate_task_breakdown(goal: str, context: str = "") -> AIBreakdownResponse:
    if not settings.has_openai:
        return _demo_breakdown(goal, context)

    try:
        from openai import OpenAI

        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        prompt = (
            "You are TaskFlow AI, an expert productivity and engineering planner. "
            "Break down the user's goal into 4 to 6 concrete, actionable subtasks. "
            "Return ONLY valid JSON with keys: "
            "'completion_plan' (string) and 'subtasks' (array of objects with 'title', 'description', 'priority' where priority is 'Low', 'Medium', or 'High').\n"
            f"Goal: {goal}\n"
            f"Additional context: {context or 'None'}"
        )
        response = client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=[
                {"role": "system", "content": "Respond strictly in JSON."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.3,
            response_format={"type": "json_object"},
        )
        raw = response.choices[0].message.content or "{}"
        data = json.loads(raw)
        subtasks = [
            AISubtaskSuggestion(
                title=str(item.get("title", "Untitled subtask"))[:255],
                description=str(item.get("description", ""))[:1000],
                priority=item.get("priority") if item.get("priority") in ("Low", "Medium", "High") else "Medium",
            )
            for item in data.get("subtasks", [])[:8]
        ]
        if not subtasks:
            return _demo_breakdown(goal, context)
        return AIBreakdownResponse(
            goal=goal,
            mode="openai",
            completion_plan=str(data.get("completion_plan", "Follow the prioritized subtasks below.")),
            subtasks=subtasks,
        )
    except Exception as exc:
        logger.warning("OpenAI breakdown failed, falling back to demo mode: %s", exc)
        return _demo_breakdown(goal, context)


def _demo_summarize(tasks: List[Task]) -> AISummarizeResponse:
    if not tasks:
        return AISummarizeResponse(
            mode="demo",
            total_analyzed=0,
            summary="You have no matching tasks to summarize right now. Create a task or use AI Breakdown to get started.",
            priority_recommendations=["Add your top 3 priorities for the week."],
        )

    high = [t for t in tasks if t.priority == "High"]
    med = [t for t in tasks if t.priority == "Medium"]
    low = [t for t in tasks if t.priority == "Low"]

    summary = (
        f"Demo Mode Summary: You have {len(tasks)} task(s) in queue — "
        f"{len(high)} High priority, {len(med)} Medium priority, and {len(low)} Low priority. "
        "Focus on completing High-priority items with upcoming deadlines first."
    )
    recs: List[str] = []
    for t in high[:3]:
        recs.append(f"[High] Tackle '{t.title}' first" + (f" (due {t.due_date})" if t.due_date else "") + ".")
    for t in med[:2]:
        recs.append(f"[Medium] Schedule '{t.title}' after high-priority work.")
    if not recs:
        recs.append(f"Start with '{tasks[0].title}' to build momentum.")

    return AISummarizeResponse(
        mode="demo",
        total_analyzed=len(tasks),
        summary=summary,
        priority_recommendations=recs,
    )


def summarize_tasks(tasks: List[Task]) -> AISummarizeResponse:
    if not settings.has_openai or not tasks:
        return _demo_summarize(tasks)

    try:
        from openai import OpenAI

        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        task_lines = [
            f"- {t.title} | Priority: {t.priority} | Status: {t.status} | Due: {t.due_date or 'None'}"
            for t in tasks[:30]
        ]
        prompt = (
            "Summarize these tasks concisely and provide 3-5 priority recommendations. "
            "Return ONLY valid JSON with keys: 'summary' (string) and 'priority_recommendations' (array of strings).\n"
            + "\n".join(task_lines)
        )
        response = client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=[
                {"role": "system", "content": "Respond strictly in JSON."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.3,
            response_format={"type": "json_object"},
        )
        data = json.loads(response.choices[0].message.content or "{}")
        recs = [str(r) for r in data.get("priority_recommendations", [])][:6]
        return AISummarizeResponse(
            mode="openai",
            total_analyzed=len(tasks),
            summary=str(data.get("summary", "Summary generated.")),
            priority_recommendations=recs or ["Focus on High-priority tasks first."],
        )
    except Exception as exc:
        logger.warning("OpenAI summarize failed, falling back to demo mode: %s", exc)
        return _demo_summarize(tasks)
