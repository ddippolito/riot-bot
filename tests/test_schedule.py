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
        
    def _startup_log(self, authenticate):
        """Run the startup check with a fake Twitch client and return what was printed"""
        import asyncio, io
        from contextlib import redirect_stdout
        from unittest.mock import MagicMock
        self.cog.twitch_enabled = True
        self.cog.twitch = MagicMock()
        self.cog.twitch.authenticate = authenticate
        out = io.StringIO()
        with redirect_stdout(out):
            asyncio.run(self.cog.cog_load())
        return out.getvalue()

    def test_startup_logs_twitch_auth_ok(self):
        """Startup logs OK when Twitch accepts the credentials"""
        self.assertIn("Twitch auth OK", self._startup_log(lambda: True))

    def test_startup_logs_twitch_auth_failed(self):
        """Startup logs FAILED when Twitch rejects the credentials"""
        self.assertIn("Twitch auth FAILED", self._startup_log(lambda: False))

    def test_startup_logs_twitch_auth_failed_on_network_error(self):
        """Startup logs FAILED and does not crash when Twitch cannot be reached"""
        def boom():
            raise ConnectionError("no network")
        log = self._startup_log(boom)
        self.assertIn("Twitch auth FAILED: ConnectionError", log)

    def test_startup_skips_check_when_twitch_disabled(self):
        """No check and no log line when Twitch is switched off"""
        import asyncio, io
        from contextlib import redirect_stdout
        self.cog.twitch_enabled = False
        out = io.StringIO()
        with redirect_stdout(out):
            asyncio.run(self.cog.cog_load())
        self.assertEqual(out.getvalue(), "")

    def test_embed_creation(self):
        """Test that the embed is created with the right data"""
        # Get the default schedule from the fallback
        schedule = self.cog.fallback_schedule
        
        # Create the embed directly (with monthly event enabled)
        embed = EmbedBuilder.create_schedule_embed(
            schedule, 
            self.cog.monthly_event,
            show_monthly_event=True
        )
        
        # Check basic embed properties
        self.assertEqual(embed.title, "📺 Weekly Stream Schedule")
        # Just check that the color exists and is a Color object
        self.assertIsInstance(embed.color, discord.Color)
        
        # Check that each day has a field
        day_fields = []
        for field in embed.fields:
            for day in schedule.keys():
                if day in field.name:
                    day_fields.append(day)
                    break
        
        # Verify all days are included
        for day in schedule.keys():
            self.assertIn(day, day_fields, f"Missing field for {day}")
            
        # Check for monthly event field
        monthly_fields = [field for field in embed.fields if "MONTHLY SPECIAL EVENT" in field.name]
        self.assertEqual(len(monthly_fields), 1, "Expected exactly one Monthly Special field")
        self.assertIn(self.cog.monthly_event, monthly_fields[0].value)
    
    def test_embed_creation_without_monthly_event(self):
        """Test that the embed is created without monthly event when disabled"""
        # Get the default schedule from the fallback
        schedule = self.cog.fallback_schedule
        
        # Create the embed with monthly event disabled
        embed = EmbedBuilder.create_schedule_embed(
            schedule, 
            self.cog.monthly_event,
            show_monthly_event=False
        )
        
        # Check basic embed properties
        self.assertEqual(embed.title, "📺 Weekly Stream Schedule")
        self.assertIsInstance(embed.color, discord.Color)
        
        # Check that each day has a field
        day_fields = []
        for field in embed.fields:
            for day in schedule.keys():
                if day in field.name:
                    day_fields.append(day)
                    break
        
        # Verify all days are included
        for day in schedule.keys():
            self.assertIn(day, day_fields, f"Missing field for {day}")
            
        # Check that NO monthly event field exists
        monthly_fields = [field for field in embed.fields if "MONTHLY SPECIAL EVENT" in field.name]
        self.assertEqual(len(monthly_fields), 0, "Monthly event field should not exist when disabled")
        

if __name__ == "__main__":
    unittest.main()