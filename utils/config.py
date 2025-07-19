import os
from dotenv import load_dotenv

class Config:
    """Configuration loader for the bot"""

    def __init__(self):
        # Load environment variables from .env file if it exists
        # This won't override existing environment variables
        load_dotenv(override=False)

        # Try multiple possible environment variable names
        self.token = os.getenv('DISCORD_BOT_TOKEN') or os.getenv('BOT_TOKEN') or os.getenv('DISCORD_TOKEN')

        if not self.token:
            raise ValueError("No Discord token found. Set the DISCORD_BOT_TOKEN environment variable")

        # We've removed the riot interval functionality, but keeping emote for now
        self.emote = os.getenv('EMOTE', '<a:riot_an:1300887950816448512>')

        # Twitch API config
        self.twitch_enabled = os.getenv('TWITCH_ENABLED', 'false').lower() == 'true'
        self.twitch_client_id = os.getenv('TWITCH_CLIENT_ID', '')
        self.twitch_client_secret = os.getenv('TWITCH_CLIENT_SECRET', '')
        self.twitch_username = os.getenv('TWITCH_USERNAME', '')

        # Discord role name for Twitch subscribers
        self.subscriber_role_name = 'Sbarbatelli'

        # Fallback schedule (used if Twitch not enabled or API call fails)
        self.fallback_schedule = {
            "Tuesday": {"game": "Monster Hunter Wilds", "start": "4pm", "end": "8pm", "timezone": "UK time"},
            "Thursday": {"game": "Monster Hunter Wilds", "start": "4pm", "end": "8pm", "timezone": "UK time"},
            "Friday": {"game": "Darkest Dungeon 2", "start": "4pm", "end": "8pm", "timezone": "UK time"},
            "Sunday": {"game": "Variety/D&D", "start": "6pm", "end": "10pm", "timezone": "UK time"}
        }
        
        # D&D One-Shot configuration
        self.dnd_oneshot_enabled = os.getenv('DND_ONESHOT_ENABLED', 'true').lower() == 'true'
        self.monthly_event = "Monthly D&D One-Shot: Last Sunday of each month"

# Create a single instance to be imported
config = Config()
