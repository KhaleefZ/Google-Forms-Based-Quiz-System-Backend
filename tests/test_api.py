import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch

from main import app
from app.models.quiz import QuizStatus

client = TestClient(app)


class TestQuizAPI:
    
    @patch('app.api.quizzes.quiz_service')
    def test_create_quiz_success(self, mock_quiz_service):
        """Test successful quiz creation via API"""
        # Mock service response
        mock_quiz = {
            "id": "quiz123",
            "title": "Test Quiz",
            "description": "A test quiz",
            "status": "draft",
            "creator_email": "test@example.com",
            "questions": [],
            "raw_quiz_text": "Q1: Test question?\nA) Option 1 *\nB) Option 2",
            "created_at": "2024-01-01T00:00:00",
            "updated_at": "2024-01-01T00:00:00"
        }
        mock_quiz_service.create_quiz = AsyncMock(return_value=type('Quiz', (), mock_quiz)())
        
        # Test data
        quiz_data = {
            "title": "Test Quiz",
            "description": "A test quiz",
            "quiz_text": "Q1: Test question?\nA) Option 1 *\nB) Option 2",
            "creator_email": "test@example.com"
        }
        
        # Execute
        response = client.post("/quizzes/", json=quiz_data)
        
        # Assertions
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Test Quiz"
        assert data["status"] == "draft"
    
    @patch('app.api.quizzes.quiz_service')
    def test_create_quiz_invalid_format(self, mock_quiz_service):
        """Test quiz creation with invalid format"""
        mock_quiz_service.create_quiz = AsyncMock(side_effect=ValueError("Invalid quiz format"))
        
        quiz_data = {
            "title": "Invalid Quiz",
            "quiz_text": "Invalid format",
            "creator_email": "test@example.com"
        }
        
        response = client.post("/quizzes/", json=quiz_data)
        
        assert response.status_code == 400
        assert "Invalid quiz format" in response.json()["detail"]
    
    @patch('app.api.quizzes.quiz_service')
    def test_list_quizzes(self, mock_quiz_service):
        """Test listing quizzes"""
        mock_quiz_response = type('QuizResponse', (), {
            "id": "quiz123",
            "title": "Test Quiz",
            "status": "draft",
            "creator_email": "test@example.com",
            "form_url": None,
            "created_at": "2024-01-01T00:00:00",
            "updated_at": "2024-01-01T00:00:00",
            "approved_at": None,
            "questions_count": 1
        })
        
        mock_quiz_service.list_quizzes = AsyncMock(return_value=[mock_quiz_response])
        
        response = client.get("/quizzes/")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["id"] == "quiz123"
    
    @patch('app.api.quizzes.quiz_service')
    def test_get_quiz_found(self, mock_quiz_service):
        """Test getting existing quiz"""
        mock_quiz = type('Quiz', (), {
            "id": "quiz123",
            "title": "Test Quiz",
            "status": "draft",
            "creator_email": "test@example.com",
            "questions": [],
            "raw_quiz_text": "test",
            "created_at": "2024-01-01T00:00:00",
            "updated_at": "2024-01-01T00:00:00"
        })
        
        mock_quiz_service.get_quiz_by_id = AsyncMock(return_value=mock_quiz)
        
        response = client.get("/quizzes/quiz123")
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == "quiz123"
    
    @patch('app.api.quizzes.quiz_service')
    def test_get_quiz_not_found(self, mock_quiz_service):
        """Test getting non-existent quiz"""
        mock_quiz_service.get_quiz_by_id = AsyncMock(return_value=None)
        
        response = client.get("/quizzes/nonexistent")
        
        assert response.status_code == 404
        assert "Quiz not found" in response.json()["detail"]
    
    @patch('app.api.quizzes.quiz_service')
    def test_approve_quiz_success(self, mock_quiz_service):
        """Test successful quiz approval"""
        mock_result = {
            "message": "Quiz approved successfully",
            "form_url": "https://forms.google.com/form123",
            "emails_sent": ["test@example.com"]
        }
        mock_quiz_service.approve_quiz = AsyncMock(return_value=mock_result)
        
        approve_data = {
            "recipient_emails": ["test@example.com"],
            "subject": "Custom Subject",
            "message": "Custom Message"
        }
        
        response = client.post("/quizzes/quiz123/approve", json=approve_data)
        
        assert response.status_code == 200
        data = response.json()
        assert "approved successfully" in data["message"]
        assert data["form_url"] == "https://forms.google.com/form123"
        assert data["emails_sent"] == ["test@example.com"]
    
    @patch('app.api.quizzes.quiz_service')
    def test_approve_quiz_invalid_status(self, mock_quiz_service):
        """Test quiz approval with invalid status"""
        mock_quiz_service.approve_quiz = AsyncMock(
            side_effect=ValueError("Can only approve quizzes in draft status")
        )
        
        approve_data = {
            "recipient_emails": ["test@example.com"]
        }
        
        response = client.post("/quizzes/quiz123/approve", json=approve_data)
        
        assert response.status_code == 400
        assert "draft status" in response.json()["detail"]
    
    @patch('app.api.quizzes.quiz_service')
    def test_delete_quiz_success(self, mock_quiz_service):
        """Test successful quiz deletion"""
        mock_quiz_service.delete_quiz = AsyncMock(return_value=True)
        
        response = client.delete("/quizzes/quiz123")
        
        assert response.status_code == 200
        assert "deleted successfully" in response.json()["message"]
    
    @patch('app.api.quizzes.quiz_service')
    def test_delete_quiz_not_found(self, mock_quiz_service):
        """Test deleting non-existent quiz"""
        mock_quiz_service.delete_quiz = AsyncMock(return_value=False)
        
        response = client.delete("/quizzes/nonexistent")
        
        assert response.status_code == 404
        assert "Quiz not found" in response.json()["detail"]
    
    @patch('app.api.quizzes.quiz_parser')
    def test_parse_quiz_text(self, mock_parser):
        """Test quiz text parsing endpoint"""
        mock_result = {
            "parsed_questions": [],
            "total_questions": 1,
            "validation_errors": [],
            "warnings": [],
            "is_valid": True
        }
        mock_parser.parse_with_validation = AsyncMock(return_value=mock_result)
        
        response = client.post("/quizzes/parse-text", params={"quiz_text": "Q1: Test?\nA) Yes *\nB) No"})
        
        assert response.status_code == 200
        data = response.json()
        assert data["total_questions"] == 1
        assert data["is_valid"] is True
    
    def test_get_sample_formats(self):
        """Test getting sample formats"""
        response = client.get("/quizzes/formats/samples")
        
        assert response.status_code == 200
        data = response.json()
        assert "supported_formats" in data
        assert "standard_format" in data["supported_formats"]
    
    def test_health_check(self):
        """Test health check endpoint"""
        response = client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
    
    def test_root_endpoint(self):
        """Test root endpoint"""
        response = client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        assert "Google Forms Quiz System API" in data["message"]