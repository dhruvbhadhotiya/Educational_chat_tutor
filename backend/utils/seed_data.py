"""
Seed data for the Educational Chat Tutor application
"""
from database import db
from models.course import Course
import json


def create_course_seed_data():
    """Create initial course data for the application"""
    
    # Calculus Course Data
    calculus_course = Course(
        name="Calculus I Fundamentals",
        subject="calculus",
        difficulty_level="beginner",
        description="Complete introduction to differential calculus covering limits, derivatives, and their applications.",
        topics=[
            "limits",
            "limit_laws", 
            "continuity",
            "derivative_definition",
            "power_rule",
            "product_rule",
            "quotient_rule",
            "chain_rule",
            "implicit_differentiation",
            "applications_of_derivatives",
            "optimization",
            "related_rates"
        ]
    )
    calculus_course.estimated_duration = 45
    
    # Advanced Calculus Course
    advanced_calculus = Course(
        name="Calculus II - Integration and Series",
        subject="calculus", 
        difficulty_level="intermediate",
        description="Advanced calculus covering integration techniques, sequences, series, and their applications.",
        topics=[
            "antiderivatives",
            "fundamental_theorem",
            "substitution_rule",
            "integration_by_parts",
            "partial_fractions",
            "improper_integrals",
            "sequences",
            "infinite_series",
            "convergence_tests",
            "power_series",
            "taylor_series"
        ]
    )
    advanced_calculus.estimated_duration = 50
    
    # Programming Fundamentals
    programming_basics = Course(
        name="Python Programming Fundamentals",
        subject="programming",
        difficulty_level="beginner", 
        description="Introduction to programming concepts using Python, covering syntax, data structures, and basic algorithms.",
        topics=[
            "python_basics",
            "variables_and_data_types",
            "control_structures",
            "functions",
            "lists_and_tuples",
            "dictionaries",
            "file_handling",
            "error_handling",
            "object_oriented_basics",
            "modules_and_packages",
            "basic_algorithms",
            "debugging"
        ]
    )
    programming_basics.estimated_duration = 40
    
    # Data Structures and Algorithms
    data_structures = Course(
        name="Data Structures and Algorithms",
        subject="programming",
        difficulty_level="intermediate",
        description="Comprehensive study of data structures and algorithms including complexity analysis and practical implementations.",
        topics=[
            "time_complexity",
            "space_complexity",
            "arrays_and_lists",
            "stacks_and_queues", 
            "linked_lists",
            "trees_and_traversal",
            "binary_search_trees",
            "hash_tables",
            "sorting_algorithms",
            "searching_algorithms",
            "graph_algorithms",
            "dynamic_programming"
        ]
    )
    data_structures.estimated_duration = 60
    
    # Linear Algebra
    linear_algebra = Course(
        name="Linear Algebra Essentials",
        subject="linear_algebra",
        difficulty_level="intermediate",
        description="Foundation course in linear algebra covering vectors, matrices, and their applications.",
        topics=[
            "vectors",
            "vector_operations",
            "matrices", 
            "matrix_operations",
            "systems_of_equations",
            "gaussian_elimination",
            "determinants",
            "eigenvalues",
            "eigenvectors",
            "linear_transformations",
            "vector_spaces",
            "applications"
        ]
    )
    linear_algebra.estimated_duration = 35
    
    return [calculus_course, advanced_calculus, programming_basics, data_structures, linear_algebra]


def seed_database():
    """Populate the database with initial seed data"""
    
    print("🌱 Starting database seeding...")
    
    # Check if courses already exist
    existing_courses = Course.query.count()
    if existing_courses > 0:
        print(f"📚 Database already contains {existing_courses} courses. Skipping seed data creation.")
        return
    
    try:
        # Create courses
        courses = create_course_seed_data()
        
        for course in courses:
            db.session.add(course)
            print(f"➕ Added course: {course.name}")
        
        db.session.commit()
        print(f"✅ Successfully seeded database with {len(courses)} courses!")
        
        # Print summary
        print("\n📊 Seeded Courses Summary:")
        for course in courses:
            print(f"  • {course.name} ({course.subject}) - {len(course.topics)} topics")
            
    except Exception as e:
        db.session.rollback()
        print(f"❌ Error seeding database: {str(e)}")
        raise e


def get_course_by_subject_and_level(subject, difficulty_level="beginner"):
    """Helper function to get a course by subject and difficulty level"""
    return Course.query.filter_by(
        subject=subject,
        difficulty_level=difficulty_level,
        is_active=True
    ).first()


def get_all_topics_by_subject(subject):
    """Get all topics for a given subject across all difficulty levels"""
    courses = Course.query.filter_by(subject=subject, is_active=True).all()
    all_topics = []
    
    for course in courses:
        if course.topics:
            all_topics.extend(course.topics)
    
    return list(set(all_topics))  # Remove duplicates


def get_course_prerequisites(course_id):
    """Get prerequisite topics for a course (simulated logic)"""
    course = Course.query.get(course_id)
    if not course:
        return []
    
    # Simple logic: beginner courses have no prerequisites
    if course.difficulty_level == "beginner":
        return []
    
    # Find beginner courses in the same subject as prerequisites
    prerequisite_courses = Course.query.filter_by(
        subject=course.subject,
        difficulty_level="beginner",
        is_active=True
    ).all()
    
    return [c.name for c in prerequisite_courses]


if __name__ == "__main__":
    # This allows running the script directly for testing
    from app import create_app
    
    app = create_app()
    with app.app_context():
        seed_database()

