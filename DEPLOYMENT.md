# 🚀 TrackIQ Deployment Guide

This guide will help you deploy TrackIQ to Streamlit Cloud (free hosting) or run it locally.

## 📋 Prerequisites

- Python 3.8 or higher
- Supabase account (free tier works)
- GitHub account (for Streamlit Cloud)

---

## 🌐 Option 1: Deploy to Streamlit Cloud (Recommended - Free)

### Step 1: Push to GitHub

1. **Initialize Git repository** (if not already done):
```bash
git init
git add .
git commit -m "Initial commit - TrackIQ MVP"
```

2. **Create a new repository on GitHub**:
   - Go to https://github.com/new
   - Create a new repository (e.g., "TrackIQ")
   - **Don't** initialize with README (you already have files)

3. **Push your code**:
```bash
git remote add origin https://github.com/YOUR_USERNAME/TrackIQ.git
git branch -M main
git push -u origin main
```

### Step 2: Deploy on Streamlit Cloud

1. **Go to Streamlit Cloud**: https://share.streamlit.io/

2. **Sign in with GitHub**

3. **Click "New app"**

4. **Configure deployment**:
   - **Repository**: Select your `TrackIQ` repository
   - **Branch**: `main`
   - **Main file path**: `app.py`
   - **App URL**: Choose a custom subdomain (e.g., `trackiq`)

5. **Click "Deploy"**

6. **Configure environment variables** (if needed):
   - Streamlit Cloud will automatically detect your `requirements.txt`
   - Your Supabase credentials are in `database.py` (you might want to move them to environment variables for security)

### Step 3: Secure Your Credentials (Important!)

**Better practice**: Move Supabase credentials to environment variables:

1. **Update `database.py`** to use environment variables:
```python
import os
SUPABASE_URL = os.getenv("SUPABASE_URL", "your-default-url")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "your-default-key")
```

2. **In Streamlit Cloud**:
   - Go to your app settings
   - Click "Secrets" tab
   - Add:
```
SUPABASE_URL = "https://wdqwwlekmsjlngfguxdh.supabase.co"
SUPABASE_KEY = "your-supabase-key"
```

3. **Create `.streamlit/secrets.toml`** for local testing:
```toml
SUPABASE_URL = "https://wdqwwlekmsjlngfguxdh.supabase.co"
SUPABASE_KEY = "your-supabase-key"
```

---

## 💻 Option 2: Run Locally

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Set Up Database

1. Go to your Supabase project: https://supabase.com/dashboard
2. Run the SQL from `DATABASE_SCHEMA.md` in SQL Editor
3. Verify tables are created

### Step 3: Run the App

```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`

---

## 🔒 Security Best Practices

### For Production:

1. **Move credentials to environment variables** (as shown above)
2. **Use Supabase Row Level Security (RLS)**:
   - Enable RLS on all tables
   - Create policies to restrict access

3. **Update `.gitignore`**:
```
.env
.streamlit/secrets.toml
__pycache__/
*.pyc
```

---

## 📱 Access Your Deployed App

Once deployed on Streamlit Cloud:
- Your app will be available at: `https://YOUR-APP-NAME.streamlit.app`
- Share this URL with anyone (they can use your app)

---

## 🔧 Troubleshooting

### Common Issues:

1. **Import errors**:
   - Make sure all dependencies are in `requirements.txt`
   - Run `pip install -r requirements.txt` again

2. **Database connection errors**:
   - Check Supabase credentials
   - Verify tables exist in Supabase
   - Check Supabase project is active

3. **Module not found**:
   - Make sure `utils/week_calculator.py` exists
   - Check file paths are correct

4. **Streamlit Cloud deployment fails**:
   - Check `requirements.txt` has all packages
   - Verify `app.py` is in root directory
   - Check Streamlit Cloud logs for errors

---

## 🎯 Quick Deployment Checklist

- [ ] Code pushed to GitHub
- [ ] Database tables created in Supabase
- [ ] `requirements.txt` is up to date
- [ ] App deployed on Streamlit Cloud
- [ ] Environment variables configured (if needed)
- [ ] Test the deployed app

---

## 📞 Need Help?

- Check Streamlit Cloud docs: https://docs.streamlit.io/streamlit-community-cloud
- Supabase docs: https://supabase.com/docs

---

**You're all set! 🎉 Your TrackIQ app should now be live and accessible!**

