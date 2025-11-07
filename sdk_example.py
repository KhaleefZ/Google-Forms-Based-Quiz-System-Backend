"""
Google Quiz SDK - Python client for Google Forms Quiz System API

This SDK provides a convenient way to interact with the Google Forms Quiz System API.

Example usage:

    from google_quiz_sdk import ApiClient, Configuration, QuizzesApi
    from google_quiz_sdk.models import QuizCreate, QuizApproveRequest
    
    # Configure the client
    config = Configuration(host="http://localhost:8000")
    client = ApiClient(config)
    api = QuizzesApi(client)
    
    # Create a quiz
    quiz_data = QuizCreate(
        title="My Quiz",
        description="A sample quiz",
        quiz_text='''Q1: What is 2+2?
        A) 3
        B) 4 *
        C) 5
        D) 6''',
        creator_email="creator@example.com"
    )
    
    quiz = api.create_quiz(quiz_data)
    print(f"Created quiz: {quiz.id}")
    
    # List quizzes
    quizzes = api.list_quizzes()
    print(f"Total quizzes: {len(quizzes)}")
    
    # Approve a quiz
    approve_request = QuizApproveRequest(
        recipient_emails=["student@example.com"],
        subject="New Quiz Available",
        message="Please take this quiz."
    )
    
    result = api.approve_quiz(quiz.id, approve_request)
    print(f"Quiz approved: {result.form_url}")

For more examples and documentation, visit the API documentation at:
http://localhost:8000/docs
"""

__version__ = "1.0.0"
__author__ = "Google Quiz System"
__email__ = "support@example.com"

# This file will be replaced when the actual SDK is generated