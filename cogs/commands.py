import discord
from discord import app_commands
from discord.ext import commands
from typing import List

from utils.embeds import EmbedBuilder

class CommandsCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="commands", description="View all available commands")
    async def list_commands(self, interaction: discord.Interaction):
        """Display all available slash commands in an embed"""
        await interaction.response.defer(thinking=True)
        
        # Get all app commands from the bot
        app_commands_list = self.bot.tree.get_commands()
        
        # Sort commands alphabetically by name
        app_commands_list.sort(key=lambda cmd: cmd.name)
        
        # Create an embed to display the commands
        embed = EmbedBuilder.create_basic_embed(
            title="📝 Available Commands",
            description="Here are all the commands you can use:",
            color=discord.Color.blue()
        )
        
        # Add each command to the embed
        for cmd in app_commands_list:
            # Skip hidden commands (if any)
            if hasattr(cmd, 'hidden') and cmd.hidden:
                continue
                
            # Add the command to the embed
            embed.add_field(
                name=f"/{cmd.name}",
                value=cmd.description or "No description available",
                inline=False
            )
        
        # Send the embed
        await interaction.followup.send(embed=embed)

async def setup(bot):
    await bot.add_cog(CommandsCog(bot))