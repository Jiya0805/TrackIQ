import streamlit as st
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from database import (
    create_month, create_week, get_all_months, 
    get_weeks_by_month, get_month_by_id, check_month_exists
)
from utils.week_calculator import parse_month_name, get_weeks_in_month
from datetime import date
import calendar

st.set_page_config(page_title="Setup - TrackIQ", layout="wide")

st.title("🚀 Setup Your Roadmap")
st.markdown("**Create your month and weeks to get started**")

# Get existing months
months = get_all_months()

# ==================== CREATE NEW MONTH ====================
with st.expander("➕ Create New Month", expanded=not months):
    with st.form("create_month_form"):
        month_name = st.text_input("Month Name (e.g., 'January 2025')", placeholder="January 2025")
        main_goal = st.text_area("Main Goal", placeholder="What do you want to achieve this month?")
        focus_theme = st.text_input("Focus Theme", placeholder="e.g., 'Advanced SQL & Python'")
        
        submit_month = st.form_submit_button("Create Month 🎯")
        
        if submit_month:
            if not month_name or not main_goal or not focus_theme:
                st.error("⚠️ Please fill in all fields")
            elif check_month_exists(month_name.strip()):
                st.error(f"❌ A month named '{month_name}' already exists! Please use a different name or edit the existing month.")
            else:
                month = create_month(month_name.strip(), main_goal.strip(), focus_theme.strip())
                if month:
                    st.success(f"✅ Month '{month_name}' created successfully!")
                    st.rerun()
                else:
                    st.error("❌ Failed to create month. Please try again.")

# ==================== SELECT MONTH AND ADD WEEKS ====================
if months:
    st.markdown("---")
    st.subheader("📅 Manage Your Months")
    
    # Month selector
    month_options = {f"{m['month_name']}": m['id'] for m in months}
    selected_month_name = st.selectbox("Select Month", list(month_options.keys()))
    selected_month_id = month_options[selected_month_name]
    selected_month = get_month_by_id(selected_month_id)
    
    if selected_month:
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.info(f"""
            **Goal:** {selected_month['main_goal']}  
            **Theme:** {selected_month['focus_theme']}
            """)
        
        with col2:
            if selected_month.get('created_at'):
                st.caption(f"Created: {selected_month['created_at']}")
        
        # Parse month name to get year and month
        year, month = parse_month_name(selected_month['month_name'])
        month_weeks = get_weeks_in_month(year, month)
        
        # Get existing weeks
        existing_weeks = get_weeks_by_month(selected_month_id)
        existing_week_numbers = {w['week_number'] for w in existing_weeks}
        
        st.markdown("### 📆 Weeks in This Month")
        st.caption(f"Calculated weeks for {calendar.month_name[month]} {year}")
        
        # Display existing weeks with date ranges
        if existing_weeks:
            st.markdown("**Existing Weeks:**")
            for week in existing_weeks:
                # Find the week index (week_number - 1)
                week_idx = week['week_number'] - 1
                if week_idx < len(month_weeks):
                    week_range = month_weeks[week_idx]
                    st.write(f"✅ **Week {week['week_number']}** ({week_range['start'].strftime('%b %d')} - {week_range['end'].strftime('%b %d')}): {week['focus_skill']}")
                else:
                    st.write(f"✅ **Week {week['week_number']}:** {week['focus_skill']}")
        
        # Show how many weeks are in the month
        st.info(f"📅 This month has **{len(month_weeks)} weeks** (Monday to Sunday)")
        
        # Check which weeks need to be added
        weeks_to_add = []
        for idx, week_info in enumerate(month_weeks):
            week_num = idx + 1
            if week_num not in existing_week_numbers:
                weeks_to_add.append((week_num, week_info))
        
        # Show message if all weeks are already added
        if not weeks_to_add:
            st.markdown("---")
            st.markdown("""
            <div style="background: linear-gradient(135deg, #1e3a1e 0%, #2e5a2e 100%); 
                        padding: 25px; border-radius: 10px; border-left: 5px solid #2E7D32; text-align: center;">
                <h4 style="color: #fff; margin-bottom: 10px;">✅ All weeks for this month have been added!</h4>
                <p style="color: #aaa; margin: 0;">Your roadmap is ready. You can now start tracking your daily progress.</p>
                <p style="color: #66BB6A; margin-top: 15px; font-weight: bold;">→ Go to the Daily page to start tracking!</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            # Add weeks form - only show if there are weeks to add
            st.markdown("---")
            with st.form("add_weeks_form"):
                st.markdown("#### Add Weeks to This Month")
                st.caption("Add focus skills for each week. Leave empty to skip a week.")
                
                # Create form inputs for weeks that need to be added
                weeks_data = []
                
                for week_num, week_info in weeks_to_add:
                    week_start = week_info['start'].strftime('%b %d')
                    week_end = week_info['end'].strftime('%b %d')
                    
                    col1, col2 = st.columns([2, 4])
                    
                    with col1:
                        st.markdown(f"**Week {week_num}**")
                        st.caption(f"{week_start} - {week_end}")
                    
                    with col2:
                        focus_skill = st.text_input(
                            f"Focus Skill",
                            placeholder="e.g., Window Functions, ETL Pipelines",
                            key=f"week_{week_num}",
                            label_visibility="visible"
                        )
                        weeks_data.append((week_num, focus_skill))
                
                submit_weeks = st.form_submit_button("Add Weeks ✅", use_container_width=True)
                
                if submit_weeks:
                    weeks_added = 0
                    skipped = 0
                    
                    for week_num, skill in weeks_data:
                        if skill.strip():  # Only add if focus skill is provided
                            week = create_week(selected_month_id, week_num, skill.strip())
                            if week:
                                weeks_added += 1
                        else:
                            skipped += 1
                    
                    if weeks_added > 0:
                        st.success(f"✅ Added {weeks_added} week(s) successfully!")
                        if skipped > 0:
                            st.info(f"ℹ️ Skipped {skipped} week(s) without focus skills")
                        st.rerun()
                    elif skipped > 0:
                        st.warning("⚠️ Please fill in at least one focus skill to add weeks")
                    elif not weeks_data:
                        st.warning("⚠️ No weeks to add. All weeks for this month have already been added.")

else:
    st.markdown("""
    <div style="background: linear-gradient(135deg, #1a2332 0%, #2a3a4a 100%); 
                padding: 40px; border-radius: 15px; text-align: center; border: 2px solid #2196F3;">
        <h3 style="color: #fff; margin-bottom: 15px;">🚀 Welcome to TrackIQ!</h3>
        <p style="color: #aaa; font-size: 1.1em; margin-bottom: 20px;">
            Get started by creating your first month and setting up your roadmap.
        </p>
        <div style="background-color: #2a2a2a; padding: 20px; border-radius: 10px; text-align: left; max-width: 500px; margin: 0 auto;">
            <p style="color: #fff; margin: 10px 0;"><strong>📅 Step 1:</strong> Create a month with your main goal</p>
            <p style="color: #fff; margin: 10px 0;"><strong>📆 Step 2:</strong> Add weeks with focus skills</p>
            <p style="color: #fff; margin: 10px 0;"><strong>✅ Step 3:</strong> Start tracking your daily progress!</p>
        </div>
        <p style="color: #888; margin-top: 20px; font-size: 0.9em;">
            👆 Click "Create New Month" above to begin
        </p>
    </div>
    """, unsafe_allow_html=True)

