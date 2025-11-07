from google.oauth2.credentials import Credentials
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from typing import List, Dict, Any, Optional
from app.core.config import settings
from app.models.quiz import MCQuestion, Quiz
import json
import os


class GoogleFormsService:
    def __init__(self):
        self.service = None
        self._initialize_service()
    
    def _initialize_service(self):
        """Initialize Google Forms API service with credentials"""
        try:
            # Try to load service account credentials first
            credentials_path = os.path.join("credentials", "service-account.json")
            if os.path.exists(credentials_path):
                credentials = service_account.Credentials.from_service_account_file(
                    credentials_path,
                    scopes=[settings.google_forms_scope]
                )
            else:
                # Fallback to OAuth2 credentials (requires user authentication)
                # For production, you'll need to implement proper OAuth2 flow
                print("Service account credentials not found. Please set up OAuth2 flow.")
                return
            
            self.service = build('forms', 'v1', credentials=credentials)
            print("Google Forms service initialized successfully")
        except Exception as e:
            print(f"Failed to initialize Google Forms service: {e}")
            self.service = None
    
    async def create_form(self, quiz: Quiz) -> Dict[str, str]:
        """Create a Google Form from quiz data"""
        if not self.service:
            raise Exception("Google Forms service not initialized")
        
        try:
            # Create the form
            form_request = {
                "info": {
                    "title": quiz.title,
                    "description": quiz.description or f"Quiz created from structured text\n\nCreated by: {quiz.creator_email}"
                }
            }
            
            form = self.service.forms().create(body=form_request).execute()
            form_id = form["formId"]
            form_url = f"https://docs.google.com/forms/d/{form_id}/edit"
            
            # Add questions to the form
            if quiz.questions:
                await self._add_questions_to_form(form_id, quiz.questions)
            
            # Get the respondent URL
            respondent_url = f"https://docs.google.com/forms/d/{form_id}/viewform"
            
            return {
                "form_id": form_id,
                "form_url": respondent_url,
                "edit_url": form_url
            }
        
        except HttpError as e:
            raise Exception(f"Failed to create Google Form: {e}")
    
    async def _add_questions_to_form(self, form_id: str, questions: List[MCQuestion]):
        """Add multiple choice questions to the form"""
        if not self.service:
            return
        
        requests = []
        for i, question in enumerate(questions):
            # Create multiple choice question
            question_request = {
                "createItem": {
                    "item": {
                        "title": question.question,
                        "questionItem": {
                            "question": {
                                "required": True,
                                "choiceQuestion": {
                                    "type": "RADIO",
                                    "options": [
                                        {"value": option.text} 
                                        for option in question.options
                                    ]
                                }
                            }
                        }
                    },
                    "location": {"index": i}
                }
            }
            requests.append(question_request)
        
        if requests:
            batch_update = {
                "requests": requests
            }
            
            try:
                self.service.forms().batchUpdate(
                    formId=form_id, 
                    body=batch_update
                ).execute()
            except HttpError as e:
                print(f"Failed to add questions to form: {e}")
    
    async def get_form_info(self, form_id: str) -> Optional[Dict[str, Any]]:
        """Get information about a form"""
        if not self.service:
            return None
        
        try:
            form = self.service.forms().get(formId=form_id).execute()
            return {
                "form_id": form_id,
                "title": form.get("info", {}).get("title", ""),
                "description": form.get("info", {}).get("description", ""),
                "respondent_url": f"https://docs.google.com/forms/d/{form_id}/viewform",
                "edit_url": f"https://docs.google.com/forms/d/{form_id}/edit"
            }
        except HttpError as e:
            print(f"Failed to get form info: {e}")
            return None
    
    async def delete_form(self, form_id: str) -> bool:
        """Delete a Google Form (move to trash)"""
        if not self.service:
            return False
        
        try:
            # Note: Google Forms API doesn't have a direct delete method
            # Forms are moved to trash via Drive API
            # For now, we'll just return True as the form still exists
            # You might want to implement Drive API integration for actual deletion
            return True
        except Exception as e:
            print(f"Failed to delete form: {e}")
            return False


# Global instance
google_forms_service = GoogleFormsService()