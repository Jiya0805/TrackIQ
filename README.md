# 📊 TrackIQ MVP

**Plan less. Do more. Track smarter.**

TrackIQ is a personal AI-style productivity + habit + roadmap system for students, interns, builders, and self-learners.

## 🎯 Core Mission

Answer one question: **"What should I do today so I can reach my goal without burnout?"**

## ✨ Features

### MVP Features (V1)

✅ **Setup & Roadmap**
- Create months with goals and focus themes
- Add weeks with focus skills
- Structured planning system

✅ **Daily Tracker**
- Task checklist with completion tracking
- Habit tracker (water, steps, mood, energy, hours studied)
- Daily notes and reflections

✅ **Weekly Reflection**
- Completion statistics
- Win/problem/improvement tracking
- New skill documentation

✅ **Monthly Insights**
- Progress overview with completion %
- Burnout indicators
- Energy and mood trends
- Progress charts

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Database Setup

1. Go to your Supabase project dashboard
2. Navigate to SQL Editor
3. Run the SQL commands from `DATABASE_SCHEMA.md` to create all required tables

### 3. Configure Database

Update `database.py` with your Supabase credentials if needed (already configured).

### 4. Run the App

```bash
streamlit run app.py
```

## 📱 User Journey

1. **Setup** → Create your first month and add weeks with focus skills
2. **Daily** → Track tasks and habits every day
3. **Weekly** → Reflect on your week and record insights
4. **Monthly** → Review progress and burnout indicators

## 🗄️ Database Structure

```
Month
  ➡ Weeks
      ➡ Daily tasks
          ➡ Tick / complete
          ➡ Log habits
      ➡ Weekly reflection
```

## 🛠️ Tech Stack

- **Frontend**: Streamlit
- **Backend**: Python
- **Database**: Supabase (PostgreSQL)
- **Charts**: Matplotlib
- **Hosting**: Streamlit Cloud (ready for deployment)

## 📋 Pages

- **0_Setup.py** - Create months and weeks
- **1_Daily.py** - Daily task checklist and habit tracking
- **2_Weekly.py** - Weekly reflection and statistics
- **3_Monthly.py** - Monthly insights and burnout detection

## 🔮 Future Features (Phase 2)

- AI-powered task generation
- Smart burnout detection and break suggestions
- Automated roadmap builder
- AI coach messages

## 📝 License

Built for personal productivity and growth.

---

**Built with ❤️ for students, interns, builders, and self-learners**

