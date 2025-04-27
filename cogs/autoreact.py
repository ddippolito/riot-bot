import discord
from discord.ext import commands
import os
from utils.config import config

class AutoReactCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.enabled = os.getenv('AUTO_REACT_ENABLED', 'false').lower() == 'true'
        self.target_user_id = int(os.getenv('RIOT_QUEEN_ID', '0'))
        self.target_channel_id = int(os.getenv('AUTO_REACT_CHANNEL_ID', '0'))
        self.reaction_emote = os.getenv('FLIP_EMOTE', '🖕')

        # Log configuration on startup
        if self.enabled:
            print(f"[AUTO_REACT] Enabled for User ID: {self.target_user_id}, Channel ID: {self.target_channel_id}")
            print(f"[AUTO_REACT] Using emote: {self.reaction_emote}")
        else:
            print("[AUTO_REACT] Disabled (set AUTO_REACT_ENABLED=true to enable)")

    @commands.Cog.listener()
    async def on_message(self, message):
        """React to messages from target user in target channel"""
        # Skip if feature is disabled
        if not self.enabled:
            return

        # Skip bot messages
        if message.author.bot:
            return

        # Check if message is from target user in target channel
        if (message.author.id == self.target_user_id and 
            message.channel.id == self.target_channel_id):

            try:
                # Add the reaction (using either custom emoji or unicode)
                await message.add_reaction(self.reaction_emote)
                print(f"[AUTO_REACT] Added reaction to message from {message.author.name} in #{message.channel.name}")
            except discord.errors.HTTPException as e:
                print(f"[AUTO_REACT] Error adding reaction: {e}")

    @commands.Cog.listener()
    async def on_ready(self):
        """Log status on bot ready"""
        if self.enabled:
            # Try to get user and channel names for better logging
            user = self.bot.get_user(self.target_user_id)
            user_name = user.name if user else f"Unknown User ({self.target_user_id})"

            # Find channel across all guilds
            channel = None
            for guild in self.bot.guilds:
                channel = guild.get_channel(self.target_channel_id)
                if channel:
                    break

            channel_name = f"#{channel.name}" if channel else f"Unknown Channel ({self.target_channel_id})"

            print(f"[AUTO_REACT] Ready to react to messages from {user_name} in {channel_name}")

async def setup(bot):
    await bot.add_cog(AutoReactCog(bot))
