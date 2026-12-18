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

    async def cog_load(self):
        """Check the Twitch credentials once at startup and log the result"""
        if not self.twitch_enabled:
            return
        try:
            loop = asyncio.get_running_loop()
            ok = await loop.run_in_executor(None, self.twitch.authenticate)
        except Exception as e:
            print(f"Twitch auth FAILED: {type(e).__name__}")
            return
        print("Twitch auth OK" if ok else "Twitch auth FAILED: Twitch rejected the client ID or secret")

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
        embed = EmbedBuilder.create_schedule_embed(schedule, self.monthly_event, config.dnd_oneshot_enabled)

        # Add source footer to indicate where schedule came from
        source = "Twitch" if self.twitch_enabled and schedule != self.fallback_schedule else "Default"
        if embed.footer:
            embed.footer.text += f" • Source: {source} • Last updated: {datetime.datetime.now().strftime('%H:%M')}"
        else:
            embed.set_footer(text=f"Source: {source} • Last updated: {datetime.datetime.now().strftime('%H:%M')}")

        # Send the embed
        await interaction.followup.send(embed=embed)
        
    @app_commands.command(name="next", description="View the next upcoming stream")
    async def show_next_stream(self, interaction: discord.Interaction):
        """Display the next upcoming stream in an embed"""
        # Show typing indicator while fetching schedule
        await interaction.response.defer(thinking=True)
        
        # Try to get next stream with Discord timestamp if Twitch is enabled
        if self.twitch_enabled and self.twitch:
            try:
                # Run the Twitch API call in a separate thread to avoid blocking
                loop = asyncio.get_running_loop()
                next_stream_data, success = await loop.run_in_executor(
                    None, 
                    lambda: self.twitch.get_next_stream_with_timestamp(config.twitch_username)
                )
                
                if success and next_stream_data:
                    # Create embed with Discord timestamp
                    embed = EmbedBuilder.create_next_stream_embed_with_timestamp(next_stream_data)
                    embed.set_footer(text=f"Source: Twitch • Last updated: {datetime.datetime.now().strftime('%H:%M')}")
                    await interaction.followup.send(embed=embed)
                    return
                else:
                    print("Failed to get next stream from Twitch API, falling back to schedule")
            except Exception as e:
                print(f"Error fetching next stream from Twitch: {e}")
        
        # Fallback: Get the schedule (either from Twitch or fallback)
        schedule = await self.get_schedule()
        
        # Get current day and time
        today = datetime.datetime.now()
        current_day_name = today.strftime("%A")
        
        # Order of days in a week
        day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        today_index = day_order.index(current_day_name)
        
        # Reorder days so we start with today and cycle through the week
        ordered_days = day_order[today_index:] + day_order[:today_index]
        
        # Find the next stream
        next_stream_day = None
        next_stream_info = None
        next_stream_date = None
        
        for day_name in ordered_days:
            if day_name not in schedule:
                continue
                
            details = schedule[day_name]
            
            # If this is today, check if the stream hasn't ended yet
            if day_name == current_day_name:
                # Parse the end time
                end_time_str = details["end"].lower().replace("pm", "").replace("am", "").strip()
                end_hour = int(end_time_str.split(":")[0] if ":" in end_time_str else end_time_str)
                if "pm" in details["end"].lower() and end_hour < 12:
                    end_hour += 12
                    
                # If the stream has already ended today, continue to next day
                if today.hour >= end_hour:
                    continue
            
            # We found our next stream
            next_stream_day = day_name
            next_stream_info = details
            
            # Calculate the date for this stream
            if 'date' in details:
                next_stream_date = details['date']
            else:
                target_weekday = day_order.index(day_name)
                days_ahead = (target_weekday - today_index) % 7
                
                # If it's today and the stream is over, show next week
                if days_ahead == 0 and today.hour >= end_hour:
                    days_ahead = 7
                    
                next_date = today + datetime.timedelta(days=days_ahead)
                next_stream_date = next_date.strftime("%d %b")
                
            break
            
        # If no stream was found (unlikely), just use the first stream in the schedule
        if not next_stream_day:
            for day_name, details in schedule.items():
                next_stream_day = day_name
                next_stream_info = details
                if 'date' in details:
                    next_stream_date = details['date']
                else:
                    next_date = today + datetime.timedelta(days=7)  # Set to next week
                    next_stream_date = next_date.strftime("%d %b")
                break
                
        # Create the embed for the next stream
        embed = EmbedBuilder.create_next_stream_embed(next_stream_info, next_stream_day, next_stream_date)
        
        # Add source footer to indicate where schedule came from
        source = "Twitch" if self.twitch_enabled and schedule != self.fallback_schedule else "Default"
        embed.set_footer(text=f"Source: {source} • Last updated: {datetime.datetime.now().strftime('%H:%M')}")
        
        # Send the embed
        await interaction.followup.send(embed=embed)

async def setup(bot):
    await bot.add_cog(ScheduleCog(bot))
