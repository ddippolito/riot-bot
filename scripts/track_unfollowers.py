#!/usr/bin/env python3
"""
Twitch Unfollow Tracker

This script tracks followers of a Twitch channel and detects unfollows.
Requires setup_database.py to be run first.

Usage:
    python scripts/track_unfollowers.py

Features:
    - Detects new followers and unfollowers
    - Stores complete follower history in SQLite database
    - Generates reports of follower changes
    - Exports unfollow events to CSV
"""

import os
import sys
import sqlite3
import requests
import datetime
import csv
from typing import List, Dict, Tuple
from dotenv import load_dotenv

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Load environment variables from .env file
load_dotenv()

from utils.twitch_api import TwitchAPI
from dotenv import set_key


class UnfollowTracker:
    def __init__(self):
        # Load environment variables
        self.client_id = os.getenv('TWITCH_CLIENT_ID')
        self.client_secret = os.getenv('TWITCH_CLIENT_SECRET')
        self.username = os.getenv('TWITCH_USERNAME')
        self.user_access_token = os.getenv('TWITCH_USER_ACCESS_TOKEN')
        self.refresh_token = os.getenv('TWITCH_REFRESH_TOKEN')
        
        if not all([self.client_id, self.client_secret, self.username]):
            raise ValueError("Missing required environment variables: TWITCH_CLIENT_ID, TWITCH_CLIENT_SECRET, TWITCH_USERNAME")
        
        if not self.user_access_token:
            print("⚠️  TWITCH_USER_ACCESS_TOKEN not found.")
            print("   The followers endpoint requires a User Access Token with 'moderator:read:followers' scope")
            print("   You can use the same token from the subscriber script, or generate a new one with both scopes:")
            print("   - channel:read:subscriptions")
            print("   - moderator:read:followers")
            raise ValueError("Missing TWITCH_USER_ACCESS_TOKEN environment variable")
        
        # Try to validate and refresh token if needed
        self.user_access_token = self._ensure_valid_token()
        
        # Initialize Twitch API client for getting broadcaster ID
        self.twitch = TwitchAPI(
            client_id=self.client_id,
            client_secret=self.client_secret
        )
        
        # Get broadcaster ID
        self.broadcaster_id = self.twitch.get_broadcaster_id(self.username)
        if not self.broadcaster_id:
            raise ValueError(f"Could not find broadcaster ID for username: {self.username}")
        
        # Database path
        self.db_path = self._get_db_path()
        
        # Check if database exists
        if not os.path.exists(self.db_path):
            print("❌ Database not found! Please run setup first:")
            print("   python scripts/setup_database.py")
            sys.exit(1)
        
        print(f"🎯 Tracking followers for: {self.username}")
        print(f"📊 Broadcaster ID: {self.broadcaster_id}")
        print(f"🔑 Using User Access Token for follower data access")

    def _ensure_valid_token(self) -> str:
        """Validate current token and refresh if needed"""
        # First check if current token is valid
        headers = {'Authorization': f'Bearer {self.user_access_token}'}
        response = requests.get('https://id.twitch.tv/oauth2/validate', headers=headers)
        
        if response.status_code == 200:
            token_info = response.json()
            expires_in = token_info.get('expires_in', 0)
            if expires_in > 60:  # Token still valid for more than 1 minute
                return self.user_access_token
            print("⚠️  Token expiring soon, refreshing...")
        else:
            print("⚠️  Current token invalid, attempting refresh...")
        
        # Try to refresh using refresh token
        if self.refresh_token:
            new_token = self._refresh_token()
            if new_token:
                return new_token
        
        # If we get here, we couldn't refresh
        print("❌ Token expired and refresh failed!")
        print("   Please generate a new token manually:")
        print("   twitch token -u -s 'channel:read:subscriptions moderator:read:followers'")
        sys.exit(1)
    
    def _refresh_token(self) -> str:
        """Refresh the access token using the refresh token"""
        print("🔄 Refreshing access token...")
        
        response = requests.post('https://id.twitch.tv/oauth2/token', data={
            'grant_type': 'refresh_token',
            'refresh_token': self.refresh_token,
            'client_id': self.client_id,
            'client_secret': self.client_secret
        })
        
        if response.status_code == 200:
            token_data = response.json()
            new_access_token = token_data['access_token']
            new_refresh_token = token_data.get('refresh_token', self.refresh_token)
            
            # Update .env file
            env_path = '.env'
            set_key(env_path, 'TWITCH_USER_ACCESS_TOKEN', new_access_token)
            if new_refresh_token != self.refresh_token:
                set_key(env_path, 'TWITCH_REFRESH_TOKEN', new_refresh_token)
            
            print("✅ Token refreshed successfully!")
            return new_access_token
        else:
            print(f"❌ Failed to refresh token: {response.status_code}")
            print(f"   Response: {response.text}")
            return None

    def _get_db_path(self) -> str:
        """Get the path to the SQLite database file"""
        project_root = os.path.dirname(os.path.dirname(__file__))
        data_dir = os.path.join(project_root, 'data')
        return os.path.join(data_dir, 'followers.db')

    def get_current_followers(self) -> List[Dict]:
        """Fetch all current followers from Twitch API using User Access Token"""
        followers = []
        cursor = None
        page = 1
        
        print("🔄 Fetching current followers from Twitch...")
        
        while True:
            print(f"   📄 Fetching page {page}...")
            
            url = "https://api.twitch.tv/helix/channels/followers"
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
                print("❌ 401 Unauthorized: User Access Token may be expired or lacks required scope")
                print("   Required scope: 'moderator:read:followers'")
                print("   Generate a new token with the correct scope")
                return []
            elif response.status_code == 403:
                print("❌ 403 Forbidden: Token doesn't have permission to read followers")
                print("   Make sure the token has 'moderator:read:followers' scope")
                return []
            elif response.status_code != 200:
                print(f"❌ Error fetching followers: {response.status_code} - {response.text}")
                break
            
            data = response.json()
            
            # Add followers from this page
            page_followers = data.get("data", [])
            followers.extend(page_followers)
            
            print(f"   ✅ Found {len(page_followers)} followers on page {page}")
            
            # Check if there are more pages
            pagination = data.get("pagination", {})
            cursor = pagination.get("cursor")
            
            if not cursor or len(page_followers) == 0:
                break
                
            page += 1
        
        print(f"📊 Total current followers: {len(followers)}")
        return followers

    def update_database(self, current_followers: List[Dict]) -> Tuple[List[Dict], List[Dict]]:
        """Update database with current followers and detect changes"""
        current_time = datetime.datetime.now().isoformat()
        new_followers = []
        unfollowers = []
        
        # Convert current followers to a set of user IDs for fast lookup
        current_user_ids = {follower['user_id'] for follower in current_followers}
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Get previously known followers
            cursor.execute("SELECT user_id, username, display_name FROM followers WHERE is_following = 1")
            previous_followers = {row[0]: (row[1], row[2]) for row in cursor.fetchall()}
            previous_user_ids = set(previous_followers.keys())
            
            # Find new followers (in current but not in previous)
            new_user_ids = current_user_ids - previous_user_ids
            for follower in current_followers:
                if follower['user_id'] in new_user_ids:
                    new_followers.append(follower)
                    
                    # Add to followers table
                    cursor.execute('''
                        INSERT OR REPLACE INTO followers 
                        (user_id, username, display_name, followed_at, first_seen, is_following)
                        VALUES (?, ?, ?, ?, ?, 1)
                    ''', (
                        follower['user_id'],
                        follower['user_login'],
                        follower['user_name'],
                        follower['followed_at'],
                        current_time
                    ))
                    
                    # Add follow event
                    cursor.execute('''
                        INSERT INTO follow_events 
                        (user_id, username, display_name, event_type, event_time, followed_at)
                        VALUES (?, ?, ?, 'follow', ?, ?)
                    ''', (
                        follower['user_id'],
                        follower['user_login'],
                        follower['user_name'],
                        current_time,
                        follower['followed_at']
                    ))
            
            # Find unfollowers (in previous but not in current)
            unfollowed_user_ids = previous_user_ids - current_user_ids
            for user_id in unfollowed_user_ids:
                username, display_name = previous_followers[user_id]
                unfollowers.append({
                    'user_id': user_id,
                    'username': username,
                    'display_name': display_name
                })
                
                # Mark as not following
                cursor.execute('''
                    UPDATE followers SET is_following = 0 WHERE user_id = ?
                ''', (user_id,))
                
                # Add unfollow event
                cursor.execute('''
                    INSERT INTO follow_events 
                    (user_id, username, display_name, event_type, event_time)
                    VALUES (?, ?, ?, 'unfollow', ?)
                ''', (user_id, username, display_name, current_time))
            
            # Update existing followers (in case display names changed)
            for follower in current_followers:
                if follower['user_id'] in previous_user_ids:
                    cursor.execute('''
                        UPDATE followers 
                        SET username = ?, display_name = ?, is_following = 1
                        WHERE user_id = ?
                    ''', (
                        follower['user_login'],
                        follower['user_name'],
                        follower['user_id']
                    ))
            
            conn.commit()
        
        return new_followers, unfollowers

    def generate_report(self, new_followers: List[Dict], unfollowers: List[Dict]):
        """Generate and display a report of changes"""
        print("\n" + "="*60)
        print("📊 FOLLOWER CHANGE REPORT")
        print("="*60)
        print(f"🕐 Report Time: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()
        
        if new_followers:
            print(f"🎉 NEW FOLLOWERS ({len(new_followers)}):")
            for follower in new_followers:
                follow_date = datetime.datetime.fromisoformat(follower['followed_at'].replace('Z', '+00:00'))
                print(f"   ➕ {follower['user_name']} (@{follower['user_login']}) - followed {follow_date.strftime('%Y-%m-%d %H:%M')}")
        else:
            print("🎉 NEW FOLLOWERS: None")
        
        print()
        
        if unfollowers:
            print(f"😢 UNFOLLOWERS ({len(unfollowers)}):")
            for unfollower in unfollowers:
                print(f"   ➖ {unfollower['display_name']} (@{unfollower['username']})")
        else:
            print("😢 UNFOLLOWERS: None")
        
        print()
        
        # Get total stats
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM followers WHERE is_following = 1")
            current_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM followers")
            total_tracked = cursor.fetchone()[0]
        
        print(f"📈 STATISTICS:")
        print(f"   Current Followers: {current_count}")
        print(f"   Total Ever Tracked: {total_tracked}")
        print(f"   Net Change: {len(new_followers) - len(unfollowers):+d}")
        print("="*60)

    def export_unfollow_events(self) -> str:
        """Export unfollow events to CSV"""
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Create exports directory if it doesn't exist
        exports_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'exports')
        os.makedirs(exports_dir, exist_ok=True)
        
        filename = f"unfollow_events_{self.username}_{timestamp}.csv"
        filepath = os.path.join(exports_dir, filename)
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT user_id, username, display_name, event_type, event_time, followed_at
                FROM follow_events 
                ORDER BY event_time DESC
            ''')
            events = cursor.fetchall()
        
        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['user_id', 'username', 'display_name', 'event_type', 'event_time', 'followed_at']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            writer.writeheader()
            for event in events:
                writer.writerow({
                    'user_id': event[0],
                    'username': event[1],
                    'display_name': event[2],
                    'event_type': event[3],
                    'event_time': event[4],
                    'followed_at': event[5] or ''
                })
        
        print(f"📄 Events exported to: {filepath}")
        return filepath

    def run(self):
        """Main execution method"""
        try:
            print("🚀 Starting unfollow tracker...")
            
            # Fetch current followers
            current_followers = self.get_current_followers()
            
            if not current_followers:
                print("⚠️  No followers found. This might be an API issue or authentication problem.")
                return
            
            # Update database and detect changes
            new_followers, unfollowers = self.update_database(current_followers)
            
            # Generate report
            self.generate_report(new_followers, unfollowers)
            
            # Export events if there were any changes
            if new_followers or unfollowers:
                self.export_unfollow_events()
            
            print("✅ Tracking complete!")
            
        except Exception as e:
            print(f"❌ Error: {e}")
            sys.exit(1)


if __name__ == "__main__":
    tracker = UnfollowTracker()
    tracker.run()