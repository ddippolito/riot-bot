#!/usr/bin/env python3
"""
Database Setup Script

This script initializes the SQLite database for follower tracking.
Run this once before using the unfollow tracker.

Usage:
    python scripts/setup_database.py
"""

import os
import sqlite3
import sys

def get_db_path() -> str:
    """Get the path to the SQLite database file"""
    project_root = os.path.dirname(os.path.dirname(__file__))
    data_dir = os.path.join(project_root, 'data')
    os.makedirs(data_dir, exist_ok=True)
    return os.path.join(data_dir, 'followers.db')

def init_database(db_path: str):
    """Initialize the SQLite database with required tables"""
    print(f"📋 Setting up database at: {db_path}")
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        # Table for current followers
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS followers (
                user_id TEXT PRIMARY KEY,
                username TEXT NOT NULL,
                display_name TEXT NOT NULL,
                followed_at TEXT NOT NULL,
                first_seen TEXT NOT NULL,
                is_following INTEGER DEFAULT 1
            )
        ''')
        
        # Table for follow/unfollow events
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS follow_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                username TEXT NOT NULL,
                display_name TEXT NOT NULL,
                event_type TEXT NOT NULL,  -- 'follow' or 'unfollow'
                event_time TEXT NOT NULL,
                followed_at TEXT  -- Original follow date from Twitch
            )
        ''')
        
        # Indexes for faster queries
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_follow_events_time ON follow_events(event_time)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_follow_events_user ON follow_events(user_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_followers_following ON followers(is_following)')
        
        conn.commit()
        
        # Get table info
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        print("✅ Database setup complete!")
        print(f"📊 Tables created: {', '.join([table[0] for table in tables])}")
        
        # Show current stats
        cursor.execute("SELECT COUNT(*) FROM followers")
        follower_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM follow_events")
        event_count = cursor.fetchone()[0]
        
        print(f"📈 Current data:")
        print(f"   Followers tracked: {follower_count}")
        print(f"   Events recorded: {event_count}")

def main():
    try:
        db_path = get_db_path()
        init_database(db_path)
        print("\n🎯 Ready to start tracking followers!")
        print("   Run: python scripts/track_unfollowers.py")
        
    except Exception as e:
        print(f"❌ Error setting up database: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()