import os
import discord
import asyncio
from discord.ext import commands
from utils.config import config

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
    bot.run(config.token)