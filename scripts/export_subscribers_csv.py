#!/usr/bin/env python3
"""
Export Twitch Subscribers to CSV

This script exports all current subscribers from Twitch to a CSV file.
Requires a Twitch User Access Token with 'channel:read:subscriptions' scope.

Setup:
1. Go to https://dev.twitch.tv/console/apps
2. Create or select your application
3. Generate a User Access Token with scope: channel:read:subscriptions
4. Add to your .env file:
   TWITCH_USER_ACCESS_TOKEN=your_user_token_here

Usage:
    python scripts/export_subscribers_csv.py
"""

import os
import sys
import csv
import datetime
import requests
from typing import List, Dict, Optional

def get_env_config() -> tuple[str, str, str]:
    """Get configuration from environment variables"""
    # Try to load from .env file
    env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
    if os.path.exists(env_path):
        from dotenv import load_dotenv
        load_dotenv(env_path)

    client_id = os.getenv('TWITCH_CLIENT_ID')
    user_token = os.getenv('TWITCH_USER_ACCESS_TOKEN')
    broadcaster_id = os.getenv('TWITCH_BROADCASTER_ID')

    return client_id, user_token, broadcaster_id

def get_broadcaster_id(client_id: str, user_token: str, username: str) -> Optional[str]:
    """Get broadcaster ID from username"""
    url = "https://api.twitch.tv/helix/users"
    headers = {
        "Client-ID": client_id,
        "Authorization": f"Bearer {user_token}"
    }
    params = {"login": username}

    response = requests.get(url, headers=headers, params=params)

    if response.status_code == 200:
        data = response.json()
        if data.get("data"):
            return data["data"][0]["id"]

    print(f"❌ Failed to get broadcaster ID: {response.status_code}")
    return None

def fetch_all_subscribers(client_id: str, user_token: str, broadcaster_id: str) -> List[Dict]:
    """Fetch all subscribers using pagination"""
    url = "https://api.twitch.tv/helix/subscriptions"
    headers = {
        "Client-ID": client_id,
        "Authorization": f"Bearer {user_token}"
    }

    all_subscribers = []
    cursor = None

    print("📡 Fetching subscribers from Twitch...")

    while True:
        params = {
            "broadcaster_id": broadcaster_id,
            "first": 100  # Max per request
        }

        if cursor:
            params["after"] = cursor

        response = requests.get(url, headers=headers, params=params)

        if response.status_code != 200:
            print(f"❌ API Error: {response.status_code}")
            print(f"Response: {response.text}")
            break

        data = response.json()
        subscribers = data.get("data", [])

        if not subscribers:
            break

        all_subscribers.extend(subscribers)
        print(f"   Fetched {len(all_subscribers)} subscribers so far...")

        # Check for pagination
        pagination = data.get("pagination", {})
        cursor = pagination.get("cursor")

        if not cursor:
            break

    return all_subscribers

def export_subscribers_to_csv(subscribers: List[Dict]) -> str:
    """Export subscribers to CSV file"""
    # Create exports directory if it doesn't exist
    exports_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'exports')
    os.makedirs(exports_dir, exist_ok=True)

    # Generate filename with timestamp
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"subscribers_{timestamp}.csv"
    filepath = os.path.join(exports_dir, filename)

    # Write to CSV
    with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = [
            'user_id',
            'user_login',
            'user_name',
            'tier',
            'is_gift',
            'gifter_id',
            'gifter_login',
            'gifter_name'
        ]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        writer.writeheader()
        for sub in subscribers:
            writer.writerow({
                'user_id': sub.get('user_id', ''),
                'user_login': sub.get('user_login', ''),
                'user_name': sub.get('user_name', ''),
                'tier': sub.get('tier', ''),
                'is_gift': 'Yes' if sub.get('is_gift') else 'No',
                'gifter_id': sub.get('gifter_id', ''),
                'gifter_login': sub.get('gifter_login', ''),
                'gifter_name': sub.get('gifter_name', '')
            })

    return filepath

def main():
    print("🔍 Twitch Subscribers CSV Export")
    print("=" * 50)

    # Get configuration
    client_id, user_token, broadcaster_id = get_env_config()

    # Validate configuration
    if not client_id:
        print("❌ Missing TWITCH_CLIENT_ID in environment variables")
        print("   Add it to your .env file")
        sys.exit(1)

    if not user_token:
        print("❌ Missing TWITCH_USER_ACCESS_TOKEN in environment variables")
        print()
        print("To get a user access token:")
        print("1. Go to: https://dev.twitch.tv/console/apps")
        print("2. Select your app or create one")
        print("3. Add OAuth Redirect URL: http://localhost")
        print("4. Generate User Access Token with scope: channel:read:subscriptions")
        print("5. Add to .env file: TWITCH_USER_ACCESS_TOKEN=your_token_here")
        print()
        print("Quick token generator: https://twitchtokengenerator.com/")
        sys.exit(1)

    # Get broadcaster ID if not provided
    if not broadcaster_id:
        username = os.getenv('TWITCH_USERNAME')
        if not username:
            print("❌ Missing TWITCH_BROADCASTER_ID or TWITCH_USERNAME")
            sys.exit(1)

        broadcaster_id = get_broadcaster_id(client_id, user_token, username)
        if not broadcaster_id:
            sys.exit(1)

    print(f"📺 Broadcaster ID: {broadcaster_id}")

    # Fetch subscribers
    subscribers = fetch_all_subscribers(client_id, user_token, broadcaster_id)

    if not subscribers:
        print("⚠️  No subscribers found!")
        print("   Make sure your token has the correct scope: channel:read:subscriptions")
        sys.exit(1)

    # Export to CSV
    print(f"💾 Exporting {len(subscribers)} subscribers to CSV...")
    filepath = export_subscribers_to_csv(subscribers)

    print()
    print(f"✅ Success! Exported {len(subscribers)} subscribers")
    print(f"📁 File: {os.path.abspath(filepath)}")

    # Show tier breakdown
    tier_counts = {}
    for sub in subscribers:
        tier = sub.get('tier', 'Unknown')
        tier_counts[tier] = tier_counts.get(tier, 0) + 1

    print()
    print("📊 Subscription Tiers:")
    for tier, count in sorted(tier_counts.items()):
        print(f"   Tier {tier}: {count} subs")

    # Show gift breakdown
    gifted = sum(1 for sub in subscribers if sub.get('is_gift'))
    print(f"   Gifted: {gifted} subs")

if __name__ == "__main__":
    main()
