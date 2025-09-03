"""
Chat History model for the Educational Chat Tutor application
"""
from datetime import datetime
import json
from database import db


class ChatHistory(db.Model):
    """Model for storing chat conversation history and context"""
    __tablename__ = 'chat_history'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    session_id = db.Column(db.String(50), nullable=False, index=True)
    
    # Message Details
    message_type = db.Column(db.String(20), nullable=False)  # user, assistant, system
    content = db.Column(db.Text, nullable=False)
    topic = db.Column(db.String(100), index=True)  # Current topic being discussed
    
    # Context and Metadata
    context_data = db.Column(db.JSON)  # Additional context for AI processing
    parent_message_id = db.Column(db.Integer, db.ForeignKey('chat_history.id'))
    
    # Feedback and Quality
    user_rating = db.Column(db.Integer)  # 1-5 rating from user
    was_helpful = db.Column(db.Boolean)
    
    # Timestamps
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    # Relationships
    replies = db.relationship('ChatHistory', backref=db.backref('parent_message', remote_side=[id]))
    
    # Indexes for performance
    __table_args__ = (
        db.Index('idx_session_timestamp', 'session_id', 'timestamp'),
        db.Index('idx_user_session', 'user_id', 'session_id'),
        db.Index('idx_topic_timestamp', 'topic', 'timestamp'),
    )
    
    def __init__(self, user_id, course_id, session_id, message_type, content, topic=None):
        self.user_id = user_id
        self.course_id = course_id
        self.session_id = session_id
        self.message_type = message_type
        self.content = content
        self.topic = topic
        self.context_data = {}
    
    def add_context(self, key, value):
        """Add context data for AI processing"""
        if not self.context_data:
            self.context_data = {}
        self.context_data[key] = value
    
    def get_context(self, key, default=None):
        """Get context data"""
        if not self.context_data:
            return default
        return self.context_data.get(key, default)
    
    def set_user_feedback(self, rating=None, helpful=None):
        """Set user feedback for this message"""
        if rating is not None:
            self.user_rating = max(1, min(5, rating))  # Ensure rating is 1-5
        if helpful is not None:
            self.was_helpful = helpful
    
    def is_user_message(self):
        """Check if this is a user message"""
        return self.message_type == 'user'
    
    def is_assistant_message(self):
        """Check if this is an assistant message"""
        return self.message_type == 'assistant'
    
    def is_system_message(self):
        """Check if this is a system message"""
        return self.message_type == 'system'
    
    def get_conversation_context(self, max_messages=10):
        """Get recent conversation context for AI processing"""
        recent_messages = ChatHistory.query.filter_by(
            session_id=self.session_id
        ).filter(
            ChatHistory.timestamp <= self.timestamp
        ).order_by(
            ChatHistory.timestamp.desc()
        ).limit(max_messages).all()
        
        # Reverse to get chronological order
        recent_messages.reverse()
        
        return [
            {
                'type': msg.message_type,
                'content': msg.content,
                'topic': msg.topic,
                'timestamp': msg.timestamp.isoformat()
            }
            for msg in recent_messages
        ]
    
    def to_dict(self, include_context=False):
        """Convert chat history to dictionary"""
        result = {
            'id': self.id,
            'user_id': self.user_id,
            'course_id': self.course_id,
            'session_id': self.session_id,
            'message_type': self.message_type,
            'content': self.content,
            'topic': self.topic,
            'parent_message_id': self.parent_message_id,
            'user_rating': self.user_rating,
            'was_helpful': self.was_helpful,
            'timestamp': self.timestamp.isoformat()
        }
        
        if include_context and self.context_data:
            result['context_data'] = self.context_data
        
        return result
    
    @classmethod
    def get_session_history(cls, session_id, limit=50):
        """Get conversation history for a session"""
        return cls.query.filter_by(
            session_id=session_id
        ).order_by(cls.timestamp.asc()).limit(limit).all()
    
    @classmethod
    def get_user_history(cls, user_id, course_id=None, limit=100):
        """Get conversation history for a user"""
        query = cls.query.filter_by(user_id=user_id)
        if course_id:
            query = query.filter_by(course_id=course_id)
        return query.order_by(cls.timestamp.desc()).limit(limit).all()
    
    @classmethod
    def get_topic_history(cls, user_id, topic, limit=20):
        """Get conversation history for a specific topic"""
        return cls.query.filter_by(
            user_id=user_id,
            topic=topic
        ).order_by(cls.timestamp.desc()).limit(limit).all()
    
    @classmethod
    def get_recent_sessions(cls, user_id, days=7, limit=10):
        """Get recent unique sessions for a user"""
        from datetime import timedelta
        
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        # Get distinct session IDs
        sessions = db.session.query(
            cls.session_id,
            db.func.max(cls.timestamp).label('last_message')
        ).filter(
            cls.user_id == user_id,
            cls.timestamp >= cutoff_date
        ).group_by(
            cls.session_id
        ).order_by(
            db.text('last_message DESC')
        ).limit(limit).all()
        
        return sessions
    
    @classmethod
    def cleanup_old_messages(cls, days=90):
        """Clean up old chat messages (for maintenance)"""
        from datetime import timedelta
        
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        old_messages = cls.query.filter(cls.timestamp < cutoff_date)
        count = old_messages.count()
        old_messages.delete()
        return count
    
    def __repr__(self):
        return f'<ChatHistory {self.message_type} in session {self.session_id}>'
