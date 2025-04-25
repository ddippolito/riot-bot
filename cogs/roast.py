import discord
from discord import app_commands
from discord.ext import commands
import random
import yaml
import os
from utils.config import config

class RoastCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.roasts = self._load_roasts()
        self.incinerates = self._load_incinerates()

    def _load_roasts(self):
        """Load roasts from the YAML file"""
        try:
            # Get the absolute path to the roasts file
            roasts_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'roasts.yaml')

            # Open and read the YAML file
            with open(roasts_path, 'r') as file:
                data = yaml.safe_load(file)

            # Return the list of roasts
            return data.get('roasts', [])
        except Exception as e:
            print(f"Error loading roasts: {e}")
            # Return a default roast if the file can't be loaded
            return ["I would roast you, but the roast file seems to be missing."]

    def _load_incinerates(self):
        """Load incinerate roasts from the YAML file"""
        try:
            # Get the absolute path to the incinerate file
            incinerate_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'incinerate.yaml')

            # Open and read the YAML file
            with open(incinerate_path, 'r') as file:
                data = yaml.safe_load(file)

            # Return the list of incinerate roasts
            return data.get('incinerates', [])
        except Exception as e:
            print(f"Error loading incinerate roasts: {e}")
            # Return a default message if the file can't be loaded
            return ["The incineration chamber is currently under maintenance."]

    @app_commands.command(name="roast", description="Get roasted by the bot")
    async def roast_command(self, interaction: discord.Interaction, user: discord.Member = None):
        """Send a random roast message"""
        # Acknowledge the command immediately
        await interaction.response.defer()

        # Check if we have any roasts
        if not self.roasts:
            await interaction.followup.send("I can't roast you right now. The burns department is closed.")
            return
        
        # Get a random roast
        roast = random.choice(self.roasts)
        
        # Send the roast as a regular message (not an embed)
        if user and user.id != interaction.user.id:
            await interaction.followup.send(f"{user.mention} {roast}")
        else:
            # If no target or targeting self, just send the roast
            await interaction.followup.send(roast)

    @app_commands.command(name="incinerate", description="Get intensely roasted (Twitch subscribers only)")
    async def incinerate_command(self, interaction: discord.Interaction, user: discord.Member = None):
        """Send a random intense roast message (subscribers only)"""
        # Acknowledge the command immediately
        await interaction.response.defer()

        # Target defaults to command user if not specified
        target = user or interaction.user

        # Get the name of the subscriber role from config
        subscriber_role_name = getattr(config, 'subscriber_role_name', 'Twitch Subscriber')

        # Check if the user has the subscriber role
        is_subscriber = False
        username = interaction.user.name
        user_id = interaction.user.id
        print(f"[ROLE CHECK] User {username} (ID: {user_id}) attempting to use /incinerate")
        print(f"[ROLE CHECK] Looking for subscriber role: '{subscriber_role_name}'")
        
        if interaction.guild:
            try:
                # Use interaction.user directly instead of trying to fetch the member again
                member = interaction.user
                if hasattr(member, 'roles'):
                    user_roles = [role.name for role in member.roles]
                    is_subscriber = any(role.name == subscriber_role_name for role in member.roles)
                    print(f"[ROLE CHECK] User roles: {user_roles}")
                    print(f"[ROLE CHECK] Has subscriber role: {is_subscriber}")
                else:
                    print(f"[ROLE CHECK] Member doesn't have roles attribute, trying alternate method")
                    # Alternative: try to get the member directly from the command interaction
                    is_subscriber = any(role.name == subscriber_role_name for role in interaction.user.roles)
                    print(f"[ROLE CHECK] Has subscriber role (alternate check): {is_subscriber}")
            except Exception as e:
                print(f"[ROLE CHECK] Error checking roles: {str(e)}")
        else:
            print(f"[ROLE CHECK] No guild context available in interaction")

        # If not a subscriber, send a message explaining this is a subscriber-only feature
        if not is_subscriber:
            await interaction.followup.send(
                f"🔥 The `/incinerate` command is only available to Twitch subscribers! 🔥\n"
                f"Subscribe to **{config.twitch_username}** on Twitch to access premium roasts!"
            )
            return

        # Check if we have any incinerate roasts
        if not self.incinerates:
            await interaction.followup.send("The premium roasts file is empty. Please let the streamer know!")
            return

        # Check if user is trying to roast themselves or didn't specify a target
        if not user or user.id == interaction.user.id:
            # If targeting self or no target, send a message asking to mention someone
            await interaction.followup.send("Please mention someone along with the command to incinerate them.")
            return
            
        # Get a random incinerate roast
        incinerate = random.choice(self.incinerates)
        
        # Send the roast, mentioning the target
        await interaction.followup.send(f"{user.mention} {incinerate}")

async def setup(bot):
    await bot.add_cog(RoastCog(bot))
