"""
Student Profile Management Routes
Handles CRUD operations for student profiles and learning preferences
"""

from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from marshmallow import Schema, fields, validate, ValidationError
from datetime import datetime

from database import db
from models.user import User
from models.student_profile import StudentProfile
from models.covered_topic import CoveredTopic
from utils.logging_config import log_api_request, log_error, log_user_action

# Create blueprint
profile_bp = Blueprint('profile', __name__)


class StudentProfileSchema(Schema):
    """Schema for student profile data validation"""
    learning_style = fields.Str(
        validate=validate.OneOf(['visual', 'auditory', 'kinesthetic']),
        allow_none=True
    )
    current_level = fields.Str(
        validate=validate.OneOf(['beginner', 'intermediate', 'advanced']),
        allow_none=True
    )
    preferred_subjects = fields.List(fields.Str(), missing=[])
    learning_goals = fields.Str(validate=validate.Length(max=500), allow_none=True)
    study_schedule = fields.Dict(allow_none=True)


class ProfileUpdateSchema(Schema):
    """Schema for profile updates"""
    learning_style = fields.Str(
        validate=validate.OneOf(['visual', 'auditory', 'kinesthetic']),
        allow_none=True
    )
    current_level = fields.Str(
        validate=validate.OneOf(['beginner', 'intermediate', 'advanced']),
        allow_none=True
    )
    preferred_subjects = fields.List(fields.Str(), allow_none=True)
    learning_goals = fields.Str(validate=validate.Length(max=500), allow_none=True)
    study_schedule = fields.Dict(allow_none=True)


@profile_bp.route('', methods=['GET'])
@profile_bp.route('/', methods=['GET'])
@jwt_required()
def get_profile():
    """Get current user's student profile"""
    try:
        log_api_request(current_app.logger, request, get_jwt_identity())
        
        current_user_id = int(get_jwt_identity())
        user = User.query.get(current_user_id)
        
        if not user:
            return jsonify({
                'success': False,
                'message': 'User not found'
            }), 404
        
        # Get or create student profile
        profile = user.student_profile
        if not profile:
            profile = StudentProfile(
                user_id=current_user_id,
                learning_style='visual',
                current_level='beginner',
                preferred_subjects=[],
                learning_goals='',
                study_schedule={}
            )
            db.session.add(profile)
            db.session.commit()
            
            log_user_action(current_app.logger, current_user_id, 'profile_created', {
                'learning_style': profile.learning_style,
                'current_level': profile.current_level
            })
        
        # Calculate progress statistics
        total_topics = CoveredTopic.query.filter_by(user_id=current_user_id).count()
        mastered_topics = CoveredTopic.query.filter(
            CoveredTopic.user_id == current_user_id,
            CoveredTopic.mastery_level >= 0.8
        ).count()
        
        profile_data = {
            'user_id': profile.user_id,
            'username': user.username,
            'email': user.email,
            'learning_style': profile.learning_style,
            'current_level': profile.current_level,
            'preferred_subjects': profile.preferred_subjects or [],
            'learning_goals': profile.learning_goals,
            'study_schedule': profile.study_schedule or {},
            'last_active': profile.last_active.isoformat() if profile.last_active else None,
            'total_study_time': profile.total_study_time,
            'learning_streak': profile.learning_streak,
            'statistics': {
                'total_topics_studied': total_topics,
                'mastered_topics': mastered_topics,
                'mastery_percentage': round((mastered_topics / total_topics * 100), 1) if total_topics > 0 else 0
            },
            'created_at': user.created_at.isoformat(),
            'updated_at': user.updated_at.isoformat() if hasattr(user, 'updated_at') and user.updated_at else None
        }
        
        log_user_action(current_app.logger, current_user_id, 'profile_viewed', {})
        
        return jsonify({
            'success': True,
            'profile': profile_data
        })
        
    except Exception as e:
        error_message = f"Error retrieving profile: {str(e)}"
        log_error(current_app.logger, error_message)
        current_app.logger.error(error_message)
        
        return jsonify({
            'success': False,
            'message': 'Failed to retrieve profile'
        }), 500


@profile_bp.route('/', methods=['PUT'])
@jwt_required()
def update_profile():
    """Update current user's student profile"""
    try:
        log_api_request(current_app.logger, request, get_jwt_identity())
        
        # Validate request data
        schema = ProfileUpdateSchema()
        try:
            data = schema.load(request.json or {})
        except ValidationError as e:
            return jsonify({
                'success': False,
                'message': 'Invalid profile data',
                'errors': e.messages
            }), 400
        
        current_user_id = int(get_jwt_identity())
        user = User.query.get(current_user_id)
        
        if not user:
            return jsonify({
                'success': False,
                'message': 'User not found'
            }), 404
        
        # Get or create student profile
        profile = user.student_profile
        if not profile:
            profile = StudentProfile(user_id=current_user_id)
            db.session.add(profile)
        
        # Update profile fields
        if 'learning_style' in data and data['learning_style']:
            profile.learning_style = data['learning_style']
        
        if 'current_level' in data and data['current_level']:
            profile.current_level = data['current_level']
        
        if 'preferred_subjects' in data:
            profile.preferred_subjects = data['preferred_subjects']
        
        if 'learning_goals' in data:
            profile.learning_goals = data['learning_goals']
        
        if 'study_schedule' in data:
            profile.study_schedule = data['study_schedule']
        
        # Update last active timestamp
        profile.last_active = datetime.utcnow()
        
        db.session.commit()
        
        log_user_action(current_app.logger, current_user_id, 'profile_updated', {
            'updated_fields': list(data.keys()),
            'learning_style': profile.learning_style,
            'current_level': profile.current_level
        })
        
        return jsonify({
            'success': True,
            'message': 'Profile updated successfully',
            'profile': {
                'learning_style': profile.learning_style,
                'current_level': profile.current_level,
                'preferred_subjects': profile.preferred_subjects or [],
                'learning_goals': profile.learning_goals,
                'study_schedule': profile.study_schedule or {},
                'last_active': profile.last_active.isoformat()
            }
        })
        
    except Exception as e:
        db.session.rollback()
        error_message = f"Error updating profile: {str(e)}"
        log_error(current_app.logger, error_message)
        current_app.logger.error(error_message)
        
        return jsonify({
            'success': False,
            'message': 'Failed to update profile'
        }), 500


@profile_bp.route('/learning-style', methods=['GET'])
@jwt_required()
def get_learning_style():
    """Get current user's learning style"""
    try:
        current_user_id = int(get_jwt_identity())
        profile = StudentProfile.query.filter_by(user_id=current_user_id).first()
        
        return jsonify({
            'success': True,
            'learning_style': profile.learning_style if profile else 'visual'
        })
        
    except Exception as e:
        current_app.logger.error(f"Error getting learning style: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Failed to get learning style'
        }), 500


@profile_bp.route('/learning-style', methods=['PUT'])
@jwt_required()
def update_learning_style():
    """Update current user's learning style"""
    try:
        data = request.json or {}
        learning_style = data.get('learning_style')
        
        if learning_style not in ['visual', 'auditory', 'kinesthetic']:
            return jsonify({
                'success': False,
                'message': 'Invalid learning style. Must be: visual, auditory, or kinesthetic'
            }), 400
        
        current_user_id = int(get_jwt_identity())
        profile = StudentProfile.query.filter_by(user_id=current_user_id).first()
        
        if not profile:
            profile = StudentProfile(
                user_id=current_user_id,
                learning_style=learning_style
            )
            db.session.add(profile)
        else:
            profile.learning_style = learning_style
            profile.last_active = datetime.utcnow()
        
        db.session.commit()
        
        log_user_action(current_app.logger, current_user_id, 'learning_style_updated', {
            'new_learning_style': learning_style
        })
        
        return jsonify({
            'success': True,
            'message': 'Learning style updated successfully',
            'learning_style': learning_style
        })
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Error updating learning style: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Failed to update learning style'
        }), 500


@profile_bp.route('/progress', methods=['GET'])
@jwt_required()
def get_progress():
    """Get current user's learning progress"""
    try:
        current_user_id = int(get_jwt_identity())
        profile = StudentProfile.query.filter_by(user_id=current_user_id).first()
        
        # Get covered topics with progress
        covered_topics = CoveredTopic.query.filter_by(user_id=current_user_id).all()
        
        # Calculate statistics
        total_topics = len(covered_topics)
        total_time = sum(topic.total_time_spent for topic in covered_topics)
        average_mastery = sum(topic.mastery_level for topic in covered_topics) / total_topics if total_topics > 0 else 0
        
        # Group by subject/course
        progress_by_subject = {}
        for topic in covered_topics:
            if hasattr(topic, 'course') and topic.course:
                subject = topic.course.subject
            else:
                subject = 'General'
            
            if subject not in progress_by_subject:
                progress_by_subject[subject] = {
                    'total_topics': 0,
                    'mastered_topics': 0,
                    'total_time': 0,
                    'average_mastery': 0
                }
            
            progress_by_subject[subject]['total_topics'] += 1
            progress_by_subject[subject]['total_time'] += topic.total_time_spent
            if topic.mastery_level >= 0.8:
                progress_by_subject[subject]['mastered_topics'] += 1
        
        # Calculate averages
        for subject_data in progress_by_subject.values():
            if subject_data['total_topics'] > 0:
                subject_data['mastery_percentage'] = round(
                    (subject_data['mastered_topics'] / subject_data['total_topics']) * 100, 1
                )
            else:
                subject_data['mastery_percentage'] = 0
        
        progress_data = {
            'overall': {
                'total_topics_studied': total_topics,
                'total_study_time_minutes': total_time,
                'average_mastery_level': round(average_mastery, 3),
                'learning_streak': profile.learning_streak if profile else 0,
                'last_active': profile.last_active.isoformat() if profile and profile.last_active else None
            },
            'by_subject': progress_by_subject,
            'recent_topics': [
                {
                    'topic_name': topic.topic_name,
                    'mastery_level': topic.mastery_level,
                    'time_spent': topic.total_time_spent,
                    'last_studied': topic.last_studied.isoformat(),
                    'status': topic.status if hasattr(topic, 'status') else 'in_progress'
                }
                for topic in sorted(covered_topics, key=lambda x: x.last_studied, reverse=True)[:10]
            ]
        }
        
        log_user_action(current_app.logger, current_user_id, 'progress_viewed', {})
        
        return jsonify({
            'success': True,
            'progress': progress_data
        })
        
    except Exception as e:
        current_app.logger.error(f"Error getting progress: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Failed to get progress data'
        }), 500


@profile_bp.route('/analytics', methods=['GET'])
@jwt_required()
def get_analytics():
    """Get detailed analytics for the user's learning patterns"""
    try:
        current_user_id = int(get_jwt_identity())
        profile = StudentProfile.query.filter_by(user_id=current_user_id).first()
        
        if not profile:
            return jsonify({
                'success': False,
                'message': 'Profile not found'
            }), 404
        
        # Get learning analytics
        covered_topics = CoveredTopic.query.filter_by(user_id=current_user_id).all()
        
        # Calculate learning velocity (topics per week)
        if covered_topics:
            first_topic_date = min(topic.last_studied for topic in covered_topics)
            days_learning = (datetime.utcnow() - first_topic_date).days
            weeks_learning = max(days_learning / 7, 1)  # At least 1 week
            topics_per_week = len(covered_topics) / weeks_learning
        else:
            topics_per_week = 0
        
        # Learning consistency (study frequency)
        study_dates = [topic.last_studied.date() for topic in covered_topics]
        unique_study_dates = len(set(study_dates))
        
        analytics_data = {
            'learning_velocity': {
                'topics_per_week': round(topics_per_week, 2),
                'total_topics': len(covered_topics),
                'learning_period_days': (datetime.utcnow() - min(study_dates) if study_dates else datetime.utcnow()).days
            },
            'study_patterns': {
                'total_study_sessions': unique_study_dates,
                'average_session_time': round(sum(topic.total_time_spent for topic in covered_topics) / unique_study_dates, 1) if unique_study_dates > 0 else 0,
                'longest_streak': profile.learning_streak,
                'consistency_score': round((unique_study_dates / max((datetime.utcnow().date() - min(study_dates) if study_dates else datetime.utcnow().date()).days, 1)) * 100, 1) if study_dates else 0
            },
            'mastery_distribution': {
                'beginner': sum(1 for topic in covered_topics if topic.mastery_level < 0.4),
                'intermediate': sum(1 for topic in covered_topics if 0.4 <= topic.mastery_level < 0.8),
                'advanced': sum(1 for topic in covered_topics if topic.mastery_level >= 0.8)
            },
            'profile_info': {
                'learning_style': profile.learning_style,
                'current_level': profile.current_level,
                'preferred_subjects': profile.preferred_subjects or [],
                'total_study_time': profile.total_study_time
            }
        }
        
        return jsonify({
            'success': True,
            'analytics': analytics_data
        })
        
    except Exception as e:
        current_app.logger.error(f"Error getting analytics: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Failed to get analytics data'
        }), 500


@profile_bp.errorhandler(404)
def profile_not_found(error):
    """Handle profile not found errors"""
    return jsonify({
        'success': False,
        'message': 'Profile endpoint not found'
    }), 404


@profile_bp.errorhandler(500)
def profile_server_error(error):
    """Handle server errors"""
    return jsonify({
        'success': False,
        'message': 'Internal server error'
    }), 500
