"""
Course Management Routes
Handles course enrollment, curriculum management, and progress tracking
"""

from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from marshmallow import Schema, fields, validate, ValidationError
from datetime import datetime
from sqlalchemy import func

from database import db
from models.user import User
from models.course import Course
from models.student_profile import StudentProfile
from models.covered_topic import CoveredTopic
from utils.logging_config import log_api_request, log_error, log_user_action

# Create blueprint
course_bp = Blueprint('course', __name__)


class CourseEnrollmentSchema(Schema):
    """Schema for course enrollment"""
    course_id = fields.Int(required=True)


class CourseCreationSchema(Schema):
    """Schema for creating new courses (admin only)"""
    name = fields.Str(required=True, validate=validate.Length(min=1, max=100))
    subject = fields.Str(required=True, validate=validate.Length(min=1, max=50))
    difficulty_level = fields.Str(validate=validate.OneOf(['beginner', 'intermediate', 'advanced']))
    description = fields.Str(validate=validate.Length(max=1000))
    topics = fields.List(fields.Str(), missing=[])
    estimated_duration = fields.Int(validate=validate.Range(min=1))


@course_bp.route('', methods=['GET'])
@course_bp.route('/', methods=['GET'])
def get_courses():
    """Get all available courses"""
    try:
        log_api_request(current_app.logger, request)
        
        # Get query parameters
        subject = request.args.get('subject')
        difficulty = request.args.get('difficulty')
        page = request.args.get('page', 1, type=int)
        per_page = min(request.args.get('per_page', 10, type=int), 50)
        
        # Build query
        query = Course.query
        
        if subject:
            query = query.filter(Course.subject.ilike(f'%{subject}%'))
        
        if difficulty:
            query = query.filter(Course.difficulty_level == difficulty)
        
        # Paginate results
        courses_paginated = query.paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        courses_data = []
        for course in courses_paginated.items:
            # Get enrollment count
            enrollment_count = CoveredTopic.query.filter_by(course_id=course.id).distinct(CoveredTopic.user_id).count()
            
            courses_data.append({
                'id': course.id,
                'name': course.name,
                'subject': course.subject,
                'difficulty_level': course.difficulty_level,
                'description': course.description,
                'topics': course.topics or [],
                'estimated_duration': course.estimated_duration,
                'created_at': course.created_at.isoformat(),
                'enrollment_count': enrollment_count
            })
        
        return jsonify({
            'success': True,
            'courses': courses_data,
            'pagination': {
                'page': page,
                'pages': courses_paginated.pages,
                'per_page': per_page,
                'total': courses_paginated.total,
                'has_next': courses_paginated.has_next,
                'has_prev': courses_paginated.has_prev
            }
        })
        
    except Exception as e:
        error_message = f"Error retrieving courses: {str(e)}"
        log_error(current_app.logger, error_message)
        current_app.logger.error(error_message)
        
        return jsonify({
            'success': False,
            'message': 'Failed to retrieve courses'
        }), 500


@course_bp.route('/<int:course_id>', methods=['GET'])
def get_course(course_id):
    """Get detailed information about a specific course"""
    try:
        log_api_request(current_app.logger, request)
        
        course = Course.query.get(course_id)
        if not course:
            return jsonify({
                'success': False,
                'message': 'Course not found'
            }), 404
        
        # Get enrollment and completion statistics
        total_enrollments = CoveredTopic.query.filter_by(course_id=course_id).distinct(CoveredTopic.user_id).count()
        completed_enrollments = db.session.query(CoveredTopic.user_id).filter(
            CoveredTopic.course_id == course_id,
            CoveredTopic.mastery_level >= 0.8
        ).group_by(CoveredTopic.user_id).having(
            func.count(CoveredTopic.id) >= len(course.topics or [])
        ).count()
        
        course_data = {
            'id': course.id,
            'name': course.name,
            'subject': course.subject,
            'difficulty_level': course.difficulty_level,
            'description': course.description,
            'topics': course.topics or [],
            'estimated_duration': course.estimated_duration,
            'created_at': course.created_at.isoformat(),
            'statistics': {
                'total_enrollments': total_enrollments,
                'completed_enrollments': completed_enrollments,
                'completion_rate': round((completed_enrollments / total_enrollments * 100), 1) if total_enrollments > 0 else 0,
                'total_topics': len(course.topics or [])
            }
        }
        
        return jsonify({
            'success': True,
            'course': course_data
        })
        
    except Exception as e:
        error_message = f"Error retrieving course {course_id}: {str(e)}"
        log_error(current_app.logger, error_message)
        current_app.logger.error(error_message)
        
        return jsonify({
            'success': False,
            'message': 'Failed to retrieve course'
        }), 500


@course_bp.route('/<int:course_id>/enroll', methods=['POST'])
@jwt_required()
def enroll_in_course(course_id):
    """Enroll current user in a course"""
    try:
        log_api_request(current_app.logger, request, get_jwt_identity())
        
        current_user_id = int(get_jwt_identity())
        
        # Check if course exists
        course = Course.query.get(course_id)
        if not course:
            return jsonify({
                'success': False,
                'message': 'Course not found'
            }), 404
        
        # Check if user is already enrolled
        existing_enrollment = CoveredTopic.query.filter_by(
            user_id=current_user_id,
            course_id=course_id
        ).first()
        
        if existing_enrollment:
            return jsonify({
                'success': False,
                'message': 'Already enrolled in this course'
            }), 400
        
        # Create initial covered topic entries for course topics
        if course.topics:
            for topic_name in course.topics:
                covered_topic = CoveredTopic(
                    user_id=current_user_id,
                    course_id=course_id,
                    topic_name=topic_name,
                    mastery_level=0.0,
                    status='not_started'
                )
                db.session.add(covered_topic)
        
        db.session.commit()
        
        log_user_action(current_app.logger, current_user_id, 'course_enrolled', {
            'course_id': course_id,
            'course_name': course.name,
            'subject': course.subject,
            'topics_count': len(course.topics or [])
        })
        
        return jsonify({
            'success': True,
            'message': f'Successfully enrolled in {course.name}',
            'course': {
                'id': course.id,
                'name': course.name,
                'subject': course.subject,
                'topics_count': len(course.topics or [])
            }
        })
        
    except Exception as e:
        db.session.rollback()
        error_message = f"Error enrolling in course {course_id}: {str(e)}"
        log_error(current_app.logger, error_message)
        current_app.logger.error(error_message)
        
        return jsonify({
            'success': False,
            'message': 'Failed to enroll in course'
        }), 500


@course_bp.route('/enrolled', methods=['GET'])
@jwt_required()
def get_enrolled_courses():
    """Get courses the current user is enrolled in"""
    try:
        log_api_request(current_app.logger, request, get_jwt_identity())
        
        current_user_id = int(get_jwt_identity())
        
        # Get courses with user's progress
        enrolled_courses_query = db.session.query(Course).join(
            CoveredTopic, Course.id == CoveredTopic.course_id
        ).filter(CoveredTopic.user_id == current_user_id).distinct()
        
        enrolled_courses = []
        for course in enrolled_courses_query.all():
            # Get user's progress in this course
            course_topics = CoveredTopic.query.filter_by(
                user_id=current_user_id,
                course_id=course.id
            ).all()
            
            total_topics = len(course_topics)
            completed_topics = sum(1 for topic in course_topics if topic.mastery_level >= 0.8)
            average_mastery = sum(topic.mastery_level for topic in course_topics) / total_topics if total_topics > 0 else 0
            total_time = sum(topic.total_time_spent for topic in course_topics)
            
            # Find current/next topic
            current_topic = None
            next_topic = None
            for topic in course_topics:
                if topic.status == 'in_progress':
                    current_topic = topic.topic_name
                    break
                elif topic.status == 'not_started':
                    next_topic = topic.topic_name
                    break
            
            enrolled_courses.append({
                'id': course.id,
                'name': course.name,
                'subject': course.subject,
                'difficulty_level': course.difficulty_level,
                'description': course.description,
                'progress': {
                    'total_topics': total_topics,
                    'completed_topics': completed_topics,
                    'completion_percentage': round((completed_topics / total_topics * 100), 1) if total_topics > 0 else 0,
                    'average_mastery': round(average_mastery, 3),
                    'total_time_minutes': total_time,
                    'current_topic': current_topic,
                    'next_topic': next_topic
                },
                'enrolled_at': min(topic.last_studied for topic in course_topics) if course_topics else None
            })
        
        return jsonify({
            'success': True,
            'enrolled_courses': enrolled_courses,
            'total_enrolled': len(enrolled_courses)
        })
        
    except Exception as e:
        error_message = f"Error retrieving enrolled courses: {str(e)}"
        log_error(current_app.logger, error_message)
        current_app.logger.error(error_message)
        
        return jsonify({
            'success': False,
            'message': 'Failed to retrieve enrolled courses'
        }), 500


@course_bp.route('/<int:course_id>/progress', methods=['GET'])
@jwt_required()
def get_course_progress(course_id):
    """Get current user's progress in a specific course"""
    try:
        log_api_request(current_app.logger, request, get_jwt_identity())
        
        current_user_id = int(get_jwt_identity())
        
        # Check if course exists
        course = Course.query.get(course_id)
        if not course:
            return jsonify({
                'success': False,
                'message': 'Course not found'
            }), 404
        
        # Get user's progress in this course
        course_topics = CoveredTopic.query.filter_by(
            user_id=current_user_id,
            course_id=course_id
        ).all()
        
        if not course_topics:
            return jsonify({
                'success': False,
                'message': 'Not enrolled in this course'
            }), 400
        
        # Calculate detailed progress
        topics_progress = []
        for topic in course_topics:
            topics_progress.append({
                'topic_name': topic.topic_name,
                'mastery_level': topic.mastery_level,
                'time_spent': topic.total_time_spent,
                'quiz_attempts': topic.quiz_attempts,
                'best_quiz_score': topic.best_quiz_score,
                'status': topic.status if hasattr(topic, 'status') else 'in_progress',
                'last_studied': topic.last_studied.isoformat()
            })
        
        # Overall statistics
        total_topics = len(course_topics)
        completed_topics = sum(1 for topic in course_topics if topic.mastery_level >= 0.8)
        total_time = sum(topic.total_time_spent for topic in course_topics)
        average_mastery = sum(topic.mastery_level for topic in course_topics) / total_topics if total_topics > 0 else 0
        
        progress_data = {
            'course': {
                'id': course.id,
                'name': course.name,
                'subject': course.subject,
                'total_topics': len(course.topics or [])
            },
            'overall_progress': {
                'total_topics': total_topics,
                'completed_topics': completed_topics,
                'completion_percentage': round((completed_topics / total_topics * 100), 1) if total_topics > 0 else 0,
                'average_mastery': round(average_mastery, 3),
                'total_time_minutes': total_time,
                'estimated_completion_time': course.estimated_duration
            },
            'topics_progress': topics_progress,
            'last_activity': max(topic.last_studied for topic in course_topics).isoformat() if course_topics else None
        }
        
        return jsonify({
            'success': True,
            'progress': progress_data
        })
        
    except Exception as e:
        error_message = f"Error retrieving course progress: {str(e)}"
        log_error(current_app.logger, error_message)
        current_app.logger.error(error_message)
        
        return jsonify({
            'success': False,
            'message': 'Failed to retrieve course progress'
        }), 500


@course_bp.route('/subjects', methods=['GET'])
def get_subjects():
    """Get list of available subjects"""
    try:
        subjects = db.session.query(Course.subject).distinct().all()
        subjects_list = [subject[0] for subject in subjects]
        
        return jsonify({
            'success': True,
            'subjects': subjects_list
        })
        
    except Exception as e:
        current_app.logger.error(f"Error retrieving subjects: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Failed to retrieve subjects'
        }), 500


@course_bp.route('/recommendations', methods=['GET'])
@jwt_required()
def get_course_recommendations():
    """Get personalized course recommendations for the user"""
    try:
        current_user_id = int(get_jwt_identity())
        
        # Get user profile
        profile = StudentProfile.query.filter_by(user_id=current_user_id).first()
        if not profile:
            return jsonify({
                'success': False,
                'message': 'Profile not found. Please complete your profile first.'
            }), 400
        
        # Get enrolled courses
        enrolled_course_ids = db.session.query(CoveredTopic.course_id).filter_by(
            user_id=current_user_id
        ).distinct().subquery()
        
        # Find recommendations based on user profile
        recommendations_query = Course.query.filter(
            ~Course.id.in_(enrolled_course_ids)
        )
        
        # Filter by user's preferred subjects if available
        if profile.preferred_subjects:
            recommendations_query = recommendations_query.filter(
                Course.subject.in_(profile.preferred_subjects)
            )
        
        # Filter by user's level
        if profile.current_level:
            recommendations_query = recommendations_query.filter(
                Course.difficulty_level == profile.current_level
            )
        
        recommendations = recommendations_query.limit(5).all()
        
        recommendations_data = []
        for course in recommendations:
            recommendations_data.append({
                'id': course.id,
                'name': course.name,
                'subject': course.subject,
                'difficulty_level': course.difficulty_level,
                'description': course.description,
                'estimated_duration': course.estimated_duration,
                'match_reason': f"Matches your {profile.current_level} level" + 
                              (f" and interest in {course.subject}" if course.subject in (profile.preferred_subjects or []) else "")
            })
        
        return jsonify({
            'success': True,
            'recommendations': recommendations_data,
            'based_on': {
                'learning_level': profile.current_level,
                'preferred_subjects': profile.preferred_subjects or [],
                'learning_style': profile.learning_style
            }
        })
        
    except Exception as e:
        current_app.logger.error(f"Error getting recommendations: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Failed to get course recommendations'
        }), 500


@course_bp.errorhandler(404)
def course_not_found(error):
    """Handle course not found errors"""
    return jsonify({
        'success': False,
        'message': 'Course endpoint not found'
    }), 404


@course_bp.errorhandler(500)
def course_server_error(error):
    """Handle server errors"""
    return jsonify({
        'success': False,
        'message': 'Internal server error'
    }), 500
