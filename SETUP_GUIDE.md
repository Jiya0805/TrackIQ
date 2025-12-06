# 🚀 TrackIQ Setup Guide

## ✅ Step 1: Set Up Database Tables in Supabase

You need to create 5 tables in your Supabase database:

1. **Go to your Supabase project**: https://supabase.com/dashboard
2. **Navigate to SQL Editor** (left sidebar)
3. **Create a new query** and paste ALL the SQL below:

```sql
-- 1. Create months table
CREATE TABLE months (
    id SERIAL PRIMARY KEY,
    month_name TEXT NOT NULL,
    main_goal TEXT NOT NULL,
    focus_theme TEXT NOT NULL,
    created_at DATE DEFAULT CURRENT_DATE
);

-- 2. Create weeks table
CREATE TABLE weeks (
    id SERIAL PRIMARY KEY,
    month_id INTEGER REFERENCES months(id) ON DELETE CASCADE,
    week_number INTEGER NOT NULL,
    focus_skill TEXT NOT NULL
);

-- 3. Create tasks table
CREATE TABLE tasks (
    id SERIAL PRIMARY KEY,
    week_id INTEGER REFERENCES weeks(id) ON DELETE CASCADE,
    task_name TEXT NOT NULL,
    task_date DATE NOT NULL,
    is_done BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW()
);

-- 4. Create daily_tracker table
CREATE TABLE daily_tracker (
    id SERIAL PRIMARY KEY,
    week_id INTEGER REFERENCES weeks(id) ON DELETE CASCADE,
    log_date DATE NOT NULL,
    water INTEGER DEFAULT 0,
    steps INTEGER DEFAULT 0,
    mood INTEGER CHECK (mood >= 1 AND mood <= 10) DEFAULT 5,
    energy INTEGER CHECK (energy >= 1 AND energy <= 10) DEFAULT 5,
    hours_studied DECIMAL(4,2) DEFAULT 0,
    notes TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(week_id, log_date)
);

-- 5. Create weekly_reflection table
CREATE TABLE weekly_reflection (
    id SERIAL PRIMARY KEY,
    week_id INTEGER REFERENCES weeks(id) ON DELETE CASCADE UNIQUE,
    biggest_win TEXT NOT NULL,
    biggest_problem TEXT NOT NULL,
    improvement TEXT NOT NULL,
    new_skill TEXT,
    completion_percent DECIMAL(5,2),
    avg_energy DECIMAL(4,2),
    avg_mood DECIMAL(4,2),
    created_at TIMESTAMP DEFAULT NOW()
);

-- 6. Create daily_expenditure table
CREATE TABLE daily_expenditure (
    id SERIAL PRIMARY KEY,
    week_id INTEGER REFERENCES weeks(id) ON DELETE CASCADE,
    expense_date DATE NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    category TEXT,
    description TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(week_id, expense_date)
);

-- 7. Create monthly_finance table
CREATE TABLE monthly_finance (
    id SERIAL PRIMARY KEY,
    month_id INTEGER REFERENCES months(id) ON DELETE CASCADE UNIQUE,
    total_earning DECIMAL(10,2) DEFAULT 0,
    total_savings DECIMAL(10,2) DEFAULT 0,
    total_spending DECIMAL(10,2) DEFAULT 0,
    updated_at TIMESTAMP DEFAULT NOW()
);
```

4. **Click "Run"** to execute the SQL
5. **Verify tables** by going to **Table Editor** - you should see all 7 tables (months, weeks, tasks, daily_tracker, weekly_reflection, daily_expenditure, monthly_finance)

## ✅ Step 2: Run the App

Open terminal in your TrackIQ folder and run:

```bash
streamlit run app.py
```

The app will open in your browser automatically!

## ✅ Step 3: Start Using TrackIQ

1. **Go to "0 Setup" page** (left sidebar)
2. **Create your first month:**
   - Enter month name (e.g., "January 2025")
   - Enter your main goal
   - Enter focus theme (e.g., "Advanced SQL & Python")
   - Click "Create Month"

3. **Add weeks:**
   - Select your month
   - Fill in 4 weeks with focus skills
   - Click "Add Weeks"

4. **Use Daily page:**
   - Add tasks for today
   - Track your habits (water, mood, energy, hours studied)
   - Save your daily log

5. **At end of week:**
   - Go to Weekly Reflection page
   - Review your stats
   - Fill in reflection form

6. **At end of month:**
   - Check Monthly Insights
   - See your progress and burnout indicators

## 🎯 That's It!

You're ready to use TrackIQ! The app will help you:
- ✅ Know what to do each day
- 📊 Track your habits and energy
- 💭 Reflect and improve
- 📈 See your progress over time

---

**Need help?** Check the README.md for more details.

