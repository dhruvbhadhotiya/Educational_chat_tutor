"""
Student Profile model for the Educational Chat Tutor application
"""
from datetime import datetime
from database import db


class StudentProfile(db.Model):
    """Student Profile model for detailed learning preferences and analytics"""
    __tablename__ = 'student_profiles'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
    
    # Learning Preferences
    learning_style = db.Column(db.String(20))  # visual, auditory, kinesthetic
    current_level = db.Column(db.String(20), default='beginner')  # beginner, intermediate, advanced
    preferred_subjects = db.Column(db.JSON)  # List of subjects user is interested in
    learning_goals = db.Column(db.Text)  # User's learning objectives
    study_schedule = db.Column(db.JSON)  # Preferred study times and frequency
    
    # Activity Tracking
    last_active = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    total_study_time = db.Column(db.Integer, default=0)  # in minutes
    learning_streak = db.Column(db.Integer, default=0)  # consecutive days of activity
    
    # Performance Metrics
    average_quiz_score = db.Column(db.Float, default=0.0)
    topics_mastered = db.Column(db.Integer, default=0)
    total_sessions = db.Column(db.Integer, default=0)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __init__(self, user_id, learning_style=None, current_level='beginner'):
        self.user_id = user_id
        self.learning_style = learning_style
        self.current_level = current_level
        self.preferred_subjects = []
        self.study_schedule = {}
    
    def add_preferred_subject(self, subject):
        """Add a subject to the user's preferred subjects"""
        if not self.preferred_subjects:
            self.preferred_subjects = []
        if subject not in self.preferred_subjects:
            self.preferred_subjects.append(subject)
    
    def remove_preferred_subject(self, subject):
        """Remove a subject from the user's preferred subjects"""
        if self.preferred_subjects and subject in self.preferred_subjects:
            self.preferred_subjects.remove(subject)
    
    def update_activity(self, session_duration_minutes=0):
        """Update activity metrics after a study session"""
        self.last_active = datetime.utcnow()
        self.total_study_time += session_duration_minutes
        self.total_sessions += 1
        
        # Update learning streak (simplified logic)
        # In a real implementation, this would check if the user studied yesterday
        self.learning_streak += 1
    
    def calculate_average_quiz_score(self):
        """Calculate the average quiz score from all quiz results"""
        from models.quiz_result import QuizResult
        
        quiz_results = QuizResult.query.filter_by(user_id=self.user_id).all()
        if not quiz_results:
            return 0.0
        
        total_score = sum(result.score for result in quiz_results)
        self.average_quiz_score = total_score / len(quiz_results)
        return self.average_quiz_score
    
    def count_mastered_topics(self):
        """Count topics that have been mastered (mastery_level >= 0.8)"""
        from models.covered_topic import CoveredTopic
        
        mastered_topics = CoveredTopic.query.filter(
            CoveredTopic.user_id == self.user_id,
            CoveredTopic.mastery_level >= 0.8
        ).count()
        
        self.topics_mastered = mastered_topics
        return self.topics_mastered
    
    def get_learning_analytics(self):
        """Get comprehensive learning analytics for the student"""
        return {
            'total_study_time_hours': round(self.total_study_time / 60, 2),
            'learning_streak_days': self.learning_streak,
            'average_quiz_score': self.average_quiz_score,
            'topics_mastered': self.topics_mastered,
            'total_sessions': self.total_sessions,
            'last_active': self.last_active.isoformat() if self.last_active else None
        }
    
    def to_dict(self):
        """Convert student profile to dictionary"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'learning_style': self.learning_style,
            'current_level': self.current_level,
            'preferred_subjects': self.preferred_subjects or [],
            'learning_goals': self.learning_goals,
            'study_schedule': self.study_schedule or {},
            'last_active': self.last_active.isoformat() if self.last_active else None,
            'total_study_time': self.total_study_time,
            'learning_streak': self.learning_streak,
            'average_quiz_score': self.average_quiz_score,
            'topics_mastered': self.topics_mastered,
            'total_sessions': self.total_sessions,
            'analytics': self.get_learning_analytics(),
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
    
    def __repr__(self):
        return f'<StudentProfile for User {self.user_id}>'
