"""
Tutoring routes for the Educational Chat Tutor application
"""
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from marshmallow import Schema, fields, ValidationError, validate
from datetime import datetime
import uuid

from database import db
from models.user import User
from models.user_session import UserSession
from models.chat_history import ChatHistory
from models.course import Course
from models.covered_topic import CoveredTopic
from models.student_profile import StudentProfile
from services.gemini_services import get_gemini_services
from utils.logging_config import log_api_request, log_error, log_user_action, log_ai_interaction

# Create blueprint
tutor_bp = Blueprint('tutor', __name__)

# Gemini service is now handled by the get_gemini_services function


class StartSessionSchema(Schema):
    """Schema for starting a tutoring session"""
    course_id = fields.Int(required=True)
    topic = fields.Str(required=False)
    session_type = fields.Str(missing='tutoring', validate=validate.OneOf(['tutoring', 'review', 'practice']))
    goals = fields.List(fields.Str(), missing=[])


class ChatMessageSchema(Schema):
    """Schema for chat messages"""
    session_id = fields.Str(required=True)
    message = fields.Str(required=True, validate=fields.Length(min=1, max=2000))
    topic = fields.Str(required=False)


class StudyMaterialSchema(Schema):
    """Schema for study material generation"""
    topic = fields.Str(required=True)
    difficulty_level = fields.Str(missing='beginner', validate=validate.OneOf(['beginner', 'intermediate', 'advanced']))
    learning_style = fields.Str(missing='visual', validate=validate.OneOf(['visual', 'auditory', 'kinesthetic']))


@tutor_bp.route('/session/start', methods=['POST'])
@jwt_required()
def start_session():
    """Start a new tutoring session"""
    try:
        log_api_request(current_app.logger, request)
        
        # Get current user
        current_user_id = get_jwt_identity()
        user = User.query.get(int(current_user_id))
        
        if not user:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'USER_NOT_FOUND',
                    'message': 'User not found'
                }
            }), 404
        
        # Validate request data
        schema = StartSessionSchema()
        try:
            data = schema.load(request.json or {})
        except ValidationError as err:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'VALIDATION_ERROR',
                    'message': 'Invalid input data',
                    'details': err.messages
                }
            }), 400
        
        # Check if course exists
        course = Course.query.get(data['course_id'])
        if not course:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'COURSE_NOT_FOUND',
                    'message': 'Course not found'
                }
            }), 404
        
        # End any existing active session
        existing_session = UserSession.get_active_session(user.id)
        if existing_session:
            existing_session.end_session("Automatically ended to start new session")
            db.session.commit()
        
        # Create new session
        new_session = UserSession(
            user_id=user.id,
            course_id=data['course_id'],
            session_type=data['session_type']
        )
        
        if data.get('topic'):
            new_session.current_topic = data['topic']
            new_session.add_topic(data['topic'])
        
        # Add goals
        for goal in data.get('goals', []):
            new_session.add_goal(goal)
        
        db.session.add(new_session)
        db.session.commit()
        
        # Create welcome message
        welcome_msg = f"Welcome to your {data['session_type']} session for {course.name}!"
        if data.get('topic'):
            welcome_msg += f" Today we'll be focusing on {data['topic']}."
        welcome_msg += " How can I help you learn today?"
        
        # Save welcome message to chat history
        chat_msg = ChatHistory(
            user_id=user.id,
            course_id=data['course_id'],
            session_id=new_session.session_id,
            message_type='assistant',
            content=welcome_msg,
            topic=data.get('topic')
        )
        
        db.session.add(chat_msg)
        db.session.commit()
        
        log_user_action(current_app.logger, user.id, "SESSION_STARTED", {
            'session_id': new_session.session_id,
            'course_id': data['course_id'],
            'topic': data.get('topic')
        })
        
        log_api_request(current_app.logger, request, 201)
        
        return jsonify({
            'success': True,
            'message': 'Tutoring session started',
            'data': {
                'session': new_session.to_dict(include_details=True),
                'welcome_message': welcome_msg
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        log_error(current_app.logger, e, "Failed to start tutoring session")
        
        return jsonify({
            'success': False,
            'error': {
                'code': 'SESSION_START_FAILED',
                'message': 'Failed to start tutoring session'
            }
        }), 500


@tutor_bp.route('/session/resume', methods=['POST'])
@jwt_required()
def resume_session():
    """Resume the last active session"""
    try:
        log_api_request(current_app.logger, request)
        
        current_user_id = get_jwt_identity()
        user = User.query.get(int(current_user_id))
        
        if not user:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'USER_NOT_FOUND',
                    'message': 'User not found'
                }
            }), 404
        
        # Get the most recent session
        last_session = UserSession.query.filter_by(user_id=user.id).order_by(
            UserSession.start_time.desc()
        ).first()
        
        if not last_session:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'NO_SESSION_FOUND',
                    'message': 'No previous session found'
                }
            }), 404
        
        # Resume or reactivate the session
        if last_session.status in ['paused', 'active']:
            last_session.resume_session()
        else:
            # Create a new session based on the last one
            last_session = UserSession(
                user_id=user.id,
                course_id=last_session.course_id,
                session_type=last_session.session_type
            )
            last_session.current_topic = last_session.current_topic
            db.session.add(last_session)
        
        db.session.commit()
        
        # Get recent chat history
        chat_history = ChatHistory.get_session_history(last_session.session_id, limit=10)
        
        log_user_action(current_app.logger, user.id, "SESSION_RESUMED", {
            'session_id': last_session.session_id
        })
        
        return jsonify({
            'success': True,
            'data': {
                'session': last_session.to_dict(include_details=True),
                'chat_history': [msg.to_dict() for msg in chat_history],
                'message': 'Welcome back! Ready to continue learning?'
            }
        }), 200
        
    except Exception as e:
        log_error(current_app.logger, e, "Failed to resume session")
        
        return jsonify({
            'success': False,
            'error': {
                'code': 'SESSION_RESUME_FAILED',
                'message': 'Failed to resume session'
            }
        }), 500


@tutor_bp.route('/chat', methods=['POST'])
@jwt_required()
def chat():
    """Send a message in tutoring session"""
    try:
        log_api_request(current_app.logger, request)
        
        current_user_id = get_jwt_identity()
        user = User.query.get(int(current_user_id))
        
        if not user:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'USER_NOT_FOUND',
                    'message': 'User not found'
                }
            }), 404
        
        # Validate request data
        schema = ChatMessageSchema()
        try:
            data = schema.load(request.json or {})
        except ValidationError as err:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'VALIDATION_ERROR',
                    'message': 'Invalid input data',
                    'details': err.messages
                }
            }), 400
        
        # Find the session
        session = UserSession.query.filter_by(session_id=data['session_id']).first()
        if not session:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'SESSION_NOT_FOUND',
                    'message': 'Session not found'
                }
            }), 404
        
        if session.user_id != user.id:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'ACCESS_DENIED',
                    'message': 'Access denied to this session'
                }
            }), 403
        
        # Save user message to chat history
        user_msg = ChatHistory(
            user_id=user.id,
            course_id=session.course_id,
            session_id=session.session_id,
            message_type='user',
            content=data['message'],
            topic=data.get('topic', session.current_topic)
        )
        
        db.session.add(user_msg)
        session.add_message()
        
        if data.get('topic'):
            session.add_topic(data['topic'])
        
        db.session.commit()
        
        # Get conversation context
        chat_history = ChatHistory.get_session_history(session.session_id, limit=10)
        context = [
            {
                'type': msg.message_type,
                'content': msg.content,
                'topic': msg.topic,
                'timestamp': msg.timestamp.isoformat()
            }
            for msg in chat_history
        ]
        
        # Get user profile for context
        user_profile = user.student_profile
        profile_dict = user_profile.to_dict() if user_profile else {}
        
        # Generate AI response using Gemini
        try:
            gemini = get_gemini_services()
            ai_response = gemini.generate_chat_response(
                user_message=data['message'],
                conversation_context=context,
                current_topic=session.current_topic,
                user_profile=profile_dict
            )
            
            if ai_response['success']:
                response_content = ai_response['response']
                log_ai_interaction(current_app.logger, user.id, "CHAT_RESPONSE", True)
            else:
                response_content = "I'm having trouble processing your question right now. Could you please rephrase it?"
                log_ai_interaction(current_app.logger, user.id, "CHAT_RESPONSE", False, ai_response.get('error'))
            
        except Exception as ai_error:
            log_ai_interaction(current_app.logger, user.id, "CHAT_RESPONSE", False, str(ai_error))
            response_content = "I'm experiencing some technical difficulties. Please try again in a moment."
        
        # Save AI response to chat history
        ai_msg = ChatHistory(
            user_id=user.id,
            course_id=session.course_id,
            session_id=session.session_id,
            message_type='assistant',
            content=response_content,
            topic=data.get('topic', session.current_topic)
        )
        
        db.session.add(ai_msg)
        session.add_message()
        db.session.commit()
        
        log_api_request(current_app.logger, request, 200)
        
        return jsonify({
            'success': True,
            'data': {
                'response': {
                    'message_id': ai_msg.id,
                    'content': response_content,
                    'topic': session.current_topic,
                    'timestamp': ai_msg.timestamp.isoformat()
                },
                'session_info': {
                    'session_id': session.session_id,
                    'current_topic': session.current_topic,
                    'messages_count': session.messages_count
                }
            }
        }), 200
        
    except Exception as e:
        db.session.rollback()
        log_error(current_app.logger, e, "Failed to process chat message")
        
        return jsonify({
            'success': False,
            'error': {
                'code': 'CHAT_FAILED',
                'message': 'Failed to process chat message'
            }
        }), 500


@tutor_bp.route('/generate-material', methods=['POST'])
@jwt_required()
def generate_study_material():
    """Generate study material for a topic"""
    try:
        log_api_request(current_app.logger, request)
        
        current_user_id = get_jwt_identity()
        user = User.query.get(int(current_user_id))
        
        if not user:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'USER_NOT_FOUND',
                    'message': 'User not found'
                }
            }), 404
        
        # Validate request data
        schema = StudyMaterialSchema()
        try:
            data = schema.load(request.json or {})
        except ValidationError as err:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'VALIDATION_ERROR',
                    'message': 'Invalid input data',
                    'details': err.messages
                }
            }), 400
        
        # Get user context
        user_profile = user.student_profile
        covered_topics = []
        if user_profile:
            user_covered = CoveredTopic.query.filter_by(user_id=user.id).all()
            covered_topics = [topic.topic_name for topic in user_covered]
        
        user_context = {
            'covered_topics': covered_topics,
            'learning_level': user_profile.current_level if user_profile else 'beginner'
        }
        
        # Generate study material
        try:
            gemini = get_gemini_services()
            material = gemini.generate_study_material(
                topic=data['topic'],
                difficulty_level=data['difficulty_level'],
                learning_style=data['learning_style'],
                user_context=user_context
            )
            
            if material['success']:
                log_ai_interaction(current_app.logger, user.id, "STUDY_MATERIAL", True)
            else:
                log_ai_interaction(current_app.logger, user.id, "STUDY_MATERIAL", False, material.get('error'))
            
        except Exception as ai_error:
            log_ai_interaction(current_app.logger, user.id, "STUDY_MATERIAL", False, str(ai_error))
            material = {
                'success': False,
                'error': 'Failed to generate study material'
            }
        
        log_api_request(current_app.logger, request, 200)
        
        return jsonify({
            'success': material['success'],
            'data': material if material['success'] else None,
            'error': material.get('error') if not material['success'] else None
        }), 200
        
    except Exception as e:
        log_error(current_app.logger, e, "Failed to generate study material")
        
        return jsonify({
            'success': False,
            'error': {
                'code': 'MATERIAL_GENERATION_FAILED',
                'message': 'Failed to generate study material'
            }
        }), 500


@tutor_bp.route('/session/<session_id>/history', methods=['GET'])
@jwt_required()
def get_session_history(session_id):
    """Get chat history for a session"""
    try:
        log_api_request(current_app.logger, request)
        
        current_user_id = get_jwt_identity()
        user = User.query.get(int(current_user_id))
        
        if not user:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'USER_NOT_FOUND',
                    'message': 'User not found'
                }
            }), 404
        
        # Find session and verify ownership
        session = UserSession.query.filter_by(session_id=session_id).first()
        if not session:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'SESSION_NOT_FOUND',
                    'message': 'Session not found'
                }
            }), 404
        
        if session.user_id != user.id:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'ACCESS_DENIED',
                    'message': 'Access denied to this session'
                }
            }), 403
        
        # Get chat history
        limit = request.args.get('limit', 50, type=int)
        chat_history = ChatHistory.get_session_history(session_id, limit=limit)
        
        log_api_request(current_app.logger, request, 200)
        
        return jsonify({
            'success': True,
            'data': {
                'chat_history': [msg.to_dict() for msg in chat_history],
                'session_info': session.to_dict()
            }
        }), 200
        
    except Exception as e:
        log_error(current_app.logger, e, "Failed to get session history")
        
        return jsonify({
            'success': False,
            'error': {
                'code': 'HISTORY_FETCH_FAILED',
                'message': 'Failed to fetch session history'
            }
        }), 500


@tutor_bp.route('/session/<session_id>/end', methods=['PUT'])
@jwt_required()
def end_session(session_id):
    """End a tutoring session"""
    try:
        log_api_request(current_app.logger, request)
        
        current_user_id = get_jwt_identity()
        user = User.query.get(int(current_user_id))
        
        if not user:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'USER_NOT_FOUND',
                    'message': 'User not found'
                }
            }), 404
        
        # Find session
        session = UserSession.query.filter_by(session_id=session_id).first()
        if not session:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'SESSION_NOT_FOUND',
                    'message': 'Session not found'
                }
            }), 404
        
        if session.user_id != user.id:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'ACCESS_DENIED',
                    'message': 'Access denied to this session'
                }
            }), 403
        
        # Get optional session notes from request
        session_notes = None
        if request.json:
            session_notes = request.json.get('session_notes')
        
        # End the session
        session.end_session(session_notes)
        db.session.commit()
        
        log_user_action(current_app.logger, user.id, "SESSION_ENDED", {
            'session_id': session_id,
            'duration_minutes': session.total_duration
        })
        
        log_api_request(current_app.logger, request, 200)
        
        return jsonify({
            'success': True,
            'message': 'Session ended successfully',
            'data': {
                'session_summary': session.get_activity_summary()
            }
        }), 200
        
    except Exception as e:
        db.session.rollback()
        log_error(current_app.logger, e, "Failed to end session")
        
        return jsonify({
            'success': False,
            'error': {
                'code': 'SESSION_END_FAILED',
                'message': 'Failed to end session'
            }
        }), 500
