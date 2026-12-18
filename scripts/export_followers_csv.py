#!/usr/bin/env python3
"""
Export Twitch Followers to CSV

This script exports all current followers from the database to a CSV file.
Requires the followers database to be set up and populated first.

Usage:
    python scripts/export_followers_csv.py

    # Export only currently following users
    python scripts/export_followers_csv.py --current-only

    # Export all users ever tracked
    python scripts/export_followers_csv.py --all
"""

import os
import sys
import sqlite3
import csv
import datetime
import argparse

def get_db_path() -> str:
    """Get the path to the SQLite database file"""
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(project_root, 'data')
    return os.path.join(data_dir, 'followers.db')

def export_followers_to_csv(current_only: bool = True) -> str:
    """Export followers to CSV file"""
    db_path = get_db_path()

    # Check if database exists
    if not os.path.exists(db_path):
        print("❌ Database not found! Please run setup and tracking first:")
        print("   1. python scripts/setup_database.py")
        print("   2. python scripts/track_unfollowers.py")
        sys.exit(1)

    # Create exports directory if it doesn't exist
    exports_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'exports')
    os.makedirs(exports_dir, exist_ok=True)

    # Generate filename with timestamp
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    status = "current" if current_only else "all"
    filename = f"followers_{status}_{timestamp}.csv"
    filepath = os.path.join(exports_dir, filename)

    # Query database
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()

        if current_only:
            query = '''
                SELECT user_id, username, display_name, followed_at, first_seen, is_following
                FROM followers
                WHERE is_following = 1
                ORDER BY followed_at DESC
            '''
            print("📊 Exporting current followers only...")
        else:
            query = '''
                SELECT user_id, username, display_name, followed_at, first_seen, is_following
                FROM followers
                ORDER BY followed_at DESC
            '''
            print("📊 Exporting all tracked followers...")

        cursor.execute(query)
        followers = cursor.fetchall()

    if not followers:
        print("⚠️  No followers found in database!")
        print("   Run: python scripts/track_unfollowers.py")
        return None

    # Write to CSV
    with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['user_id', 'username', 'display_name', 'followed_at', 'first_seen', 'is_following']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        writer.writeheader()
        for follower in followers:
            writer.writerow({
                'user_id': follower[0],
                'username': follower[1],
                'display_name': follower[2],
                'followed_at': follower[3],
                'first_seen': follower[4],
                'is_following': 'Yes' if follower[5] == 1 else 'No'
            })

    print(f"✅ Exported {len(followers)} followers to: {filepath}")
    print(f"📁 File location: {os.path.abspath(filepath)}")

    return filepath

def main():
    parser = argparse.ArgumentParser(
        description='Export Twitch followers to CSV',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  Export current followers:
    python scripts/export_followers_csv.py
    python scripts/export_followers_csv.py --current-only

  Export all tracked users (including unfollowers):
    python scripts/export_followers_csv.py --all
        """
    )

    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        '--current-only',
        action='store_true',
        default=True,
        help='Export only currently following users (default)'
    )
    group.add_argument(
        '--all',
        action='store_true',
        help='Export all users ever tracked, including unfollowers'
    )

    args = parser.parse_args()

    # Determine which export mode to use
    current_only = not args.all

    export_followers_to_csv(current_only=current_only)

if __name__ == "__main__":
    main()
