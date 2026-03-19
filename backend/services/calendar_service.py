"""
Calendar and task management service
"""
import re
import json
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from pathlib import Path
from dateutil import parser
from backend.config.settings import settings
from backend.utils.logger import log


class CalendarService:
    """Service for managing calendar events and tasks"""

    def __init__(self):
        """Initialize calendar service with local database"""
        self.db_path = Path(settings.calendar_storage)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_database()
        log.info(f"Calendar service initialized with database: {self.db_path}")

    def _init_database(self):
        """Initialize SQLite database for calendar storage"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Create events table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                start_time TIMESTAMP NOT NULL,
                end_time TIMESTAMP,
                event_type TEXT DEFAULT 'event',
                status TEXT DEFAULT 'active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        conn.commit()
        conn.close()

    async def execute(self, action: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute calendar action

        Args:
            action: Action to perform
            parameters: Action parameters

        Returns:
            Result dictionary
        """
        try:
            if action == "add_event":
                return await self.add_event(parameters)
            elif action == "list_events":
                return await self.list_events(parameters)
            elif action == "delete_event":
                return await self.delete_event(parameters)
            else:
                return {
                    "success": False,
                    "message": f"Unknown action: {action}"
                }
        except Exception as e:
            log.error(f"Error executing calendar action {action}: {str(e)}")
            return {
                "success": False,
                "message": str(e)
            }

    async def add_event(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Add a new event or task

        Args:
            parameters: Event details

        Returns:
            Result dictionary
        """
        try:
            query = parameters.get('query', '')
            # Try to build a clean title:
            # Strip temporal/preposition phrases from the captured query text.
            # If nothing remains, fall back to the event_type word (e.g. "meeting").
            title = self._extract_clean_title(query, parameters.get('event_type', ''))

            # Parse time from query
            start_time = self._parse_time(parameters)

            # If no specific time, default to next hour
            if not start_time:
                start_time = datetime.now().replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)

            # Add event to database
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('''
                INSERT INTO events (title, start_time, event_type, status)
                VALUES (?, ?, ?, ?)
            ''', (title, start_time.isoformat(), 'event', 'active'))

            event_id = cursor.lastrowid
            conn.commit()
            conn.close()

            log.info(f"Added event: {title} at {start_time}")

            return {
                "success": True,
                "message": f"Added event: {title}",
                "event": {
                    "id": event_id,
                    "title": title,
                    "start_time": start_time.isoformat(),
                }
            }

        except Exception as e:
            log.error(f"Error adding event: {str(e)}")
            return {
                "success": False,
                "message": f"Failed to add event: {str(e)}"
            }

    async def list_events(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        List events/tasks

        Args:
            parameters: Query parameters

        Returns:
            Result dictionary with events
        """
        try:
            query = parameters.get('query', '').lower()

            # Determine time filter
            start_date, end_date = self._parse_date_range(query)

            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            if start_date and end_date:
                cursor.execute('''
                    SELECT id, title, description, start_time, event_type, status
                    FROM events
                    WHERE status = 'active'
                    AND start_time BETWEEN ? AND ?
                    ORDER BY start_time ASC
                ''', (start_date.isoformat(), end_date.isoformat()))
            else:
                cursor.execute('''
                    SELECT id, title, description, start_time, event_type, status
                    FROM events
                    WHERE status = 'active'
                    ORDER BY start_time ASC
                    LIMIT 20
                ''')

            rows = cursor.fetchall()
            conn.close()

            events = []
            for row in rows:
                events.append({
                    "id": row[0],
                    "title": row[1],
                    "description": row[2],
                    "start_time": row[3],
                    "event_type": row[4],
                    "status": row[5]
                })

            log.info(f"Retrieved {len(events)} events")

            return {
                "success": True,
                "message": f"Found {len(events)} events",
                "events": events,
                "count": len(events)
            }

        except Exception as e:
            log.error(f"Error listing events: {str(e)}")
            return {
                "success": False,
                "message": f"Failed to list events: {str(e)}"
            }

    async def delete_event(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Delete an event/task

        Args:
            parameters: Event identifier

        Returns:
            Result dictionary
        """
        try:
            query = parameters.get('query', '').lower()

            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # Try to find event by title
            cursor.execute('''
                UPDATE events
                SET status = 'deleted', updated_at = CURRENT_TIMESTAMP
                WHERE title LIKE ? AND status = 'active'
            ''', (f'%{query}%',))

            deleted_count = cursor.rowcount
            conn.commit()
            conn.close()

            if deleted_count > 0:
                log.info(f"Deleted {deleted_count} event(s) matching: {query}")
                return {
                    "success": True,
                    "message": f"Deleted {deleted_count} event(s)",
                    "count": deleted_count
                }
            else:
                return {
                    "success": False,
                    "message": f"No events found matching: {query}"
                }

        except Exception as e:
            log.error(f"Error deleting event: {str(e)}")
            return {
                "success": False,
                "message": f"Failed to delete event: {str(e)}"
            }

    def _parse_time(self, parameters: Dict[str, Any]) -> Optional[datetime]:
        """
        Parse time from parameters

        Args:
            parameters: Parameters containing time info

        Returns:
            Datetime object or None
        """
        now = datetime.now()
        base_date = None

        # Explicit ISO date (YYYY-MM-DD) takes highest priority
        if 'date' in parameters:
            try:
                base_date = parser.parse(parameters['date'])
            except Exception:
                pass

        # Relative date reference (if no explicit date)
        if base_date is None:
            when = parameters.get('when', '').lower()
            if when == 'today':
                base_date = now
            elif when == 'tomorrow':
                base_date = now + timedelta(days=1)
            elif when == 'next_week':
                base_date = now + timedelta(weeks=1)

        # Apply explicit time to the base date (or today if no base_date)
        if 'time' in parameters:
            try:
                parsed = parser.parse(parameters['time'])
                target = base_date if base_date else now
                return target.replace(
                    hour=parsed.hour,
                    minute=parsed.minute,
                    second=0,
                    microsecond=0
                )
            except Exception:
                pass

        # Return base date at noon if we have a day reference but no time
        if base_date:
            return base_date.replace(hour=12, minute=0, second=0, microsecond=0)

        # Try to parse from query string as last resort
        query = parameters.get('query', '')
        try:
            return parser.parse(query, fuzzy=True)
        except Exception:
            return None

    def _parse_date_range(self, query: str) -> tuple:
        """
        Parse date range from query

        Args:
            query: Query string

        Returns:
            Tuple of (start_date, end_date)
        """
        now = datetime.now()

        if 'today' in query or re.search(r"\b(?:for|on)\s+(?:the\s+)?day\b", query):
            start = now.replace(hour=0, minute=0, second=0, microsecond=0)
            end = now.replace(hour=23, minute=59, second=59, microsecond=999999)
            return start, end
        elif 'tomorrow' in query:
            tomorrow = now + timedelta(days=1)
            start = tomorrow.replace(hour=0, minute=0, second=0, microsecond=0)
            end = tomorrow.replace(hour=23, minute=59, second=59, microsecond=999999)
            return start, end
        elif 'week' in query:
            start = now.replace(hour=0, minute=0, second=0, microsecond=0)
            end = now + timedelta(days=7)
            return start, end
        elif 'month' in query:
            start = now.replace(hour=0, minute=0, second=0, microsecond=0)
            end = now + timedelta(days=30)
            return start, end

        return None, None

    def _extract_clean_title(self, query: str, event_type: str = '') -> str:
        """
        Extract a clean event title by stripping temporal/preposition phrases.

        Args:
            query: Captured query text (e.g. "tomorrow at 5 pm")
            event_type: The event type keyword captured (e.g. "meeting")

        Returns:
            Clean title string
        """
        temporal_patterns = [
            r'\btomorrow\b',
            r'\btoday\b',
            r'\bnext\s+week\b',
            r'\bthis\s+week\b',
            r'\d{4}-\d{2}-\d{2}',
            r'\bat\s+\d{1,2}(?::\d{2})?\s*(?:am|pm)?\b',
            r'\bon\s+(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b',
            r'\bthis\s+(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b',
            r'\bin\s+the\s+(?:morning|afternoon|evening)\b',
        ]
        title = query
        for pattern in temporal_patterns:
            title = re.sub(pattern, '', title, flags=re.IGNORECASE)
        title = re.sub(r'\s+', ' ', title).strip()

        # If stripping left nothing, use the event_type word (e.g. "meeting")
        if not title:
            title = event_type if event_type else query

        return title or 'Event'
