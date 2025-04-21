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
            # List available environment variables for debugging (excluding any with 'token' for security)
            available_vars = [k for k in os.environ.keys() if 'token' not in k.lower()]
            print(f"Available environment variables: {available_vars}")
            print("TOKEN environment variables present: " + ", ".join([k for k in os.environ.keys() if 'token' in k.lower()]))
            raise ValueError("No Discord token found. Set the DISCORD_BOT_TOKEN environment variable")

        # Default values for emote tracker
        self.emote = os.getenv('EMOTE', '<a:riot_an:1300887950816448512>')
        self.max_emotes_per_user = int(os.getenv('MAX_EMOTES_PER_USER', '10'))
        self.required_unique_users = int(os.getenv('REQUIRED_UNIQUE_USERS', '5'))
        self.required_total_emotes = int(os.getenv('REQUIRED_TOTAL_EMOTES', '50'))
        self.riot_interval = int(os.getenv('RIOT_INTERVAL', '600'))  # In seconds

# Create a single instance to be imported
config = Config()
