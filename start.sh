#!/usr/bin/env bash
# Render start script for Educational Chat Tutor

cd backend
export GEMINI_API_KEY=$GEMINI_API_KEY
export FLASK_ENV=development
export FLASK_DEBUG=True

# Start the Flask application with gunicorn
gunicorn --bind 0.0.0.0:$PORT app:app --workers 1 --timeout 120
