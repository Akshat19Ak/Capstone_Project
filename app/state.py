"""
CareerForge AI — State Schema

Defines the CareerForgeState TypedDict that flows through every node in the
LangGraph pipeline. Every field written by any node MUST exist here.

Design Rationale:
- Core fields (question, messages, route, answer) drive the graph flow
- Retrieval fields (retrieved, sources) separate context from source tracking
- Tool fields (tool_name, tool_input, tool_result) enable structured tool interaction
- Evaluation fields (faithfulness, eval_retries) enable the self-reflection loop
- Profile fields are extracted incrementally from conversation and persist across turns
"""

from typing import TypedDict, List, Optional


class CareerForgeState(TypedDict):
    """
    Complete state schema for the CareerForge AI agent graph.
    
    This TypedDict is the single source of truth for all data flowing through
    the LangGraph pipeline. Nodes read from and write to specific fields.
    """

    # -----------------------------------------------------------------------
    # Core Conversation Fields
    # -----------------------------------------------------------------------
    question: str
    """Current user query being processed."""

    messages: List[dict]
    """Full conversation history as a list of {role, content} dicts.
    Roles: 'user', 'assistant', 'system'."""

    route: str
    """Router decision for the current query: 'retrieve' | 'tool' | 'skip'."""

    # -----------------------------------------------------------------------
    # Retrieval Fields
    # -----------------------------------------------------------------------
    retrieved: List[str]
    """Retrieved knowledge base text chunks for the current query."""

    sources: List[str]
    """Topic names of the retrieved knowledge base documents."""

    # -----------------------------------------------------------------------
    # Tool Fields
    # -----------------------------------------------------------------------
    tool_name: str
    """Name of the tool to invoke (e.g., 'ats_score_checker')."""

    tool_input: str
    """Extracted input string for the tool."""

    tool_result: str
    """Output string from the tool execution."""

    # -----------------------------------------------------------------------
    # Response Fields
    # -----------------------------------------------------------------------
    answer: str
    """Generated assistant response for the current turn."""

    faithfulness: float
    """Faithfulness score from self-evaluation (0.0–1.0)."""

    eval_retries: int
    """Number of evaluation retries attempted for the current answer."""

    # -----------------------------------------------------------------------
    # Student Profile Fields (extracted incrementally from conversation)
    # -----------------------------------------------------------------------
    student_name: Optional[str]
    """Student's name, extracted from conversation."""

    year_of_study: Optional[str]
    """Year of study, e.g., '3rd year', '4th year', 'fresher'."""

    target_role: Optional[str]
    """Target job role, e.g., 'SDE', 'Data Scientist', 'ML Engineer'."""

    target_domain: Optional[str]
    """Target domain, e.g., 'Web Development', 'ML/AI', 'Data Science'."""

    current_skill_level: Optional[str]
    """Self-assessed skill level: 'beginner', 'intermediate', 'advanced'."""

    resume_summary: Optional[str]
    """Brief summary of the student's current resume status."""

    resume_score: Optional[float]
    """ATS score if computed by the tool, 0.0–100.0."""

    job_description: Optional[str]
    """Target job description if provided by the student."""

    action_plan: Optional[str]
    """Generated action plan from a previous turn."""

    career_goal: Optional[str]
    """Student's stated career goal."""

    linkedin_profile_notes: Optional[str]
    """Notes about the student's LinkedIn/portfolio/GitHub status."""


def get_initial_state(question: str = "", messages: List[dict] = None) -> dict:
    """
    Create a clean initial state dictionary with sensible defaults.
    
    Args:
        question: The user's first query.
        messages: Optional existing message history.
    
    Returns:
        A dict matching CareerForgeState with all fields initialized.
    """
    return {
        # Core
        "question": question,
        "messages": messages if messages is not None else [],
        "route": "",
        # Retrieval
        "retrieved": [],
        "sources": [],
        # Tool
        "tool_name": "",
        "tool_input": "",
        "tool_result": "",
        # Response
        "answer": "",
        "faithfulness": 0.0,
        "eval_retries": 0,
        # Profile
        "student_name": None,
        "year_of_study": None,
        "target_role": None,
        "target_domain": None,
        "current_skill_level": None,
        "resume_summary": None,
        "resume_score": None,
        "job_description": None,
        "action_plan": None,
        "career_goal": None,
        "linkedin_profile_notes": None,
    }
