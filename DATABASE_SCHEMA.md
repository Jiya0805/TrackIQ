# TrackIQ Database Schema

This document outlines the database tables required for TrackIQ. You need to create these tables in your Supabase PostgreSQL database.

## Tables Required

### 1. `months`
Stores monthly goals and focus themes.

```sql
CREATE TABLE months (
    id SERIAL PRIMARY KEY,
    month_name TEXT NOT NULL,
    main_goal TEXT NOT NULL,
    focus_theme TEXT NOT NULL,
    created_at DATE DEFAULT CURRENT_DATE
);
```

### 2. `weeks`
Stores weekly focus skills linked to months.

```sql
CREATE TABLE weeks (
    id SERIAL PRIMARY KEY,
    month_id INTEGER REFERENCES months(id) ON DELETE CASCADE,
    week_number INTEGER NOT NULL,
    focus_skill TEXT NOT NULL
);
```

### 3. `tasks`
Stores daily tasks linked to weeks.

```sql
CREATE TABLE tasks (
    id SERIAL PRIMARY KEY,
    week_id INTEGER REFERENCES weeks(id) ON DELETE CASCADE,
    task_name TEXT NOT NULL,
    task_date DATE NOT NULL,
    is_done BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW()
);
```

### 4. `daily_tracker`
Stores daily habit tracking data.

```sql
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
```

### 5. `weekly_reflection`
Stores weekly reflection data.

```sql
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
```

## Setup Instructions

1. Go to your Supabase project dashboard
2. Navigate to SQL Editor
3. Run each CREATE TABLE statement above
4. Verify tables are created in the Table Editor

### 6. `daily_expenditure`
Stores daily spending records.

```sql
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
```

### 7. `monthly_finance`
Stores monthly earning and savings.

```sql
CREATE TABLE monthly_finance (
    id SERIAL PRIMARY KEY,
    month_id INTEGER REFERENCES months(id) ON DELETE CASCADE UNIQUE,
    total_earning DECIMAL(10,2) DEFAULT 0,
    total_savings DECIMAL(10,2) DEFAULT 0,
    total_spending DECIMAL(10,2) DEFAULT 0,
    updated_at TIMESTAMP DEFAULT NOW()
);
```

## Notes

- All foreign keys use `ON DELETE CASCADE` to maintain data integrity
- The `daily_tracker` table has a UNIQUE constraint on `(week_id, log_date)` to prevent duplicate entries for the same day
- The `weekly_reflection` table has a UNIQUE constraint on `week_id` to ensure one reflection per week
- The `daily_expenditure` table tracks daily spending linked to weeks
- The `monthly_finance` table tracks monthly earning and savings linked to months
- All timestamp fields default to current time/date

