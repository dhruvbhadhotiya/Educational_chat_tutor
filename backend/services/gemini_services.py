"""
Google Gemini AI Services for the Educational Chat Tutor application
Compatible with Flask 2.0
"""
import google.generativeai as genai
import os
import json
from typing import Dict, List, Any, Optional
from datetime import datetime
from flask import current_app


class GeminiServices:
    """Service class for interacting with Google Gemini AI API"""
    
    def __init__(self, api_key: str = None):
        """Initialize the Gemini service with API configuration"""
        self.api_key = api_key or os.getenv('GEMINI_API_KEY')
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY environment variable is required")
        
        # Configure Gemini API
        genai.configure(api_key=self.api_key)
        
        # Model name (using the newer API format)
        self.model_name = 'gemini-2.0-flash'
        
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

    def _log_interaction(self, interaction_type: str, success: bool, error: str = None):
        """Log AI interactions using Flask's current_app logger if available"""
        try:
            if current_app:
                if success:
                    current_app.logger.info(f"Gemini AI {interaction_type}: SUCCESS")
                else:
                    current_app.logger.error(f"Gemini AI {interaction_type}: FAILED - {error}")
        except RuntimeError:
            # Outside of Flask app context
            pass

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
            
            # Create model and generate response (API v0.8.5)
            model = genai.GenerativeModel(self.model_name)
            response = model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=self.generation_config["temperature"],
                    max_output_tokens=self.generation_config["max_output_tokens"]
                ),
                safety_settings=self.safety_settings
            )
            
            self._log_interaction("CHAT_RESPONSE", True)
            
            return {
                "success": True,
                "response": response.text,
                "current_topic": current_topic,
                "generated_at": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            error_msg = f"Failed to generate chat response: {str(e)}"
            self._log_interaction("CHAT_RESPONSE", False, error_msg)
            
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
                generation_config=genai.types.GenerationConfig(
                    temperature=self.generation_config["temperature"],
                    max_output_tokens=self.generation_config["max_output_tokens"]
                ),
                safety_settings=self.safety_settings
            )
            
            content = {"content": response.text, "type": "study_material"}
            
            self._log_interaction("STUDY_MATERIAL", True)
            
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
            self._log_interaction("STUDY_MATERIAL", False, error_msg)
            
            return {
                "success": False,
                "error": error_msg,
                "topic": topic
            }

    def generate_step_by_step_explanation(self, problem: str, subject: str, 
                                        difficulty_level: str = "beginner") -> Dict[str, Any]:
        """
        Generate step-by-step explanation for solving a problem
        
        Args:
            problem: The problem statement
            subject: Subject area (calculus, programming, etc.)
            difficulty_level: Complexity level
        
        Returns:
            Dictionary containing step-by-step explanation
        """
        try:
            prompt = self._build_problem_solving_prompt(problem, subject, difficulty_level)
            
            model = genai.GenerativeModel(self.model_name)
            response = model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=self.generation_config["temperature"],
                    max_output_tokens=self.generation_config["max_output_tokens"]
                ),
                safety_settings=self.safety_settings
            )
            
            steps = self._parse_step_by_step_response(response.text)
            
            self._log_interaction("STEP_BY_STEP", True)
            
            return {
                "success": True,
                "problem": problem,
                "subject": subject,
                "steps": steps,
                "generated_at": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            error_msg = f"Failed to generate explanation for problem: {str(e)}"
            self._log_interaction("STEP_BY_STEP", False, error_msg)
            
            return {
                "success": False,
                "error": error_msg,
                "problem": problem
            }

    def generate_quiz_questions(self, topic: str, difficulty_level: str = "medium", 
                              question_count: int = 5, quiz_type: str = "mixed") -> Dict[str, Any]:
        """
        Generate quiz questions for a specific topic
        
        Args:
            topic: Topic for the quiz
            difficulty_level: easy, medium, or hard
            question_count: Number of questions to generate
            quiz_type: mixed, mcq, short_answer, or problem_solving
        
        Returns:
            Dictionary containing quiz questions
        """
        try:
            prompt = self._build_quiz_generation_prompt(topic, difficulty_level, question_count, quiz_type)
            
            model = genai.GenerativeModel(self.model_name)
            response = model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=self.generation_config["temperature"],
                    max_output_tokens=self.generation_config["max_output_tokens"]
                ),
                safety_settings=self.safety_settings
            )
            
            questions = self._parse_quiz_response(response.text)
            
            self._log_interaction("QUIZ_GENERATION", True)
            
            return {
                "success": True,
                "topic": topic,
                "difficulty_level": difficulty_level,
                "question_count": len(questions),
                "questions": questions,
                "generated_at": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            error_msg = f"Failed to generate quiz for topic '{topic}': {str(e)}"
            self._log_interaction("QUIZ_GENERATION", False, error_msg)
            
            return {
                "success": False,
                "error": error_msg,
                "topic": topic
            }

    def evaluate_user_answer(self, question: str, user_answer: str, correct_answer: str, 
                           question_type: str = "short_answer") -> Dict[str, Any]:
        """
        Evaluate a user's answer and provide detailed feedback
        
        Args:
            question: The question that was asked
            user_answer: User's response
            correct_answer: Expected correct answer
            question_type: Type of question for context
        
        Returns:
            Dictionary containing evaluation and feedback
        """
        try:
            prompt = self._build_evaluation_prompt(question, user_answer, correct_answer, question_type)
            
            model = genai.GenerativeModel(self.model_name)
            response = model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=self.generation_config["temperature"],
                    max_output_tokens=self.generation_config["max_output_tokens"]
                ),
                safety_settings=self.safety_settings
            )
            
            evaluation = self._parse_evaluation_response(response.text)
            
            self._log_interaction("ANSWER_EVALUATION", True)
            
            return {
                "success": True,
                "question": question,
                "user_answer": user_answer,
                "evaluation": evaluation,
                "generated_at": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            error_msg = f"Failed to evaluate answer: {str(e)}"
            self._log_interaction("ANSWER_EVALUATION", False, error_msg)
            
            return {
                "success": False,
                "error": error_msg,
                "question": question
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
        
        prompt = f"""You are an expert educational tutor having a conversation with a student.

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
Keep responses concise but thorough (1-3 paragraphs)."""
        
        return prompt

    def _build_study_material_prompt(self, topic: str, difficulty_level: str, 
                                   learning_style: str, user_context: Dict = None) -> str:
        """Build prompt for study material generation"""
        context_info = ""
        if user_context:
            covered_topics = user_context.get('covered_topics', [])
            if covered_topics:
                context_info = f"\nPrevious Topics Covered: {', '.join(covered_topics[-5:])}"
        
        prompt = f"""You are an expert educational tutor. Generate comprehensive study material for the topic: {topic}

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
- Practice Questions"""
        
        return prompt

    def _build_problem_solving_prompt(self, problem: str, subject: str, difficulty_level: str) -> str:
        """Build prompt for step-by-step problem solving"""
        prompt = f"""You are a patient tutor helping a student solve this {subject} problem step-by-step.

Problem: {problem}
Student Level: {difficulty_level}

Instructions:
1. Break down the problem into smaller, manageable steps
2. Explain the reasoning behind each step clearly
3. Highlight common mistakes to avoid
4. Provide encouragement throughout
5. End with a summary of key concepts used
6. Use simple language appropriate for {difficulty_level} level

Please format your response with numbered steps and clear explanations."""
        
        return prompt

    def _build_quiz_generation_prompt(self, topic: str, difficulty_level: str, 
                                    question_count: int, quiz_type: str) -> str:
        """Build prompt for quiz generation"""
        prompt = f"""Generate a {question_count}-question quiz for the topic: {topic}

Requirements:
- Difficulty Level: {difficulty_level}
- Question Types: {quiz_type}
- Progressive difficulty within the quiz
- Include detailed explanations for each answer

Return in JSON format:
{{
  "questions": [
    {{
      "id": 1,
      "type": "multiple_choice|short_answer|problem_solving",
      "question": "Question text",
      "options": ["A", "B", "C", "D"],
      "correct_answer": "Answer",
      "explanation": "Detailed explanation",
      "difficulty": "{difficulty_level}",
      "topic_tags": ["{topic}"]
    }}
  ]
}}

Topic: {topic}"""
        
        return prompt

    def _build_evaluation_prompt(self, question: str, user_answer: str, 
                               correct_answer: str, question_type: str) -> str:
        """Build prompt for answer evaluation"""
        prompt = f"""Evaluate the student's answer and provide detailed feedback.

Question: {question}
Correct Answer: {correct_answer}
Student Answer: {user_answer}
Question Type: {question_type}

Evaluation Criteria:
1. Correctness (0-100%)
2. Approach and methodology
3. Common mistakes identification
4. Specific improvement suggestions
5. Encouragement and next steps

Provide response in JSON format:
{{
  "score": 85,
  "is_correct": true,
  "feedback": "Detailed feedback here",
  "strengths": ["What they did well"],
  "improvements": ["Areas to work on"],
  "next_steps": ["Recommended follow-up topics"]
}}"""
        
        return prompt

    def _parse_step_by_step_response(self, response_text: str) -> List[Dict[str, str]]:
        """Parse step-by-step response into structured steps"""
        lines = response_text.split('\n')
        steps = []
        current_step = {"step_number": 0, "content": ""}
        
        for line in lines:
            line = line.strip()
            if line and (line[0].isdigit() or line.startswith('Step')):
                if current_step["content"]:
                    steps.append(current_step)
                current_step = {
                    "step_number": len(steps) + 1,
                    "content": line
                }
            elif line and current_step["content"]:
                current_step["content"] += "\n" + line
        
        if current_step["content"]:
            steps.append(current_step)
        
        return steps

    def _parse_quiz_response(self, response_text: str) -> List[Dict[str, Any]]:
        """Parse quiz response and extract questions"""
        try:
            # Try to parse as JSON first
            if '{' in response_text and '}' in response_text:
                json_start = response_text.find('{')
                json_end = response_text.rfind('}') + 1
                json_text = response_text[json_start:json_end]
                quiz_data = json.loads(json_text)
                return quiz_data.get('questions', [])
        except:
            pass
        
        # Fallback: create simple questions from the text
        return [
            {
                "id": 1,
                "type": "short_answer",
                "question": "Based on the generated content, please provide a summary.",
                "correct_answer": "Generated content summary",
                "explanation": response_text[:500] + "...",
                "difficulty": "medium"
            }
        ]

    def _parse_evaluation_response(self, response_text: str) -> Dict[str, Any]:
        """Parse evaluation response"""
        try:
            # Try to parse as JSON
            if '{' in response_text and '}' in response_text:
                json_start = response_text.find('{')
                json_end = response_text.rfind('}') + 1
                json_text = response_text[json_start:json_end]
                return json.loads(json_text)
        except:
            pass
        
        # Fallback: simple evaluation
        return {
            "score": 75,
            "is_correct": True,
            "feedback": response_text,
            "strengths": ["Good effort"],
            "improvements": ["Continue practicing"],
            "next_steps": ["Review related topics"]
        }


# Flask 2.0 compatible singleton pattern
_gemini_services_instance = None

def get_gemini_services() -> GeminiServices:
    """Get or create Gemini services instance (Flask 2.0 compatible)"""
    global _gemini_services_instance
    
    if _gemini_services_instance is None:
        try:
            _gemini_services_instance = GeminiServices()
        except Exception as e:
            if current_app:
                current_app.logger.error(f"Failed to initialize Gemini services: {str(e)}")
            raise e
    
    return _gemini_services_instance
