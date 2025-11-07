"""
Mock email service for testing purposes
"""
from typing import List, Optional


class MockEmailService:
    async def send_quiz_creation_notification(self, creator_email: str, quiz_title: str, quiz_id: str):
        """Mock quiz creation notification"""
        print(f"📧 Mock: Quiz creation notification sent to {creator_email} for quiz '{quiz_title}' (ID: {quiz_id})")
        return True
    
    async def send_quiz_approval_email(self, 
                                     recipient_emails: List[str], 
                                     quiz_title: str, 
                                     form_url: str,
                                     custom_subject: Optional[str] = None,
                                     custom_message: Optional[str] = None) -> List[str]:
        """Mock quiz approval email"""
        print(f"📧 Mock: Quiz approval emails sent to {recipient_emails} for quiz '{quiz_title}' at {form_url}")
        return recipient_emails


# Global instance
mock_email_service = MockEmailService()