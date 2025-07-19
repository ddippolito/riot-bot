# Testing Twitch API Integration

This guide will walk you through setting up and testing the Twitch API integration for your Discord bot's schedule command.

## Prerequisites

1. A Twitch account with a schedule set up
2. A Discord bot token 
3. Twitch Developer credentials

## Step 1: Create a Twitch Developer Application

1. Go to [Twitch Developer Console](https://dev.twitch.tv/console/apps)
2. Click "Register Your Application"
3. Fill in the required fields:
   - **Name**: Your bot name (e.g., "Discord Schedule Bot")
   - **OAuth Redirect URLs**: `http://localhost` (not actually used, but required)
   - **Category**: Choose "Application Integration"
4. Click "Create"
5. On the next page, click "Manage" next to your new application
6. Click "New Secret" to generate a client secret
7. Save both the **Client ID** and **Client Secret** - you'll need these for the bot

## Step 2: Set Up Your Environment Variables

Edit the `.env` file in your bot's root directory and add the following:

```
# Discord Bot Token
DISCORD_BOT_TOKEN=your_discord_bot_token

# Twitch API Integration
TWITCH_ENABLED=true
TWITCH_CLIENT_ID=your_twitch_client_id_here
TWITCH_CLIENT_SECRET=your_twitch_client_secret_here
TWITCH_USERNAME=your_twitch_username_here
```

Replace the placeholder values with your actual credentials:
- `TWITCH_CLIENT_ID`: Client ID from the Twitch Developer Console
- `TWITCH_CLIENT_SECRET`: Client Secret from the Twitch Developer Console
- `TWITCH_USERNAME`: Your Twitch channel username (case sensitive)

## Step 3: Set Up Your Twitch Schedule

For testing, make sure you have at least one scheduled stream on Twitch:

1. Go to [Twitch Creator Dashboard](https://dashboard.twitch.tv/)
2. Navigate to "Channel" → "Schedule"
3. Add a scheduled stream with:
   - Title
   - Category/Game
   - Start date and time
   - Duration
4. Save your schedule

## Step 4: Testing in Local Environment

### A. Testing the Twitch API Module Independently

Create a simple test script to check if the Twitch API module works:

1. Create a file called `test_twitch.py` in your bot's root directory:

```python
import os
from dotenv import load_dotenv
from utils.twitch_api import TwitchAPI

# Load environment variables
load_dotenv()

# Get credentials from .env
client_id = os.getenv('TWITCH_CLIENT_ID')
client_secret = os.getenv('TWITCH_CLIENT_SECRET')
twitch_username = os.getenv('TWITCH_USERNAME')

print(f"Testing Twitch API with username: {twitch_username}")

# Create Twitch API client
twitch = TwitchAPI(client_id, client_secret)

# Authenticate
print("Authenticating with Twitch...")
success = twitch.authenticate()
print(f"Authentication {'successful' if success else 'failed'}")

if success:
    # Get broadcaster ID
    print(f"Getting broadcaster ID for {twitch_username}...")
    broadcaster_id = twitch.get_broadcaster_id(twitch_username)
    print(f"Broadcaster ID: {broadcaster_id}")
    
    if broadcaster_id:
        # Get schedule
        print("Getting channel schedule...")
        schedule = twitch.get_channel_schedule(broadcaster_id)
        print(f"Found {len(schedule)} scheduled segments")
        
        # Print details of each schedule segment
        for i, segment in enumerate(schedule):
            print(f"\nSegment {i+1}:")
            print(f"  Title: {segment.get('title', 'No title')}")
            print(f"  Category: {segment.get('category', {}).get('name', 'No category')}")
            print(f"  Start Time: {segment.get('start_time', 'No start time')}")
            print(f"  End Time: {segment.get('end_time', 'No end time')}")
            
        # Format schedule for Discord
        print("\nFormatting schedule for Discord...")
        formatted = twitch.format_schedule_for_discord(schedule)
        print(f"Formatted schedule by day ({len(formatted)} days):")
        for day, details in formatted.items():
            print(f"  {day}: {details['game']} ({details['start']} - {details['end']})")
```

2. Run the test script:

```bash
python test_twitch.py
```

3. Check the output. If everything is working correctly, you should see:
   - Successful authentication
   - A valid broadcaster ID
   - Your scheduled streams listed with proper details
   - The formatted schedule showing days of the week with games and times

### B. Testing the Bot's Schedule Command

1. Start the bot:

```bash
python main.py
```

2. In your Discord server, use the `/schedule` command
3. The bot should respond with an embed showing your Twitch schedule
4. Check that the "Source: Twitch" appears in the footer to confirm it's using Twitch data

## Troubleshooting

### Common Issues:

1. **Authentication Failure**
   - Double-check your Client ID and Client Secret
   - Make sure they are copied correctly without extra spaces
   - Try regenerating the Client Secret and updating your .env file

2. **No Broadcaster ID Found**
   - Verify your Twitch username is correct and exactly matches your channel name
   - Twitch usernames are case-sensitive in the API

3. **Empty Schedule**
   - Confirm you have streams scheduled on Twitch
   - Note that past streams or streams that have already started won't appear
   - Check if your schedule is set to public on Twitch

4. **Incorrect Time Display**
   - The bot converts Twitch's UTC times to UK time
   - This is hardcoded to UK time (GMT/BST) in the current implementation

### Enabling Debug Logs:

If you need more detailed logs, add the following to your code before testing:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## After Testing

Once you've confirmed everything works:

1. Update the environment variables on your deployment platform (like Railway)
2. Deploy the latest code
3. Test again on the deployed version

## Additional Notes

- The schedule is cached for 1 hour to reduce API calls to Twitch
- If the API call fails, the bot will use the fallback schedule defined in config.py
- Each Twitch Developer Application has a rate limit (30 requests per minute per client ID)
- Cancelled streams are automatically filtered out from the schedule
- Streams are displayed in order starting with the current day of the week
- The embed includes spacers between days for better readability
- The monthly special event is highlighted at the bottom

## Customizing the Display

If you want to customize the visual appearance of the schedule:

1. The `utils/embeds.py` file contains the formatting for the embed
2. The `utils/twitch_api.py` file handles fetching and processing the Twitch schedule data

Some things you might want to customize:
- Time format (currently showing as 4pm - 8pm)
- Day ordering (currently showing today first, then the rest of the week)
- Timezone display (currently hardcoded to UK time)
- Colors and styling of the embed