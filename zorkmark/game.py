"""
Zork game interface using pyfrotz.
"""

from pyfrotz import Frotz
from .config import GAME_FILE, DFROTZ_PATH


class ZorkGame:
    """Wrapper around pyfrotz for Zork I gameplay."""

    def __init__(self):
        self.frotz = Frotz(str(GAME_FILE), interpreter=DFROTZ_PATH)
        # Get the initial game text properly using get_intro()
        intro = self.frotz.get_intro()
        print(f"[DEBUG] Intro from get_intro(): {repr(intro)}")

        # If get_intro() returns empty, fall back to sending "look"
        if not intro:
            print("[DEBUG] get_intro() returned empty, using 'look' command")
            room, description = self.frotz.do_command("look")
            if room and description:
                self.initial_text = f"{room}\n{description}"
            elif description:
                self.initial_text = description
            elif room:
                self.initial_text = room
            else:
                # Ultimate fallback
                self.initial_text = "West of House\nYou are standing in an open field west of a white house, with a boarded front door.\nThere is a small mailbox here."
        else:
            self.initial_text = intro

    def send_command(self, command: str) -> str:
        """Send a command to the game and return the response."""
        try:
            room, description = self.frotz.do_command(command)
            # Combine room and description if both exist
            if room and description:
                return f"{room}\n{description}"
            elif description:
                return description
            elif room:
                return room
            else:
                return ""
        except Exception as e:
            # Let it crash for now - fail fast during development
            raise RuntimeError(f"Game command failed: {e}") from e


# Global game instance
_game_instance = None

def get_game() -> ZorkGame:
    """Get or create the global game instance."""
    global _game_instance
    if _game_instance is None:
        _game_instance = ZorkGame()
    return _game_instance


# No more tool functions - the model's output goes directly to the game!