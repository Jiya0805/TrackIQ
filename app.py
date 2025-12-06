import streamlit as st
import sys
import os
sys.path.append(os.path.dirname(__file__))
from database import (
    get_current_month, get_weeks_by_month, get_tasks_by_week,
    get_daily_logs_by_week, get_week_containing_date,
    get_logging_streak, get_task_completion_streak, get_tasks_by_date
)
from utils.week_calculator import get_weeks_in_month, parse_month_name
from datetime import date, datetime

st.set_page_config(
    page_title="TrackIQ",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for dark mode and styling
st.markdown("""
<style>
    /* Main app styling */
    .main {
        background-color: #0e1117;
    }
    
    /* Header styling */
    h1 {
        color: #f0f2f6;
        font-weight: 700;
    }
    
    h2, h3 {
        color: #f0f2f6;
    }
    
    /* Custom container styling */
    .stContainer {
        background-color: #262730;
        padding: 1rem;
        border-radius: 10px;
    }
    
    /* Metrics styling */
    [data-testid="stMetricValue"] {
        color: #66BB6A;
        font-size: 2rem;
    }
    
    /* Success messages */
    .stSuccess {
        background-color: #1e3a1e;
        border-left: 4px solid #2E7D32;
    }
    
    /* Info boxes */
    .stInfo {
        background-color: #1a2332;
        border-left: 4px solid #2196F3;
    }
    
    /* Warning boxes */
    .stWarning {
        background-color: #3d2f1e;
        border-left: 4px solid #F9A825;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.title("📊 TrackIQ")
st.markdown("### **Plan less. Do more. Track smarter.**")
st.markdown("---")

# Welcome section
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("""
    ### 🎯 Your Personal Productivity System
    
    TrackIQ helps you reach your goals without burnout by providing:
    - ✅ **Clear Roadmap** - Structure your months and weeks
    - 📅 **Daily Checklist** - Know exactly what to do today
    - 📊 **Habit Tracking** - Monitor energy, mood, and productivity
    - 💭 **Built-in Reflection** - Learn from each week
    
    **Get started:** Use the pages in the sidebar to navigate.
    """)

with col2:
    st.info("""
    **🚀 Quick Start:**
    1. **Setup** - Create your first month
    2. **Daily** - Track tasks & habits
    3. **Weekly** - Reflect & learn
    4. **Monthly** - See your progress
    """)

st.markdown("---")

# Feature cards
st.subheader("✨ Core Features")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown("""
    **📅 Daily Tracker**
    - Task checklist
    - Habit logging
    - Energy & mood
    """)

with col2:
    st.markdown("""
    **📝 Weekly Reflection**
    - Completion stats
    - Wins & challenges
    - Improvement plans
    """)

with col3:
    st.markdown("""
    **📊 Monthly Insights**
    - Progress overview
    - Burnout indicators
    - Trend charts
    """)

with col4:
    st.markdown("""
    **💰 Financial Tracker**
    - Daily spending
    - Monthly earning
    - Savings tracking
    """)

st.markdown("---")

st.markdown("---")

# ==================== QUICK STATS DASHBOARD ====================
current_month = get_current_month()
if current_month:
    st.subheader("📊 Quick Stats Dashboard")
    
    today = date.today()
    
    # Get current week
    weeks = get_weeks_by_month(current_month["id"])
    current_week_obj = None
    
    if weeks:
        current_week_obj = get_week_containing_date(current_month["id"], today, current_month["month_name"])
        if not current_week_obj:
            current_week_obj = weeks[0]  # Fallback to first week
    
    if current_week_obj:
        # Get today's tasks
        today_tasks = get_tasks_by_date(current_week_obj["id"], today)
        completed_tasks = [t for t in today_tasks if t.get("is_done")]
        completion_percent = (len(completed_tasks) / len(today_tasks) * 100) if today_tasks else 0
        
        # Get streaks
        logging_streak = get_logging_streak(current_week_obj["id"])
        task_streak = get_task_completion_streak(current_week_obj["id"])
        
        # Get week stats
        week_tasks = get_tasks_by_week(current_week_obj["id"])
        week_completed = len([t for t in week_tasks if t.get("is_done")])
        week_completion = (week_completed / len(week_tasks) * 100) if week_tasks else 0
        
        # Get daily logs for week
        week_logs = get_daily_logs_by_week(current_week_obj["id"])
        avg_energy = sum([log.get("energy", 5) for log in week_logs]) / len(week_logs) if week_logs else 0
        avg_mood = sum([log.get("mood", 5) for log in week_logs]) / len(week_logs) if week_logs else 0
        
        # Display quick metrics
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            st.metric("✅ Today's Progress", f"{completion_percent:.0f}%", f"{len(completed_tasks)}/{len(today_tasks)} tasks")
        
        with col2:
            st.metric("📈 Week Progress", f"{week_completion:.0f}%", f"{week_completed}/{len(week_tasks)} tasks")
        
        with col3:
            st.metric("🔥 Logging Streak", f"{logging_streak} days", "Keep it up!" if logging_streak > 0 else "Start today!")
        
        with col4:
            st.metric("⚡ Avg Energy", f"{avg_energy:.1f}/10", "This week")
        
        with col5:
            st.metric("😊 Avg Mood", f"{avg_mood:.1f}/10", "This week")
        
        st.markdown("---")
        
        # Quick actions
        st.subheader("⚡ Quick Actions")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if st.button("📅 Go to Daily Tracker", use_container_width=True):
                st.switch_page("pages/1_Daily.py")
        
        with col2:
            if st.button("📝 Weekly Reflection", use_container_width=True):
                st.switch_page("pages/2_Weekly.py")
        
    with col3:
        if st.button("📊 Monthly Insights", use_container_width=True):
            st.switch_page("pages/3_Monthly.py")
    
    with col4:
        if st.button("💰 Financial", use_container_width=True):
            st.switch_page("pages/4_Financial.py")
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    col5, col6 = st.columns(2)
    with col5:
        if st.button("⚙️ Setup", use_container_width=True):
            st.switch_page("pages/0_Setup.py")
        
        # Motivational message based on progress
        st.markdown("---")
        if completion_percent >= 80:
            st.success(f"🎉 **Great job today!** You've completed {len(completed_tasks)} out of {len(today_tasks)} tasks. Keep up the momentum!")
        elif completion_percent >= 50:
            st.info(f"💪 **You're making progress!** {len(completed_tasks)} tasks done. You're halfway there!")
        elif today_tasks:
            st.warning(f"📋 **Keep going!** You have {len(today_tasks) - len(completed_tasks)} tasks remaining today.")
        
        if logging_streak >= 7:
            st.success(f"🔥 **Amazing streak!** You've logged {logging_streak} days in a row. Don't break the chain!")
        elif logging_streak >= 3:
            st.info(f"💪 **Good momentum!** {logging_streak} day streak. Keep it going!")

else:
    st.info("👆 **Get Started:** Create your first month in the Setup page to see your dashboard!")
