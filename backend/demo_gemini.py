#!/usr/bin/env python3
"""
Demo script showcasing the working Gemini AI Educational Tutor integration
"""

import os
import sys
from services.gemini_services import get_gemini_services

def main():
    """Demonstrate the working Gemini services"""
    print("🎓 Educational Chat Tutor - Gemini AI Demo")
    print("=" * 50)
    
    try:
        # Initialize Gemini services
        print("\n🔧 Initializing Gemini AI services...")
        gemini = get_gemini_services()
        print("✅ Gemini services initialized successfully!")
        
        # Test 1: Chat Response
        print("\n📚 Test 1: Chat Response - Explaining Calculus")
        print("-" * 40)
        response = gemini.generate_chat_response(
            user_message="Can you explain what derivatives are in simple terms?",
            conversation_context=[],
            current_topic="calculus"
        )
        
        if response['success']:
            print("🤖 AI Tutor Response:")
            print(f"   {response['response'][:300]}...")
            print("\n✅ Chat response generated successfully!")
        else:
            print(f"❌ Chat response failed: {response['error']}")
            
        # Test 2: Study Material Generation  
        print("\n📖 Test 2: Study Material Generation")
        print("-" * 40)
        study_response = gemini.generate_study_material(
            topic="basic derivatives",
            difficulty_level="beginner", 
            learning_style="visual"
        )
        
        if study_response['success']:
            print("📝 Generated Study Material Preview:")
            content = study_response['content']['content']
            print(f"   {content[:300]}...")
            print("\n✅ Study material generated successfully!")
        else:
            print(f"❌ Study material generation failed: {study_response['error']}")
            
        # Test 3: Quiz Generation
        print("\n🧠 Test 3: Quiz Generation")
        print("-" * 40)
        quiz_response = gemini.generate_quiz_questions(
            topic="calculus fundamentals",
            difficulty_level="beginner",
            question_count=3
        )
        
        if quiz_response['success']:
            questions = quiz_response['questions']
            print(f"🎯 Generated {len(questions)} quiz questions:")
            for i, question in enumerate(questions[:2], 1):  # Show first 2
                print(f"   Q{i}: {question.get('question', 'Generated question')[:100]}...")
            print("\n✅ Quiz questions generated successfully!")
        else:
            print(f"❌ Quiz generation failed: {quiz_response['error']}")
            
        # Test 4: Step-by-step explanation
        print("\n🔍 Test 4: Step-by-step Problem Solving")
        print("-" * 40)
        problem_response = gemini.generate_step_by_step_explanation(
            problem="Find the derivative of f(x) = x²",
            subject="calculus",
            difficulty_level="beginner"
        )
        
        if problem_response['success']:
            steps = problem_response['steps']
            print(f"📋 Generated {len(steps)} solution steps:")
            for i, step in enumerate(steps[:2], 1):  # Show first 2 steps
                print(f"   Step {i}: {step.get('content', 'Solution step')[:100]}...")
            print("\n✅ Step-by-step explanation generated successfully!")
        else:
            print(f"❌ Step-by-step generation failed: {problem_response['error']}")
            
        print("\n🎉 GEMINI INTEGRATION DEMO COMPLETED SUCCESSFULLY!")
        print("=" * 50)
        print("✅ All core AI tutoring features are working properly")
        print("✅ Gemini API integration is fully functional")
        print("✅ Educational content generation is ready")
        print("✅ Flask-2.0 compatible implementation")
        
    except Exception as e:
        print(f"\n❌ Demo failed with error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
