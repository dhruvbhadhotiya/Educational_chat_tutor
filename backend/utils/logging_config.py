"""
Logging configuration for the Educational Chat Tutor application
"""
import logging
import os
from datetime import datetime


def setup_logging(app):
    """Configure logging for the Flask application"""
    
    # Create logs directory if it doesn't exist
    logs_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'logs')
    if not os.path.exists(logs_dir):
        os.makedirs(logs_dir)
    
    # Configure logging level based on environment
    if app.config.get('DEBUG', False):
        log_level = logging.DEBUG
    else:
        log_level = logging.INFO
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # File handler for general application logs
    app_log_file = os.path.join(logs_dir, 'app.log')
    file_handler = logging.FileHandler(app_log_file)
    file_handler.setLevel(log_level)
    file_handler.setFormatter(formatter)
    
    # File handler for errors
    error_log_file = os.path.join(logs_dir, 'errors.log')
    error_handler = logging.FileHandler(error_log_file)
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(formatter)
    
    # Console handler for development
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    console_handler.setFormatter(formatter)
    
    # Configure Flask app logger
    app.logger.setLevel(log_level)
    app.logger.addHandler(file_handler)
    app.logger.addHandler(error_handler)
    
    if app.config.get('DEBUG', False):
        app.logger.addHandler(console_handler)
    
    # Configure SQLAlchemy logging (less verbose in production)
    sql_logger = logging.getLogger('sqlalchemy.engine')
    if app.config.get('DEBUG', False):
        sql_logger.setLevel(logging.INFO)
    else:
        sql_logger.setLevel(logging.WARNING)
    
    app.logger.info("Logging configuration completed")
    return app.logger


def log_api_request(logger, request, response_status=None):
    """Log API requests for monitoring"""
    logger.info(
        f"API Request: {request.method} {request.path} - "
        f"IP: {request.remote_addr} - Status: {response_status or 'Unknown'}"
    )


def log_error(logger, error, context=None):
    """Log errors with context information"""
    error_msg = f"Error occurred: {str(error)}"
    if context:
        error_msg += f" - Context: {context}"
    
    logger.error(error_msg, exc_info=True)


def log_user_action(logger, user_id, action, details=None):
    """Log user actions for audit trail"""
    log_msg = f"User {user_id} performed action: {action}"
    if details:
        log_msg += f" - Details: {details}"
    
    logger.info(log_msg)


def log_ai_interaction(logger, user_id, prompt_type, success=True, error=None):
    """Log AI/Gemini API interactions"""
    status = "SUCCESS" if success else "FAILED"
    log_msg = f"AI Interaction - User: {user_id}, Type: {prompt_type}, Status: {status}"
    
    if error:
        log_msg += f" - Error: {str(error)}"
        logger.error(log_msg)
    else:
        logger.info(log_msg)

