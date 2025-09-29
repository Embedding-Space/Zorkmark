"""
Configuration loading from environment variables.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file from project root
load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
if not OPENROUTER_API_KEY:
    raise ValueError("OPENROUTER_API_KEY must be set in .env file")

MODEL_NAME = os.getenv("MODEL_NAME", "anthropic/claude-3-haiku")

# Logfire configuration (optional)
LOGFIRE_TOKEN = os.getenv("LOGFIRE_TOKEN")

# GitHub token for Gist sharing (optional)
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

# Path constants
PROJECT_ROOT = Path(__file__).parent.parent
GAME_FILE = PROJECT_ROOT / "zork1.z3"
MANUAL_FILE = PROJECT_ROOT / "zork1.md"
PROMPT_DIR = Path(__file__).parent / "prompts"

DFROTZ_PATH = "/opt/homebrew/bin/dfrotz"