from supabase import create_client
from datetime import date, datetime, timedelta

SUPABASE_URL = "https://wdqwwlekmsjlngfguxdh.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6IndkcXd3bGVrbXNqbG5nZmd1eGRoIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjUwMTYxMjUsImV4cCI6MjA4MDU5MjEyNX0.6a06VdFl3-qFfZHrEtWM1SAZTvBsKn_uNZTNRZbvsrA"

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

# ==================== MONTHS ====================
def create_month(month_name, main_goal, focus_theme):
    """Create a new month with goal and focus theme"""
    data = {
        "month_name": month_name,
        "main_goal": main_goal,
        "focus_theme": focus_theme,
        "created_at": str(date.today())
    }
    result = supabase.table("months").insert(data).execute()
    return result.data[0] if result.data else None

def get_all_months():
    """Get all months ordered by created_at"""
    result = supabase.table("months").select("*").order("created_at", desc=True).execute()
    return result.data if result.data else []

def get_month_by_id(month_id):
    """Get a specific month by ID"""
    result = supabase.table("months").select("*").eq("id", month_id).execute()
    return result.data[0] if result.data else None

def get_current_month():
    """Get the most recent month"""
    months = get_all_months()
    return months[0] if months else None

# ==================== WEEKS ====================
def create_week(month_id, week_number, focus_skill):
    """Create a new week with focus skill"""
    data = {
        "month_id": month_id,
        "week_number": week_number,
        "focus_skill": focus_skill
    }
    result = supabase.table("weeks").insert(data).execute()
    return result.data[0] if result.data else None

def get_weeks_by_month(month_id):
    """Get all weeks for a specific month"""
    result = supabase.table("weeks").select("*").eq("month_id", month_id).order("week_number").execute()
    return result.data if result.data else []

def get_current_week():
    """Get the current week based on today's date"""
    current_month = get_current_month()
    if not current_month:
        return None
    
    weeks = get_weeks_by_month(current_month["id"])
    if not weeks:
        return None
    
    # Simple logic: return the first week for now
    # Can be enhanced to calculate based on actual dates
    return weeks[0]

def get_week_containing_date(month_id, target_date, month_name=None):
    """Get the week that contains a specific date by calculating week ranges"""
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(__file__)))
    from utils.week_calculator import parse_month_name, get_weeks_in_month
    
    # Get month info
    if not month_name:
        month_record = get_month_by_id(month_id)
        if not month_record:
            return None
        month_name = month_record['month_name']
    
    year, month = parse_month_name(month_name)
    month_weeks = get_weeks_in_month(year, month)
    
    # Find which week contains target_date
    for week_info in month_weeks:
        if week_info['start'] <= target_date <= week_info['end']:
            # Found the week! Now find the week record
            weeks = get_weeks_by_month(month_id)
            for week in weeks:
                if week['week_number'] == week_info['week_num']:
                    return week
    
    return None

def get_week_by_id(week_id):
    """Get a specific week by ID"""
    result = supabase.table("weeks").select("*").eq("id", week_id).execute()
    return result.data[0] if result.data else None

# ==================== TASKS ====================
def create_task(week_id, task_name, task_date):
    """Create a new task"""
    data = {
        "week_id": week_id,
        "task_name": task_name,
        "task_date": str(task_date),
        "is_done": False
    }
    result = supabase.table("tasks").insert(data).execute()
    return result.data[0] if result.data else None

def get_tasks_by_week(week_id):
    """Get all tasks for a specific week"""
    result = supabase.table("tasks").select("*").eq("week_id", week_id).order("task_date").execute()
    return result.data if result.data else []

def get_tasks_by_date(week_id, task_date):
    """Get tasks for a specific date"""
    result = supabase.table("tasks").select("*").eq("week_id", week_id).eq("task_date", str(task_date)).execute()
    return result.data if result.data else []

def toggle_task(task_id, is_done):
    """Toggle task completion status"""
    result = supabase.table("tasks").update({"is_done": is_done}).eq("id", task_id).execute()
    return result.data[0] if result.data else None

def update_task(task_id, task_name):
    """Update task name"""
    result = supabase.table("tasks").update({"task_name": task_name}).eq("id", task_id).execute()
    return result.data[0] if result.data else None

def delete_task(task_id):
    """Delete a task"""
    supabase.table("tasks").delete().eq("id", task_id).execute()

def check_month_exists(month_name):
    """Check if a month with the same name already exists"""
    result = supabase.table("months").select("id").eq("month_name", month_name).execute()
    return len(result.data) > 0 if result.data else False

# ==================== DAILY TRACKER ====================
def create_daily_log(week_id, log_date, water=0, steps=0, mood=5, energy=5, hours_studied=0, notes=""):
    """Create or update daily habit tracker"""
    data = {
        "week_id": week_id,
        "log_date": str(log_date),
        "water": water,
        "steps": steps,
        "mood": mood,
        "energy": energy,
        "hours_studied": hours_studied,
        "notes": notes
    }
    
    # Check if log already exists for this date
    existing = get_daily_log_by_date(week_id, log_date)
    if existing:
        result = supabase.table("daily_tracker").update(data).eq("id", existing["id"]).execute()
    else:
        result = supabase.table("daily_tracker").insert(data).execute()
    
    return result.data[0] if result.data else None

def get_daily_log_by_date(week_id, log_date):
    """Get daily log for a specific date"""
    result = supabase.table("daily_tracker").select("*").eq("week_id", week_id).eq("log_date", str(log_date)).execute()
    return result.data[0] if result.data else None

def get_daily_logs_by_week(week_id):
    """Get all daily logs for a week"""
    result = supabase.table("daily_tracker").select("*").eq("week_id", week_id).order("log_date").execute()
    return result.data if result.data else []

# ==================== WEEKLY REFLECTION ====================
def create_weekly_reflection(week_id, biggest_win, biggest_problem, improvement, new_skill, completion_percent, avg_energy, avg_mood):
    """Create weekly reflection"""
    data = {
        "week_id": week_id,
        "biggest_win": biggest_win,
        "biggest_problem": biggest_problem,
        "improvement": improvement,
        "new_skill": new_skill,
        "completion_percent": completion_percent,
        "avg_energy": avg_energy,
        "avg_mood": avg_mood
    }
    
    # Check if reflection already exists
    existing = get_weekly_reflection(week_id)
    if existing:
        result = supabase.table("weekly_reflection").update(data).eq("id", existing["id"]).execute()
    else:
        result = supabase.table("weekly_reflection").insert(data).execute()
    
    return result.data[0] if result.data else None

def get_weekly_reflection(week_id):
    """Get weekly reflection for a week"""
    result = supabase.table("weekly_reflection").select("*").eq("week_id", week_id).execute()
    return result.data[0] if result.data else None

def get_weekly_reflections_by_month(month_id):
    """Get all weekly reflections for a month"""
    weeks = get_weeks_by_month(month_id)
    week_ids = [w["id"] for w in weeks]
    
    if not week_ids:
        return []
    
    result = supabase.table("weekly_reflection").select("*, weeks(*)").in_("week_id", week_ids).execute()
    return result.data if result.data else []

# ==================== STREAK TRACKING ====================
def get_logging_streak(week_id):
    """Calculate consecutive days of logging for a week"""
    daily_logs = get_daily_logs_by_week(week_id)
    if not daily_logs:
        return 0
    
    # Sort by date descending
    sorted_logs = sorted(daily_logs, key=lambda x: x.get("log_date", ""), reverse=True)
    
    streak = 0
    today = date.today()
    
    for log in sorted_logs:
        log_date_str = log.get("log_date")
        if not log_date_str:
            continue
        
        try:
            log_date = datetime.strptime(log_date_str, "%Y-%m-%d").date()
        except:
            continue
        
        expected_date = today - timedelta(days=streak)
        
        # Check if this log is for the expected date in the streak
        if log_date == expected_date:
            streak += 1
        elif log_date > expected_date:
            # Future date, skip
            continue
        else:
            # Gap in streak
            break
    
    return streak

def get_task_completion_streak(week_id):
    """Calculate consecutive days with at least one completed task"""
    tasks = get_tasks_by_week(week_id)
    completed_tasks = [t for t in tasks if t.get("is_done")]
    
    if not completed_tasks:
        return 0
    
    # Get unique dates with completed tasks
    dates_with_completions = set()
    for task in completed_tasks:
        task_date_str = task.get("task_date")
        if task_date_str:
            dates_with_completions.add(task_date_str)
    
    if not dates_with_completions:
        return 0
    
    # Sort dates descending
    sorted_dates = sorted([datetime.strptime(d, "%Y-%m-%d").date() for d in dates_with_completions], reverse=True)
    
    streak = 0
    today = date.today()
    
    for task_date in sorted_dates:
        expected_date = today - timedelta(days=streak)
        
        if task_date == expected_date:
            streak += 1
        elif task_date > expected_date:
            continue
        else:
            break
    
    return streak

def get_all_daily_logs_by_month(month_id):
    """Get all daily logs for all weeks in a month"""
    weeks = get_weeks_by_month(month_id)
    all_logs = []
    
    for week in weeks:
        week_logs = get_daily_logs_by_week(week["id"])
        all_logs.extend(week_logs)
    
    return sorted(all_logs, key=lambda x: x.get("log_date", ""))

def get_all_tasks_by_month(month_id):
    """Get all tasks for all weeks in a month"""
    weeks = get_weeks_by_month(month_id)
    all_tasks = []
    
    for week in weeks:
        week_tasks = get_tasks_by_week(week["id"])
        all_tasks.extend(week_tasks)
    
    return all_tasks

# ==================== FINANCIAL TRACKING ====================
def create_daily_expenditure(week_id, expense_date, amount, category="", description=""):
    """Create or update daily spending record"""
    data = {
        "week_id": week_id,
        "expense_date": str(expense_date),
        "amount": float(amount),
        "category": category,
        "description": description
    }
    
    # Check if expenditure already exists for this date
    existing = get_daily_expenditure_by_date(week_id, expense_date)
    if existing:
        result = supabase.table("daily_expenditure").update(data).eq("id", existing["id"]).execute()
    else:
        result = supabase.table("daily_expenditure").insert(data).execute()
    
    # Update monthly finance totals
    update_monthly_finance_from_expenses(week_id)
    
    return result.data[0] if result.data else None

def get_daily_expenditure_by_date(week_id, expense_date):
    """Get daily expenditure for a specific date"""
    result = supabase.table("daily_expenditure").select("*").eq("week_id", week_id).eq("expense_date", str(expense_date)).execute()
    return result.data[0] if result.data else None

def get_daily_expenditures_by_week(week_id):
    """Get all daily expenditures for a week"""
    result = supabase.table("daily_expenditure").select("*").eq("week_id", week_id).order("expense_date").execute()
    return result.data if result.data else []

def get_all_expenditures_by_month(month_id):
    """Get all expenditures for all weeks in a month"""
    weeks = get_weeks_by_month(month_id)
    all_expenses = []
    
    for week in weeks:
        week_expenses = get_daily_expenditures_by_week(week["id"])
        all_expenses.extend(week_expenses)
    
    return all_expenses

def get_monthly_finance(month_id):
    """Get monthly finance record"""
    result = supabase.table("monthly_finance").select("*").eq("month_id", month_id).execute()
    return result.data[0] if result.data else None

def create_or_update_monthly_finance(month_id, total_earning=0, total_savings=0):
    """Create or update monthly finance record"""
    # Calculate total spending from all expenses
    all_expenses = get_all_expenditures_by_month(month_id)
    total_spending = sum([float(e.get("amount", 0)) for e in all_expenses])
    
    data = {
        "month_id": month_id,
        "total_earning": float(total_earning),
        "total_savings": float(total_savings),
        "total_spending": total_spending,
        "updated_at": datetime.now().isoformat()
    }
    
    existing = get_monthly_finance(month_id)
    if existing:
        result = supabase.table("monthly_finance").update(data).eq("id", existing["id"]).execute()
    else:
        result = supabase.table("monthly_finance").insert(data).execute()
    
    return result.data[0] if result.data else None

def update_monthly_finance_from_expenses(week_id):
    """Update monthly finance spending totals when expenses change"""
    # Get the month_id from week
    week = get_week_by_id(week_id)
    if not week:
        return
    
    month_id = week.get("month_id")
    if not month_id:
        return
    
    # Get existing finance record
    finance = get_monthly_finance(month_id)
    if finance:
        # Recalculate spending
        all_expenses = get_all_expenditures_by_month(month_id)
        total_spending = sum([float(e.get("amount", 0)) for e in all_expenses])
        
        supabase.table("monthly_finance").update({
            "total_spending": total_spending,
            "updated_at": datetime.now().isoformat()
        }).eq("id", finance["id"]).execute()

def delete_daily_expenditure(expense_id, week_id):
    """Delete a daily expenditure"""
    supabase.table("daily_expenditure").delete().eq("id", expense_id).execute()
    # Update monthly finance
    update_monthly_finance_from_expenses(week_id)
