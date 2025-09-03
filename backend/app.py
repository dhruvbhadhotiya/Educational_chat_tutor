"""
Educational Chat Tutor Flask Application
"""
import os
from flask import Flask
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from dotenv import load_dotenv

from config import DevelopmentConfig, ProductionConfig
from database import db
from utils.logging_config import setup_logging

# Load environment variables
load_dotenv()

def create_app(config_name='development'):
    """Application factory"""
    app = Flask(__name__)
    
    # Load configuration
    if config_name == 'production':
        app.config.from_object(ProductionConfig)
    else:
        app.config.from_object(DevelopmentConfig)
    
    # Initialize extensions
    db.init_app(app)
    
    # Set up migrations
    migrate = Migrate(app, db)
    
    # Set up JWT
    jwt = JWTManager(app)
    
    # Set up CORS
    CORS(app, resources={
        r"/api/*": {
            "origins": [
                "http://localhost:8000", 
                "http://127.0.0.1:8000",
                "https://ai-tutor-frontend.onrender.com",
                "https://*.onrender.com"
            ],
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization"]
        }
    })
    
    # Set up rate limiting
    limiter = Limiter(
        key_func=get_remote_address,
        default_limits=["200 per day", "50 per hour"]
    )
    limiter.init_app(app)
    
    # Set up logging
    setup_logging(app)
    
    # Import all models to ensure they're registered with SQLAlchemy
    from models.user import User
    from models.course import Course
    from models.student_profile import StudentProfile
    from models.covered_topic import CoveredTopic
    from models.chat_history import ChatHistory
    from models.quiz_result import QuizResult
    from models.user_session import UserSession
    
    # Register blueprints
    from routes.auth import auth_bp
    from routes.tutor import tutor_bp
    from routes.profile import profile_bp
    from routes.course import course_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(tutor_bp, url_prefix='/api/tutor')
    app.register_blueprint(profile_bp, url_prefix='/api/profile')
    app.register_blueprint(course_bp, url_prefix='/api/courses')
    
    # Basic health check route
    @app.route('/api/health')
    def health_check():
        return {'status': 'healthy', 'message': 'Educational Chat Tutor API is running'}
    
    # CLI command for seeding database
    @app.cli.command('seed-db')
    def seed_database_command():
        """Seed the database with initial data."""
        print("Seeding database...")
        from utils.seed_data import seed_database
        seed_database()
        print("Database seeded successfully!")
    
    return app

# Create the Flask application
app = create_app()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)