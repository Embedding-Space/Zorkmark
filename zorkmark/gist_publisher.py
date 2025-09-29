"""
Publish Zorkmark gameplay to GitHub Gist for live sharing.
"""

import json
from datetime import datetime
from typing import Optional
import requests
from .config import GITHUB_TOKEN


class GistPublisher:
    """Publishes game transcripts to GitHub Gist with rate limit protection."""

    def __init__(self, token: Optional[str] = None, update_frequency: int = 10):
        self.token = token or GITHUB_TOKEN
        self.gist_id = None
        self.transcript = []
        self.session_start = datetime.now()
        self.update_frequency = update_frequency  # Update every N turns
        self.pending_turns = []  # Buffer for turns not yet pushed
        self.total_turns = 0
        self.model_name = "GPT-5-mini"  # Default, can be updated
        self.last_update_turn = 0

    def initialize_gist(self, model_name: str) -> Optional[str]:
        """Create a new gist for this game session."""
        self.model_name = model_name
        if not self.token:
            return None

        headers = {
            "Authorization": f"token {self.token}",
            "Accept": "application/vnd.github.v3+json"
        }

        timestamp = self.session_start.strftime("%Y-%m-%d %H:%M:%S UTC")
        content = f"# Zorkmark - AI Playing Zork I\n\n"
        content += f"**Model:** {model_name}\n"
        content += f"**Started:** {timestamp}\n"
        content += f"**Status:** 🎮 Playing...\n"
        content += f"**Update Frequency:** Every {self.update_frequency} turns\n\n"
        content += "---\n\n"
        content += "## Game Transcript\n\n"

        data = {
            "description": f"Zorkmark - {model_name} plays Zork I ({timestamp})",
            "public": True,
            "files": {
                "zorkmark_transcript.md": {
                    "content": content
                }
            }
        }

        response = requests.post(
            "https://api.github.com/gists",
            headers=headers,
            json=data
        )

        if response.status_code == 201:
            gist_data = response.json()
            self.gist_id = gist_data["id"]
            print(f"\n📝 Live transcript: {gist_data['html_url']}")
            print(f"   (Updates every {self.update_frequency} turns to avoid rate limits)\n")
            return gist_data["html_url"]
        else:
            print(f"Failed to create gist: {response.status_code}")
            return None

    def add_turn(self, turn_number: int, thinking: str, command: str, response: str):
        """Add a game turn to the transcript."""
        turn_text = f"### Turn {turn_number}\n\n"

        if thinking:
            # Truncate very long thinking to avoid huge gists
            if len(thinking) > 500:
                thinking = thinking[:497] + "..."
            turn_text += f"💭 **Thinking:** {thinking}\n\n"

        turn_text += f"**Command:** `{command}`\n\n"
        turn_text += f"**Response:**\n```\n{response}\n```\n\n---\n\n"

        self.pending_turns.append(turn_text)
        self.total_turns = turn_number

        # Only update every N turns to avoid rate limits
        if turn_number % self.update_frequency == 0:
            self._flush_updates()
            print(f"   [Gist updated at turn {turn_number}]")

    def end_game(self, final_score: Optional[int] = None):
        """Mark the game as ended."""
        # Flush any pending turns first
        if self.pending_turns:
            print("   [Flushing final turns to gist...]")
            self._flush_updates()

        end_text = f"\n## Game Ended\n\n"
        end_text += f"**Duration:** {(datetime.now() - self.session_start).total_seconds():.0f} seconds\n"
        end_text += f"**Total Turns:** {self.total_turns}\n"
        if final_score is not None:
            end_text += f"**Final Score:** {final_score}\n"
        end_text += f"**Status:** ✅ Complete\n"

        self.transcript.append(end_text)
        self._update_gist(force=True)

    def _flush_updates(self):
        """Flush pending turns to transcript and update gist."""
        if self.pending_turns:
            self.transcript.extend(self.pending_turns)
            self.pending_turns = []
            self._update_gist()

    def _update_gist(self, force: bool = False):
        """Update the gist with the current transcript."""
        if not self.token or not self.gist_id:
            return

        # Skip if we haven't accumulated enough turns (unless forced)
        if not force and self.last_update_turn == len(self.transcript):
            return

        headers = {
            "Authorization": f"token {self.token}",
            "Accept": "application/vnd.github.v3+json"
        }

        # Rebuild the full content
        timestamp = self.session_start.strftime("%Y-%m-%d %H:%M:%S UTC")
        content = f"# Zorkmark - AI Playing Zork I\n\n"
        content += f"**Model:** {self.model_name}\n"
        content += f"**Started:** {timestamp}\n"
        content += f"**Turns:** {self.total_turns}\n"
        content += f"**Last Updated:** Turn {self.total_turns}\n"
        content += f"**Update Frequency:** Every {self.update_frequency} turns\n\n"
        content += "---\n\n"
        content += "## Game Transcript\n\n"
        content += "".join(self.transcript)

        # Limit total size to avoid hitting GitHub's size limits (1MB)
        if len(content) > 900000:  # Leave some buffer
            content = content[:900000] + "\n\n---\n\n**[Transcript truncated due to size limits]**"

        data = {
            "files": {
                "zorkmark_transcript.md": {
                    "content": content
                }
            }
        }

        response = requests.patch(
            f"https://api.github.com/gists/{self.gist_id}",
            headers=headers,
            json=data
        )

        if response.status_code == 200:
            self.last_update_turn = len(self.transcript)
        elif response.status_code == 403:
            print(f"   [Rate limited by GitHub - will retry next batch]")
        else:
            print(f"   [Failed to update gist: {response.status_code}]")