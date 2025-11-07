"""
Mock Google Forms service for testing purposes when Google API libraries have compatibility issues
"""
from typing import Dict, Any
from app.models.quiz import Quiz


class MockGoogleFormsService:
    async def create_form(self, quiz: Quiz) -> Dict[str, Any]:
        """Mock form creation - returns fake form data"""
        return {
            "form_id": f"mock_form_{quiz.id}",
            "form_url": f"https://forms.gle/mock_{quiz.id}",
            "responder_uri": f"https://docs.google.com/forms/d/mock_{quiz.id}/viewform"
        }
    
    async def get_form_responses(self, form_id: str) -> Dict[str, Any]:
        """Mock responses retrieval"""
        return {
            "responses": [],
            "total_responses": 0
        }


# Global instance
mock_google_forms_service = MockGoogleFormsService()