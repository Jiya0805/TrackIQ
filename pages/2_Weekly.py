import streamlit as st
from database import (
    get_current_month, get_weeks_by_month, get_week_by_id,
    get_tasks_by_week, get_daily_logs_by_week,
    create_weekly_reflection, get_weekly_reflection
)
from datetime import date

st.set_page_config(page_title="Weekly Reflection - TrackIQ", layout="wide")

st.title("📝 Weekly Reflection")
st.markdown("**Review your week and reflect for growth**")

# Get current month
current_month = get_current_month()
if not current_month:
    st.warning("⚠️ No month found. Please set up your roadmap first.")
    st.stop()

# Get weeks
weeks = get_weeks_by_month(current_month["id"])
if not weeks:
    st.markdown("""
    <div style="background: linear-gradient(135deg, #3d2f1e 0%, #4d3f2e 100%); 
                padding: 30px; border-radius: 10px; text-align: center; border-left: 5px solid #F9A825;">
        <h4 style="color: #fff; margin-bottom: 10px;">📆 No weeks found</h4>
        <p style="color: #aaa; margin-bottom: 15px;">
            Add weeks to your month to start weekly reflections and track your progress.
        </p>
        <p style="color: #F9A825; font-weight: bold;">→ Go to the Setup page to add weeks</p>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

# Week selector
week_options = {f"Week {w['week_number']}: {w['focus_skill']}": w['id'] for w in weeks}
selected_week_label = st.selectbox("Select Week to Reflect On", list(week_options.keys()))
selected_week_id = week_options[selected_week_label]
selected_week = get_week_by_id(selected_week_id)

st.markdown("---")

# ==================== WEEK STATISTICS ====================
st.subheader("📊 Week Statistics")

# Get all tasks for this week
tasks = get_tasks_by_week(selected_week_id)
tasks_done = [t for t in tasks if t.get("is_done")]
completion_percent = (len(tasks_done) / len(tasks) * 100) if tasks else 0

# Get daily logs
daily_logs = get_daily_logs_by_week(selected_week_id)
avg_energy = sum([log.get("energy", 5) for log in daily_logs]) / len(daily_logs) if daily_logs else 5
avg_mood = sum([log.get("mood", 5) for log in daily_logs]) / len(daily_logs) if daily_logs else 5
total_hours = sum([log.get("hours_studied", 0) for log in daily_logs])
days_tracked = len(daily_logs)

# Display metrics
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    if tasks:
        st.metric("✅ Tasks Done", f"{len(tasks_done)}/{len(tasks)}")
    else:
        st.metric("✅ Tasks Done", "0/0")
with col2:
    st.metric("📈 Completion", f"{completion_percent:.1f}%")
with col3:
    st.metric("⚡ Avg Energy", f"{avg_energy:.1f}/10")
with col4:
    st.metric("😊 Avg Mood", f"{avg_mood:.1f}/10")
with col5:
    st.metric("📚 Total Hours", f"{total_hours:.1f}h")

st.markdown("---")

# Task breakdown
if tasks:
    st.markdown("### ✅ Task Breakdown")
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Completed Tasks:**")
        if tasks_done:
            for task in tasks_done:
                st.write(f"✅ {task['task_name']}")
        else:
            st.markdown("""
            <div style="background-color: #2a2a2a; padding: 15px; border-radius: 5px; text-align: center; border: 1px dashed #555;">
                <span style="color: #888; font-style: italic;">No completed tasks yet</span>
            </div>
            """, unsafe_allow_html=True)
    
    with col2:
        incomplete = [t for t in tasks if not t.get("is_done")]
        st.markdown("**Pending Tasks:**")
        if incomplete:
            for task in incomplete:
                st.write(f"⏳ {task['task_name']}")
        elif tasks:
            st.markdown("""
            <div style="background: linear-gradient(135deg, #1e3a1e 0%, #2e5a2e 100%); 
                        padding: 15px; border-radius: 5px; text-align: center; border: 2px solid #2E7D32;">
                <span style="color: #66BB6A; font-weight: bold;">🎉 All tasks completed!</span>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div style="background-color: #2a2a2a; padding: 15px; border-radius: 5px; text-align: center; border: 1px dashed #555;">
                <span style="color: #888; font-style: italic;">No tasks for this week</span>
            </div>
            """, unsafe_allow_html=True)

st.markdown("---")

# ==================== WEEKLY REFLECTION FORM ====================
st.subheader("💭 Weekly Reflection")

# Get existing reflection if any
existing_reflection = get_weekly_reflection(selected_week_id)

with st.form("weekly_reflection_form"):
    st.markdown("Take a moment to reflect on your week:")
    
    biggest_win = st.text_area(
        "✅ Biggest Win",
        value=existing_reflection.get("biggest_win", "") if existing_reflection else "",
        placeholder="What was your biggest achievement this week?"
    )
    
    biggest_problem = st.text_area(
        "❌ Biggest Problem",
        value=existing_reflection.get("biggest_problem", "") if existing_reflection else "",
        placeholder="What was the biggest challenge you faced?"
    )
    
    improvement = st.text_area(
        "🔁 What I'll Improve",
        value=existing_reflection.get("improvement", "") if existing_reflection else "",
        placeholder="What will you do differently next week?"
    )
    
    new_skill = st.text_area(
        "🧠 New Skill Learned",
        value=existing_reflection.get("new_skill", "") if existing_reflection else "",
        placeholder="What new skill or knowledge did you gain?"
    )
    
    submit_reflection = st.form_submit_button("💾 Save Reflection", use_container_width=True)
    
    if submit_reflection:
        if biggest_win and biggest_problem and improvement:
            create_weekly_reflection(
                selected_week_id,
                biggest_win,
                biggest_problem,
                improvement,
                new_skill,
                completion_percent,
                avg_energy,
                avg_mood
            )
            st.success("✅ Reflection saved successfully!")
            st.rerun()
        else:
            st.error("Please fill in at least: Biggest Win, Biggest Problem, and Improvement fields")

# ==================== SHOW EXISTING REFLECTION ====================
if existing_reflection:
    st.markdown("---")
    st.subheader("📋 Your Reflection")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**✅ Biggest Win:**")
        st.info(existing_reflection.get("biggest_win", "N/A"))
        
        st.markdown("**❌ Biggest Problem:**")
        st.warning(existing_reflection.get("biggest_problem", "N/A"))
    
    with col2:
        st.markdown("**🔁 What I'll Improve:**")
        st.info(existing_reflection.get("improvement", "N/A"))
        
        st.markdown("**🧠 New Skill Learned:**")
        st.success(existing_reflection.get("new_skill", "None recorded"))

