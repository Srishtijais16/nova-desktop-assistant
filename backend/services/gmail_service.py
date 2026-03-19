"""
Gmail automation service using Gmail API
"""
import base64
import re
import socket
import smtplib
import ssl
import time
from typing import Dict, Any, List, Optional
from pathlib import Path
from email.message import EmailMessage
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
        self.smtp_enabled = str(settings.smtp_enabled).lower() == 'true'
        self.smtp_host = settings.smtp_host
        self.smtp_port = settings.smtp_port
        self.smtp_username = settings.smtp_username
        self.smtp_password = settings.smtp_password
        self.smtp_from_email = settings.smtp_from_email or settings.smtp_username
        self.smtp_use_tls = str(settings.smtp_use_tls).lower() == 'true'
        self.smtp_use_ssl = str(settings.smtp_use_ssl).lower() == 'true'

        if GMAIL_AVAILABLE:
            self._authenticate()
        else:
            log.warning("Gmail service initialized but API not available")

    def get_status(self) -> Dict[str, Any]:
        """Return setup/authentication status for UI and diagnostics."""
        return {
            "available": GMAIL_AVAILABLE,
            "authenticated": self.authenticated,
            "smtp_enabled": self.smtp_enabled,
            "smtp_configured": self._smtp_configured(),
            "smtp_host": self.smtp_host,
            "smtp_port": self.smtp_port,
            "smtp_from_email": self.smtp_from_email,
            "credentials_path": str(self.credentials_path),
            "token_path": str(self.token_path),
            "credentials_file_exists": self.credentials_path.exists(),
            "token_file_exists": self.token_path.exists(),
        }

    def _smtp_configured(self) -> bool:
        """Check whether SMTP settings are fully configured for sending."""
        required = [self.smtp_host, self.smtp_username, self.smtp_password, self.smtp_from_email]
        return self.smtp_enabled and all(bool(v) for v in required)

    def _check_smtp_connectivity(self, timeout_seconds: int = 5) -> bool:
        """Quickly verify that SMTP host is reachable from this machine."""
        if not self.smtp_host:
            return False
        try:
            with socket.create_connection((self.smtp_host, int(self.smtp_port)), timeout=timeout_seconds):
                return True
        except Exception as e:
            log.warning(f"SMTP host unreachable: {str(e)}")
            return False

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

    def _check_gmail_connectivity(self, timeout_seconds: int = 5) -> bool:
        """Quickly verify that Gmail API host is reachable from this machine."""
        try:
            with socket.create_connection(("gmail.googleapis.com", 443), timeout=timeout_seconds):
                return True
        except Exception as e:
            log.warning(f"Gmail API host unreachable: {str(e)}")
            return False

    def _is_transient_network_error(self, error: Exception) -> bool:
        """Classify timeout/temporary network failures that should be retried."""
        message = str(error).lower()
        transient_markers = [
            "winerror 10060",
            "timed out",
            "timeout",
            "temporary failure",
            "connection reset",
            "failed to respond",
        ]
        return any(marker in message for marker in transient_markers)

    async def execute(self, action: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute Gmail action

        Args:
            action: Action to perform
            parameters: Action parameters

        Returns:
            Result dictionary
        """
        try:
            if action == "send_email":
                return await self.send_email(parameters)

            # Gmail API based actions (read/check) still require Gmail API auth.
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

            if action == "check_email":
                return await self.check_email()
            elif action == "check_new_email":
                return await self.check_new_email()
            elif action == "read_latest_email":
                return await self.read_latest_email()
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
            recipient = str(parameters.get('recipient', '')).strip()
            message_text = str(parameters.get('message', parameters.get('query', ''))).strip()
            subject = str(parameters.get('subject', 'Message from Jarvis')).strip() or 'Message from Jarvis'

            if not recipient:
                return {
                    "success": False,
                    "message": "No recipient specified"
                }

            if not message_text:
                return {
                    "success": False,
                    "message": "No email message body provided"
                }

            # Require an email address to avoid mis-sending from speech-to-text names.
            if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", recipient):
                return {
                    "success": False,
                    "message": "Recipient must be a valid email address, like alex@example.com"
                }

            if not self._smtp_configured():
                return {
                    "success": False,
                    "message": "SMTP is not configured. Set SMTP_ENABLED=true and provide SMTP_HOST, SMTP_PORT, SMTP_USERNAME, SMTP_PASSWORD, SMTP_FROM_EMAIL."
                }

            if not self._check_smtp_connectivity():
                return {
                    "success": False,
                    "message": f"Cannot reach SMTP server {self.smtp_host}:{self.smtp_port}. Check internet/VPN/firewall and SMTP settings."
                }

            sent_message_id = None
            last_error = None
            for attempt in range(2):
                try:
                    sent_message_id = self._send_via_smtp(recipient, subject, message_text)
                    break
                except Exception as e:
                    last_error = e
                    if attempt == 0 and self._is_transient_network_error(e):
                        log.warning("Transient SMTP send error. Retrying once...")
                        time.sleep(1.0)
                        continue
                    raise

            if sent_message_id is None and last_error is not None:
                raise last_error

            log.info(f"Sent email to {recipient}")

            return {
                "success": True,
                "message": f"Email sent to {recipient}",
                "message_id": sent_message_id,
                "recipient": recipient,
                "subject": subject
            }

        except HttpError as e:
            log.error(f"Gmail API error: {str(e)}")
            return {
                "success": False,
                "message": f"Failed to send email: {str(e)}"
            }
        except Exception as e:
            log.error(f"Unexpected error sending email: {str(e)}")
            if self._is_transient_network_error(e):
                return {
                    "success": False,
                    "message": "SMTP request timed out. Check internet/VPN/firewall and try again."
                }
            return {
                "success": False,
                "message": f"Failed to send email: {str(e)}"
            }

    def _send_via_smtp(self, recipient: str, subject: str, body: str) -> str:
        """Send email using Python smtplib and return a generated message id string."""
        msg = EmailMessage()
        msg['Subject'] = subject
        msg['From'] = self.smtp_from_email
        msg['To'] = recipient
        msg.set_content(body)

        if self.smtp_use_ssl:
            context = ssl.create_default_context()
            with smtplib.SMTP_SSL(self.smtp_host, int(self.smtp_port), context=context, timeout=20) as server:
                server.login(self.smtp_username, self.smtp_password)
                server.send_message(msg)
        else:
            with smtplib.SMTP(self.smtp_host, int(self.smtp_port), timeout=20) as server:
                if self.smtp_use_tls:
                    context = ssl.create_default_context()
                    server.starttls(context=context)
                server.login(self.smtp_username, self.smtp_password)
                server.send_message(msg)

        # SMTP does not always return provider-side message id synchronously.
        return f"smtp-{int(time.time())}"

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
