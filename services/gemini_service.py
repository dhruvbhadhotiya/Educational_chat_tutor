"""
Google Gemini AI service for the Educational Chat Tutor application
"""
import google.generativeai as genai
import os
import json
from typing import Dict, List, Any, Optional
from datetime import datetime


class GeminiService:
    """Service class for interacting with Google Gemini AI API"""
    
    def __init__(self):
        """Initialize the Gemini service with API configuration"""
        self.api_key = os.getenv('GEMINI_API_KEY')
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY environment variable is required")
        
        # Configure Gemini API
        genai.configure(api_key=self.api_key)
        
        # Model name
        self.model_name = 'gemini-pro'
        
        # Safety settings for educational content
        self.safety_settings = [
            {
                "category": "HARM_CATEGORY_HARASSMENT",
                "threshold": "BLOCK_MEDIUM_AND_ABOVE",
            },
            {
                "category": "HARM_CATEGORY_HATE_SPEECH", 
                "threshold": "BLOCK_MEDIUM_AND_ABOVE",
            },
            {
                "category": "HARM_CATEGORY_SEXUALLY_EXPLICIT",
                "threshold": "BLOCK_MEDIUM_AND_ABOVE",
            },
            {
                "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
                "threshold": "BLOCK_MEDIUM_AND_ABOVE",
            },
        ]
        
        # Generation configuration
        self.generation_config = {
            "temperature": 0.7,
            "top_p": 0.8,
            "top_k": 40,
            "max_output_tokens": 2048,
        }
    
    def generate_chat_response(self, user_message: str, conversation_context: List[Dict] = None, 
                             current_topic: str = None, user_profile: Dict = None) -> Dict[str, Any]:
        """
        Generate contextual chat response for tutoring conversation
        
        Args:
            user_message: User's latest message
            conversation_context: Previous conversation history
            current_topic: Current topic being discussed
            user_profile: User's learning profile and preferences
        
        Returns:
            Dictionary containing AI response
        """
        try:
            prompt = self._build_chat_prompt(user_message, conversation_context or [], current_topic, user_profile)
            
            # Create model instance and generate response
            model = genai.GenerativeModel(self.model_name)
            response = model.generate_content(
                prompt,
                generation_config=self.generation_config,
                safety_settings=self.safety_settings
            )
            
            return {
                "success": True,
                "response": response.text,
                "current_topic": current_topic,
                "generated_at": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            error_msg = f"Failed to generate chat response: {str(e)}"
            return {
                "success": False,
                "error": error_msg,
                "message": user_message
            }
    
    def generate_study_material(self, topic: str, difficulty_level: str = "beginner", 
                              learning_style: str = "visual", user_context: Dict = None) -> Dict[str, Any]:
        """
        Generate comprehensive study material for a specific topic
        
        Args:
            topic: The topic to generate material for
            difficulty_level: beginner, intermediate, or advanced
            learning_style: visual, auditory, or kinesthetic
            user_context: Additional context about the user's progress
        
        Returns:
            Dictionary containing generated study material
        """
        try:
            prompt = self._build_study_material_prompt(topic, difficulty_level, learning_style, user_context)
            
            model = genai.GenerativeModel(self.model_name)
            response = model.generate_content(
                prompt,
                generation_config=self.generation_config,
                safety_settings=self.safety_settings
            )
            
            content = {"content": response.text, "type": "study_material"}
            
            return {
                "success": True,
                "topic": topic,
                "difficulty_level": difficulty_level,
                "learning_style": learning_style,
                "content": content,
                "generated_at": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            error_msg = f"Failed to generate study material for topic '{topic}': {str(e)}"
            return {
                "success": False,
                "error": error_msg,
                "topic": topic
            }
    
    def _build_chat_prompt(self, user_message: str, conversation_context: List[Dict], 
                          current_topic: str = None, user_profile: Dict = None) -> str:
        """Build prompt for chat conversation"""
        context_str = ""
        if conversation_context:
            recent_messages = conversation_context[-5:]  # Last 5 messages
            context_str = "\n".join([
                f"{msg.get('type', 'user')}: {msg.get('content', '')}" 
                for msg in recent_messages
            ])
        
        profile_info = ""
        if user_profile:
            profile_info = f"""
Student Profile:
- Level: {user_profile.get('current_level', 'beginner')}
- Learning Style: {user_profile.get('learning_style', 'visual')}
- Goals: {user_profile.get('learning_goals', 'General improvement')}
"""
        
        topic_info = f"Current Topic: {current_topic}" if current_topic else ""
        
        prompt = f"""
You are an expert educational tutor having a conversation with a student.

{profile_info}
{topic_info}

Recent Conversation:
{context_str}

Student's Latest Message: {user_message}

Tutoring Guidelines:
1. Be encouraging and supportive
2. Ask probing questions to check understanding
3. Provide hints before giving direct answers
4. Connect new concepts to previously learned material
5. Adapt explanations to the student's learning style
6. Suggest practice problems when appropriate
7. Celebrate progress and milestones

Response should be conversational, helpful, and educationally focused.
Keep responses concise but thorough (1-3 paragraphs).
"""
        return prompt
    
    def _build_study_material_prompt(self, topic: str, difficulty_level: str, 
                                   learning_style: str, user_context: Dict = None) -> str:
        """Build prompt for study material generation"""
        context_info = ""
        if user_context:
            covered_topics = user_context.get('covered_topics', [])
            if covered_topics:
                context_info = f"\nPrevious Topics Covered: {', '.join(covered_topics[-5:])}"
        
        prompt = f"""
You are an expert educational tutor. Generate comprehensive study material for the topic: {topic}

Student Profile:
- Learning Level: {difficulty_level}
- Learning Style: {learning_style}
{context_info}

Requirements:
1. Provide clear explanations with examples
2. Include step-by-step breakdowns for complex concepts
3. Adapt language complexity to {difficulty_level} level
4. Include practical applications and real-world examples
5. End with 3-5 practice questions with hints
6. Structure content for {learning_style} learners

Topic: {topic}

Please structure your response with clear headings:
- Overview
- Key Concepts
- Examples
- Practice Questions
"""
        return prompt

