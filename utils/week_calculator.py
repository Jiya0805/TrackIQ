"""Utility functions for week calculations"""
from datetime import date, timedelta
import calendar

def parse_month_name(month_name):
    """Parse month name like 'January 2025' to get year and month number"""
    try:
        month_map = {
            'january': 1, 'february': 2, 'march': 3, 'april': 4,
            'may': 5, 'june': 6, 'july': 7, 'august': 8,
            'september': 9, 'october': 10, 'november': 11, 'december': 12,
            'jan': 1, 'feb': 2, 'mar': 3, 'apr': 4,
            'jun': 6, 'jul': 7, 'aug': 8, 'sep': 9,
            'oct': 10, 'nov': 11, 'dec': 12
        }
        
        parts = month_name.lower().strip().split()
        if len(parts) >= 2:
            month_str = parts[0]
            year_str = parts[-1]
            
            if month_str in month_map and year_str.isdigit():
                return int(year_str), month_map[month_str]
        
        # Try parsing with datetime
        from datetime import datetime
        for fmt in ['%B %Y', '%b %Y', '%m/%Y', '%Y-%m']:
            try:
                dt = datetime.strptime(month_name.strip(), fmt)
                return dt.year, dt.month
            except:
                continue
        
        today = date.today()
        return today.year, today.month
    except:
        today = date.today()
        return today.year, today.month

def get_weeks_in_month(year, month):
    """Calculate all weeks (Monday to Sunday) that fall in the given month"""
    first_day = date(year, month, 1)
    last_day_num = calendar.monthrange(year, month)[1]
    last_day = date(year, month, last_day_num)
    
    first_day_weekday = first_day.weekday()
    week_start = first_day - timedelta(days=first_day_weekday)
    
    weeks = []
    current_week_start = week_start
    
    while current_week_start <= last_day:
        week_end = current_week_start + timedelta(days=6)
        
        if week_end >= first_day and current_week_start <= last_day:
            weeks.append({
                'start': current_week_start,
                'end': week_end,
                'week_num': len(weeks) + 1
            })
        
        current_week_start += timedelta(days=7)
        
        if current_week_start.year > year or (current_week_start.year == year and current_week_start.month > month + 1):
            break
    
    return weeks

