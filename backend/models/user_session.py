"""
User Session model for the Educational Chat Tutor application
"""
from datetime import datetime
import uuid
from database import db


class UserSession(db.Model):
    """Model for tracking user tutoring sessions"""
    __tablename__ = 'user_sessions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'))
    session_id = db.Column(db.String(50), unique=True, nullable=False, index=True)
    
    # Session Details
    current_topic = db.Column(db.String(100))
    session_type = db.Column(db.String(20), default='tutoring')  # tutoring, quiz, review
    
    # Timing Information
    start_time = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    end_time = db.Column(db.DateTime)
    last_activity = db.Column(db.DateTime, default=datetime.utcnow)
    total_duration = db.Column(db.Integer)  # in minutes
    
    # Activity Metrics
    messages_count = db.Column(db.Integer, default=0)
    topics_covered = db.Column(db.JSON)  # List of topics discussed in this session
    questions_asked = db.Column(db.Integer, default=0)
    
    # Session Status
    status = db.Column(db.String(20), default='active')  # active, paused, completed, abandoned
    
    # Context and Metadata
    session_goals = db.Column(db.JSON)  # What the user wants to achieve
    session_notes = db.Column(db.Text)  # AI-generated session summary
    
    # Indexes for performance
    __table_args__ = (
        db.Index('idx_user_start_time', 'user_id', 'start_time'),
        db.Index('idx_session_status', 'session_id', 'status'),
    )
    
    def __init__(self, user_id, course_id=None, session_type='tutoring'):
        self.user_id = user_id
        self.course_id = course_id
        self.session_id = self.generate_session_id()
        self.session_type = session_type
        self.topics_covered = []
        self.session_goals = []
    
    @staticmethod
    def generate_session_id():
        """Generate a unique session ID"""
        return str(uuid.uuid4())[:8] + '_' + datetime.utcnow().strftime('%Y%m%d_%H%M')
    
    def add_message(self):
        """Increment message count and update last activity"""
        self.messages_count += 1
        self.last_activity = datetime.utcnow()
    
    def add_topic(self, topic_name):
        """Add a topic to the session's covered topics"""
        if not self.topics_covered:
            self.topics_covered = []
        
        if topic_name and topic_name not in self.topics_covered:
            self.topics_covered.append(topic_name)
            
        # Update current topic
        self.current_topic = topic_name
    
    def add_goal(self, goal):
        """Add a learning goal for this session"""
        if not self.session_goals:
            self.session_goals = []
        
        if goal and goal not in self.session_goals:
            self.session_goals.append(goal)
    
    def pause_session(self):
        """Pause the current session"""
        self.status = 'paused'
        self.last_activity = datetime.utcnow()
    
    def resume_session(self):
        """Resume a paused session"""
        if self.status == 'paused':
            self.status = 'active'
            self.last_activity = datetime.utcnow()
    
    def end_session(self, session_notes=None):
        """End the session and calculate duration"""
        self.end_time = datetime.utcnow()
        self.status = 'completed'
        
        if self.start_time:
            duration_seconds = (self.end_time - self.start_time).total_seconds()
            self.total_duration = int(duration_seconds / 60)  # Convert to minutes
        
        if session_notes:
            self.session_notes = session_notes
    
    def abandon_session(self):
        """Mark session as abandoned (user left without proper ending)"""
        self.status = 'abandoned'
        self.last_activity = datetime.utcnow()
        
        # Calculate duration up to last activity
        if self.start_time and self.last_activity:
            duration_seconds = (self.last_activity - self.start_time).total_seconds()
            self.total_duration = int(duration_seconds / 60)
    
    def is_active(self):
        """Check if session is currently active"""
        return self.status == 'active'
    
    def is_expired(self, timeout_minutes=60):
        """Check if session has expired due to inactivity"""
        if not self.is_active() or not self.last_activity:
            return False
        
        inactive_minutes = (datetime.utcnow() - self.last_activity).total_seconds() / 60
        return inactive_minutes > timeout_minutes
    
    def get_session_duration_formatted(self):
        """Get formatted session duration"""
        if not self.total_duration:
            return "0 min"
        
        hours = self.total_duration // 60
        minutes = self.total_duration % 60
        
        if hours > 0:
            return f"{hours}h {minutes}m"
        else:
            return f"{minutes}m"
    
    def get_activity_summary(self):
        """Get summary of session activity"""
        return {
            'duration': self.get_session_duration_formatted(),
            'messages_exchanged': self.messages_count,
            'topics_covered': len(self.topics_covered or []),
            'questions_asked': self.questions_asked,
            'goals_set': len(self.session_goals or [])
        }
    
    def to_dict(self, include_details=False):
        """Convert session to dictionary"""
        result = {
            'id': self.id,
            'user_id': self.user_id,
            'course_id': self.course_id,
            'session_id': self.session_id,
            'current_topic': self.current_topic,
            'session_type': self.session_type,
            'status': self.status,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'last_activity': self.last_activity.isoformat() if self.last_activity else None,
            'total_duration': self.total_duration,
            'duration_formatted': self.get_session_duration_formatted(),
            'messages_count': self.messages_count,
            'questions_asked': self.questions_asked,
            'activity_summary': self.get_activity_summary()
        }
        
        if include_details:
            result.update({
                'topics_covered': self.topics_covered or [],
                'session_goals': self.session_goals or [],
                'session_notes': self.session_notes
            })
        
        return result
    
    @classmethod
    def get_active_session(cls, user_id):
        """Get the active session for a user"""
        return cls.query.filter_by(
            user_id=user_id,
            status='active'
        ).first()
    
    @classmethod
    def get_recent_sessions(cls, user_id, limit=10):
        """Get recent sessions for a user"""
        return cls.query.filter_by(
            user_id=user_id
        ).order_by(
            cls.start_time.desc()
        ).limit(limit).all()
    
    @classmethod
    def get_user_session_stats(cls, user_id, days=30):
        """Get session statistics for a user"""
        from datetime import timedelta
        
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        sessions = cls.query.filter(
            cls.user_id == user_id,
            cls.start_time >= cutoff_date
        ).all()
        
        if not sessions:
            return None
        
        completed_sessions = [s for s in sessions if s.status == 'completed']
        total_duration = sum(s.total_duration for s in completed_sessions if s.total_duration)
        
        return {
            'total_sessions': len(sessions),
            'completed_sessions': len(completed_sessions),
            'total_study_time_minutes': total_duration,
            'average_session_duration': total_duration / len(completed_sessions) if completed_sessions else 0,
            'total_messages': sum(s.messages_count for s in sessions),
            'unique_topics_covered': len(set(
                topic for s in sessions for topic in (s.topics_covered or [])
            ))
        }
    
    @classmethod
    def cleanup_expired_sessions(cls, timeout_minutes=60):
        """Clean up expired active sessions"""
        from datetime import timedelta
        
        cutoff_time = datetime.utcnow() - timedelta(minutes=timeout_minutes)
        
        expired_sessions = cls.query.filter(
            cls.status == 'active',
            cls.last_activity < cutoff_time
        ).all()
        
        for session in expired_sessions:
            session.abandon_session()
        
        return len(expired_sessions)
    
    def __repr__(self):
        return f'<UserSession {self.session_id} (User {self.user_id}, Status: {self.status})>'
