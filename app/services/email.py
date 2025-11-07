import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Optional
from app.core.config import settings
import asyncio
from concurrent.futures import ThreadPoolExecutor


class EmailService:
    def __init__(self):
        self.smtp_server = settings.smtp_server
        self.smtp_port = settings.smtp_port
        self.smtp_username = settings.smtp_username
        self.smtp_password = settings.smtp_password
        self.executor = ThreadPoolExecutor(max_workers=3)
    
    def _send_email_sync(self, to_emails: List[str], subject: str, body: str, is_html: bool = False) -> bool:
        """Synchronous email sending method"""
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['From'] = self.smtp_username
            msg['To'] = ', '.join(to_emails)
            msg['Subject'] = subject
            
            # Add body
            if is_html:
                msg.attach(MIMEText(body, 'html'))
            else:
                msg.attach(MIMEText(body, 'plain'))
            
            # Connect and send
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_username, self.smtp_password)
                server.send_message(msg)
            
            return True
        except Exception as e:
            print(f"Failed to send email: {e}")
            return False
    
    async def send_email(self, to_emails: List[str], subject: str, body: str, is_html: bool = False) -> bool:
        """Asynchronous email sending"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            self.executor, 
            self._send_email_sync, 
            to_emails, 
            subject, 
            body, 
            is_html
        )
    
    async def send_quiz_approval_email(
        self, 
        to_emails: List[str], 
        quiz_title: str, 
        form_url: str,
        custom_subject: Optional[str] = None,
        custom_message: Optional[str] = None
    ) -> List[str]:
        """Send quiz approval email with form link"""
        
        subject = custom_subject or f"Quiz Available: {quiz_title}"
        
        if custom_message:
            body = custom_message
        else:
            body = f"""
Hello,

A new quiz "{quiz_title}" has been approved and is now available for you to take.

Click the link below to access the quiz:
{form_url}

This quiz was created using our Google Forms-based Quiz System.

Best regards,
Quiz System Team
"""
        
        # For HTML version
        html_body = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Quiz Available</title>
</head>
<body>
    <h2>Quiz Available: {quiz_title}</h2>
    
    <p>Hello,</p>
    
    <p>A new quiz "<strong>{quiz_title}</strong>" has been approved and is now available for you to take.</p>
    
    <p>
        <a href="{form_url}" style="background-color: #4CAF50; color: white; padding: 14px 20px; text-decoration: none; display: inline-block; border-radius: 4px;">
            Take Quiz
        </a>
    </p>
    
    <p>Or copy and paste this link into your browser:<br>
    <a href="{form_url}">{form_url}</a></p>
    
    <p>This quiz was created using our Google Forms-based Quiz System.</p>
    
    <p>Best regards,<br>
    Quiz System Team</p>
</body>
</html>
"""
        
        successful_emails = []
        failed_emails = []
        
        # Send to each email individually for better error handling
        for email in to_emails:
            try:
                success = await self.send_email([email], subject, html_body, is_html=True)
                if success:
                    successful_emails.append(email)
                else:
                    failed_emails.append(email)
            except Exception as e:
                print(f"Failed to send email to {email}: {e}")
                failed_emails.append(email)
        
        if failed_emails:
            print(f"Failed to send emails to: {failed_emails}")
        
        return successful_emails
    
    async def send_quiz_creation_notification(self, creator_email: str, quiz_title: str, quiz_id: str) -> bool:
        """Send notification to quiz creator about successful creation"""
        subject = f"Quiz Created Successfully: {quiz_title}"
        
        body = f"""
Hello,

Your quiz "{quiz_title}" has been created successfully and is currently in draft status.

Quiz ID: {quiz_id}

To approve and distribute this quiz, please use the quiz management interface or API.

Best regards,
Quiz System Team
"""
        
        return await self.send_email([creator_email], subject, body)


# Global instance
email_service = EmailService()