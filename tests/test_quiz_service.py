import pytest
import pytest_asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime

from app.models.quiz import QuizCreate, QuizStatus
from app.services.quiz_service import quiz_service


@pytest.mark.asyncio
class TestQuizService:
    
    @patch('app.services.quiz_service.get_quiz_collection')
    @patch('app.services.quiz_service.email_service')
    async def test_create_quiz_success(self, mock_email_service, mock_get_collection):
        """Test successful quiz creation"""
        # Mock collection
        mock_collection = AsyncMock()
        mock_collection.insert_one.return_value = MagicMock(inserted_id="507f1f77bcf86cd799439011")
        mock_get_collection.return_value = mock_collection
        
        # Mock email service
        mock_email_service.send_quiz_creation_notification = AsyncMock(return_value=True)
        
        # Test data
        quiz_data = QuizCreate(
            title="Test Quiz",
            description="A test quiz",
            quiz_text="""Q1: What is 2+2?
A) 3
B) 4 *
C) 5
D) 6""",
            creator_email="test@example.com"
        )
        
        # Execute
        quiz = await quiz_service.create_quiz(quiz_data)
        
        # Assertions
        assert quiz.title == "Test Quiz"
        assert quiz.status == QuizStatus.DRAFT
        assert quiz.id == "507f1f77bcf86cd799439011"
        assert len(quiz.questions) == 1
        assert quiz.questions[0].question == "What is 2+2?"
        
        # Verify collection was called
        mock_collection.insert_one.assert_called_once()
        
        # Verify email was sent
        mock_email_service.send_quiz_creation_notification.assert_called_once_with(
            "test@example.com", "Test Quiz", "507f1f77bcf86cd799439011"
        )
    
    @patch('app.services.quiz_service.get_quiz_collection')
    async def test_create_quiz_invalid_format(self, mock_get_collection):
        """Test quiz creation with invalid format"""
        quiz_data = QuizCreate(
            title="Invalid Quiz",
            quiz_text="This is not a valid quiz format",
            creator_email="test@example.com"
        )
        
        with pytest.raises(ValueError, match="Invalid quiz format"):
            await quiz_service.create_quiz(quiz_data)
    
    @patch('app.services.quiz_service.get_quiz_collection')
    async def test_get_quiz_by_id_found(self, mock_get_collection):
        """Test getting quiz by ID when quiz exists"""
        # Mock collection
        mock_collection = AsyncMock()
        mock_quiz_data = {
            "_id": "507f1f77bcf86cd799439011",
            "title": "Test Quiz",
            "status": "draft",
            "creator_email": "test@example.com",
            "questions": [],
            "raw_quiz_text": "test",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        mock_collection.find_one.return_value = mock_quiz_data
        mock_get_collection.return_value = mock_collection
        
        # Execute
        quiz = await quiz_service.get_quiz_by_id("507f1f77bcf86cd799439011")
        
        # Assertions
        assert quiz is not None
        assert quiz.id == "507f1f77bcf86cd799439011"
        assert quiz.title == "Test Quiz"
    
    @patch('app.services.quiz_service.get_quiz_collection')
    async def test_get_quiz_by_id_not_found(self, mock_get_collection):
        """Test getting quiz by ID when quiz doesn't exist"""
        mock_collection = AsyncMock()
        mock_collection.find_one.return_value = None
        mock_get_collection.return_value = mock_collection
        
        quiz = await quiz_service.get_quiz_by_id("nonexistent")
        assert quiz is None
    
    @patch('app.services.quiz_service.get_quiz_by_id')
    @patch('app.services.quiz_service.google_forms_service')
    @patch('app.services.quiz_service.email_service')
    @patch('app.services.quiz_service.get_quiz_collection')
    async def test_approve_quiz_success(self, mock_get_collection, mock_email_service, 
                                       mock_google_forms, mock_get_quiz):
        """Test successful quiz approval"""
        # Mock quiz
        mock_quiz = MagicMock()
        mock_quiz.status = QuizStatus.DRAFT
        mock_quiz.questions = [MagicMock()]  # Non-empty questions
        mock_quiz.title = "Test Quiz"
        mock_get_quiz.return_value = mock_quiz
        
        # Mock Google Forms service
        mock_google_forms.create_form = AsyncMock(return_value={
            "form_id": "form123",
            "form_url": "https://forms.google.com/form123"
        })
        
        # Mock email service
        mock_email_service.send_quiz_approval_email = AsyncMock(return_value=["test@example.com"])
        
        # Mock collection
        mock_collection = AsyncMock()
        mock_get_collection.return_value = mock_collection
        
        # Execute
        result = await quiz_service.approve_quiz(
            "quiz123", 
            ["test@example.com"],
            "Custom Subject",
            "Custom Message"
        )
        
        # Assertions
        assert "approved successfully" in result["message"]
        assert result["form_url"] == "https://forms.google.com/form123"
        assert result["emails_sent"] == ["test@example.com"]
        
        # Verify Google Form was created
        mock_google_forms.create_form.assert_called_once_with(mock_quiz)
        
        # Verify email was sent
        mock_email_service.send_quiz_approval_email.assert_called_once()
        
        # Verify database was updated
        mock_collection.update_one.assert_called_once()
    
    @patch('app.services.quiz_service.get_quiz_by_id')
    async def test_approve_quiz_invalid_status(self, mock_get_quiz):
        """Test quiz approval with invalid status"""
        mock_quiz = MagicMock()
        mock_quiz.status = QuizStatus.APPROVED  # Already approved
        mock_get_quiz.return_value = mock_quiz
        
        with pytest.raises(ValueError, match="Can only approve quizzes in draft status"):
            await quiz_service.approve_quiz("quiz123", ["test@example.com"])
    
    @patch('app.services.quiz_service.get_quiz_by_id')
    async def test_approve_quiz_not_found(self, mock_get_quiz):
        """Test quiz approval when quiz doesn't exist"""
        mock_get_quiz.return_value = None
        
        with pytest.raises(ValueError, match="Quiz not found"):
            await quiz_service.approve_quiz("nonexistent", ["test@example.com"])
    
    @patch('app.services.quiz_service.get_quiz_by_id')
    async def test_approve_quiz_no_questions(self, mock_get_quiz):
        """Test quiz approval when quiz has no questions"""
        mock_quiz = MagicMock()
        mock_quiz.status = QuizStatus.DRAFT
        mock_quiz.questions = []  # Empty questions
        mock_get_quiz.return_value = mock_quiz
        
        with pytest.raises(ValueError, match="Cannot approve quiz without questions"):
            await quiz_service.approve_quiz("quiz123", ["test@example.com"])
    
    @patch('app.services.quiz_service.get_quiz_collection')
    async def test_list_quizzes(self, mock_get_collection):
        """Test listing quizzes"""
        # Mock collection with cursor
        mock_cursor = AsyncMock()
        mock_cursor.__aiter__.return_value = [
            {
                "_id": "quiz1",
                "title": "Quiz 1", 
                "status": "draft",
                "creator_email": "test@example.com",
                "questions": [{}],
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }
        ]
        
        mock_collection = AsyncMock()
        mock_collection.find.return_value.skip.return_value.limit.return_value.sort.return_value = mock_cursor
        mock_get_collection.return_value = mock_collection
        
        # Execute
        quizzes = await quiz_service.list_quizzes(skip=0, limit=10)
        
        # Assertions
        assert len(quizzes) == 1
        assert quizzes[0].id == "quiz1"
        assert quizzes[0].title == "Quiz 1"
        assert quizzes[0].questions_count == 1
    
    @patch('app.services.quiz_service.get_quiz_collection')
    async def test_delete_quiz(self, mock_get_collection):
        """Test quiz deletion"""
        # Mock quiz exists
        with patch.object(quiz_service, 'get_quiz_by_id', return_value=MagicMock()):
            mock_collection = AsyncMock()
            mock_get_collection.return_value = mock_collection
            
            result = await quiz_service.delete_quiz("quiz123")
            
            assert result is True
            mock_collection.update_one.assert_called_once()
    
    @patch('app.services.quiz_service.get_quiz_collection')
    async def test_delete_quiz_not_found(self, mock_get_collection):
        """Test deleting non-existent quiz"""
        with patch.object(quiz_service, 'get_quiz_by_id', return_value=None):
            result = await quiz_service.delete_quiz("nonexistent")
            assert result is False