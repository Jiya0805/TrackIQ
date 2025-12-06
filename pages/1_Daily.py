import streamlit as st
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from database import (
    get_current_month, get_current_week, get_week_by_id,
    get_tasks_by_date, create_task, toggle_task, delete_task, update_task,
    get_tasks_by_week,
    create_daily_log, get_daily_log_by_date, get_daily_logs_by_week, get_weeks_by_month,
    get_week_containing_date, get_logging_streak, get_task_completion_streak
)
from utils.week_calculator import get_weeks_in_month, parse_month_name
from datetime import date, timedelta, datetime
import calendar
import matplotlib.pyplot as plt
import pandas as pd

st.set_page_config(page_title="Daily - TrackIQ", layout="wide")

# Custom CSS for better UI
st.markdown("""
<style>
    /* Week view calendar cards */
    .day-card {
        background-color: #1e1e1e;
        border-radius: 10px;
        padding: 15px;
        border: 2px solid #333;
        min-height: 400px;
        transition: all 0.3s ease;
    }
    
    .day-card-today {
        background-color: #1a3a1a;
        border: 2px solid #2E7D32;
        box-shadow: 0 4px 8px rgba(46, 125, 50, 0.3);
    }
    
    .day-card-logged {
        border-color: #66BB6A;
        background-color: #1e2a1e;
    }
    
    .task-item {
        padding: 5px 0;
        font-size: 0.9em;
    }
    
    .task-completed {
        opacity: 0.6;
        text-decoration: line-through;
    }
    
    .habit-badge {
        display: inline-block;
        padding: 4px 8px;
        border-radius: 5px;
        font-size: 0.85em;
        margin: 2px;
        background-color: rgba(102, 187, 106, 0.2);
    }
    
    .energy-high { background-color: rgba(46, 125, 50, 0.3); }
    .energy-medium { background-color: rgba(249, 168, 37, 0.3); }
    .energy-low { background-color: rgba(244, 67, 54, 0.3); }
    
    .mood-high { background-color: rgba(46, 125, 50, 0.3); }
    .mood-medium { background-color: rgba(249, 168, 37, 0.3); }
    .mood-low { background-color: rgba(244, 67, 54, 0.3); }
</style>
""", unsafe_allow_html=True)

st.title("📅 Daily Tracker")
st.markdown("**Plan less. Do more. Track smarter.**")

# Get current month and week
current_month = get_current_month()
if not current_month:
    st.markdown("""
    <div style="background: linear-gradient(135deg, #3d2f1e 0%, #4d3f2e 100%); 
                padding: 40px; border-radius: 15px; text-align: center; border: 2px solid #F9A825;">
        <h3 style="color: #fff; margin-bottom: 15px;">🚀 Get Started with TrackIQ</h3>
        <p style="color: #aaa; font-size: 1.1em; margin-bottom: 20px;">
            You haven't created a month yet. Set up your roadmap to start tracking!
        </p>
        <p style="color: #F9A825; font-weight: bold; font-size: 1.1em;">
            → Go to the Setup page to create your first month
        </p>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

# Get weeks
weeks = get_weeks_by_month(current_month["id"])
if not weeks:
    st.markdown("""
    <div style="background: linear-gradient(135deg, #3d2f1e 0%, #4d3f2e 100%); 
                padding: 30px; border-radius: 10px; text-align: center; border-left: 5px solid #F9A825;">
        <h4 style="color: #fff; margin-bottom: 10px;">📆 No weeks found</h4>
        <p style="color: #aaa; margin-bottom: 15px;">
            Add weeks to your month to start tracking daily tasks and habits.
        </p>
        <p style="color: #F9A825; font-weight: bold;">→ Go to the Setup page to add weeks</p>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

# Auto-detect current week based on today's date
today = date.today()
current_week_obj = get_week_containing_date(current_month["id"], today, current_month["month_name"])

# Default to first week if current week not found
default_week_index = 0
if current_week_obj:
    # Find index of current week in the weeks list
    for idx, week in enumerate(weeks):
        if week["id"] == current_week_obj["id"]:
            default_week_index = idx
            break

# Week selector with auto-selection
week_options = {f"Week {w['week_number']}: {w['focus_skill']}": w['id'] for w in weeks}
week_labels = list(week_options.keys())

# Add "Current Week" badge to the current week label
if current_week_obj and default_week_index < len(week_labels):
    week_labels[default_week_index] = f"🔥 {week_labels[default_week_index]} (Current Week)"

selected_week_label = st.selectbox("Select Week", week_labels, index=default_week_index)
# Remove badge if present for lookup
clean_label = selected_week_label.replace("🔥 ", "").replace(" (Current Week)", "")
current_week_id = week_options[clean_label]
current_week = get_week_by_id(current_week_id)

# Get week date range for display
year, month = parse_month_name(current_month["month_name"])
month_weeks = get_weeks_in_month(year, month)
week_range = None
for w in month_weeks:
    if w['week_num'] == current_week['week_number']:
        week_range = w
        break

# Display current context with streaks - improved styling
logging_streak = get_logging_streak(current_week_id)
task_streak = get_task_completion_streak(current_week_id)

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #1a2332 0%, #2a3a4a 100%); 
                padding: 15px; border-radius: 10px; border-left: 4px solid #2196F3;">
        <div style="font-size: 0.9em; color: #aaa; margin-bottom: 5px;">📅 Today</div>
        <div style="font-size: 1.2em; color: #fff; font-weight: bold;">{today.strftime("%B %d, %Y")}</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #1a2332 0%, #2a3a4a 100%); 
                padding: 15px; border-radius: 10px; border-left: 4px solid #2196F3;">
        <div style="font-size: 0.9em; color: #aaa; margin-bottom: 5px;">📍 Month</div>
        <div style="font-size: 1.2em; color: #fff; font-weight: bold;">{current_month["month_name"]}</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    focus_text = f"Week {current_week['week_number']}"
    if week_range:
        focus_text += f"<br><span style='font-size: 0.8em; color: #aaa;'>{week_range['start'].strftime('%b %d')} - {week_range['end'].strftime('%b %d')}</span>"
    elif current_week:
        focus_text += f"<br><span style='font-size: 0.8em; color: #aaa;'>{current_week['focus_skill']}</span>"
    
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #1e3a1e 0%, #2e5a2e 100%); 
                padding: 15px; border-radius: 10px; border-left: 4px solid #2E7D32;">
        <div style="font-size: 0.9em; color: #aaa; margin-bottom: 5px;">🎯 Week Focus</div>
        <div style="font-size: 1.1em; color: #fff; font-weight: bold;">{focus_text}</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    streak_color = "#F9A825" if logging_streak > 0 else "#666"
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #3d2f1e 0%, #4d3f2e 100%); 
                padding: 15px; border-radius: 10px; border-left: 4px solid {streak_color};">
        <div style="font-size: 0.9em; color: #aaa; margin-bottom: 5px;">🔥 Streaks</div>
        <div style="font-size: 1em; color: {streak_color}; font-weight: bold;">
            Log: {logging_streak} days<br>
            Tasks: {task_streak} days
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ==================== VIEW TOGGLE ====================
st.markdown("### Select View Mode")
view_mode = st.radio("View Mode", ["📅 Week View", "📝 Day View"], horizontal=True, label_visibility="collapsed")
st.markdown("---")

if view_mode == "📅 Week View":
    # ==================== WEEK VIEW CALENDAR ====================
    st.markdown("""
    <div style="background: linear-gradient(135deg, #1a2332 0%, #2a3a4a 100%); 
                padding: 15px 20px; border-radius: 10px; margin-bottom: 20px; border-left: 5px solid #2196F3;">
        <h3 style="color: #fff; margin: 0;">📅 Week View - All Tasks & Habits</h3>
        <p style="color: #aaa; margin: 5px 0 0 0; font-size: 0.9em;">View your entire week at a glance</p>
    </div>
    """, unsafe_allow_html=True)
    
    if week_range:
        week_start = week_range['start']
        week_end = week_range['end']
        
        # Get all tasks for the week
        all_week_tasks = get_tasks_by_week(current_week_id)
        all_week_logs = get_daily_logs_by_week(current_week_id)
        
        # Create task dict by date
        tasks_by_date = {}
        logs_by_date = {}
        
        for task in all_week_tasks:
            task_date_str = task.get("task_date")
            if task_date_str:
                try:
                    task_date = datetime.strptime(task_date_str, "%Y-%m-%d").date()
                    if task_date not in tasks_by_date:
                        tasks_by_date[task_date] = []
                    tasks_by_date[task_date].append(task)
                except:
                    pass
        
        for log in all_week_logs:
            log_date_str = log.get("log_date")
            if log_date_str:
                try:
                    log_date = datetime.strptime(log_date_str, "%Y-%m-%d").date()
                    logs_by_date[log_date] = log
                except:
                    pass
        
        # Display week calendar grid with improved UI
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        days_short = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        
        # Create columns for each day
        cols = st.columns(7)
        
        current_date = week_start
        day_idx = 0
        
        while current_date <= week_end and day_idx < 7:
            with cols[day_idx]:
                is_today = current_date == today
                day_log = logs_by_date.get(current_date)
                day_tasks = tasks_by_date.get(current_date, [])
                completed_tasks = [t for t in day_tasks if t.get("is_done")]
                task_completion = (len(completed_tasks) / len(day_tasks) * 100) if day_tasks else 0
                
                # Determine card style
                card_class = "day-card"
                if is_today:
                    card_class += " day-card-today"
                elif day_log:
                    card_class += " day-card-logged"
                
                # Day header with better styling
                if is_today:
                    st.markdown(f"""
                    <div style="background: linear-gradient(135deg, #2E7D32 0%, #66BB6A 100%); 
                                padding: 10px; border-radius: 8px; margin-bottom: 10px; text-align: center;">
                        <h4 style="color: white; margin: 0;">🔥 {days_short[day_idx]}</h4>
                        <p style="color: white; margin: 5px 0 0 0; font-size: 0.9em;">{current_date.strftime('%b %d')}</p>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div style="background-color: #2a2a2a; padding: 10px; border-radius: 8px; 
                                margin-bottom: 10px; text-align: center; border: 1px solid #444;">
                        <h4 style="color: #f0f0f0; margin: 0;">{days_short[day_idx]}</h4>
                        <p style="color: #aaa; margin: 5px 0 0 0; font-size: 0.9em;">{current_date.strftime('%b %d')}</p>
                    </div>
                    """, unsafe_allow_html=True)
                
                # Task completion indicator
                if day_tasks:
                    completion_color = "#2E7D32" if task_completion == 100 else "#F9A825" if task_completion >= 50 else "#f44336"
                    st.markdown(f"""
                    <div style="background-color: {completion_color}20; padding: 5px 8px; border-radius: 5px; 
                                margin-bottom: 10px; text-align: center; border-left: 3px solid {completion_color};">
                        <span style="font-size: 0.85em; color: {completion_color};">
                            ✅ {len(completed_tasks)}/{len(day_tasks)} tasks ({task_completion:.0f}%)
                        </span>
                    </div>
                    """, unsafe_allow_html=True)
                
                # Show tasks for this day in a scrollable container
                if day_tasks:
                    with st.container():
                        for task in day_tasks[:5]:  # Show max 5 tasks
                            task_style = ""
                            if task.get("is_done"):
                                task_style = "opacity: 0.6; text-decoration: line-through;"
                            
                            checkbox = st.checkbox(
                                task['task_name'][:30] + ("..." if len(task['task_name']) > 30 else ""),
                                value=task.get("is_done", False),
                                key=f"week_task_{task['id']}",
                                help=task['task_name'] if len(task['task_name']) > 30 else None
                            )
                            if checkbox != task.get("is_done", False):
                                toggle_task(task["id"], checkbox)
                                st.rerun()
                        
                        if len(day_tasks) > 5:
                            st.caption(f"... and {len(day_tasks) - 5} more")
                else:
                    st.markdown("""
                    <div style="text-align: center; padding: 20px; color: #888; font-style: italic;">
                        📝 No tasks yet for this day<br>
                        <span style="font-size: 0.85em;">Add a task using the Quick Add button below</span>
                    </div>
                    """, unsafe_allow_html=True)
                
                st.markdown("<br>", unsafe_allow_html=True)
                
                # Show habit summary with better visualization
                if day_log:
                    energy = day_log.get('energy', 0)
                    mood = day_log.get('mood', 0)
                    water = day_log.get('water', 0)
                    hours = day_log.get('hours_studied', 0)
                    
                    # Energy indicator
                    energy_color = "#2E7D32" if energy >= 7 else "#F9A825" if energy >= 5 else "#f44336"
                    st.markdown(f"""
                    <div style="background-color: {energy_color}20; padding: 5px 8px; border-radius: 5px; 
                                margin: 5px 0; border-left: 3px solid {energy_color};">
                        <span style="font-size: 0.85em;">⚡ Energy: <strong>{energy}/10</strong></span>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Mood indicator
                    mood_color = "#2E7D32" if mood >= 7 else "#F9A825" if mood >= 5 else "#f44336"
                    st.markdown(f"""
                    <div style="background-color: {mood_color}20; padding: 5px 8px; border-radius: 5px; 
                                margin: 5px 0; border-left: 3px solid {mood_color};">
                        <span style="font-size: 0.85em;">😊 Mood: <strong>{mood}/10</strong></span>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Quick stats
                    st.markdown(f"""
                    <div style="background-color: #1a2332; padding: 8px; border-radius: 5px; margin: 5px 0;">
                        <div style="font-size: 0.8em; color: #66BB6A;">💧 {water} glasses</div>
                        <div style="font-size: 0.8em; color: #66BB6A;">📚 {hours}h studied</div>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown("""
                    <div style="background-color: #2a2a2a; padding: 15px; border-radius: 5px; 
                                margin: 10px 0; text-align: center; border: 1px dashed #555;">
                        <span style="font-size: 0.85em; color: #888;">No log yet</span>
                    </div>
                    """, unsafe_allow_html=True)
                
                # Quick add task (compact)
                with st.expander("➕ Quick Add", expanded=False):
                    with st.form(f"quick_add_{current_date}"):
                        new_task = st.text_input("Task", key=f"task_{current_date}", placeholder="Add task...", label_visibility="collapsed")
                        if st.form_submit_button("Add", use_container_width=True):
                            if new_task:
                                create_task(current_week_id, new_task, current_date)
                                st.rerun()
            
            current_date += timedelta(days=1)
            day_idx += 1
        
        st.markdown("---")
        
        # Habit trends for the week
        st.subheader("📊 Week Habit Trends")
        
        if all_week_logs:
            # Prepare data
            dates_list = []
            energy_list = []
            mood_list = []
            water_list = []
            hours_list = []
            
            for log in sorted(all_week_logs, key=lambda x: x.get("log_date", "")):
                log_date_str = log.get("log_date")
                if log_date_str:
                    try:
                        log_date = datetime.strptime(log_date_str, "%Y-%m-%d").date()
                        dates_list.append(log_date.strftime("%b %d"))
                        energy_list.append(log.get("energy", 0))
                        mood_list.append(log.get("mood", 0))
                        water_list.append(log.get("water", 0))
                        hours_list.append(log.get("hours_studied", 0))
                    except:
                        pass
            
            if dates_list:
                # Create mini charts
                fig, axes = plt.subplots(2, 2, figsize=(12, 6))
                
                # Energy
                axes[0, 0].plot(dates_list, energy_list, marker='o', color='#2E7D32', linewidth=2)
                axes[0, 0].set_title('Energy Levels')
                axes[0, 0].set_ylabel('Energy (1-10)')
                axes[0, 0].set_ylim(0, 10)
                axes[0, 0].grid(True, alpha=0.3)
                axes[0, 0].tick_params(axis='x', rotation=45)
                
                # Mood
                axes[0, 1].plot(dates_list, mood_list, marker='o', color='#66BB6A', linewidth=2)
                axes[0, 1].set_title('Mood')
                axes[0, 1].set_ylabel('Mood (1-10)')
                axes[0, 1].set_ylim(0, 10)
                axes[0, 1].grid(True, alpha=0.3)
                axes[0, 1].tick_params(axis='x', rotation=45)
                
                # Water
                axes[1, 0].bar(dates_list, water_list, color='#2196F3', alpha=0.7)
                axes[1, 0].set_title('Water Intake')
                axes[1, 0].set_ylabel('Glasses')
                axes[1, 0].grid(True, alpha=0.3, axis='y')
                axes[1, 0].tick_params(axis='x', rotation=45)
                
                # Hours Studied
                axes[1, 1].bar(dates_list, hours_list, color='#F9A825', alpha=0.7)
                axes[1, 1].set_title('Hours Studied')
                axes[1, 1].set_ylabel('Hours')
                axes[1, 1].grid(True, alpha=0.3, axis='y')
                axes[1, 1].tick_params(axis='x', rotation=45)
                
                plt.tight_layout()
                st.pyplot(fig)
        
    else:
        st.info("Week date range not available. Please ensure weeks are set up correctly.")
    
    st.markdown("---")

# ==================== DAY VIEW (ORIGINAL) ====================
st.subheader("✅ Today's Tasks" if view_mode == "📝 Day View" else "📝 Detailed Day Log")

selected_date = st.date_input("Select Date", today, key="task_date")

# Get tasks for selected date
tasks = get_tasks_by_date(current_week_id, selected_date)

# Display existing tasks with inline editing
if tasks:
    st.markdown("**Your Tasks:**")
    for task in tasks:
        task_id = task['id']
        task_edit_key = f"edit_task_{task_id}"
        task_display_key = f"display_task_{task_id}"
        
        # Check if this task is being edited
        if task_edit_key not in st.session_state:
            st.session_state[task_edit_key] = False
        if task_display_key not in st.session_state:
            st.session_state[task_display_key] = task['task_name']
        
        col1, col2, col3, col4 = st.columns([1, 6, 1, 1])
        
        with col1:
            checkbox = st.checkbox("Complete", value=task["is_done"], key=f"task_{task_id}", label_visibility="collapsed")
            if checkbox != task["is_done"]:
                toggle_task(task_id, checkbox)
                st.rerun()
        
        with col2:
            if st.session_state[task_edit_key]:
                # Edit mode
                edited_name = st.text_input(
                    "Edit task",
                    value=st.session_state[task_display_key],
                    key=f"edit_input_{task_id}",
                    label_visibility="collapsed"
                )
                col_save, col_cancel = st.columns(2)
                with col_save:
                    if st.button("💾", key=f"save_{task_id}", use_container_width=True):
                        if edited_name.strip():
                            update_task(task_id, edited_name.strip())
                            st.session_state[task_display_key] = edited_name.strip()
                            st.session_state[task_edit_key] = False
                            st.rerun()
                        else:
                            st.warning("Task name cannot be empty")
                with col_cancel:
                    if st.button("❌", key=f"cancel_{task_id}", use_container_width=True):
                        st.session_state[task_edit_key] = False
                        st.rerun()
            else:
                # Display mode
                task_display = st.session_state[task_display_key]
                if task["is_done"]:
                    st.markdown(f"~~{task_display}~~ ✅")
                else:
                    st.markdown(task_display)
        
        with col3:
            if not st.session_state[task_edit_key]:
                if st.button("✏️", key=f"edit_{task_id}", use_container_width=True):
                    st.session_state[task_edit_key] = True
                    st.rerun()
        
        with col4:
            if not st.session_state[task_edit_key]:
                if st.button("🗑️", key=f"delete_{task_id}", use_container_width=True):
                    delete_task(task_id)
                    # Clean up session state
                    if task_edit_key in st.session_state:
                        del st.session_state[task_edit_key]
                    if task_display_key in st.session_state:
                        del st.session_state[task_display_key]
                    st.rerun()
else:
    st.markdown("""
    <div style="background: linear-gradient(135deg, #1a2332 0%, #2a3a4a 100%); 
                padding: 30px; border-radius: 10px; text-align: center; border: 2px dashed #444;">
        <h4 style="color: #fff; margin-bottom: 10px;">📋 No tasks for this date</h4>
        <p style="color: #aaa; margin: 0;">Add your first task below to get started!</p>
        <p style="color: #888; margin-top: 10px; font-size: 0.9em;">💡 Tip: Break down your goals into actionable tasks</p>
    </div>
    """, unsafe_allow_html=True)

# Add new task with date validation
with st.form("add_task_form"):
    new_task = st.text_input("Add New Task", placeholder="What should I do today?")
    submit_task = st.form_submit_button("➕ Add Task")
    
    if submit_task:
        if not new_task or not new_task.strip():
            st.error("⚠️ Please enter a task name")
        else:
            # Validate date is within week range
            if week_range:
                week_start = week_range['start']
                week_end = week_range['end']
                if selected_date < week_start or selected_date > week_end:
                    st.warning(f"⚠️ Selected date ({selected_date.strftime('%b %d')}) is outside the current week range ({week_start.strftime('%b %d')} - {week_end.strftime('%b %d')}). Task will still be added to this week.")
            
            task = create_task(current_week_id, new_task.strip(), selected_date)
            if task:
                st.success("✅ Task added successfully!")
                st.rerun()
            else:
                st.error("❌ Failed to add task. Please try again.")

st.markdown("---")

# ==================== HABIT TRACKER SECTION ====================
st.subheader("📊 Habit Tracker")

# Get existing daily log if any
existing_log = get_daily_log_by_date(current_week_id, selected_date)

with st.form("habit_tracker_form"):
    col1, col2 = st.columns(2)
    
    with col1:
        water = st.number_input(
            "💧 Water Intake (glasses)", 
            min_value=0, 
            max_value=20, 
            value=existing_log.get("water", 0) if existing_log else 0,
            step=1
        )
        steps = st.number_input(
            "🚶 Steps/Movement", 
            min_value=0, 
            max_value=50000, 
            value=existing_log.get("steps", 0) if existing_log else 0,
            step=100
        )
        mood = st.slider(
            "😊 Mood (1-10)", 
            min_value=1, 
            max_value=10, 
            value=existing_log.get("mood", 5) if existing_log else 5,
            help="How are you feeling today?"
        )
    
    with col2:
        energy = st.slider(
            "⚡ Energy (1-10)", 
            min_value=1, 
            max_value=10, 
            value=existing_log.get("energy", 5) if existing_log else 5,
            help="How energized do you feel?"
        )
        hours_studied = st.number_input(
            "📚 Hours Studied/Learning", 
            min_value=0.0, 
            max_value=24.0, 
            value=float(existing_log.get("hours_studied", 0)) if existing_log else 0.0,
            step=0.5,
            help="How many hours did you spend learning/working today?"
        )
        notes = st.text_area(
            "📝 Notes", 
            value=existing_log.get("notes", "") if existing_log else "",
            placeholder="Any thoughts, insights, or reflections for today?"
        )
    
    submit_habits = st.form_submit_button("💾 Save Daily Log", use_container_width=True)
    
    if submit_habits:
        create_daily_log(
            current_week_id, 
            selected_date, 
            water=water,
            steps=steps,
            mood=mood,
            energy=energy,
            hours_studied=hours_studied,
            notes=notes
        )
        st.success("✅ Daily log saved successfully!")
        st.rerun()

# ==================== TODAY'S SUMMARY ====================
if existing_log:
    st.markdown("---")
    st.subheader("📈 Today's Summary")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("💧 Water", f"{existing_log.get('water', 0)} glasses")
    with col2:
        st.metric("⚡ Energy", f"{existing_log.get('energy', 0)}/10")
    with col3:
        st.metric("😊 Mood", f"{existing_log.get('mood', 0)}/10")
    with col4:
        st.metric("📚 Hours", f"{existing_log.get('hours_studied', 0)}h")
