#!/usr/bin/env bash
# Render build script for Educational Chat Tutor (Development Configuration)

set -o errexit  # exit on error

echo "🚀 Starting build process..."

# Install backend dependencies
echo "📦 Installing Python dependencies..."
cd backend
pip install --upgrade pip
pip install -r requirements.txt

# Initialize database (SQLite)
echo "🗄️ Setting up SQLite database..."
python -c "
from app import app, db
with app.app_context():
    db.create_all()
    print('Database tables created successfully')
"

# Seed database with initial data
echo "🌱 Seeding database..."
flask seed-db

echo "✅ Build completed successfully with SQLite!"
