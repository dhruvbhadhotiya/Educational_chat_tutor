"""
Authentication routes for the Educational Chat Tutor application
"""
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity
from werkzeug.security import check_password_hash
from marshmallow import Schema, fields, ValidationError, validates_schema
from datetime import timedelta

from database import db
from models.user import User
from models.student_profile import StudentProfile
from utils.logging_config import log_api_request, log_error, log_user_action

# Create blueprint
auth_bp = Blueprint('auth', __name__)


class UserRegistrationSchema(Schema):
    """Schema for user registration validation"""
    username = fields.Str(required=True, validate=fields.Length(min=3, max=50))
    email = fields.Email(required=True)
    password = fields.Str(required=True, validate=fields.Length(min=8))
    
    @validates_schema
    def validate_unique_fields(self, data, **kwargs):
        # Check for existing username
        if User.query.filter_by(username=data['username']).first():
            raise ValidationError('Username already exists', field_name='username')
        
        # Check for existing email
        if User.query.filter_by(email=data['email']).first():
            raise ValidationError('Email already registered', field_name='email')


class UserLoginSchema(Schema):
    """Schema for user login validation"""
    email = fields.Email(required=True)
    password = fields.Str(required=True)


@auth_bp.route('/register', methods=['POST'])
def register():
    """Register a new user account"""
    try:
        # Log the API request
        log_api_request(current_app.logger, request)
        
        # Validate request data
        schema = UserRegistrationSchema()
        try:
            data = schema.load(request.json or {})
        except ValidationError as err:
            log_error(current_app.logger, f"Registration validation error: {err.messages}")
            return jsonify({
                'success': False,
                'error': {
                    'code': 'VALIDATION_ERROR',
                    'message': 'Invalid input data',
                    'details': err.messages
                }
            }), 400
        
        # Create new user
        user = User(
            username=data['username'],
            email=data['email'],
            password=data['password']
        )
        
        # Save user first to get the ID
        db.session.add(user)
        db.session.flush()  # This assigns the ID without committing
        
        # Create associated student profile with the user ID
        student_profile = StudentProfile(user_id=user.id)
        
        # Save to database
        db.session.add(student_profile)
        db.session.commit()
        
        # Log successful registration
        log_user_action(current_app.logger, user.id, "USER_REGISTERED", {
            'username': user.username,
            'email': user.email
        })
        
        log_api_request(current_app.logger, request, 201)
        
        return jsonify({
            'success': True,
            'message': 'User registered successfully',
            'data': {
                'user_id': user.id,
                'username': user.username,
                'email': user.email
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        log_error(current_app.logger, e, "User registration failed")
        
        return jsonify({
            'success': False,
            'error': {
                'code': 'REGISTRATION_FAILED',
                'message': 'Failed to register user. Please try again.'
            }
        }), 500


@auth_bp.route('/login', methods=['POST'])
def login():
    """Authenticate user and return JWT tokens"""
    try:
        # Log the API request
        log_api_request(current_app.logger, request)
        
        # Validate request data
        schema = UserLoginSchema()
        try:
            data = schema.load(request.json or {})
        except ValidationError as err:
            log_error(current_app.logger, f"Login validation error: {err.messages}")
            return jsonify({
                'success': False,
                'error': {
                    'code': 'VALIDATION_ERROR',
                    'message': 'Invalid input data',
                    'details': err.messages
                }
            }), 400
        
        # Find user by email
        user = User.query.filter_by(email=data['email']).first()
        
        if not user or not user.check_password(data['password']):
            log_error(current_app.logger, f"Failed login attempt for email: {data['email']}")
            return jsonify({
                'success': False,
                'error': {
                    'code': 'INVALID_CREDENTIALS',
                    'message': 'Invalid email or password'
                }
            }), 401
        
        if not user.is_active:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'ACCOUNT_DISABLED',
                    'message': 'Account has been disabled'
                }
            }), 401
        
        # Create JWT tokens (identity must be string)
        access_token = create_access_token(
            identity=str(user.id),
            expires_delta=timedelta(hours=24)
        )
        refresh_token = create_refresh_token(
            identity=str(user.id),
            expires_delta=timedelta(days=30)
        )
        
        # Update last login time (if we add this field later)
        # user.last_login = datetime.utcnow()
        # db.session.commit()
        
        # Log successful login
        log_user_action(current_app.logger, user.id, "USER_LOGIN", {
            'username': user.username,
            'email': user.email
        })
        
        log_api_request(current_app.logger, request, 200)
        
        return jsonify({
            'success': True,
            'message': 'Login successful',
            'data': {
                'access_token': access_token,
                'refresh_token': refresh_token,
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                    'created_at': user.created_at.isoformat()
                }
            }
        }), 200
        
    except Exception as e:
        log_error(current_app.logger, e, "User login failed")
        
        return jsonify({
            'success': False,
            'error': {
                'code': 'LOGIN_FAILED',
                'message': 'Login failed. Please try again.'
            }
        }), 500


@auth_bp.route('/refresh-token', methods=['POST'])
@jwt_required(refresh=True)
def refresh_token():
    """Refresh access token using refresh token"""
    try:
        # Log the API request
        log_api_request(current_app.logger, request)
        
        # Get current user from refresh token
        current_user_id = get_jwt_identity()
        user = User.query.get(int(current_user_id))
        
        if not user or not user.is_active:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'INVALID_USER',
                    'message': 'User not found or account disabled'
                }
            }), 401
        
        # Create new access token (identity must be string)
        new_access_token = create_access_token(
            identity=str(user.id),
            expires_delta=timedelta(hours=24)
        )
        
        log_user_action(current_app.logger, user.id, "TOKEN_REFRESHED")
        log_api_request(current_app.logger, request, 200)
        
        return jsonify({
            'success': True,
            'data': {
                'access_token': new_access_token
            }
        }), 200
        
    except Exception as e:
        log_error(current_app.logger, e, "Token refresh failed")
        
        return jsonify({
            'success': False,
            'error': {
                'code': 'TOKEN_REFRESH_FAILED',
                'message': 'Failed to refresh token'
            }
        }), 500


@auth_bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    """Logout user (in a stateless JWT system, this is mainly for logging)"""
    try:
        # Log the API request
        log_api_request(current_app.logger, request)
        
        # Get current user
        current_user_id = get_jwt_identity()
        user = User.query.get(int(current_user_id))
        
        if user:
            log_user_action(current_app.logger, user.id, "USER_LOGOUT", {
                'username': user.username
            })
        
        log_api_request(current_app.logger, request, 200)
        
        return jsonify({
            'success': True,
            'message': 'Logged out successfully'
        }), 200
        
    except Exception as e:
        log_error(current_app.logger, e, "Logout failed")
        
        return jsonify({
            'success': False,
            'error': {
                'code': 'LOGOUT_FAILED',
                'message': 'Logout failed'
            }
        }), 500


@auth_bp.route('/verify-token', methods=['GET'])
@jwt_required()
def verify_token():
    """Verify JWT token and return user information"""
    try:
        # Log the API request
        log_api_request(current_app.logger, request)
        
        # Get current user
        current_user_id = get_jwt_identity()
        user = User.query.get(int(current_user_id))
        
        if not user or not user.is_active:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'INVALID_USER',
                    'message': 'User not found or account disabled'
                }
            }), 401
        
        log_api_request(current_app.logger, request, 200)
        
        return jsonify({
            'success': True,
            'data': {
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                    'is_active': user.is_active,
                    'created_at': user.created_at.isoformat()
                }
            }
        }), 200
        
    except Exception as e:
        log_error(current_app.logger, e, "Token verification failed")
        
        return jsonify({
            'success': False,
            'error': {
                'code': 'TOKEN_VERIFICATION_FAILED',
                'message': 'Token verification failed'
            }
        }), 500


# Error handlers for the auth blueprint
@auth_bp.errorhandler(ValidationError)
def handle_validation_error(e):
    """Handle Marshmallow validation errors"""
    return jsonify({
        'success': False,
        'error': {
            'code': 'VALIDATION_ERROR',
            'message': 'Invalid input data',
            'details': e.messages
        }
    }), 400


@auth_bp.errorhandler(500)
def handle_internal_error(e):
    """Handle internal server errors"""
    log_error(current_app.logger, e, "Internal server error in auth blueprint")
    
    return jsonify({
        'success': False,
        'error': {
            'code': 'INTERNAL_ERROR',
            'message': 'Internal server error'
        }
    }), 500
