# API Endpoints Specification - Educational Chat Tutor

## Overview

This document defines the complete REST API specification for the Educational Chat Tutor application. All endpoints follow RESTful conventions and return JSON responses.

## Base Configuration

- **Base URL**: `http://localhost:5000/api` (development)
- **Authentication**: JWT Bearer tokens
- **Content-Type**: `application/json`
- **Rate Limiting**: Applied per endpoint

## Authentication Endpoints

### POST /api/auth/register
Register a new user account.

**Request Body:**
```json
{
  "username": "string (3-50 chars, unique)",
  "email": "string (valid email, unique)",
  "password": "string (min 8 chars)"
}
```

**Response (201 Created):**
```json
{
  "success": true,
  "message": "User registered successfully",
  "data": {
    "user_id": 123,
    "username": "johndoe",
    "email": "john@example.com"
  }
}
```

**Rate Limit:** 5 requests per hour per IP

---

### POST /api/auth/login
Authenticate user and receive JWT tokens.

**Request Body:**
```json
{
  "email": "string",
  "password": "string"
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Login successful",
  "data": {
    "access_token": "jwt_access_token",
    "refresh_token": "jwt_refresh_token",
    "user": {
      "id": 123,
      "username": "johndoe",
      "email": "john@example.com"
    }
  }
}
```

**Rate Limit:** 10 requests per minute per IP

---

### POST /api/auth/refresh-token
Refresh access token using refresh token.

**Headers:** `Authorization: Bearer <refresh_token>`

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "access_token": "new_jwt_access_token"
  }
}
```

---

### POST /api/auth/logout
Logout user and invalidate tokens.

**Headers:** `Authorization: Bearer <access_token>`

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Logged out successfully"
}
```

## User Profile Endpoints

### GET /api/profile
Get current user's profile information.

**Headers:** `Authorization: Bearer <access_token>`

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "user": {
      "id": 123,
      "username": "johndoe",
      "email": "john@example.com",
      "created_at": "2024-01-01T00:00:00Z"
    },
    "student_profile": {
      "learning_style": "visual",
      "current_level": "intermediate", 
      "preferred_subjects": ["calculus", "programming"],
      "learning_goals": "Master calculus fundamentals",
      "total_study_time": 120,
      "learning_streak": 7,
      "topics_mastered": 15
    }
  }
}
```

---

### PUT /api/profile
Update user profile information.

**Headers:** `Authorization: Bearer <access_token>`

**Request Body:**
```json
{
  "learning_style": "visual|auditory|kinesthetic",
  "current_level": "beginner|intermediate|advanced",
  "preferred_subjects": ["calculus", "programming"],
  "learning_goals": "string",
  "study_schedule": {
    "monday": {"start": "19:00", "duration": 60},
    "wednesday": {"start": "19:00", "duration": 60}
  }
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Profile updated successfully",
  "data": {
    "student_profile": { /* updated profile data */ }
  }
}
```

---

### GET /api/profile/analytics
Get detailed learning analytics.

**Headers:** `Authorization: Bearer <access_token>`

**Query Parameters:**
- `days`: Number of days to analyze (default: 30)

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "study_time_hours": 25.5,
    "learning_streak_days": 7,
    "average_quiz_score": 85.3,
    "topics_mastered": 15,
    "total_sessions": 42,
    "quiz_analytics": {
      "total_quizzes": 28,
      "passing_rate": 89.2,
      "grade_distribution": {"A": 12, "B": 10, "C": 4, "D": 2}
    }
  }
}
```

## Course Management Endpoints

### GET /api/courses
Get list of available courses.

**Query Parameters:**
- `subject`: Filter by subject (optional)
- `difficulty`: Filter by difficulty level (optional)
- `limit`: Number of results (default: 50)

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "courses": [
      {
        "id": 1,
        "name": "Calculus I Fundamentals",
        "subject": "calculus",
        "difficulty_level": "beginner",
        "description": "Introduction to differential calculus",
        "topics": ["limits", "derivatives", "applications"],
        "estimated_duration": 40
      }
    ],
    "total": 12
  }
}
```

---

### GET /api/courses/:id
Get detailed course information.

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "course": {
      "id": 1,
      "name": "Calculus I Fundamentals",
      "subject": "calculus",
      "difficulty_level": "beginner",
      "description": "Complete introduction to differential calculus",
      "topics": ["limits", "derivatives", "chain_rule", "applications"],
      "estimated_duration": 40,
      "prerequisites": [],
      "enrollment_count": 1234
    }
  }
}
```

---

### POST /api/courses/:id/enroll
Enroll in a course.

**Headers:** `Authorization: Bearer <access_token>`

**Response (201 Created):**
```json
{
  "success": true,
  "message": "Successfully enrolled in course",
  "data": {
    "enrollment_id": 456,
    "course_id": 1,
    "enrolled_at": "2024-01-01T00:00:00Z"
  }
}
```

---

### GET /api/courses/enrolled
Get user's enrolled courses.

**Headers:** `Authorization: Bearer <access_token>`

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "enrolled_courses": [
      {
        "course": { /* course details */ },
        "progress": {
          "topics_completed": 3,
          "total_topics": 8,
          "completion_percentage": 37.5,
          "last_studied": "2024-01-01T00:00:00Z"
        }
      }
    ]
  }
}
```

## Tutoring Session Endpoints

### POST /api/tutor/session/start
Start a new tutoring session.

**Headers:** `Authorization: Bearer <access_token>`

**Request Body:**
```json
{
  "course_id": 1,
  "topic": "derivatives (optional)",
  "session_type": "tutoring|review|practice",
  "goals": ["understand limits", "solve basic problems"]
}
```

**Response (201 Created):**
```json
{
  "success": true,
  "message": "Tutoring session started",
  "data": {
    "session": {
      "session_id": "abc123_20240101_1400",
      "course_id": 1,
      "current_topic": "derivatives",
      "status": "active",
      "start_time": "2024-01-01T14:00:00Z"
    }
  }
}
```

**Rate Limit:** 20 requests per hour

---

### POST /api/tutor/session/resume
Resume the last active session.

**Headers:** `Authorization: Bearer <access_token>`

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "session": {
      "session_id": "abc123_20240101_1400",
      "current_topic": "derivatives", 
      "chat_history": [
        {
          "message_type": "assistant",
          "content": "Welcome back! We were discussing derivatives...",
          "timestamp": "2024-01-01T14:00:00Z"
        }
      ],
      "recommendations": ["Practice basic derivative rules"]
    }
  }
}
```

---

### POST /api/tutor/chat
Send a message in tutoring session.

**Headers:** `Authorization: Bearer <access_token>`

**Request Body:**
```json
{
  "session_id": "abc123_20240101_1400",
  "message": "Can you explain the chain rule?",
  "topic": "derivatives (optional)"
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "response": {
      "message_id": 789,
      "content": "The chain rule is a fundamental technique for finding derivatives of composite functions...",
      "topic": "derivatives",
      "context_data": {
        "difficulty_level": "intermediate",
        "related_topics": ["product_rule", "quotient_rule"]
      },
      "timestamp": "2024-01-01T14:05:00Z"
    }
  }
}
```

**Rate Limit:** 30 requests per minute per user

---

### GET /api/tutor/session/:id/history
Get chat history for a session.

**Headers:** `Authorization: Bearer <access_token>`

**Query Parameters:**
- `limit`: Number of messages (default: 50)

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "chat_history": [
      {
        "id": 1,
        "message_type": "user",
        "content": "What is a derivative?",
        "timestamp": "2024-01-01T14:00:00Z"
      },
      {
        "id": 2,
        "message_type": "assistant", 
        "content": "A derivative represents the rate of change...",
        "timestamp": "2024-01-01T14:00:30Z"
      }
    ],
    "session_info": {
      "session_id": "abc123_20240101_1400",
      "topic": "derivatives",
      "duration_minutes": 45
    }
  }
}
```

---

### PUT /api/tutor/session/:id/end
End a tutoring session.

**Headers:** `Authorization: Bearer <access_token>`

**Request Body (Optional):**
```json
{
  "session_notes": "Covered basic derivative rules",
  "topics_learned": ["power_rule", "constant_rule"],
  "difficulty_rating": 3
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Session ended successfully",
  "data": {
    "session_summary": {
      "duration_minutes": 45,
      "messages_exchanged": 24,
      "topics_covered": ["derivatives", "chain_rule"],
      "progress_made": "Improved understanding of derivative rules"
    }
  }
}
```

## Quiz System Endpoints

### POST /api/quiz/generate
Generate a new quiz for a topic.

**Headers:** `Authorization: Bearer <access_token>`

**Request Body:**
```json
{
  "topic": "derivatives",
  "difficulty": "medium",
  "question_count": 5,
  "quiz_type": "practice|assessment|review"
}
```

**Response (201 Created):**
```json
{
  "success": true,
  "data": {
    "quiz": {
      "quiz_id": "quiz_456",
      "topic": "derivatives",
      "difficulty": "medium",
      "total_questions": 5,
      "questions": [
        {
          "id": 1,
          "type": "multiple_choice",
          "question": "What is the derivative of x²?",
          "options": ["2x", "x²", "2", "x"],
          "difficulty": "easy"
        }
      ],
      "time_limit_minutes": 15
    }
  }
}
```

**Rate Limit:** 10 requests per hour per user

---

### POST /api/quiz/submit
Submit quiz answers for evaluation.

**Headers:** `Authorization: Bearer <access_token>`

**Request Body:**
```json
{
  "quiz_id": "quiz_456",
  "answers": [
    {"question_id": 1, "answer": "2x"},
    {"question_id": 2, "answer": "Chain rule"}
  ],
  "time_taken_seconds": 420
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "results": {
      "quiz_result_id": 789,
      "score": 85.0,
      "grade_letter": "B",
      "correct_answers": 4,
      "total_questions": 5,
      "is_passing": true,
      "feedback": "Great work! You demonstrated solid understanding...",
      "question_analysis": [
        {
          "question_id": 1,
          "is_correct": true,
          "explanation": "Correct! The power rule gives us 2x."
        }
      ],
      "strengths": ["Power rule application", "Basic derivatives"],
      "improvements": ["Chain rule practice needed"],
      "next_topics": ["Product rule", "Quotient rule"]
    }
  }
}
```

---

### GET /api/quiz/results/:id
Get detailed quiz results.

**Headers:** `Authorization: Bearer <access_token>`

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "quiz_result": {
      "id": 789,
      "topic": "derivatives",
      "score": 85.0,
      "completed_at": "2024-01-01T15:00:00Z",
      "time_taken_minutes": 7,
      "detailed_feedback": "Complete feedback text...",
      "question_breakdown": [ /* detailed analysis */ ]
    }
  }
}
```

---

### GET /api/quiz/history
Get user's quiz history.

**Headers:** `Authorization: Bearer <access_token>`

**Query Parameters:**
- `topic`: Filter by topic (optional)
- `limit`: Number of results (default: 20)

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "quiz_history": [
      {
        "id": 789,
        "topic": "derivatives",
        "score": 85.0,
        "grade": "B",
        "completed_at": "2024-01-01T15:00:00Z"
      }
    ],
    "analytics": {
      "average_score": 82.5,
      "total_quizzes": 15,
      "passing_rate": 87.0
    }
  }
}
```

## Progress Tracking Endpoints

### GET /api/progress/topics
Get topic progress for user.

**Headers:** `Authorization: Bearer <access_token>`

**Query Parameters:**
- `course_id`: Filter by course (optional)

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "covered_topics": [
      {
        "topic_name": "derivatives",
        "mastery_level": 0.85,
        "status": "mastered",
        "total_time_spent": 180,
        "last_studied": "2024-01-01T15:00:00Z",
        "quiz_attempts": 3,
        "best_score": 92.0
      }
    ]
  }
}
```

---

### PUT /api/progress/topics/:topic
Update topic progress.

**Headers:** `Authorization: Bearer <access_token>`

**Request Body:**
```json
{
  "study_duration_minutes": 30,
  "difficulty_rating": 3,
  "understanding_level": 4
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Progress updated successfully",
  "data": {
    "updated_topic": {
      "topic_name": "derivatives",
      "mastery_level": 0.88,
      "total_time_spent": 210
    }
  }
}
```

## Error Response Format

All endpoints return errors in a consistent format:

```json
{
  "success": false,
  "error": {
    "code": "ERROR_CODE",
    "message": "Human readable error message",
    "details": "Additional error details (optional)"
  }
}
```

### Common HTTP Status Codes
- `200 OK`: Request successful
- `201 Created`: Resource created successfully
- `400 Bad Request`: Invalid request data
- `401 Unauthorized`: Authentication required or invalid
- `403 Forbidden`: Insufficient permissions
- `404 Not Found`: Resource not found
- `429 Too Many Requests`: Rate limit exceeded
- `500 Internal Server Error`: Server error

## Rate Limiting

Rate limits are applied per user and endpoint:

| Endpoint Pattern | Limit |
|-----------------|-------|
| `/api/auth/register` | 5/hour per IP |
| `/api/auth/login` | 10/minute per IP |
| `/api/tutor/chat` | 30/minute per user |
| `/api/quiz/generate` | 10/hour per user |
| All other endpoints | 100/minute per user |

Rate limit headers are included in responses:
- `X-RateLimit-Limit`: Rate limit ceiling
- `X-RateLimit-Remaining`: Number of requests left
- `X-RateLimit-Reset`: UTC epoch seconds when limit resets

This comprehensive API specification provides all the endpoints needed for the Educational Chat Tutor application, enabling frontend development and clear integration patterns.

