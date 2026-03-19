"""
Intent router for classifying user commands and routing to appropriate services
"""
import re
from enum import Enum
from typing import Dict, Any, Optional
from dataclasses import dataclass
from backend.utils.logger import log


class IntentType(Enum):
    """Types of intents the assistant can handle"""
    BROWSER = "browser"
    CALENDAR = "calendar"
    VSCODE = "vscode"
    GMAIL = "gmail"
    FILE_SYSTEM = "file_system"
    SYSTEM = "system"
    GENERAL = "general"
    UNKNOWN = "unknown"


@dataclass
class Intent:
    """Represents a classified user intent"""
    intent_type: IntentType
    action: str
    parameters: Dict[str, Any]
    confidence: float
    raw_query: str


class IntentRouter:
    """Routes user queries to appropriate services based on detected intent"""

    def __init__(self):
        self.patterns = self._initialize_patterns()

    def _initialize_patterns(self) -> Dict[IntentType, list]:
        """Initialize regex patterns for intent detection"""
        return {
            IntentType.BROWSER: [
                (r"open\s+([\w\s]+?)\s+(?:in\s+)?(?:browser|web)", "open_website", 0.9),
                (r"search\s+(?:for\s+)?(.+?)(?:\s+on\s+google|\s+on\s+web)?$", "search_web", 0.9),
                (r"go\s+to\s+([\w\s]+)", "open_website", 0.85),
                (r"browse\s+(.+)", "open_website", 0.85),
            ],
            IntentType.CALENDAR: [
                (r"add\s+(?:a\s+)?(task|event|meeting|appointment)\s+(.+)", "add_event", 0.9),
                (r"(?:add|schedule|create)\s+(?:a\s+|an\s+)?(?:new\s+)?(.+?)\s+(?:on|at)\s+(.+)", "add_event", 0.8),
                (r"(?:what|show)\s+(?:tasks|events|meetings|appointments)(?:\s+(.+))?", "list_events", 0.9),
                (r"(?:list|show|check|what(?:'|\s+)?s)\s+(?:my\s+)?(?:tasks|events|meetings|appointments)(?:\s+(?:for|on)\s+(.+))?", "list_events", 0.95),
                (r"(?:list|show|check)\s+(?:my\s+)?(?:schedule|calendar)(?:\s+(?:for|on)\s+(.+))?", "list_events", 0.92),
                (r"delete\s+(?:task|event|meeting|appointment)\s+(.+)", "delete_event", 0.9),
                (r"(?:remove|cancel)\s+(.+?)\s+(?:task|event|meeting|appointment)", "delete_event", 0.85),
                (r"what'?s\s+(?:on\s+)?(?:my\s+)?(?:schedule|calendar)", "list_events", 0.85),
            ],
            IntentType.VSCODE: [
                (r"open\s+(?:vs\s*code|vscode)", "open_vscode", 0.95),
                (r"(?:show|list)\s+(?:my\s+)?projects", "list_projects", 0.9),
                (r"create\s+(?:a\s+|an\s+)?(?:new\s+)?project\s+(?:called\s+|named\s+)?(.+)", "create_project", 0.92),
                (r"(?:make|new)\s+(?:a\s+)?(?:new\s+)?project\s+(?:called\s+|named\s+)?(.+)", "create_project", 0.9),
                (r"open\s+(.+?)\s+(?:project|in\s+vscode|in\s+vs\s*code)", "open_project", 0.9),
                (r"start\s+coding", "open_vscode", 0.8),
            ],
            IntentType.GMAIL: [
                (r"(?:check|read|show)\s+(?:my\s+)?(?:email|emails|inbox)", "check_email", 0.9),
                (r"send\s+(?:an\s+)?email\s+to\s+(.+)", "send_email", 0.95),
                (r"(?:email|mail)\s+(.+?)\s+(?:saying|about|that|message|subject)\s+(.+)", "send_email", 0.93),
                (r"(?:any\s+)?new\s+(?:email|emails|messages)", "check_new_email", 0.9),
                (r"read\s+(?:latest|last)\s+email", "read_latest_email", 0.9),
            ],
            IntentType.FILE_SYSTEM: [
                (r"find\s+(?:my\s+)?(.+?)\s+(?:file|files)", "find_file", 0.9),
                (r"search\s+for\s+(.+?)\s+(?:file|files)", "find_file", 0.9),
                (r"open\s+(.+?)\s+(?:file|document)", "open_file", 0.85),
                (r"locate\s+(.+)", "find_file", 0.8),
            ],
            IntentType.SYSTEM: [
                (r"what'?s\s+the\s+(?:time|date)", "get_time", 0.95),
                (r"(?:check|show)\s+battery", "get_battery", 0.95),
                (r"(?:check|show)\s+(?:cpu|memory|ram)\s+usage", "get_system_stats", 0.9),
                (r"take\s+(?:a\s+)?screenshot", "take_screenshot", 0.95),
                (r"set\s+volume\s+to\s+(\d+)", "set_volume", 0.9),
                (r"(?:increase|decrease)\s+volume", "adjust_volume", 0.9),
            ],
        }

    def classify_intent(self, query: str) -> Intent:
        """
        Classify user query into an intent

        Args:
            query: User's natural language query

        Returns:
            Intent object with classification results
        """
        query_lower = query.lower().strip()
        log.debug(f"Classifying query: {query}")

        best_match = None
        best_confidence = 0.0

        # Try to match against all patterns
        for intent_type, patterns in self.patterns.items():
            for pattern, action, base_confidence in patterns:
                match = re.search(pattern, query_lower, re.IGNORECASE)
                if match:
                    # Extract parameters from regex groups
                    parameters = {}
                    non_none_groups = [g for g in match.groups() if g is not None]
                    if len(non_none_groups) == 2:
                        # Two-group patterns: first is sub-type (e.g. event_type), second is content
                        parameters['event_type'] = non_none_groups[0].strip()
                        parameters['query'] = non_none_groups[1].strip()
                    elif len(non_none_groups) == 1:
                        parameters['query'] = non_none_groups[0].strip()
                    else:
                        parameters['query'] = query

                    # Calculate confidence based on match quality
                    confidence = base_confidence
                    if match.start() == 0:  # Match at beginning
                        confidence *= 1.1
                    if match.end() == len(query_lower):  # Match at end
                        confidence *= 1.05

                    confidence = min(confidence, 1.0)  # Cap at 1.0

                    if confidence > best_confidence:
                        best_confidence = confidence
                        best_match = Intent(
                            intent_type=intent_type,
                            action=action,
                            parameters=parameters,
                            confidence=confidence,
                            raw_query=query
                        )

        # If no match found, classify as GENERAL
        if not best_match:
            best_match = Intent(
                intent_type=IntentType.GENERAL,
                action="chat",
                parameters={'query': query},
                confidence=0.5,
                raw_query=query
            )

        log.info(f"Intent: {best_match.intent_type.value}, Action: {best_match.action}, Confidence: {best_match.confidence:.2f}")
        return best_match

    def extract_parameters(self, intent: Intent, query: str) -> Dict[str, Any]:
        """
        Extract additional parameters based on intent type

        Args:
            intent: Classified intent
            query: Original query

        Returns:
            Dictionary of extracted parameters
        """
        params = intent.parameters.copy()

        # Add intent-specific parameter extraction logic
        if intent.intent_type == IntentType.CALENDAR:
            params.update(self._extract_calendar_params(query))
        elif intent.intent_type == IntentType.GMAIL:
            params.update(self._extract_email_params(query))
        elif intent.intent_type == IntentType.SYSTEM:
            params.update(self._extract_system_params(query))

        return params

    def _extract_calendar_params(self, query: str) -> Dict[str, Any]:
        """Extract calendar-specific parameters"""
        params = {}

        # Extract time references
        time_patterns = [
            (r"tomorrow", "tomorrow"),
            (r"today", "today"),
            (r"next\s+week", "next_week"),
            (r"at\s+(\d{1,2}(?::\d{2})?\s*(?:am|pm)?)", "time"),
        ]

        for pattern, param_name in time_patterns:
            match = re.search(pattern, query.lower())
            if match:
                if param_name == "time":
                    params['time'] = match.group(1)
                else:
                    params['when'] = param_name

        # Extract specific ISO date (YYYY-MM-DD)
        date_match = re.search(r'(\d{4}-\d{2}-\d{2})', query)
        if date_match:
            params['date'] = date_match.group(1)

        # Common spoken phrase: "for the day" means today.
        if re.search(r"\b(?:for|on)\s+(?:the\s+)?day\b", query.lower()):
            params['when'] = 'today'

        return params

    def _extract_email_params(self, query: str) -> Dict[str, Any]:
        """Extract email-specific parameters"""
        params = {}

        # Extract recipient; supports plain names and full emails.
        recipient_match = re.search(
            r"(?:send\s+(?:an\s+)?email\s+to|email\s+|mail\s+)(.+?)(?:\s+subject\s+|\s+saying\s+|\s+about\s+|\s+that\s+|\s+message\s+|$)",
            query,
            re.IGNORECASE,
        )
        if recipient_match:
            params['recipient'] = recipient_match.group(1).strip()

        # Extract subject if provided.
        subject_match = re.search(r"subject\s+(.+?)(?:\s+saying\s+|\s+about\s+|\s+that\s+|\s+message\s+|$)", query, re.IGNORECASE)
        if subject_match:
            params['subject'] = subject_match.group(1).strip()

        # Extract message content.
        message_match = re.search(r"(?:saying|about|that|message)\s+(.+)$", query, re.IGNORECASE)
        if message_match:
            params['message'] = message_match.group(1).strip()

        return params

    def _extract_system_params(self, query: str) -> Dict[str, Any]:
        """Extract system-specific parameters"""
        params = {}

        # Extract volume level
        volume_match = re.search(r"(?:to|at)\s+(\d+)", query)
        if volume_match:
            params['level'] = int(volume_match.group(1))

        # Extract direction for volume adjustment
        if "increase" in query.lower() or "up" in query.lower():
            params['direction'] = "up"
        elif "decrease" in query.lower() or "down" in query.lower():
            params['direction'] = "down"

        return params
