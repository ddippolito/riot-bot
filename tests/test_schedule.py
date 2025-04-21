import unittest
import discord
import datetime

# Import our test utilities
from tests.test_utils import BotTestCase

# Import modules to test
from cogs.schedule import ScheduleCog
from utils.embeds import EmbedBuilder

class TestScheduleCommand(BotTestCase):
    def setUp(self):
        # Call the parent setUp to initialize base mocks
        super().setUp()
        
        # Create the cog
        self.cog = ScheduleCog(self.bot)
    
    def test_schedule_command_configuration(self):
        """Test that the schedule command is configured correctly"""
        # Get the command
        command = self.cog.show_schedule
        
        # Verify command properties
        self.assertEqual(command.name, "schedule")
        self.assertEqual(command.description, "View the weekly streaming schedule")
        
    def test_embed_creation(self):
        """Test that the embed is created with the right data"""
        # Create the embed directly
        embed = EmbedBuilder.create_schedule_embed(
            self.cog.schedule, 
            self.cog.monthly_event
        )
        
        # Check basic embed properties
        self.assertEqual(embed.title, "📺 Weekly Stream Schedule")
        # Just check that the color exists and is a Color object
        self.assertIsInstance(embed.color, discord.Color)
        
        # Check that each day has a field
        day_fields = []
        for field in embed.fields:
            for day in self.cog.schedule.keys():
                if day in field.name:
                    day_fields.append(day)
                    break
        
        # Verify all days are included
        for day in self.cog.schedule.keys():
            self.assertIn(day, day_fields, f"Missing field for {day}")
            
        # Check for monthly event field
        monthly_fields = [field for field in embed.fields if "Monthly Special" in field.name]
        self.assertEqual(len(monthly_fields), 1, "Expected exactly one Monthly Special field")
        self.assertIn(self.cog.monthly_event, monthly_fields[0].value)
        

if __name__ == "__main__":
    unittest.main()