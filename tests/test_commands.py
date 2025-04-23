import unittest
import discord

# Import our test utilities
from tests.test_utils import BotTestCase

# Import modules to test
from cogs.commands import CommandsCog

class TestCommandsCommand(BotTestCase):
    def setUp(self):
        # Call the parent setUp to initialize base mocks
        super().setUp()
        
        # Create the cog
        self.cog = CommandsCog(self.bot)
    
    def test_commands_command_configuration(self):
        """Test that the commands command is configured correctly"""
        # Get the command
        command = self.cog.list_commands
        
        # Verify command properties
        self.assertEqual(command.name, "commands")
        self.assertEqual(command.description, "View all available commands")

if __name__ == "__main__":
    unittest.main()