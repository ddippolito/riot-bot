# Discord Bot

A Discord bot with various commands and features, built using discord.py.

## Features

- `/schedule` - Displays weekly streaming schedule with upcoming dates and times
  - Can automatically fetch your schedule from Twitch (optional)

## Setup

### Local Development

1. **Clone the repository**

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   Create a `.env` file in the root directory with the following content:
   ```
   DISCORD_BOT_TOKEN=your_discord_bot_token
   ```

4. **Set up Twitch API (Optional)**
   
   To fetch your schedule from Twitch:
   
   a. Create a Twitch Developer Application:
      - Go to [dev.twitch.tv/console/apps](https://dev.twitch.tv/console/apps)
      - Click "Register Your Application"
      - Set a name for your app
      - Set OAuth Redirect URL to `http://localhost` (not used but required)
      - Set Category to "Application Integration"
      - Get your Client ID and generate a Client Secret
   
   b. Add to your `.env` file:
   ```
   TWITCH_ENABLED=true
   TWITCH_CLIENT_ID=your_twitch_client_id
   TWITCH_CLIENT_SECRET=your_twitch_client_secret
   TWITCH_USERNAME=your_twitch_username
   ```

5. **Run the bot**
   ```bash
   python main.py
   ```

6. **Run tests (optional)**
   ```bash
   python run_tests.py
   ```

### Deployment on Railway

1. **Create a Railway account** at [railway.app](https://railway.app/)

2. **Create a new project** from your GitHub repository

3. **Set environment variables** 
   - Open your project settings in Railway
   - Add the `DISCORD_BOT_TOKEN` environment variable with your Discord bot token
   - Ensure the variable name is exactly `DISCORD_BOT_TOKEN`
   - Optional: Add Twitch API integration variables:
     - `TWITCH_ENABLED=true`
     - `TWITCH_CLIENT_ID=your_twitch_client_id`
     - `TWITCH_CLIENT_SECRET=your_twitch_client_secret`
     - `TWITCH_USERNAME=your_twitch_username`

4. **Deploy the app**
   - Railway will automatically deploy your app when you push to the repository
   - You can also manually trigger a deployment from the Railway dashboard

5. **Check logs for errors**
   - If your bot doesn't start, check the logs in the Railway dashboard
   - Look for messages about environment variables or token loading

## Development

### Project Structure

- `main.py` - Entry point and bot initialization
- `cogs/` - Command modules organized as cogs
  - `schedule.py` - Streaming schedule command implementation
- `utils/` - Utility modules
  - `config.py` - Configuration and environment management
  - `embeds.py` - Reusable embed formatting utilities
- Additional modules will be added as the project grows

### Adding New Commands

1. Create a new cog file in the `cogs` directory
2. Define your commands using the `@app_commands.command()` decorator
3. Create a `setup` function to register the cog with the bot

Example cog template:
```python
import discord
from discord import app_commands
from discord.ext import commands

class MyCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @app_commands.command(name="mycommand", description="Description of my command")
    async def my_command(self, interaction: discord.Interaction):
        await interaction.response.send_message("Hello from my command!")

async def setup(bot):
    await bot.add_cog(MyCog(bot))
```

### Testing

The bot includes a simple test suite to verify functionality:

1. **Test Structure**
   - Tests are located in the `tests/` directory
   - Each command/feature has its own test file named `test_*.py`
   - Common test utilities are available in `tests/test_utils.py`

2. **Running Tests**
   - Run all tests with: `python run_tests.py`
   - Run specific tests with: `python -m unittest tests.test_schedule`

For examples of how to write tests, see the existing test files in the `tests/` directory.

## Bot Permissions

When adding the bot to a server, ensure it has the following permissions:
- Send Messages
- Embed Links
- Use Slash Commands
- Read Message History


## JUST HAVING FUN WITH NONNO
