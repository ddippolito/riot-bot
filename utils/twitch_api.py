import os
import requests
import datetime
import json
import calendar
import time
from typing import Dict, List, Optional, Tuple

class TwitchAPI:
    """Client for interacting with the Twitch API"""

    def __init__(self, client_id: str, client_secret: str, broadcaster_id: Optional[str] = None):
        """Initialize the Twitch API client

        Args:
            client_id: Twitch client ID
            client_secret: Twitch client secret
            broadcaster_id: Twitch broadcaster ID (optional)
        """
        self.client_id = client_id
        self.client_secret = client_secret
        self.broadcaster_id = broadcaster_id
        self.access_token = None
        self.token_expires_at = datetime.datetime.now()

    def authenticate(self) -> bool:
        """Get an access token from the Twitch API

        Returns:
            bool: True if authentication was successful
        """
        url = "https://id.twitch.tv/oauth2/token"
        params = {
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "grant_type": "client_credentials"
        }

        response = requests.post(url, params=params)

        if response.status_code == 200:
            data = response.json()
            self.access_token = data["access_token"]
            # Set token expiration (subtract 60 seconds to be safe)
            expires_in = data["expires_in"] - 60
            self.token_expires_at = datetime.datetime.now() + datetime.timedelta(seconds=expires_in)
            return True
        else:
            print(f"Authentication failed: {response.status_code} - {response.text}")
            return False

    def ensure_authenticated(self) -> bool:
        """Ensure that we have a valid access token

        Returns:
            bool: True if we have a valid token
        """
        if not self.access_token or datetime.datetime.now() > self.token_expires_at:
            return self.authenticate()
        return True

    def get_broadcaster_id(self, username: str) -> Optional[str]:
        """Get the broadcaster ID for a username

        Args:
            username: Twitch username

        Returns:
            str: Broadcaster ID or None if not found
        """
        if not self.ensure_authenticated():
            return None

        url = "https://api.twitch.tv/helix/users"
        headers = {
            "Client-ID": self.client_id,
            "Authorization": f"Bearer {self.access_token}"
        }
        params = {"login": username}

        response = requests.get(url, headers=headers, params=params)

        if response.status_code == 200:
            data = response.json()
            if data["data"]:
                return data["data"][0]["id"]

        print(f"Failed to get broadcaster ID: {response.status_code} - {response.text}")
        return None

    def get_channel_schedule(self, broadcaster_id: Optional[str] = None) -> List[Dict]:
        """Get the channel schedule from Twitch

        Args:
            broadcaster_id: Broadcaster ID (defaults to self.broadcaster_id)

        Returns:
            list: List of scheduled segments or empty list if failed
        """
        if not broadcaster_id:
            broadcaster_id = self.broadcaster_id

        if not broadcaster_id:
            print("No broadcaster ID provided")
            return []

        if not self.ensure_authenticated():
            return []

        url = "https://api.twitch.tv/helix/schedule"
        headers = {
            "Client-ID": self.client_id,
            "Authorization": f"Bearer {self.access_token}"
        }
        params = {"broadcaster_id": broadcaster_id}

        response = requests.get(url, headers=headers, params=params)

        if response.status_code == 200:
            data = response.json()
            if "data" in data and "segments" in data["data"]:
                return data["data"]["segments"]
            return []

        print(f"Failed to get channel schedule: {response.status_code} - {response.text}")
        return []

    def format_schedule_for_discord(self, schedule: List[Dict]) -> Dict[str, Dict]:
        """Format Twitch schedule segments for Discord display

        Args:
            schedule: List of Twitch schedule segments

        Returns:
            dict: Formatted schedule by day of week
        """
        formatted_schedule = {}

        # Track which days have cancelled streams to fully exclude them
        cancelled_days = set()

        # Sort segments by start time
        schedule.sort(key=lambda x: x.get("start_time", ""))

        # First pass: identify cancelled streams and their days
        for segment in schedule:
            # Check if stream is cancelled
            if segment.get("is_canceled", False) or segment.get("canceled_until") is not None:
                # Parse dates to identify which day is cancelled
                start_time = datetime.datetime.fromisoformat(segment["start_time"].replace("Z", "+00:00"))
                # Convert to UK time
                uk_tz = datetime.timezone(datetime.timedelta(hours=1))  # BST, use 0 for GMT
                start_time_uk = start_time.astimezone(uk_tz)
                # Get day name
                day_name = start_time_uk.strftime("%A")
                # Add to cancelled days set
                cancelled_days.add(day_name)
                print(f"Skipping cancelled stream for {day_name}: {segment.get('title', 'Unknown')}")
        
        if cancelled_days:
            print(f"Days that will be removed from schedule due to cancellations: {', '.join(sorted(cancelled_days))}")
        
        # Second pass: add only non-cancelled streams
        for segment in schedule:
            # Skip if already identified as cancelled
            if segment.get("is_canceled", False) or segment.get("canceled_until") is not None:
                continue
                
            # Parse date to get day
            start_time = datetime.datetime.fromisoformat(segment["start_time"].replace("Z", "+00:00"))
            uk_tz = datetime.timezone(datetime.timedelta(hours=1))
            start_time_uk = start_time.astimezone(uk_tz)
            day_name = start_time_uk.strftime("%A")
            
            # Skip if this day is in the cancelled days set
            if day_name in cancelled_days:
                # Already logged in the first pass, no need to log again
                continue
                
            # End time is already parsed above, but we need it for formatting
            end_time = datetime.datetime.fromisoformat(segment["end_time"].replace("Z", "+00:00"))
            end_time_uk = end_time.astimezone(uk_tz)

            # Format times in cleaner format (just hour - no leading zeros)
            start_str = start_time_uk.strftime("%I%p").lower().lstrip("0")
            end_str = end_time_uk.strftime("%I%p").lower().lstrip("0")

            # Get segment details
            title = segment.get("title", "Untitled Stream")
            category = segment.get("category", {}).get("name", "")

            game_title = category or title

            # Truncate very long game titles
            if len(game_title) > 30:
                game_title = game_title[:27] + "..."

            # Add to formatted schedule
            if day_name not in formatted_schedule:
                formatted_schedule[day_name] = {
                    "game": game_title,
                    "start": start_str,
                    "end": end_str,
                    "timezone": "UK time",
                    "date": start_time_uk.strftime("%d %b"),  # Store date for sorting later
                    "timestamp": start_time_uk  # Store full timestamp for sorting
                }

        return formatted_schedule

    def get_formatted_schedule(self, username: Optional[str] = None) -> Tuple[Dict[str, Dict], bool]:
        """Get a formatted schedule ready for Discord display

        Args:
            username: Twitch username (optional if broadcaster_id is set)

        Returns:
            tuple: (formatted schedule dict, success flag)
        """
        # If username is provided, get broadcaster_id
        if username and not self.broadcaster_id:
            self.broadcaster_id = self.get_broadcaster_id(username)
            if not self.broadcaster_id:
                return {}, False

        # Get channel schedule
        schedule = self.get_channel_schedule()
        if not schedule:
            return {}, False

        # Format for Discord
        formatted_schedule = self.format_schedule_for_discord(schedule)
        return formatted_schedule, True

    def get_next_stream_with_timestamp(self, username: Optional[str] = None) -> Tuple[Optional[Dict], bool]:
        """Get the next upcoming stream with Discord timestamp formatting
        
        Args:
            username: Twitch username (optional if broadcaster_id is set)
            
        Returns:
            tuple: (next stream data with discord timestamp, success flag)
        """
        # If username is provided, get broadcaster_id
        if username and not self.broadcaster_id:
            self.broadcaster_id = self.get_broadcaster_id(username)
            if not self.broadcaster_id:
                return None, False

        # Get channel schedule
        schedule = self.get_channel_schedule()
        if not schedule:
            return None, False

        # Find the next upcoming stream
        now = datetime.datetime.now(datetime.timezone.utc)
        
        for segment in schedule:
            # Parse the start time
            start_time_str = segment["start_time"]
            start_time = datetime.datetime.fromisoformat(start_time_str.replace("Z", "+00:00"))
            
            # If this stream is in the future, it's our next stream
            if start_time > now:
                # Convert to Unix timestamp for Discord
                unix_timestamp = int(calendar.timegm(start_time.timetuple()))
                
                # Get stream details
                title = segment.get("title", "Untitled Stream")
                category = segment.get("category", {}).get("name", "")
                game_title = category or title
                
                return {
                    "title": title,
                    "game": game_title,
                    "start_time": start_time_str,
                    "unix_timestamp": unix_timestamp,
                    "discord_timestamp": f"<t:{unix_timestamp}:F>",
                    "discord_timestamp_relative": f"<t:{unix_timestamp}:R>"
                }, True
        
        # No upcoming streams found
        return None, False
