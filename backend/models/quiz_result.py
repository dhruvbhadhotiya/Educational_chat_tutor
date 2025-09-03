"""
Quiz Result model for the Educational Chat Tutor application
"""
from datetime import datetime
from database import db


class QuizResult(db.Model):
    """Model for storing quiz results and performance analytics"""
    __tablename__ = 'quiz_results'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    
    # Quiz Metadata
    topic = db.Column(db.String(100), nullable=False, index=True)
    quiz_type = db.Column(db.String(50))  # practice, assessment, review
    difficulty_level = db.Column(db.String(20), index=True)  # easy, medium, hard
    
    # Quiz Content and Responses
    questions = db.Column(db.JSON, nullable=False)  # Generated questions
    answers = db.Column(db.JSON, nullable=False)    # User answers
    
    # Performance Metrics
    score = db.Column(db.Float, nullable=False)  # Score as percentage (0-100)
    total_questions = db.Column(db.Integer, nullable=False)
    correct_answers = db.Column(db.Integer, nullable=False)
    time_taken = db.Column(db.Integer)  # in seconds
    
    # AI Feedback
    feedback = db.Column(db.Text)  # Detailed feedback from Gemini
    strengths = db.Column(db.JSON)  # Identified strong areas
    weaknesses = db.Column(db.JSON)  # Areas needing improvement
    recommendations = db.Column(db.JSON)  # Next steps and recommendations
    
    # Status and Tracking
    is_completed = db.Column(db.Boolean, default=False)
    attempts_count = db.Column(db.Integer, default=1)  # If user retakes
    
    # Timestamps
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    
    # Indexes for performance
    __table_args__ = (
        db.Index('idx_user_topic_score', 'user_id', 'topic', 'score'),
        db.Index('idx_user_completed', 'user_id', 'completed_at'),
    )
    
    def __init__(self, user_id, course_id, topic, questions, quiz_type='practice', difficulty_level='medium'):
        self.user_id = user_id
        self.course_id = course_id
        self.topic = topic
        self.quiz_type = quiz_type
        self.difficulty_level = difficulty_level
        self.questions = questions
        self.total_questions = len(questions) if questions else 0
        self.answers = []
        self.score = 0.0
        self.correct_answers = 0
    
    def submit_answers(self, user_answers):
        """Submit quiz answers and calculate score"""
        self.answers = user_answers
        self.completed_at = datetime.utcnow()
        self.is_completed = True
        
        # Calculate score
        self._calculate_score()
    
    def _calculate_score(self):
        """Calculate quiz score based on correct answers"""
        if not self.questions or not self.answers:
            self.score = 0.0
            self.correct_answers = 0
            return
        
        correct_count = 0
        for i, question in enumerate(self.questions):
            if i < len(self.answers):
                user_answer = self.answers[i]
                correct_answer = question.get('correct_answer', '')
                
                # Simple string comparison (can be enhanced for different question types)
                if str(user_answer).strip().lower() == str(correct_answer).strip().lower():
                    correct_count += 1
        
        self.correct_answers = correct_count
        self.score = (correct_count / self.total_questions) * 100 if self.total_questions > 0 else 0.0
    
    def calculate_time_taken(self):
        """Calculate time taken for the quiz"""
        if self.started_at and self.completed_at:
            delta = self.completed_at - self.started_at
            self.time_taken = int(delta.total_seconds())
            return self.time_taken
        return 0
    
    def get_grade_letter(self):
        """Get letter grade based on score"""
        if self.score >= 90:
            return 'A'
        elif self.score >= 80:
            return 'B'
        elif self.score >= 70:
            return 'C'
        elif self.score >= 60:
            return 'D'
        else:
            return 'F'
    
    def is_passing(self, passing_score=70):
        """Check if the quiz result is passing"""
        return self.score >= passing_score
    
    def add_ai_feedback(self, feedback_text, strengths=None, weaknesses=None, recommendations=None):
        """Add AI-generated feedback and recommendations"""
        self.feedback = feedback_text
        self.strengths = strengths or []
        self.weaknesses = weaknesses or []
        self.recommendations = recommendations or []
    
    def get_question_analysis(self):
        """Analyze performance by question"""
        if not self.questions or not self.answers:
            return []
        
        analysis = []
        for i, question in enumerate(self.questions):
            user_answer = self.answers[i] if i < len(self.answers) else None
            correct_answer = question.get('correct_answer', '')
            is_correct = (
                str(user_answer).strip().lower() == str(correct_answer).strip().lower()
                if user_answer is not None else False
            )
            
            analysis.append({
                'question_id': i + 1,
                'question': question.get('question', ''),
                'user_answer': user_answer,
                'correct_answer': correct_answer,
                'is_correct': is_correct,
                'explanation': question.get('explanation', ''),
                'difficulty': question.get('difficulty', self.difficulty_level)
            })
        
        return analysis
    
    def to_dict(self, include_questions=False, include_analysis=False):
        """Convert quiz result to dictionary"""
        result = {
            'id': self.id,
            'user_id': self.user_id,
            'course_id': self.course_id,
            'topic': self.topic,
            'quiz_type': self.quiz_type,
            'difficulty_level': self.difficulty_level,
            'score': self.score,
            'grade_letter': self.get_grade_letter(),
            'total_questions': self.total_questions,
            'correct_answers': self.correct_answers,
            'time_taken': self.time_taken,
            'is_passing': self.is_passing(),
            'is_completed': self.is_completed,
            'attempts_count': self.attempts_count,
            'feedback': self.feedback,
            'strengths': self.strengths or [],
            'weaknesses': self.weaknesses or [],
            'recommendations': self.recommendations or [],
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None
        }
        
        if include_questions:
            result['questions'] = self.questions
            result['answers'] = self.answers
        
        if include_analysis:
            result['question_analysis'] = self.get_question_analysis()
        
        return result
    
    @classmethod
    def get_user_results(cls, user_id, course_id=None, topic=None, limit=50):
        """Get quiz results for a user"""
        query = cls.query.filter_by(user_id=user_id)
        if course_id:
            query = query.filter_by(course_id=course_id)
        if topic:
            query = query.filter_by(topic=topic)
        return query.order_by(cls.completed_at.desc()).limit(limit).all()
    
    @classmethod
    def get_topic_performance(cls, user_id, topic):
        """Get performance statistics for a specific topic"""
        results = cls.query.filter_by(user_id=user_id, topic=topic).all()
        if not results:
            return None
        
        scores = [r.score for r in results if r.is_completed]
        if not scores:
            return None
        
        return {
            'topic': topic,
            'attempts': len(scores),
            'average_score': sum(scores) / len(scores),
            'best_score': max(scores),
            'latest_score': scores[-1],
            'improvement': scores[-1] - scores[0] if len(scores) > 1 else 0
        }
    
    @classmethod
    def get_user_analytics(cls, user_id, days=30):
        """Get comprehensive quiz analytics for a user"""
        from datetime import timedelta
        
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        results = cls.query.filter(
            cls.user_id == user_id,
            cls.completed_at >= cutoff_date,
            cls.is_completed == True
        ).all()
        
        if not results:
            return None
        
        return {
            'total_quizzes': len(results),
            'average_score': sum(r.score for r in results) / len(results),
            'passing_rate': len([r for r in results if r.is_passing()]) / len(results) * 100,
            'topics_practiced': len(set(r.topic for r in results)),
            'total_time_minutes': sum(r.time_taken for r in results if r.time_taken) / 60,
            'grade_distribution': {
                'A': len([r for r in results if r.get_grade_letter() == 'A']),
                'B': len([r for r in results if r.get_grade_letter() == 'B']),
                'C': len([r for r in results if r.get_grade_letter() == 'C']),
                'D': len([r for r in results if r.get_grade_letter() == 'D']),
                'F': len([r for r in results if r.get_grade_letter() == 'F'])
            }
        }
    
    def __repr__(self):
        return f'<QuizResult {self.topic} - {self.score}% (User {self.user_id})>'
