import discord
from datetime import datetime

class EmbedBuilder:
    """Utility class to create consistently styled embeds"""
    
    @staticmethod
    def create_basic_embed(title, description, color=discord.Color.blue()):
        """Create a basic embed with title, description and color"""
        embed = discord.Embed(
            title=title,
            description=description,
            color=color,
            timestamp=datetime.now()
        )
        return embed
    
    @staticmethod
    def create_hello_embed(user):
        """Create a hello world embed for a specific user"""
        embed = discord.Embed(
            title="Hello World!",
            description=f"Welcome, {user.mention}! This is a custom embed from your bot.",
            color=discord.Color.green(),
            timestamp=datetime.now()
        )
        
        # Add fields and footer
        embed.add_field(
            name="Command Usage", 
            value="You've successfully used the `/hello` command!", 
            inline=False
        )
        embed.set_footer(text=f"Requested by {user.name}")
        
        return embed