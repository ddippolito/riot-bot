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
            color=color,
            timestamp=datetime.datetime.now()
        )
        return embed
    
    @staticmethod
    def create_hello_embed(user):
        """Create a hello world embed for a specific user"""
        embed = discord.Embed(
            title="Hello World!",
            description=f"Welcome, {user.mention}! This is a custom embed from your bot.",
            color=discord.Color.green(),
            timestamp=datetime.datetime.now()
        )
        
        # Add fields and footer
        embed.add_field(
            name="Command Usage", 
            value="You've successfully used the `/hello` command!", 
            inline=False
        )
        embed.set_footer(text=f"Requested by {user.name}")
        
        return embed
    
    @staticmethod
    def create_schedule_embed(schedule, monthly_event):
        """Create an embed showing the streaming schedule"""
        # Create a base embed
        embed = discord.Embed(
            title="📺 Weekly Stream Schedule",
            description="Here's when I'll be streaming this week!",
            color=discord.Color.purple(),
            timestamp=datetime.datetime.now()
        )
        
        # Get current day and date info
        today = datetime.datetime.now()
        current_day_name = today.strftime("%A")
        
        # Add each streaming day as a field
        for day_name, details in schedule.items():
            # Calculate the date for the next occurrence of this day
            current_weekday = today.weekday()
            target_weekday = list(calendar.day_name).index(day_name)
            days_ahead = (target_weekday - current_weekday) % 7
            
            # If it's today but the stream is over, show next week's date
            if days_ahead == 0 and today.hour >= 20:  # 8pm is the latest end time
                days_ahead = 7
                
            next_date = today + datetime.timedelta(days=days_ahead)
            date_str = next_date.strftime("%d %b")
            
            # Format value with stream details
            value = f"**{details['game']}**\n{details['start']} - {details['end']} {details['timezone']}\n📅 {date_str}"
            
            # Highlight today's stream if applicable
            if day_name == current_day_name and today.hour < 20:
                name = f"TODAY - {day_name}"
                value = f"**{value}**"
            else:
                name = day_name
                
            embed.add_field(name=name, value=value, inline=False)
        
        # Add the monthly event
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
        
        embed.add_field(
            name="🎲 Monthly Special",
            value=f"**{monthly_event}**\n📅 {last_sunday_str}",
            inline=False
        )
        
        # Add footer
        embed.set_footer(text="All times in UK timezone (GMT/BST)")
        
        return embed