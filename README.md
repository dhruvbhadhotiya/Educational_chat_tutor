# 🎓 Educational Chat Tutor - Setup & Running Guide

An AI-powered educational platform using Google Gemini AI for personalized tutoring in calculus, programming, and more.

## 🛠️ Prerequisites

Before running the application, make sure you have:

- **Python 3.9+** installed on your system
- **Git** for version control
- **Google Gemini API Key** (get from [Google AI Studio](https://makersuite.google.com/app/apikey))
- **Modern web browser** (Chrome, Firefox, Safari, Edge)

## 📁 Project Structure

```
Educational-Chat-Tutor/
├── backend/          # Flask API server
│   ├── app.py       # Main application
│   ├── models/      # Database models
│   ├── routes/      # API endpoints
│   ├── services/    # Business logic
│   └── utils/       # Utilities
├── frontend/         # Web interface
│   ├── index.html   # Main page
│   ├── css/         # Stylesheets
│   └── js/          # JavaScript
└── venv/            # Virtual environment
```

---

## 🚀 Quick Start Guide

### Step 1: Clone and Setup Environment

```bash
# Navigate to your project directory (if not already there)
cd D:\GLA\SEMESTER_3\Skill_Cread\W2

# Activate the virtual environment
# For Windows PowerShell:
venv\Scripts\Activate.ps1

# For Windows Command Prompt:
venv\Scripts\activate

# For macOS/Linux:
source venv/bin/activate
```

### Step 2: Install Dependencies

```bash
# Navigate to backend directory
cd backend

# Install Python packages
pip install -r requirements.txt
```

### Step 3: Set Environment Variables

```bash
# Set your Gemini API key (REQUIRED)
# Windows PowerShell:
$env:GEMINI_API_KEY="YOUR_ACTUAL_API_KEY_HERE"

# Windows Command Prompt:
set GEMINI_API_KEY=YOUR_ACTUAL_API_KEY_HERE

# macOS/Linux:
export GEMINI_API_KEY="YOUR_ACTUAL_API_KEY_HERE"
```

**⚠️ Important:** Replace `YOUR_ACTUAL_API_KEY_HERE` with your real Gemini API key!

### Step 4: Initialize Database

```bash
# Initialize database migrations
flask db init

# Create initial migration
flask db migrate -m "Initial migration"

# Apply migrations
flask db upgrade

# Seed database with sample courses
python -c "from app import app; from utils.seed_data import seed_database; app.app_context().push(); seed_database()"
```

### Step 5: Start the Backend Server

```bash
# Make sure you're in the backend directory
cd backend

# Run the Flask development server
python app.py
```

You should see:
```
 * Running on http://localhost:5000
 * Debug mode: on
```

### Step 6: Open the Frontend

Open a **new terminal/command prompt** and:

```bash
# Navigate to frontend directory
cd frontend

# Option 1: Open directly in browser
start index.html    # Windows
open index.html     # macOS
xdg-open index.html # Linux

# Option 2: Use a simple HTTP server (recommended)
# Python 3:
python -m http.server 8000

# Then open: http://localhost:8000
```

---

## 🧪 Test the Application

### 1. Backend API Test

Open a new terminal and test the backend:

```bash
# Test health endpoint
curl http://localhost:5000/api/health

# Should return:
# {"status": "healthy", "message": "Educational Chat Tutor API is running"}
```

### 2. Frontend Test

1. Open your browser to `http://localhost:8000` (if using HTTP server) or open `index.html` directly
2. You should see the Educational Chat Tutor homepage
3. Click **"Sign Up"** to create an account
4. After registration, try the **"Tutor"** section to chat with AI

### 3. Full Integration Test

```bash
# Run the comprehensive test script
cd backend
python test_backend_apis.py
```

---

## 🎯 Using the Application

### 1. **Create Account**
- Click "Sign Up" 
- Fill in username, email, password
- Login automatically after registration

### 2. **Browse Courses**
- Visit "Courses" section
- See available courses in calculus, programming, etc.
- Click on a course to select it

### 3. **Start Tutoring**
- Go to "Tutor" section  
- Select a course from dropdown
- Start chatting with the AI tutor!
- Ask questions like:
  - "What is a derivative?"
  - "Explain Python functions"
  - "Help me solve this calculus problem"

### 4. **Manage Profile**
- Visit "Profile" section
- Set learning style (Visual/Auditory/Kinesthetic)
- Set experience level (Beginner/Intermediate/Advanced)
- View your progress and statistics

---

## 🔧 Troubleshooting

### Common Issues & Solutions

#### 1. **"Module not found" errors**
```bash
# Make sure virtual environment is activated
venv\Scripts\Activate.ps1

# Reinstall requirements
pip install -r requirements.txt
```

#### 2. **"GEMINI_API_KEY not found"**
```bash
# Set the API key in your current session
$env:GEMINI_API_KEY="your-actual-api-key"

# Verify it's set
echo $env:GEMINI_API_KEY
```

#### 3. **Database errors**
```bash
# Reset database
rm -f backend/instance/database.db  # Linux/Mac
del backend\instance\database.db    # Windows

# Recreate database
flask db upgrade
python -c "from app import app; from utils.seed_data import seed_database; app.app_context().push(); seed_database()"
```

#### 4. **Port already in use**
```bash
# Use different port for Flask
python app.py --port 5001

# Use different port for frontend
python -m http.server 8001
```

#### 5. **CORS errors in browser**
- Make sure both backend (port 5000) and frontend (port 8000) are running
- Use the HTTP server for frontend instead of opening file directly
- Check browser console for specific error messages

### Getting API Key

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with Google account
3. Click "Create API Key" 
4. Copy the generated key
5. Use it in the environment variable

---

## 📱 Features Available

✅ **User Authentication** - Register, login, logout  
✅ **Course Catalog** - Browse and enroll in courses  
✅ **AI Tutoring** - Interactive chat with Gemini AI  
✅ **Progress Tracking** - View learning statistics  
✅ **Profile Management** - Customize learning preferences  
✅ **Session Continuity** - Resume previous conversations  
✅ **Responsive Design** - Works on desktop and mobile  

---

## 🎊 Sample Interactions

Try these with the AI tutor:

**Calculus:**
- "Explain derivatives in simple terms"
- "How do I find the derivative of x²?"
- "What's the chain rule?"

**Programming:**
- "What are Python functions?"
- "Explain loops in programming"  
- "How do I handle errors in Python?"

**General:**
- "I'm struggling with this concept..."
- "Can you give me a step-by-step solution?"
- "What should I study next?"

---

## 🚀 You're Ready!

Your Educational Chat Tutor is now running! The AI is ready to help students learn calculus, programming, and more with personalized, interactive tutoring sessions.

**Happy Learning! 🎓✨**
