# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Discord bot built with discord.py (v2.3+) that provides entertainment and utility commands for Discord servers. The bot uses a cog-based architecture for modular command organization and includes integration with the Twitch API for schedule fetching and follower tracking.

## Development Commands

### Running the Bot
```bash
python main.py
```

### Running Tests
```bash
# Run all tests
python run_tests.py

# Run specific test module
python -m unittest tests.test_schedule
python -m unittest tests.test_commands
python -m unittest tests.test_roast
python -m unittest tests.test_twitch_api
```

### Testing Twitch Integration
```bash
python test_twitch.py
```

### Database Setup
```bash
# Set up followers database (required for tracking scripts)
python scripts/setup_database.py
```

## Architecture

### Core Structure
- **main.py**: Bot initialization and event loop management. Uses commands.Bot with async cog loading
- **cogs/**: Discord command modules using the Cog pattern
  - `commands.py`: General bot commands (`/commands`)
  - `schedule.py`: Streaming schedule commands (`/schedule`, `/next`)
  - `roast.py`: Entertainment roast commands (`/roast`, `/incinerate`)
  - `autoreact.py`: Auto-reaction event listener for specific users/channels
- **utils/**: Shared utilities and configuration
  - `config.py`: Environment variable loading and fallback configuration
  - `embeds.py`: Standardized embed formatting functions
  - `twitch_api.py`: Twitch API client with OAuth2 authentication
- **data/**: YAML configuration files and SQLite databases
  - `followers.db`: SQLite database for follower tracking
  - `roasts.yaml`: Roast messages configuration
  - `incinerate.yaml`: Premium incinerate messages configuration
- **scripts/**: Standalone utility scripts for Twitch data management

### Key Design Patterns
1. **Cog-based Architecture**: Commands are organized into cogs for modularity
2. **Environment Configuration**: All secrets and configuration via .env file
3. **Async/Await Pattern**: All Discord interactions are asynchronous
4. **Error Handling**: Commands use interaction.response with error embeds
5. **Database Access**: SQLite with direct connection management (no ORM)

### Testing Architecture
- Custom AsyncTestLoader in `run_tests.py` handles async test methods
- Tests use mock interactions and bot instances
- Each cog has corresponding test file in `tests/`

## Environment Variables

Required in `.env`:
- `DISCORD_BOT_TOKEN`: Discord bot authentication token

Optional Twitch integration:
- `TWITCH_ENABLED`: Set to "true" to enable Twitch API
- `TWITCH_CLIENT_ID`: Twitch application client ID
- `TWITCH_CLIENT_SECRET`: Twitch application secret
- `TWITCH_USERNAME`: Twitch channel username for schedule fetching

Optional for scripts (follower/subscriber tracking):
- `TWITCH_USER_ACCESS_TOKEN`: User access token with required scopes
- `TWITCH_REFRESH_TOKEN`: Refresh token for automatic token renewal

Optional D&D feature:
- `DND_ONESHOT_ENABLED`: Set to "true" to show monthly D&D one-shot info in schedule

## Adding New Features

### Creating a New Cog
1. Create file in `cogs/` directory
2. Define class inheriting from `commands.Cog`
3. Implement `async def setup(bot)` function
4. Use `@app_commands.command()` decorator for slash commands
5. Create corresponding test file in `tests/test_*.py`

### Database Operations
- Followers use SQLite with tables: followers, follow_events
- Always use context managers for database connections
- Check `scripts/setup_database.py` for schema

### Discord Embeds
- Use `utils.embeds` functions for consistent formatting
- Standard colors: Blue (0x00a8ff) for info, Green (0x00ff00) for success, Red (0xff0000) for errors

## Available Bot Commands

### General Commands
- `/commands` - View all available commands with descriptions (separates regular and subscriber-only commands)
- `/schedule` - View the weekly streaming schedule (fetches from Twitch if enabled, falls back to config)
- `/next` - View the next upcoming stream with Discord timestamp

### Entertainment Commands
- `/roast [user]` - Get roasted by the bot (targets mentioned user or self)
- `/incinerate [user]` - Get intensely roasted (Twitch subscribers only, requires target user)

### Event Listeners (Automatic)
- **Auto-react**: Automatically reacts to messages from specific users in specific channels (configurable via environment variables)

## Utility Scripts

Standalone scripts in `scripts/` for Twitch data management. These run locally, not as part of the bot.

### Follower Tracking
```bash
# Initialize the followers database (run once)
python scripts/setup_database.py

# Track followers and detect unfollows
python scripts/track_unfollowers.py
```

**Required environment variables:**
- `TWITCH_CLIENT_ID`, `TWITCH_CLIENT_SECRET`, `TWITCH_USERNAME`
- `TWITCH_USER_ACCESS_TOKEN` with `moderator:read:followers` scope
- `TWITCH_REFRESH_TOKEN` (optional, for auto-refresh)

### Data Export Scripts
```bash
# Export subscribers to CSV
python scripts/export_subscribers.py

# Export followers to CSV
python scripts/export_followers_csv.py

# Export subscribers to CSV (alternate)
python scripts/export_subscribers_csv.py

# Export VIPs to CSV
python scripts/export_vips_csv.py
```

**Output:** CSV files are saved to `exports/` directory with timestamped filenames.

## Testing Strategy

### Test Architecture
The bot uses a comprehensive testing approach with custom utilities for Discord bot testing:

1. **Custom Async Test Loader** (`run_tests.py`)
   - Handles async test methods with event loop management
   - Automatically discovers and runs all test files
   - Provides proper async context for Discord.py testing

2. **Mock Objects** (`tests/test_utils.py`)
   - `MockBot`: Simulates Discord bot instance
   - `MockUser`, `MockGuild`, `MockChannel`: Simulate Discord entities
   - `MockInteraction`: Simulates slash command interactions
   - `MockInteractionResponse`: Captures bot responses for assertions

3. **Base Test Class** (`BotTestCase`)
   - Provides pre-configured mock objects
   - Standard setup for Discord interaction testing
   - Reusable across all cog tests

### Testing Patterns

1. **Async Command Testing**
   - Tests wrapped with async runners
   - Mock interactions to simulate Discord commands
   - Verify embed contents and response messages

2. **Configuration Testing**
   - Mocks environment variables with `unittest.mock.patch`
   - Tests different configuration scenarios
   - Validates fallback behaviors

3. **Database Testing**
   - Uses temporary SQLite databases for isolation
   - Sets up test data in `setUp()` method
   - Cleans up temp files in `tearDown()`

### Writing New Tests

For new cog tests:
```python
from tests.test_utils import BotTestCase

class TestMyCog(BotTestCase):
    def setUp(self):
        super().setUp()
        self.cog = MyCog(self.bot)

    async def test_my_command(self):
        await self.cog.my_command(self.interaction)
        # Assert on self.interaction.response.sent_messages
```

For database-dependent tests:
- Create temporary database in `setUp()`
- Patch database path methods
- Clean up temp files in `tearDown()`

## Database Architecture

### SQLite Database

The bot uses SQLite for persistent follower tracking data.

#### Followers Database (`data/followers.db`)

**Tables:**
- `followers`: Current follower state
  - `user_id` (PRIMARY KEY): Twitch user ID
  - `username` (TEXT): Twitch username
  - `display_name` (TEXT): Display name
  - `followed_at` (TEXT): Original follow timestamp from Twitch
  - `first_seen` (TEXT): When first detected by tracker
  - `is_following` (INTEGER): Current follow status (1 = following, 0 = unfollowed)

- `follow_events`: Event history for tracking changes
  - `id` (PRIMARY KEY): Auto-incrementing ID
  - `user_id` (TEXT): Twitch user ID
  - `username` (TEXT): Twitch username
  - `display_name` (TEXT): Display name
  - `event_type` (TEXT): 'follow' or 'unfollow'
  - `event_time` (TEXT): When the event was detected
  - `followed_at` (TEXT): Original follow date from Twitch

**Indexes:**
- `idx_follow_events_time`: Fast time-based queries
- `idx_follow_events_user`: Fast user lookups
- `idx_followers_following`: Fast filtering by follow status

### Database Management
- **No ORM**: Direct SQLite connections for simplicity
- **Context Managers**: Always use `with sqlite3.connect()` for auto-cleanup
- **Connection per Operation**: New connection for each database operation (no pooling)
- **Data Directory**: All databases stored in `data/` folder (gitignored)

## Deployment Strategy (Railway)

### Overview
The bot is deployed on [Railway](https://railway.app), a modern platform-as-a-service that provides automatic deployments from GitHub with zero-config builds. All code changes go through automated testing via GitHub Actions before deployment.

### CI/CD Pipeline

#### GitHub Actions Testing
**Workflow**: `.github/workflows/test.yml`

Automated tests run on:
- Push to `main` or `develop` branches
- All pull requests targeting `main`

**Test Environment**:
- **OS**: Ubuntu latest
- **Python**: 3.11
- **Caching**: pip dependencies cached for faster runs
- **Environment Variables**: Mock values set for CI
  - `DISCORD_BOT_TOKEN=test_token_for_ci`
  - `TWITCH_ENABLED=false`
  - `DND_ONESHOT_ENABLED=true`

**Process**:
1. Tests must pass before merging to main
2. Failed tests block deployment to Railway
3. All test files in `tests/` directory are executed

### Railway Configuration

#### 1. Project Setup
- **Deployment Type**: Worker (not web service)
- **Procfile**: `worker: python main.py`
- **Auto-deploy**: Enabled from main/master branch
- **Build Command**: Auto-detected (pip install -r requirements.txt)
- **Python Version**: Auto-detected from runtime

#### 2. Environment Variables (Required)
Set in Railway dashboard under "Variables":
```
DISCORD_BOT_TOKEN=your_bot_token_here
```

Optional variables for features:
```
# Twitch Integration
TWITCH_ENABLED=true
TWITCH_CLIENT_ID=your_client_id
TWITCH_CLIENT_SECRET=your_secret
TWITCH_USERNAME=your_twitch_username

# Auto-react Feature
AUTO_REACT_ENABLED=true
RIOT_QUEEN_ID=discord_user_id
AUTO_REACT_CHANNEL_ID=discord_channel_id
FLIP_EMOTE=<emoji>

# D&D Feature
DND_ONESHOT_ENABLED=true
```

#### 3. Deployment Process
1. **GitHub Integration**: Connect Railway to GitHub repository
2. **Automatic Builds**: Every push triggers a new deployment
3. **Zero Downtime**: New deployments replace old ones seamlessly
4. **Rollback**: Can revert to previous deployments if needed

#### 4. Monitoring & Debugging
- **Logs**: View real-time logs in Railway dashboard
- **Metrics**: Monitor memory and CPU usage
- **Restart**: Manual restart available in dashboard
- **Health**: Bot connection status visible in logs

### Local vs Production Differences
1. **Environment Variables**: Production uses Railway variables, local uses `.env`
2. **Database Persistence**: Railway provides persistent storage across deployments
3. **Auto-restart**: Railway automatically restarts crashed processes
4. **Resource Limits**: Based on Railway plan (free tier available)

### Deployment Workflow
1. **Development**: Create feature branch from `main`
2. **Testing**: Push changes, create PR to `main`
3. **CI Validation**: GitHub Actions runs all tests automatically
4. **Review**: PR can only be merged if tests pass
5. **Deployment**: Merge to `main` triggers Railway deployment

### Pre-Deployment Checklist
Before creating a PR:
- [ ] Test locally with `python main.py`
- [ ] Run tests with `python run_tests.py`
- [ ] Verify new features have corresponding tests
- [ ] Check `requirements.txt` for new dependencies
- [ ] Update documentation if needed

Before merging PR:
- [ ] GitHub Actions tests pass (required)
- [ ] Review Railway environment variables match needs
- [ ] Ensure databases are initialized (persisted in Railway)

### Common Deployment Issues
1. **Bot not starting**: Check DISCORD_BOT_TOKEN in Railway variables
2. **Commands not working**: Wait for Discord command sync (can take up to 1 hour)
3. **Database errors**: Ensure data directory exists and has write permissions
4. **Import errors**: Verify all dependencies in requirements.txt
