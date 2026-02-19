"""
Gmail automation service using Gmail API
"""
import os
import base64
from typing import Dict, Any, List, Optional
from pathlib import Path
from email.mime.text import MIMEText
from backend.config.settings import settings
from backend.utils.logger import log

try:
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    GMAIL_AVAILABLE = True
except ImportError:
    GMAIL_AVAILABLE = False
    log.warning("Gmail API libraries not available. Install google-api-python-client.")


class GmailService:
    """Service for Gmail automation"""

    SCOPES = ['https://www.googleapis.com/auth/gmail.readonly',
              'https://www.googleapis.com/auth/gmail.send']

    def __init__(self):
        """Initialize Gmail service"""
        self.credentials_path = Path(settings.gmail_credentials_path)
        self.token_path = Path(settings.gmail_token_path)
        self.service = None
        self.authenticated = False

        if GMAIL_AVAILABLE:
            self._authenticate()
        else:
            log.warning("Gmail service initialized but API not available")

    def _authenticate(self):
        """Authenticate with Gmail API"""
        try:
            creds = None

            # Load existing credentials
            if self.token_path.exists():
                creds = Credentials.from_authorized_user_file(str(self.token_path), self.SCOPES)

            # If no valid credentials, authenticate
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                elif self.credentials_path.exists():
                    flow = InstalledAppFlow.from_client_secrets_file(
                        str(self.credentials_path), self.SCOPES
                    )
                    creds = flow.run_local_server(port=0)

                    # Save credentials for future use
                    self.token_path.parent.mkdir(parents=True, exist_ok=True)
                    with open(self.token_path, 'w') as token:
                        token.write(creds.to_json())
                else:
                    log.warning(f"Gmail credentials not found at: {self.credentials_path}")
                    return

            self.service = build('gmail', 'v1', credentials=creds)
            self.authenticated = True
            log.info("Gmail service authenticated successfully")

        except Exception as e:
            log.error(f"Error authenticating with Gmail: {str(e)}")
            self.authenticated = False

    async def execute(self, action: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute Gmail action

        Args:
            action: Action to perform
            parameters: Action parameters

        Returns:
            Result dictionary
        """
        if not GMAIL_AVAILABLE:
            return {
                "success": False,
                "message": "Gmail API not available. Please install google-api-python-client."
            }

        if not self.authenticated:
            return {
                "success": False,
                "message": "Not authenticated with Gmail. Please set up credentials."
            }

        try:
            if action == "check_email":
                return await self.check_email()
            elif action == "check_new_email":
                return await self.check_new_email()
            elif action == "read_latest_email":
                return await self.read_latest_email()
            elif action == "send_email":
                return await self.send_email(parameters)
            else:
                return {
                    "success": False,
                    "message": f"Unknown action: {action}"
                }
        except Exception as e:
            log.error(f"Error executing Gmail action {action}: {str(e)}")
            return {
                "success": False,
                "message": str(e)
            }

    async def check_email(self, max_results: int = 5) -> Dict[str, Any]:
        """
        Check inbox for recent emails

        Args:
            max_results: Maximum number of emails to retrieve

        Returns:
            Result dictionary with emails
        """
        try:
            results = self.service.users().messages().list(
                userId='me',
                maxResults=max_results,
                labelIds=['INBOX']
            ).execute()

            messages = results.get('messages', [])

            emails = []
            for message in messages:
                email_data = self._get_email_details(message['id'])
                if email_data:
                    emails.append(email_data)

            log.info(f"Retrieved {len(emails)} emails from inbox")

            return {
                "success": True,
                "message": f"Found {len(emails)} emails in inbox",
                "emails": emails,
                "count": len(emails)
            }

        except HttpError as e:
            log.error(f"Gmail API error: {str(e)}")
            return {
                "success": False,
                "message": f"Failed to check email: {str(e)}"
            }

    async def check_new_email(self) -> Dict[str, Any]:
        """
        Check for unread emails

        Returns:
            Result dictionary with unread emails
        """
        try:
            results = self.service.users().messages().list(
                userId='me',
                labelIds=['INBOX', 'UNREAD'],
                maxResults=10
            ).execute()

            messages = results.get('messages', [])

            emails = []
            for message in messages:
                email_data = self._get_email_details(message['id'])
                if email_data:
                    emails.append(email_data)

            log.info(f"Found {len(emails)} unread emails")

            return {
                "success": True,
                "message": f"You have {len(emails)} unread emails",
                "emails": emails,
                "count": len(emails)
            }

        except HttpError as e:
            log.error(f"Gmail API error: {str(e)}")
            return {
                "success": False,
                "message": f"Failed to check new emails: {str(e)}"
            }

    async def read_latest_email(self) -> Dict[str, Any]:
        """
        Read the latest email

        Returns:
            Result dictionary with email details
        """
        try:
            results = self.service.users().messages().list(
                userId='me',
                maxResults=1,
                labelIds=['INBOX']
            ).execute()

            messages = results.get('messages', [])

            if not messages:
                return {
                    "success": True,
                    "message": "No emails in inbox",
                    "email": None
                }

            email_data = self._get_email_details(messages[0]['id'])

            log.info(f"Retrieved latest email: {email_data.get('subject', 'No subject')}")

            return {
                "success": True,
                "message": "Here's your latest email",
                "email": email_data
            }

        except HttpError as e:
            log.error(f"Gmail API error: {str(e)}")
            return {
                "success": False,
                "message": f"Failed to read latest email: {str(e)}"
            }

    async def send_email(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Send an email

        Args:
            parameters: Email parameters (recipient, message, subject)

        Returns:
            Result dictionary
        """
        try:
            recipient = parameters.get('recipient', '')
            message_text = parameters.get('message', parameters.get('query', ''))
            subject = parameters.get('subject', 'Message from Jarvis')

            if not recipient:
                return {
                    "success": False,
                    "message": "No recipient specified"
                }

            # Create message
            message = MIMEText(message_text)
            message['to'] = recipient
            message['subject'] = subject

            # Encode message
            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode()

            # Send message
            sent_message = self.service.users().messages().send(
                userId='me',
                body={'raw': raw_message}
            ).execute()

            log.info(f"Sent email to {recipient}")

            return {
                "success": True,
                "message": f"Email sent to {recipient}",
                "message_id": sent_message['id']
            }

        except HttpError as e:
            log.error(f"Gmail API error: {str(e)}")
            return {
                "success": False,
                "message": f"Failed to send email: {str(e)}"
            }

    def _get_email_details(self, message_id: str) -> Optional[Dict[str, Any]]:
        """
        Get details of a specific email

        Args:
            message_id: Email message ID

        Returns:
            Email details dictionary
        """
        try:
            message = self.service.users().messages().get(
                userId='me',
                id=message_id,
                format='full'
            ).execute()

            headers = message['payload']['headers']
            subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
            sender = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown')
            date = next((h['value'] for h in headers if h['name'] == 'Date'), '')

            # Get email body
            body = self._get_email_body(message['payload'])

            return {
                'id': message_id,
                'subject': subject,
                'from': sender,
                'date': date,
                'snippet': message.get('snippet', ''),
                'body': body[:500] if body else ''  # First 500 chars
            }

        except Exception as e:
            log.error(f"Error getting email details: {str(e)}")
            return None

    def _get_email_body(self, payload: Dict) -> str:
        """
        Extract email body from payload

        Args:
            payload: Email payload

        Returns:
            Email body text
        """
        if 'parts' in payload:
            for part in payload['parts']:
                if part['mimeType'] == 'text/plain':
                    data = part['body'].get('data', '')
                    if data:
                        return base64.urlsafe_b64decode(data).decode('utf-8', errors='ignore')
        elif 'body' in payload:
            data = payload['body'].get('data', '')
            if data:
                return base64.urlsafe_b64decode(data).decode('utf-8', errors='ignore')

        return ''
