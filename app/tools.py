"""
CareerForge AI — Tool Functions

Safe utility tools that the agent can invoke for structured tasks like
ATS scoring, keyword analysis, deadline calculation, and resume checks.

Safety Rule: Every tool function is wrapped in try/except. On any exception,
a safe error string is returned — tools must NEVER raise exceptions.
"""

import re
from datetime import datetime, date
from typing import List

from app.config import (
    ATS_MIN_WORD_COUNT,
    ATS_MAX_WORD_COUNT,
    ATS_REQUIRED_SECTIONS,
    ATS_BONUS_SECTIONS,
    ATS_POWER_KEYWORDS,
)


# ---------------------------------------------------------------------------
# Tool 1: ATS Score Checker
# ---------------------------------------------------------------------------
def ats_score_checker(resume_text: str) -> str:
    """
    Compute a heuristic ATS-friendliness score for resume text.
    
    Scoring Criteria (total 100 points):
    - Required sections present: 40 points (10 each)
    - Bonus sections present: 12 points (3 each)
    - Word count in optimal range: 15 points
    - Power action verbs used: 15 points
    - No special characters / clean formatting: 10 points
    - Contact info indicators: 8 points
    
    Args:
        resume_text: Plain text content of the resume.
    
    Returns:
        A formatted string with the score breakdown and suggestions.
    """
    try:
        if not resume_text or not resume_text.strip():
            return "Tool error: Empty resume text provided. Please paste your resume content."

        text_lower = resume_text.lower()
        words = resume_text.split()
        word_count = len(words)
        score = 0
        feedback = []
        found_sections = []
        missing_sections = []

        # --- Required Sections (40 points) ---
        for section in ATS_REQUIRED_SECTIONS:
            if section in text_lower:
                score += 10
                found_sections.append(section.title())
            else:
                missing_sections.append(section.title())

        if missing_sections:
            feedback.append(f"Missing required sections: {', '.join(missing_sections)}. Add these for better ATS parsing.")
        if found_sections:
            feedback.append(f"Found required sections: {', '.join(found_sections)}.")

        # --- Bonus Sections (12 points) ---
        bonus_found = []
        for section in ATS_BONUS_SECTIONS:
            if section in text_lower:
                score += 3
                bonus_found.append(section.title())

        if bonus_found:
            feedback.append(f"Bonus sections found: {', '.join(bonus_found)}.")

        # --- Word Count (15 points) ---
        if ATS_MIN_WORD_COUNT <= word_count <= ATS_MAX_WORD_COUNT:
            score += 15
            feedback.append(f"Word count ({word_count}) is in the optimal range ({ATS_MIN_WORD_COUNT}-{ATS_MAX_WORD_COUNT}).")
        elif word_count < ATS_MIN_WORD_COUNT:
            score += 5
            feedback.append(f"Word count ({word_count}) is too low. Aim for at least {ATS_MIN_WORD_COUNT} words. Your resume may appear thin.")
        else:
            score += 8
            feedback.append(f"Word count ({word_count}) exceeds {ATS_MAX_WORD_COUNT}. Consider trimming to one page for a fresher resume.")

        # --- Power Keywords (15 points) ---
        power_found = [kw for kw in ATS_POWER_KEYWORDS if kw in text_lower]
        power_ratio = len(power_found) / len(ATS_POWER_KEYWORDS)
        power_score = min(15, int(power_ratio * 15))
        score += power_score

        if power_found:
            feedback.append(f"Action verbs found ({len(power_found)}): {', '.join(power_found[:6])}.")
        if power_ratio < 0.3:
            feedback.append("Use more action verbs like 'developed', 'implemented', 'designed', 'optimized' to strengthen descriptions.")

        # --- Clean Formatting (10 points) ---
        special_chars = re.findall(r'[^\w\s.,;:!?\-\(\)/@#&+\'\"\\/%]', resume_text)
        if len(special_chars) == 0:
            score += 10
            feedback.append("Formatting is clean — no problematic special characters detected.")
        elif len(special_chars) <= 5:
            score += 6
            feedback.append(f"Minor formatting issues: {len(special_chars)} special characters found. ATS may misparse these.")
        else:
            score += 2
            feedback.append(f"Formatting concern: {len(special_chars)} special characters detected. Remove icons, emojis, and non-standard symbols.")

        # --- Contact Info (8 points) ---
        has_email = bool(re.search(r'[\w.-]+@[\w.-]+\.\w+', resume_text))
        has_phone = bool(re.search(r'[\+]?[\d\s\-\(\)]{10,}', resume_text))
        has_linkedin = 'linkedin' in text_lower
        has_github = 'github' in text_lower

        contact_count = sum([has_email, has_phone, has_linkedin, has_github])
        score += min(8, contact_count * 2)

        contact_missing = []
        if not has_email:
            contact_missing.append("email")
        if not has_phone:
            contact_missing.append("phone")
        if not has_linkedin:
            contact_missing.append("LinkedIn URL")
        if not has_github:
            contact_missing.append("GitHub URL")

        if contact_missing:
            feedback.append(f"Consider adding: {', '.join(contact_missing)} to your contact section.")

        # --- Final Score ---
        score = min(100, max(0, score))

        # Grade
        if score >= 85:
            grade = "Excellent"
        elif score >= 70:
            grade = "Good"
        elif score >= 55:
            grade = "Needs Improvement"
        else:
            grade = "Poor — Significant Changes Needed"

        result = f"ATS Score: {score}/100 ({grade})\n\n"
        result += "Detailed Feedback:\n"
        for i, fb in enumerate(feedback, 1):
            result += f"  {i}. {fb}\n"

        return result

    except Exception as e:
        return f"Tool error: Could not analyze resume. {str(e)}. Please try again with plain text."


# ---------------------------------------------------------------------------
# Tool 2: Keyword Overlap Checker
# ---------------------------------------------------------------------------
def keyword_overlap_checker(resume_text: str, job_description: str) -> str:
    """
    Compare keywords between resume and job description to find matches and gaps.
    
    Args:
        resume_text: Plain text of the resume.
        job_description: Plain text of the target job description.
    
    Returns:
        Formatted string with match percentage, matching keywords, and missing keywords.
    """
    try:
        if not resume_text or not resume_text.strip():
            return "Tool error: Empty resume text. Please provide your resume content."
        if not job_description or not job_description.strip():
            return "Tool error: Empty job description. Please provide the job description to compare against."

        # Extract meaningful keywords (3+ chars, skip common words)
        stop_words = {
            "the", "and", "for", "are", "but", "not", "you", "all", "can", "had",
            "her", "was", "one", "our", "out", "has", "have", "been", "will", "with",
            "this", "that", "from", "they", "were", "would", "there", "their", "what",
            "about", "which", "when", "make", "like", "time", "just", "know", "take",
            "people", "into", "year", "your", "good", "some", "could", "them", "than",
            "other", "look", "only", "come", "over", "such", "also", "should", "must",
            "work", "working", "ability", "strong", "experience", "required", "preferred",
            "including", "using", "role", "team", "company", "opportunities", "looking",
        }

        def extract_keywords(text: str) -> set:
            words = re.findall(r'[a-zA-Z+#]{3,}', text.lower())
            return {w for w in words if w not in stop_words}

        resume_keywords = extract_keywords(resume_text)
        jd_keywords = extract_keywords(job_description)

        if not jd_keywords:
            return "Tool error: Could not extract meaningful keywords from the job description."

        matching = resume_keywords & jd_keywords
        missing = jd_keywords - resume_keywords
        match_pct = (len(matching) / len(jd_keywords)) * 100

        # Prioritize missing keywords (show tech/skill terms first)
        tech_indicators = {'python', 'java', 'react', 'node', 'sql', 'aws', 'docker',
                           'kubernetes', 'git', 'api', 'rest', 'html', 'css', 'javascript',
                           'typescript', 'mongodb', 'postgresql', 'flask', 'django', 'spring',
                           'tensorflow', 'pytorch', 'pandas', 'numpy', 'scikit', 'agile',
                           'scrum', 'devops', 'cicd', 'linux', 'azure', 'gcp', 'ml', 'ai',
                           'nlp', 'llm', 'langchain', 'redis', 'kafka', 'graphql', 'c++'}

        missing_tech = sorted(missing & tech_indicators)
        missing_other = sorted(missing - tech_indicators)[:15]

        result = f"Keyword Match Score: {match_pct:.1f}%\n\n"
        result += f"Matching Keywords ({len(matching)}): {', '.join(sorted(list(matching))[:20])}\n\n"

        if missing_tech:
            result += f"Missing Technical Keywords ({len(missing_tech)}): {', '.join(missing_tech)}\n"
            result += "  → Consider adding these to your Skills or Projects sections if you have experience with them.\n\n"

        if missing_other:
            result += f"Other Missing Keywords ({len(missing_other)}): {', '.join(missing_other)}\n"
            result += "  → Review if any of these terms should appear in your resume.\n\n"

        # Recommendation
        if match_pct >= 70:
            result += "Assessment: Strong keyword alignment. Your resume is well-tailored for this role."
        elif match_pct >= 40:
            result += "Assessment: Moderate alignment. Add missing technical keywords where truthful to improve ATS ranking."
        else:
            result += "Assessment: Low alignment. Significant gaps between your resume and job requirements. Consider upskilling or tailoring your resume more specifically."

        return result

    except Exception as e:
        return f"Tool error: Could not compare keywords. {str(e)}. Please try again."


# ---------------------------------------------------------------------------
# Tool 3: Deadline Calculator
# ---------------------------------------------------------------------------
def deadline_calculator(target_date: str) -> str:
    """
    Calculate days remaining until a target date.
    
    Args:
        target_date: Target date string in common formats (YYYY-MM-DD, DD/MM/YYYY, etc.)
    
    Returns:
        Formatted string with days remaining and a brief urgency assessment.
    """
    try:
        if not target_date or not target_date.strip():
            return "Tool error: No date provided. Please specify a target date (e.g., '2026-12-01' or '01/12/2026')."

        # Try multiple date formats
        date_formats = [
            "%Y-%m-%d",     # 2026-12-01
            "%d/%m/%Y",     # 01/12/2026
            "%m/%d/%Y",     # 12/01/2026
            "%d-%m-%Y",     # 01-12-2026
            "%B %d, %Y",    # December 01, 2026
            "%b %d, %Y",    # Dec 01, 2026
            "%d %B %Y",     # 01 December 2026
            "%d %b %Y",     # 01 Dec 2026
        ]

        target = None
        for fmt in date_formats:
            try:
                target = datetime.strptime(target_date.strip(), fmt).date()
                break
            except ValueError:
                continue

        if target is None:
            return f"Tool error: Could not parse date '{target_date}'. Use format YYYY-MM-DD (e.g., 2026-12-01)."

        today = date.today()
        delta = (target - today).days

        if delta < 0:
            return f"The date {target.strftime('%B %d, %Y')} was {abs(delta)} days ago. Did you mean a future date?"
        elif delta == 0:
            return f"The date {target.strftime('%B %d, %Y')} is TODAY. If this is a deadline, act now!"

        # Urgency assessment
        weeks = delta // 7
        months = delta // 30

        result = f"Days until {target.strftime('%B %d, %Y')}: {delta} days ({weeks} weeks, ~{months} months)\n\n"

        if delta <= 7:
            result += "Urgency: CRITICAL — Less than a week remaining. Focus on final preparation and submissions."
        elif delta <= 30:
            result += "Urgency: HIGH — Less than a month remaining. Intensify your preparation daily."
        elif delta <= 90:
            result += "Urgency: MODERATE — You have a reasonable timeline. Create a structured weekly plan."
        else:
            result += "Urgency: LOW — You have good time. Use it to build a strong foundation. Don't procrastinate."

        return result

    except Exception as e:
        return f"Tool error: Could not calculate deadline. {str(e)}. Please try with format YYYY-MM-DD."


# ---------------------------------------------------------------------------
# Tool 4: Resume Length Checker
# ---------------------------------------------------------------------------
def resume_length_checker(resume_text: str) -> str:
    """
    Analyze resume length and provide page estimate with recommendations.
    
    Args:
        resume_text: Plain text of the resume.
    
    Returns:
        Formatted string with word count, estimated pages, and recommendations.
    """
    try:
        if not resume_text or not resume_text.strip():
            return "Tool error: Empty resume text. Please paste your resume content."

        words = resume_text.split()
        word_count = len(words)
        char_count = len(resume_text)
        line_count = len(resume_text.strip().split('\n'))

        # Estimate pages (roughly 400-500 words per page with standard formatting)
        estimated_pages = round(word_count / 450, 1)

        result = f"Resume Length Analysis:\n"
        result += f"  - Word Count: {word_count}\n"
        result += f"  - Character Count: {char_count}\n"
        result += f"  - Line Count: {line_count}\n"
        result += f"  - Estimated Pages: {estimated_pages}\n\n"

        if word_count < 150:
            result += "Assessment: Your resume is too short. It may appear incomplete to recruiters.\n"
            result += "Recommendation: Add more detail to your projects, include a skills section, and expand on any experience."
        elif word_count <= 500:
            result += "Assessment: Great length for a one-page fresher resume. This is the ideal range.\n"
            result += "Recommendation: Ensure every word adds value. Remove filler phrases."
        elif word_count <= 700:
            result += "Assessment: Slightly long for a one-page resume but manageable with formatting adjustments.\n"
            result += "Recommendation: Reduce margins to 0.5 inches, use 10-11pt font, and trim less relevant content."
        else:
            result += "Assessment: Too long for a fresher or student resume. Recruiters may not read past the first page.\n"
            result += "Recommendation: Cut to one page. Remove old achievements, reduce project descriptions, and prioritize the most relevant content."

        return result

    except Exception as e:
        return f"Tool error: Could not analyze resume length. {str(e)}. Please try again."


# ---------------------------------------------------------------------------
# Tool 5: Get Current Date
# ---------------------------------------------------------------------------
def get_current_date() -> str:
    """
    Return the current date and time in a human-readable format.
    
    Returns:
        Formatted string with current date, day of week, and time.
    """
    try:
        now = datetime.now()
        return (
            f"Current Date: {now.strftime('%B %d, %Y')} ({now.strftime('%A')})\n"
            f"Current Time: {now.strftime('%I:%M %p')}"
        )
    except Exception as e:
        return f"Tool error: Could not retrieve current date. {str(e)}"


# ---------------------------------------------------------------------------
# Tool Dispatcher
# ---------------------------------------------------------------------------
AVAILABLE_TOOLS = {
    "ats_score_checker": {
        "function": ats_score_checker,
        "description": "Analyze resume text for ATS-friendliness and provide a score with feedback",
        "requires": ["resume_text"],
    },
    "keyword_overlap_checker": {
        "function": keyword_overlap_checker,
        "description": "Compare resume keywords against a job description to find matches and gaps",
        "requires": ["resume_text", "job_description"],
    },
    "deadline_calculator": {
        "function": deadline_calculator,
        "description": "Calculate days remaining until a target date with urgency assessment",
        "requires": ["target_date"],
    },
    "resume_length_checker": {
        "function": resume_length_checker,
        "description": "Analyze resume word count, estimate pages, and suggest length adjustments",
        "requires": ["resume_text"],
    },
    "get_current_date": {
        "function": get_current_date,
        "description": "Get the current date and time",
        "requires": [],
    },
}


def dispatch_tool(tool_name: str, tool_input: str, job_description: str = "") -> str:
    """
    Safely dispatch a tool by name with the given input.
    
    Args:
        tool_name: Name of the tool to invoke.
        tool_input: Primary input text for the tool.
        job_description: Secondary input for keyword_overlap_checker.
    
    Returns:
        Tool output string (always safe, never raises).
    """
    try:
        if tool_name not in AVAILABLE_TOOLS:
            available = ", ".join(AVAILABLE_TOOLS.keys())
            return f"Tool error: Unknown tool '{tool_name}'. Available tools: {available}"

        if tool_name == "ats_score_checker":
            return ats_score_checker(tool_input)
        elif tool_name == "keyword_overlap_checker":
            return keyword_overlap_checker(tool_input, job_description)
        elif tool_name == "deadline_calculator":
            return deadline_calculator(tool_input)
        elif tool_name == "resume_length_checker":
            return resume_length_checker(tool_input)
        elif tool_name == "get_current_date":
            return get_current_date()
        else:
            return f"Tool error: Tool '{tool_name}' is registered but has no dispatch handler."

    except Exception as e:
        return f"Tool error: Unexpected failure in '{tool_name}'. {str(e)}. Please try rephrasing."
