# Riot Bot - Discord Bot Project Context

## Overview
Riot Bot is a Discord bot built with discord.py featuring streaming schedule management, roasting commands, and Twitch integration. The bot supports both regular and subscriber-only features with role-based permissions.

## Project Structure

### Core Files
- `main.py` - Entry point, bot initialization, cog loading, and error handling
- `requirements.txt` - Python dependencies (discord.py, python-dotenv, pytest, requests, pyyaml)
- `Procfile` - Railway deployment configuration

### Directory Structure
```
riot-bot/
├── main.py                 # Bot entry point
├── requirements.txt        # Dependencies
├── Procfile               # Deployment config
├── cogs/                  # Command modules (Discord cogs)
│   ├── schedule.py        # Streaming schedule commands
│   ├── commands.py        # Command listing functionality
│   ├── roast.py          # Roasting commands with role checks
│   └── autoreact.py      # Auto-reaction functionality
├── utils/                 # Utility modules
│   ├── config.py         # Environment config management
│   ├── embeds.py         # Discord embed builders
│   └── twitch_api.py     # Twitch API integration
├── data/                 # Data files
│   ├── roasts.yaml       # Regular roast messages
│   └── incinerate.yaml   # Premium roast messages (subscribers only)
└── tests/                # Test suite
    ├── test_commands.py
    ├── test_roast.py
    ├── test_schedule.py
    ├── test_twitch_api.py
    └── test_utils.py
```

## Key Components

### Bot Architecture (`main.py:22-57`)
- Uses discord.py commands framework with slash commands
- Automatic cog loading from `cogs/` directory
- Custom Bot class with setup_hook for initialization
- Sets "watching for commands" status

### Configuration Management (`utils/config.py`)
- Environment variable loading with `.env` support
- Required: `DISCORD_BOT_TOKEN`
- Optional Twitch integration: `TWITCH_ENABLED`, `TWITCH_CLIENT_ID`, `TWITCH_CLIENT_SECRET`, `TWITCH_USERNAME`
- Fallback schedule for when Twitch API unavailable
- Subscriber role name: "Sbarbatelli"

### Commands

#### Schedule Commands (`cogs/schedule.py`)
- `/schedule` - Shows weekly streaming schedule with dates
- `/next` - Shows next upcoming stream
- Twitch API integration with 1-hour caching
- Fallback to hardcoded schedule if API fails
- UK timezone support (GMT/BST)
- Smart date calculation and "today" highlighting

#### General Commands (`cogs/commands.py`)
- `/commands` - Lists all available commands, separating regular and subscriber commands

#### Roasting Commands (`cogs/roast.py`)
- `/roast [user]` - Public roasting command, loads from `data/roasts.yaml`
- `/incinerate [user]` - Subscriber-only premium roasts from `data/incinerate.yaml`
- Role-based permission checking for subscribers
- Extensive debugging logging for role verification

### Utilities

#### Embed Builder (`utils/embeds.py`)
- Consistent Discord embed styling
- Schedule embed with day ordering (today first)
- Next stream embed formatting
- Automatic timestamp addition

#### Twitch API Client (`utils/twitch_api.py`)
- OAuth2 client credentials authentication
- Channel schedule fetching
- Schedule formatting for Discord display
- Cancelled stream detection and filtering
- UK timezone conversion

## Environment Variables

### Required
- `DISCORD_BOT_TOKEN` - Discord bot token

### Optional (Twitch Integration)
- `TWITCH_ENABLED=true` - Enable Twitch API features
- `TWITCH_CLIENT_ID` - Twitch application client ID
- `TWITCH_CLIENT_SECRET` - Twitch application client secret
- `TWITCH_USERNAME` - Target Twitch username for schedule fetching

### Optional (Bot Behavior)
- `EMOTE` - Custom emote (default: `<a:riot_an:1300887950816448512>`)

## Data Files

### Roasts (`data/roasts.yaml`)
- 73 general roast messages for `/roast` command
- Variety of humor styles from mild to edgy
- YAML format with `roasts:` array

### Incinerate (`data/incinerate.yaml`)
- Premium roast messages for subscribers only
- Accessed via `/incinerate` command with role verification

## Role-Based Features
- Subscriber role name: "Sbarbatelli" (`utils/config.py:28`)
- `/incinerate` command restricted to subscribers
- Role checking with detailed logging (`cogs/roast.py:82-114`)

## Deployment
- Railway platform support via `Procfile`
- Environment variable configuration in Railway dashboard
- Automatic deployment on git push

## Testing
- Test suite in `tests/` directory
- Run with `python run_tests.py`
- Coverage for commands, roasts, schedule, Twitch API, and utilities

## Development Guidelines

### Adding New Commands
1. Create new cog in `cogs/` directory
2. Use `@app_commands.command()` decorator for slash commands
3. Include `async def setup(bot):` function
4. Follow existing embed styling patterns

### Code Patterns
- Error handling with try/catch and fallbacks
- Deferred responses for long-running operations
- Consistent embed styling via `EmbedBuilder`
- Configuration access via `config` singleton
- Role-based permission checking for premium features

### Key Dependencies
- `discord.py>=2.3.0` - Discord API wrapper
- `python-dotenv>=1.0.0` - Environment variable loading
- `requests>=2.28.2` - HTTP requests for Twitch API
- `pyyaml>=6.0` - YAML data file parsing
- `pytest>=7.3.1` - Testing framework

## File References for Quick Navigation
- Bot startup: `main.py:59-77`
- Config loading: `utils/config.py:4-40`
- Schedule logic: `cogs/schedule.py:38-88`
- Twitch API: `utils/twitch_api.py:209-231`
- Role checking: `cogs/roast.py:82-114`
- Embed creation: `utils/embeds.py:44-141`