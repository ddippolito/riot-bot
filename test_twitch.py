import os
import datetime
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
            print(f"  Is Canceled (flag): {segment.get('is_canceled', False)}")
            print(f"  Canceled Until: {segment.get('canceled_until')}")
            print(f"  Is Recurring: {segment.get('is_recurring', False)}")
            # Print all properties to understand what data we have
            print(f"  All properties: {segment.keys()}")
            
        # Format schedule for Discord
        print("\nFormatting schedule for Discord...")
        formatted = twitch.format_schedule_for_discord(schedule)
        print(f"Formatted schedule by day ({len(formatted)} days):")
        
        # Print formatted schedule in the order of days
        day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        for day in day_order:
            if day in formatted:
                details = formatted[day]
                print(f"  {day}: {details['game']} ({details['start']} - {details['end']})")
                
        # Log any cancelled streams we skipped
        cancelled_segments = [s for s in schedule if s.get('is_canceled', False) or s.get('canceled_until') is not None]
        if cancelled_segments:
            print(f"\nSkipped {len(cancelled_segments)} cancelled streams:")
            cancelled_days = set()
            for segment in cancelled_segments:
                title = segment.get('title', 'Unknown')
                start_time = datetime.datetime.fromisoformat(segment["start_time"].replace("Z", "+00:00"))
                
                # Convert to UK time for consistent day naming
                uk_tz = datetime.timezone(datetime.timedelta(hours=1))
                start_time_uk = start_time.astimezone(uk_tz)
                day = start_time_uk.strftime("%A")
                
                cancelled_days.add(day)
                cancel_reason = "is_canceled flag" if segment.get('is_canceled', False) else "canceled_until not null"
                print(f"  {day}: {title} (Reason: {cancel_reason})")
            
            print(f"\nDays completely removed from schedule due to cancellations: {', '.join(sorted(cancelled_days))}")
    else:
        print("Failed to get broadcaster ID. Check your Twitch username.")
else:
    print("Authentication failed. Check your Client ID and Client Secret.")