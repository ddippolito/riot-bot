import discord
from discord import app_commands
from discord.ext import commands
from utils.embeds import EmbedBuilder

class ScheduleCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        # Store the stream schedule
        self.schedule = {
            "Tuesday": {"game": "Monster Hunter Wilds", "start": "4pm", "end": "8pm", "timezone": "UK time"},
            "Thursday": {"game": "Monster Hunter Wilds", "start": "4pm", "end": "8pm", "timezone": "UK time"},
            "Friday": {"game": "Darkest Dungeon 2", "start": "4pm", "end": "8pm", "timezone": "UK time"},
            "Sunday": {"game": "Variety/D&D", "start": "6pm", "end": "10pm", "timezone": "UK time"}
        }
        self.monthly_event = "Monthly D&D One-Shot: Last Sunday of each month"

    @app_commands.command(name="schedule", description="View the weekly streaming schedule")
    async def show_schedule(self, interaction: discord.Interaction):
        """Display the weekly streaming schedule in an embed"""
        # Use the embed builder to create our schedule embed
        embed = EmbedBuilder.create_schedule_embed(self.schedule, self.monthly_event)

        # Send the embed
        await interaction.response.send_message(embed=embed)

async def setup(bot):
    await bot.add_cog(ScheduleCog(bot))
