from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class QuizStatus(str, Enum):
    DRAFT = "draft"
    APPROVED = "approved"
    DELETED = "deleted"


class MCQOption(BaseModel):
    text: str
    is_correct: bool = False


class MCQuestion(BaseModel):
    question: str
    options: List[MCQOption]
    explanation: Optional[str] = None


class QuizCreate(BaseModel):
    title: str
    description: Optional[str] = None
    quiz_text: str  # Raw structured text to be parsed
    creator_email: str


class QuizUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    quiz_text: Optional[str] = None


class Quiz(BaseModel):
    id: Optional[str] = Field(default=None, alias="_id")
    title: str
    description: Optional[str] = None
    status: QuizStatus = QuizStatus.DRAFT
    questions: List[MCQuestion] = []
    creator_email: str
    form_id: Optional[str] = None
    form_url: Optional[str] = None
    raw_quiz_text: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    approved_at: Optional[datetime] = None
    
    class Config:
        populate_by_name = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class QuizResponse(BaseModel):
    id: str
    title: str
    description: Optional[str] = None
    status: QuizStatus
    creator_email: str
    form_url: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    approved_at: Optional[datetime] = None
    questions_count: int = 0


class QuizApproveRequest(BaseModel):
    recipient_emails: List[str]
    subject: Optional[str] = None
    message: Optional[str] = None


class QuizApproveResponse(BaseModel):
    message: str
    form_url: str
    emails_sent: List[str]