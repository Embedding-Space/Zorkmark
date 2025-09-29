"""
Main entry point for Zorkmark.
"""

import sys
import signal
import re
from typing import Any

import logfire

from .agent import create_agent
from .game import get_game
from .gist_publisher import GistPublisher
from .config import LOGFIRE_TOKEN, MODEL_NAME, GITHUB_TOKEN


def signal_handler(sig: int, frame: Any) -> None:
    """Handle Ctrl-C gracefully."""
    print("\n\nZorkmark session ended.")
    sys.exit(0)


def strip_thinking_tags(text: str) -> str:
    """Remove <thinking>...</thinking> tags and their contents from text."""
    # Remove thinking tags and everything between them
    cleaned = re.sub(r'<thinking>.*?</thinking>', '', text, flags=re.DOTALL)
    # Strip ALL whitespace and newlines, then take just the first line
    cleaned = cleaned.strip()
    # If there are multiple lines, take only the first one
    if '\n' in cleaned:
        cleaned = cleaned.split('\n')[0]
    return cleaned.strip()


# Removed print_message_stream - no longer needed without tools


def main() -> None:
    """Main Zorkmark loop."""
    # Set up signal handler for graceful exit
    signal.signal(signal.SIGINT, signal_handler)

    print("🏰 Zorkmark: AI Playing Zork I")
    print("Press Ctrl-C to exit\n")

    # Configure Logfire if token is available
    if LOGFIRE_TOKEN:
        print("Configuring Logfire observability...")
        logfire.configure(
            token=LOGFIRE_TOKEN,
            service_name="zorkmark",
            console=False  # Disable console output, only send to Logfire
        )
        logfire.instrument_pydantic_ai()
        logfire.instrument_httpx()  # For API calls
        print("Logfire instrumentation enabled.")
    else:
        print("No Logfire token provided - running without observability.")

    try:
        # Initialize game and agent
        print("Initializing game...")
        game = get_game()
        agent = create_agent()

        # Initialize Gist publisher if we have a GitHub token
        publisher = None
        if GITHUB_TOKEN:
            print("Setting up live transcript...")
            publisher = GistPublisher()
            publisher.initialize_gist(MODEL_NAME)

        print("Starting game...\n")

        # Get the initial game text as our starting prompt
        game_output = game.initial_text
        print("=== GAME START ===")
        print(game_output)

        # Keep conversation history
        message_history = []
        turn_number = 0

        # Main game loop
        while True:
            turn_number += 1
            print("\n=== AI TURN ===\n")

            # Give the game output to the model as the user prompt
            result = agent.run_sync(game_output, message_history=message_history)

            # Get the model's full output as a string
            model_output = result.output

            # Debug: Show the FULL model output
            print(f"\n[DEBUG] Full model output: {repr(model_output)}")

            # Show the model's thinking (if you want to see it)
            thinking_match = re.search(r'<thinking>(.*?)</thinking>', model_output, re.DOTALL)
            thinking_text = ""
            if thinking_match:
                thinking_text = thinking_match.group(1).strip()
                print(f"[Thinking]: {thinking_text}")

            # Strip thinking tags to get just the command
            command = strip_thinking_tags(model_output)

            if not command:
                print("\n[Model provided no command]")
                break

            # Debug: Show exactly what we're sending (including any hidden characters)
            print(f"[DEBUG] Command after stripping: {repr(command)}")
            print(f"[DEBUG] Command has newlines: {chr(10) in command}")

            # Execute the command against the actual game
            print(f"\n>{command}")
            game_output = game.send_command(command)
            print(game_output)

            # Update the Gist if we have a publisher
            if publisher:
                publisher.add_turn(turn_number, thinking_text, command, game_output)

            # Update message history for next turn
            message_history = result.all_messages()

    except KeyboardInterrupt:
        print("\n\nZorkmark session ended.")
        if publisher:
            publisher.end_game()
    except Exception as e:
        print(f"\nError: {e}")
        if publisher:
            publisher.end_game()
        sys.exit(1)


if __name__ == "__main__":
    main()