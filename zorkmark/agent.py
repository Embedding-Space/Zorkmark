"""
PydanticAI agent setup for Zork gameplay.
"""

from pydantic_ai import Agent
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider
from .config import OPENROUTER_API_KEY, MODEL_NAME, MANUAL_FILE, PROMPT_DIR
# No tools needed anymore!


def load_system_prompt() -> str:
    """Load and assemble the system prompt from files."""
    parts = []

    # Load preamble
    preamble_file = PROMPT_DIR / "prompt_preamble.md"
    if preamble_file.exists():
        parts.append(preamble_file.read_text().strip())

    # Load manual
    if MANUAL_FILE.exists():
        parts.append(MANUAL_FILE.read_text().strip())

    # Load postamble
    postamble_file = PROMPT_DIR / "prompt_postamble.md"
    if postamble_file.exists():
        parts.append(postamble_file.read_text().strip())

    return "\n\n".join(parts)


def create_agent() -> Agent:
    """Create and configure the PydanticAI agent."""

    # Set up OpenRouter via OpenAI-compatible provider
    provider = OpenAIProvider(
        api_key=OPENROUTER_API_KEY,
        base_url="https://openrouter.ai/api/v1"
    )

    model = OpenAIChatModel(MODEL_NAME, provider=provider)

    system_prompt = load_system_prompt()

    agent = Agent(
        model=model,
        system_prompt=system_prompt
    )

    return agent