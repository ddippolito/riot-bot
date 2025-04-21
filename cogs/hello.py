import discord
from discord import app_commands
from discord.ext import commands
from utils.embeds import EmbedBuilder

class HelloCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="hello", description="Sends a hello world message with an embed")
    async def hello(self, interaction: discord.Interaction):
        """Send a hello world embed that mentions the user"""
        # Create embed using our utility
        embed = EmbedBuilder.create_hello_embed(interaction.user)

        # Send the embed
        await interaction.response.send_message(embed=embed)

async def setup(bot):
    await bot.add_cog(HelloCog(bot))
