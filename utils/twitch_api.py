import os
import requests
import datetime
import json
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
        
        # Sort segments by start time
        schedule.sort(key=lambda x: x.get("start_time", ""))
        
        for segment in schedule:
            # Parse start and end time
            start_time = datetime.datetime.fromisoformat(segment["start_time"].replace("Z", "+00:00"))
            end_time = datetime.datetime.fromisoformat(segment["end_time"].replace("Z", "+00:00"))
            
            # Convert to UK time
            uk_tz = datetime.timezone(datetime.timedelta(hours=1))  # BST, use 0 for GMT
            start_time_uk = start_time.astimezone(uk_tz)
            end_time_uk = end_time.astimezone(uk_tz)
            
            # Get day of week name
            day_name = start_time_uk.strftime("%A")
            
            # Format times in 12-hour format
            start_str = start_time_uk.strftime("%I%p").lower().lstrip("0")
            end_str = end_time_uk.strftime("%I%p").lower().lstrip("0")
            
            # Get segment details
            title = segment.get("title", "Untitled Stream")
            category = segment.get("category", {}).get("name", "")
            
            # Add to formatted schedule
            if day_name not in formatted_schedule:
                formatted_schedule[day_name] = {
                    "game": category or title,
                    "start": start_str,
                    "end": end_str,
                    "timezone": "UK time"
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
