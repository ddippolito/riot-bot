#!/usr/bin/env python3
"""
Twitch Subscriber Export Script

This script fetches all subscribers from a Twitch channel and exports them to a CSV file.
Run this script on-demand from your local machine.

Usage:
    python scripts/export_subscribers.py

Requirements:
    - TWITCH_CLIENT_ID and TWITCH_CLIENT_SECRET environment variables
    - TWITCH_USERNAME environment variable
    - Channel must have subscriber data available via Twitch API

Output:
    - Creates subscribers_{username}_{timestamp}.csv in the current directory
    - CSV contains: username, display_name, subscription_tier, subscription_date
"""

import os
import sys
import csv
import requests
import datetime
from typing import List, Dict, Optional
from dotenv import load_dotenv

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Load environment variables from .env file
load_dotenv()

from utils.twitch_api import TwitchAPI


class SubscriberExporter:
    def __init__(self):
        # Load environment variables
        self.client_id = os.getenv('TWITCH_CLIENT_ID')
        self.client_secret = os.getenv('TWITCH_CLIENT_SECRET')
        self.username = os.getenv('TWITCH_USERNAME')
        self.user_access_token = os.getenv('TWITCH_USER_ACCESS_TOKEN')
        
        if not all([self.client_id, self.client_secret, self.username]):
            raise ValueError("Missing required environment variables: TWITCH_CLIENT_ID, TWITCH_CLIENT_SECRET, TWITCH_USERNAME")
        
        if not self.user_access_token:
            raise ValueError("Missing TWITCH_USER_ACCESS_TOKEN environment variable")
        
        # Initialize Twitch API client for getting broadcaster ID
        self.twitch = TwitchAPI(
            client_id=self.client_id,
            client_secret=self.client_secret
        )
        
        # Get broadcaster ID
        self.broadcaster_id = self.twitch.get_broadcaster_id(self.username)
        if not self.broadcaster_id:
            raise ValueError(f"Could not find broadcaster ID for username: {self.username}")
        
        print(f"Found broadcaster ID {self.broadcaster_id} for {self.username}")
        print(f"Using User Access Token for subscriber data access")

    def get_subscribers(self) -> List[Dict]:
        """Fetch all subscribers from the Twitch API using User Access Token"""
        subscribers = []
        cursor = None
        page = 1
        
        while True:
            print(f"Fetching subscribers page {page}...")
            
            url = "https://api.twitch.tv/helix/subscriptions"
            headers = {
                "Client-ID": self.client_id,
                "Authorization": f"Bearer {self.user_access_token}"
            }
            params = {
                "broadcaster_id": self.broadcaster_id,
                "first": 100  # Maximum per request
            }
            
            if cursor:
                params["after"] = cursor
            
            response = requests.get(url, headers=headers, params=params)
            
            if response.status_code == 401:
                print("❌ 401 Unauthorized: User Access Token may be expired or invalid")
                print("   Generate a new token with 'channel:read:subscriptions' scope")
                break
            elif response.status_code != 200:
                print(f"❌ Error fetching subscribers: {response.status_code} - {response.text}")
                break
            
            data = response.json()
            
            # Add subscribers from this page
            page_subscribers = data.get("data", [])
            subscribers.extend(page_subscribers)
            
            print(f"✅ Found {len(page_subscribers)} subscribers on page {page}")
            
            # Check if there are more pages
            pagination = data.get("pagination", {})
            cursor = pagination.get("cursor")
            
            if not cursor:
                break
                
            page += 1
        
        print(f"📊 Total subscribers found: {len(subscribers)}")
        return subscribers

    def export_to_csv(self, subscribers: List[Dict]) -> str:
        """Export subscribers to CSV file"""
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"subscribers_{self.username}_{timestamp}.csv"
        
        # Create exports directory if it doesn't exist
        exports_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'exports')
        os.makedirs(exports_dir, exist_ok=True)
        
        # Full path to the file
        filepath = os.path.join(exports_dir, filename)
        
        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['username', 'display_name', 'subscription_tier', 'subscription_date']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            # Write header
            writer.writeheader()
            
            # Write subscriber data
            for sub in subscribers:
                # Parse subscription date
                created_at = sub.get('created_at', '')
                if created_at:
                    # Convert from ISO format to readable date
                    try:
                        dt = datetime.datetime.fromisoformat(created_at.replace('Z', '+00:00'))
                        subscription_date = dt.strftime('%Y-%m-%d %H:%M:%S UTC')
                    except:
                        subscription_date = created_at
                else:
                    subscription_date = 'Unknown'
                
                writer.writerow({
                    'username': sub.get('user_login', ''),
                    'display_name': sub.get('user_name', ''),
                    'subscription_tier': sub.get('tier', ''),
                    'subscription_date': subscription_date
                })
        
        return filepath

    def run(self):
        """Main execution method"""
        try:
            print("Starting subscriber export...")
            
            # Fetch subscribers
            subscribers = self.get_subscribers()
            
            if not subscribers:
                print("No subscribers found.")
                return
            
            # Export to CSV
            filename = self.export_to_csv(subscribers)
            
            print(f"\n✅ Export complete!")
            print(f"📄 File saved: {filename}")
            print(f"👥 Total subscribers: {len(subscribers)}")
            
        except Exception as e:
            print(f"❌ Error: {e}")
            sys.exit(1)


if __name__ == "__main__":
    exporter = SubscriberExporter()
    exporter.run()