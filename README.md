# Discord Bot

A Discord bot with various commands and features, built using discord.py.

## Features

- `/hello` - A simple hello world command that responds with an embed
- `/schedule` - Displays weekly streaming schedule with upcoming dates and times

## Setup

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

4. **Run the bot**
   ```bash
   python main.py
   ```

## Development

### Project Structure

- `main.py` - Entry point and bot initialization
- `cogs/` - Command modules organized as cogs
  - `hello.py` - Hello world command implementation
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

## Bot Permissions

When adding the bot to a server, ensure it has the following permissions:
- Send Messages
- Embed Links
- Use Slash Commands
- Read Message History