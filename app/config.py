"""
CareerForge AI — Configuration Module

Central configuration for all constants, model names, paths, and thresholds.
Every tunable parameter lives here to avoid magic numbers scattered across the codebase.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# ---------------------------------------------------------------------------
# Load environment variables from .env file
# ---------------------------------------------------------------------------
load_dotenv()

# ---------------------------------------------------------------------------
# Project Paths
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
KNOWLEDGE_BASE_PATH = DATA_DIR / "knowledge_base.json"
CHROMA_DB_PATH = str(DATA_DIR / "chroma_db")

# ---------------------------------------------------------------------------
# LLM Configuration (Google Gemini — Free Tier)
# ---------------------------------------------------------------------------
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
LLM_MODEL_NAME = "gemini-2.0-flash"          # Free tier, fast, capable
LLM_TEMPERATURE = 0.3                         # Low temperature for factual responses
LLM_MAX_OUTPUT_TOKENS = 2048                  # Sufficient for detailed advice

# ---------------------------------------------------------------------------
# Embedding Configuration (Local — No API Key Required)
# ---------------------------------------------------------------------------
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"     # sentence-transformers, runs locally
EMBEDDING_DIMENSION = 384                      # Output dimension for MiniLM-L6-v2

# ---------------------------------------------------------------------------
# ChromaDB Configuration
# ---------------------------------------------------------------------------
CHROMA_COLLECTION_NAME = "careerforge_kb"
RETRIEVAL_TOP_K = 3                            # Number of documents to retrieve

# ---------------------------------------------------------------------------
# Graph & Memory Configuration
# ---------------------------------------------------------------------------
SLIDING_WINDOW_SIZE = 10                       # Keep last N conversation turns
MAX_EVAL_RETRIES = 2                           # Max retries for faithfulness check
FAITHFULNESS_THRESHOLD = 0.7                   # Minimum faithfulness score (0.0–1.0)

# ---------------------------------------------------------------------------
# Tool Configuration
# ---------------------------------------------------------------------------
ATS_MIN_WORD_COUNT = 200                       # Minimum resume word count for ATS
ATS_MAX_WORD_COUNT = 800                       # Maximum resume word count for ATS
ATS_REQUIRED_SECTIONS = [
    "education",
    "experience",
    "skills",
    "projects",
]
ATS_BONUS_SECTIONS = [
    "certifications",
    "achievements",
    "summary",
    "objective",
]
ATS_POWER_KEYWORDS = [
    "developed", "implemented", "designed", "built", "created",
    "optimized", "improved", "managed", "led", "analyzed",
    "deployed", "integrated", "automated", "reduced", "increased",
]

# ---------------------------------------------------------------------------
# Route Labels
# ---------------------------------------------------------------------------
ROUTE_RETRIEVE = "retrieve"
ROUTE_TOOL = "tool"
ROUTE_SKIP = "skip"

# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------
def validate_config():
    """Validate critical configuration values at startup."""
    issues = []
    if not GOOGLE_API_KEY:
        issues.append("GOOGLE_API_KEY is not set. Add it to your .env file.")
    if not KNOWLEDGE_BASE_PATH.exists():
        issues.append(f"Knowledge base not found at {KNOWLEDGE_BASE_PATH}")
    return issues
