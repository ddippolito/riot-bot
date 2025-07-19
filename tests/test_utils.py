import sys
import os
import unittest

# Add the parent directory to the path to make imports work properly
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Simple mock objects for testing

class MockBot:
    """A simple mock Discord bot for testing"""
    def __init__(self, name="TestBot"):
        self.user = MockUser(name)
        self.guilds = []

class MockUser:
    """A simple mock Discord user for testing"""
    def __init__(self, name="TestUser"):
        self.name = name
        self.mention = f"@{name}"
        self.id = 123456789

class MockGuild:
    """A simple mock Discord guild for testing"""
    def __init__(self, name="Test Guild"):
        self.name = name
        self.id = 987654321

class MockChannel:
    """A simple mock Discord channel for testing"""
    def __init__(self, name="test-channel"):
        self.name = name
        self.id = 456789123

class MockInteraction:
    """A simple mock Discord interaction for testing"""
    def __init__(self, user=None, guild=None, channel=None):
        self.user = user or MockUser()
        self.guild = guild or MockGuild()
        self.channel = channel or MockChannel()
        self.response = MockInteractionResponse()

class MockInteractionResponse:
    """A simple mock for interaction responses"""
    def __init__(self):
        self.sent_messages = []
        self.sent_embeds = []
    
    async def send_message(self, content=None, embed=None, **kwargs):
        self.sent_messages.append(content)
        if embed:
            self.sent_embeds.append(embed)
        return True

# Base test case class
class BotTestCase(unittest.TestCase):
    """Base test case with common Discord bot test utilities"""
    def setUp(self):
        """Set up common test objects"""
        self.bot = MockBot()
        self.user = MockUser()
        self.guild = MockGuild()
        self.channel = MockChannel()
        self.interaction = MockInteraction(self.user, self.guild, self.channel)


class TestConfig(unittest.TestCase):
    """Test configuration loading and environment variables"""
    
    def test_dnd_oneshot_enabled_default(self):
        """Test that DND_ONESHOT_ENABLED defaults to True"""
        # Mock os.getenv to return None (not set)
        import unittest.mock
        from utils.config import Config
        
        with unittest.mock.patch('os.getenv') as mock_getenv:
            def getenv_side_effect(key, default=None):
                if key == 'DISCORD_BOT_TOKEN':
                    return 'test_token'
                elif key == 'DND_ONESHOT_ENABLED':
                    return default  # Returns 'true' (the default)
                else:
                    return default
            
            mock_getenv.side_effect = getenv_side_effect
            
            config = Config()
            self.assertTrue(config.dnd_oneshot_enabled)
    
    def test_dnd_oneshot_enabled_true(self):
        """Test that DND_ONESHOT_ENABLED=true works correctly"""
        import unittest.mock
        from utils.config import Config
        
        with unittest.mock.patch('os.getenv') as mock_getenv:
            def getenv_side_effect(key, default=None):
                if key == 'DISCORD_BOT_TOKEN':
                    return 'test_token'
                elif key == 'DND_ONESHOT_ENABLED':
                    return 'true'
                else:
                    return default
            
            mock_getenv.side_effect = getenv_side_effect
            
            config = Config()
            self.assertTrue(config.dnd_oneshot_enabled)
    
    def test_dnd_oneshot_enabled_false(self):
        """Test that DND_ONESHOT_ENABLED=false works correctly"""
        import unittest.mock
        from utils.config import Config
        
        with unittest.mock.patch('os.getenv') as mock_getenv:
            def getenv_side_effect(key, default=None):
                if key == 'DISCORD_BOT_TOKEN':
                    return 'test_token'
                elif key == 'DND_ONESHOT_ENABLED':
                    return 'false'
                else:
                    return default
            
            mock_getenv.side_effect = getenv_side_effect
            
            config = Config()
            self.assertFalse(config.dnd_oneshot_enabled)