from fastapi import APIRouter, HTTPException, Query, File, UploadFile
from typing import List, Optional
from app.models.quiz import (
    Quiz, QuizCreate, QuizUpdate, QuizResponse, 
    QuizApproveRequest, QuizApproveResponse, QuizStatus
)
from app.services.quiz_service import quiz_service
from app.services.quiz_parser import quiz_parser

router = APIRouter(prefix="/quizzes", tags=["quizzes"])


@router.post("/", response_model=Quiz, status_code=201)
async def create_quiz(quiz_data: QuizCreate):
    """
    Create a new quiz from structured text.
    
    Accepts structured quiz text and creates a draft quiz.
    The quiz text will be parsed into multiple choice questions.
    """
    try:
        quiz = await quiz_service.create_quiz(quiz_data)
        return quiz
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create quiz: {str(e)}")


@router.post("/upload", response_model=Quiz, status_code=201)
async def create_quiz_from_file(
    title: str,
    creator_email: str,
    description: Optional[str] = None,
    file: UploadFile = File(...)
):
    """
    Create a quiz from uploaded text file.
    
    Upload a text file containing structured quiz content.
    """
    try:
        # Read file content
        content = await file.read()
        quiz_text = content.decode('utf-8')
        
        quiz_data = QuizCreate(
            title=title,
            description=description,
            quiz_text=quiz_text,
            creator_email=creator_email
        )
        
        quiz = await quiz_service.create_quiz(quiz_data)
        return quiz
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create quiz from file: {str(e)}")


@router.get("/", response_model=List[QuizResponse])
async def list_quizzes(
    skip: int = Query(0, ge=0, description="Number of quizzes to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of quizzes to return"),
    status: Optional[QuizStatus] = Query(None, description="Filter by quiz status")
):
    """
    List quizzes with pagination and optional status filtering.
    
    Returns basic quiz information including ID, title, status, and form URL.
    """
    try:
        quizzes = await quiz_service.list_quizzes(skip=skip, limit=limit, status=status)
        return quizzes
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve quizzes: {str(e)}")


@router.get("/{quiz_id}", response_model=Quiz)
async def get_quiz(quiz_id: str):
    """
    Get detailed information about a specific quiz.
    
    Returns complete quiz data including questions and metadata.
    """
    quiz = await quiz_service.get_quiz_by_id(quiz_id)
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")
    return quiz


@router.put("/{quiz_id}", response_model=Quiz)
async def update_quiz(quiz_id: str, quiz_update: QuizUpdate):
    """
    Update a quiz (only allowed for drafts).
    
    Can update title, description, and quiz text.
    Only quizzes in draft status can be updated.
    """
    try:
        quiz = await quiz_service.update_quiz(quiz_id, quiz_update)
        if not quiz:
            raise HTTPException(status_code=404, detail="Quiz not found")
        return quiz
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update quiz: {str(e)}")


@router.post("/{quiz_id}/approve", response_model=QuizApproveResponse)
async def approve_quiz(quiz_id: str, approve_request: QuizApproveRequest):
    """
    Approve a quiz and send email notifications.
    
    Transitions quiz from draft to approved status.
    Creates a Google Form and sends email with form link to specified recipients.
    """
    try:
        result = await quiz_service.approve_quiz(
            quiz_id=quiz_id,
            recipient_emails=approve_request.recipient_emails,
            custom_subject=approve_request.subject,
            custom_message=approve_request.message
        )
        
        return QuizApproveResponse(
            message=result["message"],
            form_url=result["form_url"],
            emails_sent=result["emails_sent"]
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to approve quiz: {str(e)}")


@router.delete("/{quiz_id}")
async def delete_quiz(quiz_id: str):
    """
    Soft delete a quiz.
    
    Marks the quiz as deleted without removing it from the database.
    """
    success = await quiz_service.delete_quiz(quiz_id)
    if not success:
        raise HTTPException(status_code=404, detail="Quiz not found")
    
    return {"message": "Quiz deleted successfully"}


@router.get("/{quiz_id}/parse-preview")
async def preview_quiz_parsing(quiz_id: str):
    """
    Preview how the quiz text will be parsed without saving changes.
    
    Useful for testing quiz text format before updating.
    """
    quiz = await quiz_service.get_quiz_by_id(quiz_id)
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")
    
    try:
        parse_result = quiz_parser.parse_with_validation(quiz.raw_quiz_text)
        return {
            "quiz_id": quiz_id,
            "original_text": quiz.raw_quiz_text,
            "parsed_questions": [q.dict() for q in parse_result["questions"]],
            "total_questions": parse_result["total_questions"],
            "validation_errors": parse_result["validation_errors"],
            "warnings": parse_result["warnings"],
            "is_valid": parse_result["is_valid"]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to parse quiz: {str(e)}")


@router.post("/parse-text")
async def parse_quiz_text(quiz_text: str):
    """
    Parse quiz text and return the result without creating a quiz.
    
    Useful for validating quiz format before creating the actual quiz.
    """
    try:
        parse_result = quiz_parser.parse_with_validation(quiz_text)
        return {
            "parsed_questions": [q.dict() for q in parse_result["questions"]],
            "total_questions": parse_result["total_questions"],
            "validation_errors": parse_result["validation_errors"],
            "warnings": parse_result["warnings"],
            "is_valid": parse_result["is_valid"]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to parse quiz text: {str(e)}")


@router.get("/formats/samples")
async def get_sample_formats():
    """
    Get sample quiz text formats for reference.
    
    Returns examples of supported quiz text formats.
    """
    return {
        "supported_formats": quiz_parser.get_sample_formats(),
        "description": "These are the supported quiz text formats. Use one of these formats when creating quizzes."
    }


@router.get("/stats/overview")
async def get_quiz_statistics():
    """
    Get overall quiz statistics.
    
    Returns counts of quizzes by status and total count.
    """
    try:
        stats = await quiz_service.get_quiz_statistics()
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get statistics: {str(e)}")


@router.get("/students/{student_id}/results")
async def get_student_results(student_id: str):
    """
    Get student quiz results and statistics.
    
    Returns student's quiz results, performance statistics, and recent activity.
    """
    try:
        results = await quiz_service.get_student_results(student_id)
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get student results: {str(e)}")