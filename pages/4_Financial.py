import streamlit as st
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from database import (
    get_current_month, get_weeks_by_month, get_week_by_id,
    get_week_containing_date,
    create_daily_expenditure, get_daily_expenditure_by_date, get_daily_expenditures_by_week,
    get_all_expenditures_by_month, get_monthly_finance, create_or_update_monthly_finance,
    delete_daily_expenditure
)
from utils.week_calculator import get_weeks_in_month, parse_month_name
from datetime import date, datetime, timedelta
import matplotlib.pyplot as plt
import pandas as pd

st.set_page_config(page_title="Financial - TrackIQ", layout="wide")

st.title("💰 Financial Tracker")
st.markdown("**Track your spending, earnings, and savings**")

# Get current month
current_month = get_current_month()
if not current_month:
    st.markdown("""
    <div style="background: linear-gradient(135deg, #3d2f1e 0%, #4d3f2e 100%); 
                padding: 40px; border-radius: 15px; text-align: center; border: 2px solid #F9A825;">
        <h3 style="color: #fff; margin-bottom: 15px;">💰 Get Started with Financial Tracking</h3>
        <p style="color: #aaa; font-size: 1.1em; margin-bottom: 20px;">
            Create a month first to start tracking your finances.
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
            Add weeks to your month to start tracking daily expenses.
        </p>
        <p style="color: #F9A825; font-weight: bold;">→ Go to the Setup page to add weeks</p>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

# Get monthly finance
monthly_finance = get_monthly_finance(current_month["id"])

# Month selector for finance
month_options = {m['month_name']: m['id'] for m in [current_month]}
selected_month_id = current_month["id"]

st.markdown("---")

# ==================== MONTHLY FINANCE OVERVIEW ====================
st.subheader("📊 Monthly Financial Overview")

col1, col2, col3, col4 = st.columns(4)

# Calculate totals
all_expenses = get_all_expenditures_by_month(selected_month_id)
total_spending = sum([float(e.get("amount", 0)) for e in all_expenses])
total_earning = float(monthly_finance.get("total_earning", 0)) if monthly_finance else 0
total_savings = float(monthly_finance.get("total_savings", 0)) if monthly_finance else 0
net_balance = total_earning - total_spending

with col1:
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #1e3a1e 0%, #2e5a2e 100%); 
                padding: 20px; border-radius: 10px; border-left: 5px solid #2E7D32; text-align: center;">
        <div style="font-size: 0.9em; color: #aaa; margin-bottom: 5px;">💵 Total Earning</div>
        <div style="font-size: 1.8em; color: #66BB6A; font-weight: bold;">₹{total_earning:,.2f}</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #3d1e1e 0%, #4d2e2e 100%); 
                padding: 20px; border-radius: 10px; border-left: 5px solid #f44336; text-align: center;">
        <div style="font-size: 0.9em; color: #aaa; margin-bottom: 5px;">💸 Total Spending</div>
        <div style="font-size: 1.8em; color: #ff6b6b; font-weight: bold;">₹{total_spending:,.2f}</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #1a2332 0%, #2a3a4a 100%); 
                padding: 20px; border-radius: 10px; border-left: 5px solid #2196F3; text-align: center;">
        <div style="font-size: 0.9em; color: #aaa; margin-bottom: 5px;">💰 Total Savings</div>
        <div style="font-size: 1.8em; color: #64b5f6; font-weight: bold;">₹{total_savings:,.2f}</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    balance_color = "#2E7D32" if net_balance >= 0 else "#f44336"
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #2a2a2a 0%, #3a3a3a 100%); 
                padding: 20px; border-radius: 10px; border-left: 5px solid {balance_color}; text-align: center;">
        <div style="font-size: 0.9em; color: #aaa; margin-bottom: 5px;">⚖️ Net Balance</div>
        <div style="font-size: 1.8em; color: {balance_color}; font-weight: bold;">₹{net_balance:,.2f}</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# ==================== MONTHLY SETTINGS ====================
with st.expander("⚙️ Set Monthly Earning & Savings", expanded=False):
    with st.form("monthly_finance_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            earning = st.number_input(
                "💰 Total Earning (₹)",
                min_value=0.0,
                value=float(monthly_finance.get("total_earning", 0)) if monthly_finance else 0.0,
                step=100.0,
                help="Enter your total monthly earning"
            )
        
        with col2:
            savings = st.number_input(
                "💵 Total Savings (₹)",
                min_value=0.0,
                value=float(monthly_finance.get("total_savings", 0)) if monthly_finance else 0.0,
                step=100.0,
                help="Enter your total savings for this month"
            )
        
        submit_finance = st.form_submit_button("💾 Save Monthly Finance", use_container_width=True)
        
        if submit_finance:
            create_or_update_monthly_finance(selected_month_id, earning, savings)
            st.success("✅ Monthly finance updated successfully!")
            st.rerun()

st.markdown("---")

# ==================== DAILY SPENDING ====================
st.subheader("📅 Daily Spending Tracker")

# Auto-detect current week
today = date.today()
current_week_obj = get_week_containing_date(current_month["id"], today, current_month["month_name"])
default_week_index = 0
if current_week_obj:
    for idx, week in enumerate(weeks):
        if week["id"] == current_week_obj["id"]:
            default_week_index = idx
            break

# Week selector
week_options = {f"Week {w['week_number']}: {w['focus_skill']}": w['id'] for w in weeks}
week_labels = list(week_options.keys())
if current_week_obj and default_week_index < len(week_labels):
    week_labels[default_week_index] = f"🔥 {week_labels[default_week_index]} (Current Week)"

selected_week_label = st.selectbox("Select Week", week_labels, index=default_week_index)
clean_label = selected_week_label.replace("🔥 ", "").replace(" (Current Week)", "")
current_week_id = week_options[clean_label]
current_week = get_week_by_id(current_week_id)

# Get week date range
year, month = parse_month_name(current_month["month_name"])
month_weeks = get_weeks_in_month(year, month)
week_range = None
for w in month_weeks:
    if w['week_num'] == current_week['week_number']:
        week_range = w
        break

col1, col2 = st.columns(2)

with col1:
    st.metric("📅 Today", today.strftime("%B %d, %Y"))

with col2:
    week_expenses = get_daily_expenditures_by_week(current_week_id)
    week_total = sum([float(e.get("amount", 0)) for e in week_expenses])
    st.metric("💸 Week Spending", f"₹{week_total:,.2f}")

st.markdown("---")

# Daily spending form
st.markdown("#### Add Daily Spending")

selected_date = st.date_input("Select Date", today, key="expense_date")

# Get existing expense for date
existing_expense = get_daily_expenditure_by_date(current_week_id, selected_date)

with st.form("daily_expenditure_form"):
    col1, col2 = st.columns(2)
    
    with col1:
        amount = st.number_input(
            "💰 Amount Spent (₹)",
            min_value=0.0,
            value=float(existing_expense.get("amount", 0)) if existing_expense else 0.0,
            step=10.0,
            help="Enter the amount you spent today"
        )
        
        category = st.selectbox(
            "📂 Category",
            ["Food", "Transport", "Shopping", "Entertainment", "Bills", "Health", "Education", "Other"],
            index=7 if not existing_expense else ["Food", "Transport", "Shopping", "Entertainment", "Bills", "Health", "Education", "Other"].index(existing_expense.get("category", "Other")) if existing_expense.get("category") in ["Food", "Transport", "Shopping", "Entertainment", "Bills", "Health", "Education", "Other"] else 7
        )
    
    with col2:
        description = st.text_area(
            "📝 Description (Optional)",
            value=existing_expense.get("description", "") if existing_expense else "",
            placeholder="What did you spend on?",
            height=100
        )
    
    col_save, col_delete = st.columns(2)
    
    with col_save:
        submit_expense = st.form_submit_button("💾 Save Spending", use_container_width=True)
    
    with col_delete:
        if existing_expense:
            delete_expense = st.form_submit_button("🗑️ Delete", use_container_width=True, type="secondary")
        else:
            delete_expense = False
    
    if submit_expense:
        if amount > 0:
            create_daily_expenditure(current_week_id, selected_date, amount, category, description)
            st.success("✅ Spending recorded successfully!")
            st.rerun()
        else:
            st.error("⚠️ Please enter an amount greater than 0")
    
    if delete_expense and existing_expense:
        delete_daily_expenditure(existing_expense["id"], current_week_id)
        st.success("✅ Spending record deleted!")
        st.rerun()

st.markdown("---")

# ==================== WEEKLY SPENDING VIEW ====================
st.subheader("📊 Weekly Spending Breakdown")

week_expenses = get_daily_expenditures_by_week(current_week_id)

if week_expenses:
    # Create spending table
    expense_data = []
    for expense in week_expenses:
        expense_data.append({
            "Date": datetime.strptime(expense.get("expense_date", ""), "%Y-%m-%d").strftime("%b %d"),
            "Amount (₹)": f"{float(expense.get('amount', 0)):,.2f}",
            "Category": expense.get("category", "Other"),
            "Description": expense.get("description", "-")
        })
    
    df = pd.DataFrame(expense_data)
    st.dataframe(df, use_container_width=True, hide_index=True)
    
    # Spending by category
    st.markdown("#### 💰 Spending by Category")
    category_totals = {}
    for expense in week_expenses:
        cat = expense.get("category", "Other")
        amount = float(expense.get("amount", 0))
        category_totals[cat] = category_totals.get(cat, 0) + amount
    
    if category_totals:
        fig, ax = plt.subplots(figsize=(10, 6))
        categories = list(category_totals.keys())
        amounts = list(category_totals.values())
        
        colors = plt.cm.Set3(range(len(categories)))
        ax.pie(amounts, labels=categories, autopct='%1.1f%%', colors=colors, startangle=90)
        ax.set_title('Spending by Category This Week', fontsize=14, fontweight='bold')
        plt.tight_layout()
        st.pyplot(fig)
        
        # Category breakdown table
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Category Breakdown:**")
            for cat, amt in sorted(category_totals.items(), key=lambda x: x[1], reverse=True):
                percentage = (amt / sum(category_totals.values())) * 100
                st.write(f"{cat}: ₹{amt:,.2f} ({percentage:.1f}%)")
    
    # Daily spending chart
    st.markdown("#### 📈 Daily Spending Trend")
    dates_list = []
    amounts_list = []
    
    for expense in sorted(week_expenses, key=lambda x: x.get("expense_date", "")):
        expense_date_str = expense.get("expense_date")
        if expense_date_str:
            try:
                expense_date = datetime.strptime(expense_date_str, "%Y-%m-%d").date()
                dates_list.append(expense_date.strftime("%b %d"))
                amounts_list.append(float(expense.get("amount", 0)))
            except:
                pass
    
    if dates_list:
        fig, ax = plt.subplots(figsize=(12, 4))
        ax.bar(dates_list, amounts_list, color='#f44336', alpha=0.7)
        ax.set_title('Daily Spending This Week', fontsize=14, fontweight='bold')
        ax.set_xlabel('Date')
        ax.set_ylabel('Amount (₹)')
        ax.grid(True, alpha=0.3, axis='y')
        plt.xticks(rotation=45)
        plt.tight_layout()
        st.pyplot(fig)

else:
    st.markdown("""
    <div style="background: linear-gradient(135deg, #1a2332 0%, #2a3a4a 100%); 
                padding: 30px; border-radius: 10px; text-align: center; border: 2px dashed #444;">
        <h4 style="color: #fff; margin-bottom: 10px;">💰 No spending recorded yet</h4>
        <p style="color: #aaa; margin: 0;">Start tracking your daily expenses above!</p>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# ==================== MONTHLY SPENDING OVERVIEW ====================
st.subheader("📊 Monthly Spending Overview")

all_monthly_expenses = get_all_expenditures_by_month(selected_month_id)

if all_monthly_expenses:
    # Monthly spending chart
    monthly_dates = []
    monthly_amounts = []
    
    for expense in sorted(all_monthly_expenses, key=lambda x: x.get("expense_date", "")):
        expense_date_str = expense.get("expense_date")
        if expense_date_str:
            try:
                expense_date = datetime.strptime(expense_date_str, "%Y-%m-%d").date()
                monthly_dates.append(expense_date.strftime("%b %d"))
                monthly_amounts.append(float(expense.get("amount", 0)))
            except:
                pass
    
    if monthly_dates:
        fig, ax = plt.subplots(figsize=(14, 5))
        ax.plot(monthly_dates, monthly_amounts, marker='o', color='#f44336', linewidth=2, markersize=6)
        ax.fill_between(monthly_dates, monthly_amounts, alpha=0.3, color='#f44336')
        ax.set_title('Monthly Spending Trend', fontsize=14, fontweight='bold')
        ax.set_xlabel('Date')
        ax.set_ylabel('Amount (₹)')
        ax.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        plt.tight_layout()
        st.pyplot(fig)
else:
    st.info("No spending data for this month yet. Start tracking daily expenses above!")

