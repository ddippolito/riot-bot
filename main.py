import os
import sys
import discord
import asyncio
from discord.ext import commands

# Try loading config, with informative error handling
try:
    from utils.config import config
    print(f"Successfully loaded configuration. Bot token found: {'Yes' if config.token else 'No'}")
except Exception as e:
    print(f"Error loading configuration: {e}")
    print("This might be due to missing environment variables or incorrect configuration.")
    print("Make sure to set DISCORD_BOT_TOKEN in your environment or .env file.")
    sys.exit(1)

# Set up intents
intents = discord.Intents.default()
intents.message_content = True  # Required to read message content

# Create bot instance using commands framework
class Bot(commands.Bot):
    def __init__(self):
        super().__init__(
            command_prefix="!",  # Fallback prefix for text commands
            intents=intents,
            help_command=None  # Disable default help
        )

    async def setup_hook(self):
        """Called when the bot is starting up"""
        # Load all cogs
        for filename in os.listdir('./cogs'):
            if filename.endswith('.py') and filename != '__init__.py':
                try:
                    await self.load_extension(f'cogs.{filename[:-3]}')
                    print(f"Loaded extension: {filename}")
                except Exception as e:
                    print(f"Failed to load extension {filename}: {e}")

        # Sync app commands with Discord
        await self.tree.sync()
        print("Synced application commands")

    async def on_ready(self):
        """Event triggered when bot is ready"""
        print(f"Bot is online! Logged in as {self.user}")
        print(f"Bot is in {len(self.guilds)} servers")

        # Set custom status
        await self.change_presence(
            activity=discord.Activity(
                type=discord.ActivityType.watching, 
                name="for commands"
            )
        )

# Initialize and run the bot
bot = Bot()

if __name__ == "__main__":
    try:
        print("Starting bot...")
        if not config.token:
            print("ERROR: Bot token is missing or empty!")
            print("Check your environment variables and ensure DISCORD_BOT_TOKEN is set.")
            sys.exit(1)
            
        # Log successful token loading (without showing the actual token)
        token_preview = f"{config.token[:5]}...{config.token[-5:]}" if len(config.token) > 15 else "[HIDDEN]"
        print(f"Using token: {token_preview}")
        
        # Run the bot
        bot.run(config.token)
    except Exception as e:
        print(f"Failed to start the bot: {e}")
        sys.exit(1)

