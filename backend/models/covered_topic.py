"""
Covered Topic model for the Educational Chat Tutor application
"""
from datetime import datetime
from database import db


class CoveredTopic(db.Model):
    """Model for tracking student progress on individual topics"""
    __tablename__ = 'covered_topics'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    topic_name = db.Column(db.String(200), nullable=False)
    
    # Progress Tracking
    mastery_level = db.Column(db.Float, default=0.0)  # 0.0 to 1.0
    status = db.Column(db.String(20), default='not_started')  # not_started, in_progress, completed, mastered
    
    # Time Tracking
    last_studied = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    total_time_spent = db.Column(db.Integer, default=0)  # in minutes
    study_session_count = db.Column(db.Integer, default=0)
    
    # Quiz Performance
    quiz_attempts = db.Column(db.Integer, default=0)
    best_quiz_score = db.Column(db.Float, default=0.0)
    average_quiz_score = db.Column(db.Float, default=0.0)
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Composite index for efficient queries
    __table_args__ = (
        db.Index('idx_user_course_topic', 'user_id', 'course_id', 'topic_name'),
    )
    
    def __init__(self, user_id, course_id, topic_name):
        self.user_id = user_id
        self.course_id = course_id
        self.topic_name = topic_name
    
    def update_study_session(self, duration_minutes):
        """Update progress after a study session"""
        self.last_studied = datetime.utcnow()
        self.total_time_spent += duration_minutes
        self.study_session_count += 1
        
        # Update status based on time spent
        if self.status == 'not_started':
            self.status = 'in_progress'
    
    def update_quiz_performance(self, quiz_score):
        """Update quiz performance metrics"""
        self.quiz_attempts += 1
        
        # Update best score
        if quiz_score > self.best_quiz_score:
            self.best_quiz_score = quiz_score
        
        # Calculate running average
        if self.quiz_attempts == 1:
            self.average_quiz_score = quiz_score
        else:
            # Running average formula
            self.average_quiz_score = (
                (self.average_quiz_score * (self.quiz_attempts - 1) + quiz_score) /
                self.quiz_attempts
            )
        
        # Update mastery level based on performance
        self.update_mastery_level()
    
    def update_mastery_level(self):
        """Calculate and update mastery level based on various factors"""
        # Mastery calculation based on multiple factors
        factors = {
            'quiz_performance': min(self.average_quiz_score / 100, 1.0) * 0.6,  # 60% weight
            'consistency': min(self.study_session_count / 10, 1.0) * 0.2,       # 20% weight
            'time_investment': min(self.total_time_spent / 120, 1.0) * 0.2      # 20% weight (2 hours)
        }
        
        self.mastery_level = sum(factors.values())
        
        # Update status based on mastery level
        if self.mastery_level >= 0.8:
            self.status = 'mastered'
        elif self.mastery_level >= 0.6:
            self.status = 'completed'
        elif self.mastery_level > 0:
            self.status = 'in_progress'
    
    def get_progress_percentage(self):
        """Get progress as percentage (0-100)"""
        return round(self.mastery_level * 100, 1)
    
    def is_mastered(self):
        """Check if topic has been mastered"""
        return self.mastery_level >= 0.8
    
    def needs_review(self, days=7):
        """Check if topic needs review based on time since last studied"""
        if not self.last_studied:
            return False
        
        days_since_study = (datetime.utcnow() - self.last_studied).days
        return days_since_study >= days and self.mastery_level < 1.0
    
    def to_dict(self):
        """Convert covered topic to dictionary"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'course_id': self.course_id,
            'topic_name': self.topic_name,
            'mastery_level': self.mastery_level,
            'progress_percentage': self.get_progress_percentage(),
            'status': self.status,
            'last_studied': self.last_studied.isoformat() if self.last_studied else None,
            'total_time_spent': self.total_time_spent,
            'study_session_count': self.study_session_count,
            'quiz_attempts': self.quiz_attempts,
            'best_quiz_score': self.best_quiz_score,
            'average_quiz_score': self.average_quiz_score,
            'is_mastered': self.is_mastered(),
            'needs_review': self.needs_review(),
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
    
    @classmethod
    def get_user_progress(cls, user_id, course_id=None):
        """Get all progress topics for a user, optionally filtered by course"""
        query = cls.query.filter_by(user_id=user_id)
        if course_id:
            query = query.filter_by(course_id=course_id)
        return query.order_by(cls.updated_at.desc()).all()
    
    @classmethod
    def get_mastered_topics(cls, user_id, course_id=None):
        """Get all mastered topics for a user"""
        query = cls.query.filter(cls.user_id == user_id, cls.mastery_level >= 0.8)
        if course_id:
            query = query.filter_by(course_id=course_id)
        return query.all()
    
    def __repr__(self):
        return f'<CoveredTopic {self.topic_name} (User {self.user_id}, Mastery: {self.mastery_level:.2f})>'
