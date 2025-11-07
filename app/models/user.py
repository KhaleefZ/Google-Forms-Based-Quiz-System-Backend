from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


class User(BaseModel):
    id: Optional[str] = None
    email: EmailStr
    name: str
    created_at: datetime = datetime.utcnow()
    is_active: bool = True
    
    class Config:
        populate_by_name = True