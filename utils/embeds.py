import discord
import calendar
import datetime

class EmbedBuilder:
    """Utility class to create consistently styled embeds"""

    @staticmethod
    def create_basic_embed(title, description, color=discord.Color.blue()):
        """Create a basic embed with title, description and color"""
        embed = discord.Embed(
            title=title,
            description=description,
            color=color
        )
        # Set timestamp manually
        embed.timestamp = datetime.datetime.now()
        return embed

    @staticmethod
    def create_next_stream_embed(stream_info, day_name, date_str):
        """Create an embed showing only the next upcoming stream"""
        embed = discord.Embed(
            title="📺 Next Stream",
            description="Here's the next upcoming stream!",
            color=discord.Color.purple()
        )
        # Set timestamp manually
        embed.timestamp = datetime.datetime.now()
        
        # Format the stream information
        time_str = f"{stream_info['start']} - {stream_info['end']}"
        
        # Add the field with stream details
        embed.add_field(
            name=f"📆 {day_name} • {date_str}",
            value=f"**{stream_info['game']}**\n{time_str} UK time",
            inline=False
        )
        
        return embed

    @staticmethod
    def create_next_stream_embed_with_timestamp(stream_data):
        """Create an embed showing the next upcoming stream with Discord timestamp"""
        embed = discord.Embed(
            title="📺 Next Stream",
            description="Here's the next upcoming stream!",
            color=discord.Color.purple()
        )
        # Set timestamp manually
        embed.timestamp = datetime.datetime.now()
        
        # Add the field with stream details using Discord timestamp
        embed.add_field(
            name=f"🎮 {stream_data['game']}",
            value=f"**{stream_data['title']}**\n"
                  f"📅 {stream_data['discord_timestamp']}\n"
                  f"⏰ {stream_data['discord_timestamp_relative']}",
            inline=False
        )
        
        return embed
        
    @staticmethod
    def create_schedule_embed(schedule, monthly_event, show_monthly_event=True):
        """Create an embed showing the streaming schedule"""
        # Create a base embed
        embed = discord.Embed(
            title="📺 Weekly Stream Schedule",
            description="Here's when I'll be streaming this week!",
            color=discord.Color.purple()
        )
        # Set timestamp manually
        embed.timestamp = datetime.datetime.now()

        # Get current day and date info
        today = datetime.datetime.now()
        current_day_name = today.strftime("%A")

        # Add header for stream times
        embed.description += "\n\n**All times in UK timezone (GMT/BST)**"

        # Sort the schedule by day of week order (starting with today)
        day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        today_index = day_order.index(today.strftime("%A"))
        # Reorder days so today comes first, followed by the rest of the week
        ordered_days = day_order[today_index:] + day_order[:today_index]

        # Smaller spacer at the top - use an HAIR SPACE character (smaller than ZWS)
        embed.add_field(name="\u200a", value="\u200a", inline=False)

        # Add each streaming day as a field, in order
        for day_name in ordered_days:
            if day_name not in schedule:
                continue

            details = schedule[day_name]

            # Format time in a cleaner way
            time_str = f"{details['start']} - {details['end']}"

            # Use date from the details if available, otherwise calculate it
            if 'date' in details:
                date_str = details['date']
            else:
                # Calculate the date for the next occurrence of this day
                current_weekday = today.weekday()
                target_weekday = day_order.index(day_name)
                days_ahead = (target_weekday - current_weekday) % 7

                # If it's today but the stream is over, show next week's date
                if days_ahead == 0 and today.hour >= 20:  # 8pm is the latest end time
                    days_ahead = 7

                next_date = today + datetime.timedelta(days=days_ahead)
                date_str = next_date.strftime("%d %b")

            # Format value with stream details - cleaner layout
            value = f"**{details['game']}**\n{time_str} • {date_str}"

            # Highlight today's stream if applicable
            if day_name == today.strftime("%A") and today.hour < 20:
                name = f"⭐ TODAY - {day_name}"
                value = f"{value}"
            else:
                name = f"{day_name}"

            embed.add_field(name=name, value=value, inline=False)

            # Even smaller spacer - Hair Space character 
            embed.add_field(name="\u200a", value="", inline=False)

        # Add the monthly event as a special highlight (if enabled)
        if show_monthly_event:
            # Calculate the last Sunday of the current month
            year = today.year
            month = today.month
            last_day = calendar.monthrange(year, month)[1]
            last_sunday = None

            for day in range(last_day, 0, -1):
                date = datetime.date(year, month, day)
                if date.weekday() == 6:  # Sunday is 6 in Python's datetime
                    last_sunday = date
                    break

            last_sunday_str = last_sunday.strftime("%d %b") if last_sunday else "TBD"

            # Add a smaller divider before the monthly event
            embed.add_field(
                name="\u200a\u200a",
                value="",
                inline=False
            )

            # Special formatting for the monthly event
            embed.add_field(
                name="🎲 MONTHLY SPECIAL EVENT",
                value=f"**{monthly_event}**\n{last_sunday_str}",
                inline=False
            )

        return embed
