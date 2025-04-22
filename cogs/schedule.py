import discord
from discord import app_commands
from discord.ext import commands
import asyncio
import datetime
from typing import Dict

from utils.embeds import EmbedBuilder
from utils.config import config
from utils.twitch_api import TwitchAPI

class ScheduleCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        # Get schedule configuration from config
        self.fallback_schedule = config.fallback_schedule
        self.monthly_event = config.monthly_event

        # Cache for Twitch schedule data
        self.cached_schedule = self.fallback_schedule
        self.last_fetch_time = datetime.datetime.min
        self.cache_duration = datetime.timedelta(hours=1)  # Refresh cache every hour

        # Create Twitch API client if enabled
        self.twitch_enabled = config.twitch_enabled
        if self.twitch_enabled:
            self.twitch = TwitchAPI(
                client_id=config.twitch_client_id,
                client_secret=config.twitch_client_secret,
                broadcaster_id=None  # Will be fetched by username
            )
            print(f"Twitch API integration enabled for username: {config.twitch_username}")
        else:
            self.twitch = None
            print("Twitch API integration disabled, using fallback schedule")

    async def get_schedule(self) -> Dict:
        """Get the schedule, either from Twitch API or fallback"""
        now = datetime.datetime.now()

        # If Twitch is not enabled or if cache is still fresh, return cached schedule
        if not self.twitch_enabled or (now - self.last_fetch_time < self.cache_duration):
            return self.cached_schedule

        # Attempt to fetch from Twitch
        try:
            # Run API call in a separate thread to avoid blocking
            loop = asyncio.get_running_loop()
            schedule, success = await loop.run_in_executor(
                None, 
                lambda: self.twitch.get_formatted_schedule(config.twitch_username)
            )

            if success and schedule:
                self.cached_schedule = schedule
                self.last_fetch_time = now
                print("Successfully fetched schedule from Twitch API")
                return schedule
            else:
                print("Failed to fetch schedule from Twitch API, using fallback")
                return self.fallback_schedule

        except Exception as e:
            print(f"Error fetching Twitch schedule: {e}")
            return self.fallback_schedule

    @app_commands.command(name="schedule", description="View the weekly streaming schedule")
    async def show_schedule(self, interaction: discord.Interaction):
        """Display the weekly streaming schedule in an embed"""
        # Show typing indicator while fetching schedule
        await interaction.response.defer(thinking=True)

        # Get the schedule (either from Twitch or fallback)
        schedule = await self.get_schedule()

        # Use the embed builder to create our schedule embed
        embed = EmbedBuilder.create_schedule_embed(schedule, self.monthly_event)

        # Add source footer to indicate where schedule came from
        source = "Twitch" if self.twitch_enabled and schedule != self.fallback_schedule else "Default"
        if embed.footer:
            embed.footer.text += f" • Source: {source} • Last updated: {datetime.datetime.now().strftime('%H:%M')}"
        else:
            embed.set_footer(text=f"Source: {source} • Last updated: {datetime.datetime.now().strftime('%H:%M')}")

        # Send the embed
        await interaction.followup.send(embed=embed)

async def setup(bot):
    await bot.add_cog(ScheduleCog(bot))
