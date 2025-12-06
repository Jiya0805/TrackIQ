import streamlit as st
from database import (
    get_all_months, get_month_by_id, get_weeks_by_month,
    get_tasks_by_week, get_daily_logs_by_week, get_weekly_reflections_by_month
)
import matplotlib.pyplot as plt
from datetime import date

st.set_page_config(page_title="Monthly Insights - TrackIQ", layout="wide")

st.title("📊 Monthly Insights")
st.markdown("**Track your progress and avoid burnout**")

# Get all months
months = get_all_months()
if not months:
    st.warning("⚠️ No months found. Please set up your roadmap first.")
    st.stop()

# Month selector
month_options = {m['month_name']: m['id'] for m in months}
selected_month_name = st.selectbox("Select Month", list(month_options.keys()))
selected_month_id = month_options[selected_month_name]
selected_month = get_month_by_id(selected_month_id)

st.markdown("---")

# ==================== MONTH OVERVIEW ====================
st.subheader("🎯 Month Overview")

col1, col2 = st.columns([2, 1])
with col1:
    st.markdown(f"""
    **Main Goal:** {selected_month['main_goal']}  
    **Focus Theme:** {selected_month['focus_theme']}
    """)

with col2:
    if selected_month.get('created_at'):
        st.caption(f"Started: {selected_month['created_at']}")

st.markdown("---")

# ==================== CALCULATE MONTH STATS ====================
weeks = get_weeks_by_month(selected_month_id)

if not weeks:
    st.markdown("""
    <div style="background: linear-gradient(135deg, #3d2f1e 0%, #4d3f2e 100%); 
                padding: 30px; border-radius: 10px; text-align: center; border-left: 5px solid #F9A825;">
        <h4 style="color: #fff; margin-bottom: 10px;">📆 No weeks found for this month</h4>
        <p style="color: #aaa; margin-bottom: 15px;">
            Add weeks to your month to start tracking progress and see insights.
        </p>
        <p style="color: #F9A825; font-weight: bold;">→ Go to the Setup page to add weeks</p>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

# Calculate overall stats
all_tasks = []
all_daily_logs = []
total_hours = 0
total_days_tracked = 0
energy_values = []
mood_values = []

for week in weeks:
    week_tasks = get_tasks_by_week(week['id'])
    all_tasks.extend(week_tasks)
    
    week_logs = get_daily_logs_by_week(week['id'])
    all_daily_logs.extend(week_logs)
    
    for log in week_logs:
        total_hours += log.get("hours_studied", 0)
        total_days_tracked += 1
        energy_values.append(log.get("energy", 5))
        mood_values.append(log.get("mood", 5))

completed_tasks = [t for t in all_tasks if t.get("is_done")]
completion_percent = (len(completed_tasks) / len(all_tasks) * 100) if all_tasks else 0
avg_energy = sum(energy_values) / len(energy_values) if energy_values else 5
avg_mood = sum(mood_values) / len(mood_values) if mood_values else 5
avg_hours_per_day = total_hours / total_days_tracked if total_days_tracked > 0 else 0

# ==================== KEY METRICS ====================
st.subheader("📈 Key Metrics")

col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric("✅ Tasks Done", f"{len(completed_tasks)}/{len(all_tasks)}")
with col2:
    st.metric("📊 Completion", f"{completion_percent:.1f}%")
with col3:
    st.metric("🔥 Consistency", f"{total_days_tracked} days")
with col4:
    st.metric("⚡ Avg Energy", f"{avg_energy:.1f}/10")
with col5:
    st.metric("😊 Avg Mood", f"{avg_mood:.1f}/10")

st.markdown("---")

# ==================== BURNOUT INDICATOR ====================
st.subheader("⚡ Burnout Indicator")

# Simple burnout calculation
burnout_score = 0
burnout_warnings = []

if avg_energy < 4:
    burnout_score += 2
    burnout_warnings.append("⚠️ Low energy levels detected")
elif avg_energy < 6:
    burnout_score += 1
    burnout_warnings.append("⚡ Energy levels could be better")

if avg_mood < 4:
    burnout_score += 2
    burnout_warnings.append("😞 Low mood detected")
elif avg_mood < 6:
    burnout_score += 1
    burnout_warnings.append("😐 Mood could be improved")

if avg_hours_per_day > 10:
    burnout_score += 2
    burnout_warnings.append("⏰ Very high daily hours - consider breaks")
elif avg_hours_per_day > 8:
    burnout_score += 1
    burnout_warnings.append("⏱️ High daily hours - monitor fatigue")

if total_days_tracked < len(weeks) * 3:  # Less than 3 days per week average
    burnout_warnings.append("📅 Few tracked days - consistency could improve")

col1, col2 = st.columns([1, 2])

with col1:
    if burnout_score == 0:
        st.success("🟢 **Status: Healthy**")
        st.markdown("You're maintaining a good balance!")
    elif burnout_score <= 2:
        st.warning("🟡 **Status: Moderate**")
        st.markdown("Keep an eye on your energy and mood.")
    else:
        st.error("🔴 **Status: High Risk**")
        st.markdown("Consider taking breaks and adjusting your pace.")

with col2:
    if burnout_warnings:
        st.markdown("**⚠️ Alerts:**")
        for warning in burnout_warnings:
            st.write(warning)
    else:
        st.info("✅ No major concerns detected")

st.markdown("---")

# ==================== WEEKLY BREAKDOWN ====================
st.subheader("📅 Weekly Breakdown")

weekly_reflections = get_weekly_reflections_by_month(selected_month_id)
reflection_dict = {r['week_id']: r for r in weekly_reflections if r.get('week_id')}

for week in weeks:
    week_tasks = get_tasks_by_week(week['id'])
    week_completed = len([t for t in week_tasks if t.get("is_done")])
    week_completion = (week_completed / len(week_tasks) * 100) if week_tasks else 0
    
    with st.expander(f"Week {week['week_number']}: {week['focus_skill']} - {week_completion:.0f}% Complete"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Tasks", f"{week_completed}/{len(week_tasks)}")
            reflection = reflection_dict.get(week['id'])
            if reflection:
                st.markdown("**✅ Biggest Win:**")
                st.info(reflection.get('biggest_win', 'N/A'))
        
        with col2:
            week_logs = get_daily_logs_by_week(week['id'])
            if week_logs:
                week_energy = sum([log.get("energy", 5) for log in week_logs]) / len(week_logs)
                st.metric("Avg Energy", f"{week_energy:.1f}/10")
            if reflection:
                st.markdown("**🧠 New Skill:**")
                st.success(reflection.get('new_skill', 'None') or 'None')

st.markdown("---")

# ==================== CHARTS ====================
st.subheader("📊 Progress Charts")

if len(weeks) > 0 and all_daily_logs:
    # Prepare data for charts
    week_numbers = [w['week_number'] for w in weeks]
    
    # Energy and Mood trends
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))
    
    # Energy chart
    week_energies = []
    for week in weeks:
        week_logs = get_daily_logs_by_week(week['id'])
        if week_logs:
            week_avg_energy = sum([log.get("energy", 5) for log in week_logs]) / len(week_logs)
            week_energies.append(week_avg_energy)
        else:
            week_energies.append(0)
    
    ax1.plot(week_numbers, week_energies, marker='o', color='#2E7D32', linewidth=2)
    ax1.set_title('Average Energy by Week')
    ax1.set_xlabel('Week Number')
    ax1.set_ylabel('Energy (1-10)')
    ax1.set_ylim(0, 10)
    ax1.grid(True, alpha=0.3)
    
    # Mood chart
    week_moods = []
    for week in weeks:
        week_logs = get_daily_logs_by_week(week['id'])
        if week_logs:
            week_avg_mood = sum([log.get("mood", 5) for log in week_logs]) / len(week_logs)
            week_moods.append(week_avg_mood)
        else:
            week_moods.append(0)
    
    ax2.plot(week_numbers, week_moods, marker='o', color='#66BB6A', linewidth=2)
    ax2.set_title('Average Mood by Week')
    ax2.set_xlabel('Week Number')
    ax2.set_ylabel('Mood (1-10)')
    ax2.set_ylim(0, 10)
    ax2.grid(True, alpha=0.3)
    
    plt.tight_layout()
    st.pyplot(fig)
    
    # Completion percentage chart
    fig2, ax = plt.subplots(figsize=(10, 4))
    
    week_completions = []
    for week in weeks:
        week_tasks = get_tasks_by_week(week['id'])
        if week_tasks:
            week_completed = len([t for t in week_tasks if t.get("is_done")])
            week_completion = (week_completed / len(week_tasks) * 100)
            week_completions.append(week_completion)
        else:
            week_completions.append(0)
    
    ax.bar(week_numbers, week_completions, color='#F9A825', alpha=0.8)
    ax.set_title('Task Completion by Week')
    ax.set_xlabel('Week Number')
    ax.set_ylabel('Completion %')
    ax.set_ylim(0, 100)
    ax.grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    st.pyplot(fig2)
else:
    st.info("📊 Charts will appear once you have tracked data for multiple weeks")

st.markdown("---")

# ==================== RECOMMENDATIONS ====================
st.subheader("💡 Recommendations")

if completion_percent < 50:
    st.info("📌 **Low completion rate detected.** Consider breaking tasks into smaller, manageable chunks.")
elif completion_percent >= 80:
    st.success("🎉 **Great completion rate!** You're staying on track with your goals.")

if avg_energy < 6 or avg_mood < 6:
    st.warning("⚡ **Energy/Mood could improve.** Consider taking regular breaks, staying hydrated, and getting enough sleep.")

if total_days_tracked < len(weeks) * 4:
    st.info("📅 **Consistency opportunity.** Try to track your habits daily for better insights.")

if not weekly_reflections:
    st.info("📝 **Missing reflections.** Weekly reflections help you learn and improve. Try completing them at the end of each week.")

