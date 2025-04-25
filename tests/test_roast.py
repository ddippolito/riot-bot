import unittest
import discord
from unittest.mock import patch, MagicMock, mock_open

# Import our test utilities
from tests.test_utils import BotTestCase

# Import modules to test
from cogs.roast import RoastCog

class TestRoastCommands(BotTestCase):
    def setUp(self):
        # Call the parent setUp to initialize base mocks
        super().setUp()
        
        # Mock the yaml.safe_load method to return test data
        self.mock_roasts = {'roasts': ['Test roast 1', 'Test roast 2']}
        self.mock_incinerates = {'incinerates': ['Test incinerate 1', 'Test incinerate 2']}
        
        # Create mocked open and yaml.safe_load functions
        with patch('builtins.open', mock_open(read_data="dummy data")):
            with patch('yaml.safe_load', side_effect=[self.mock_roasts, self.mock_incinerates]):
                # Create the cog with mocked data sources
                self.cog = RoastCog(self.bot)
    
    def test_roast_command_configuration(self):
        """Test that the roast command is configured correctly"""
        # Get the command
        command = self.cog.roast_command
        
        # Verify command properties
        self.assertEqual(command.name, "roast")
        self.assertEqual(command.description, "Get roasted by the bot")
    
    def test_incinerate_command_configuration(self):
        """Test that the incinerate command is configured correctly"""
        # Get the command
        command = self.cog.incinerate_command
        
        # Verify command properties
        self.assertEqual(command.name, "incinerate")
        self.assertEqual(command.description, "Get intensely roasted (Twitch subscribers only)")
    
    def test_roast_loading(self):
        """Test that roasts are loaded correctly"""
        # Check that roasts were loaded from the mocked data
        self.assertEqual(len(self.cog.roasts), 2)
        self.assertEqual(self.cog.roasts[0], "Test roast 1")
        self.assertEqual(self.cog.roasts[1], "Test roast 2")
    
    def test_incinerate_loading(self):
        """Test that incinerate roasts are loaded correctly"""
        # Check that incinerate roasts were loaded from the mocked data
        self.assertEqual(len(self.cog.incinerates), 2)
        self.assertEqual(self.cog.incinerates[0], "Test incinerate 1")
        self.assertEqual(self.cog.incinerates[1], "Test incinerate 2")

if __name__ == "__main__":
    unittest.main()