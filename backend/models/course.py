"""
Course model for the Educational Chat Tutor application
"""
from datetime import datetime
from database import db


class Course(db.Model):
    """Course model for organizing educational content and curriculum"""
    __tablename__ = 'courses'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    subject = db.Column(db.String(50), nullable=False, index=True)  # calculus, programming, etc.
    difficulty_level = db.Column(db.String(20), index=True)  # beginner, intermediate, advanced
    description = db.Column(db.Text)
    topics = db.Column(db.JSON)  # List of topics in order
    estimated_duration = db.Column(db.Integer)  # in hours
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    
    # Relationships
    chat_history = db.relationship('ChatHistory', backref='course', cascade='all, delete-orphan')
    covered_topics = db.relationship('CoveredTopic', backref='course', cascade='all, delete-orphan')
    quiz_results = db.relationship('QuizResult', backref='course', cascade='all, delete-orphan')
    user_sessions = db.relationship('UserSession', backref='course')
    
    def __init__(self, name, subject, difficulty_level=None, description=None, topics=None):
        self.name = name
        self.subject = subject
        self.difficulty_level = difficulty_level
        self.description = description
        self.topics = topics or []
    
    def get_topic_list(self):
        """Get the list of topics for this course"""
        return self.topics if self.topics else []
    
    def add_topic(self, topic_name):
        """Add a topic to the course"""
        if not self.topics:
            self.topics = []
        if topic_name not in self.topics:
            self.topics.append(topic_name)
    
    def remove_topic(self, topic_name):
        """Remove a topic from the course"""
        if self.topics and topic_name in self.topics:
            self.topics.remove(topic_name)
    
    def get_prerequisites(self, topic_name):
        """Get prerequisite topics for a given topic"""
        if not self.topics or topic_name not in self.topics:
            return []
        
        topic_index = self.topics.index(topic_name)
        return self.topics[:topic_index]  # All topics before the current one
    
    def to_dict(self):
        """Convert course object to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'subject': self.subject,
            'difficulty_level': self.difficulty_level,
            'description': self.description,
            'topics': self.get_topic_list(),
            'estimated_duration': self.estimated_duration,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'is_active': self.is_active
        }
    
    @classmethod
    def get_by_subject(cls, subject):
        """Get all courses for a specific subject"""
        return cls.query.filter_by(subject=subject, is_active=True).all()
    
    @classmethod
    def get_by_difficulty(cls, difficulty_level):
        """Get all courses for a specific difficulty level"""
        return cls.query.filter_by(difficulty_level=difficulty_level, is_active=True).all()
    
    def __repr__(self):
        return f'<Course {self.name} ({self.subject})>'
