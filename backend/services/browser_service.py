"""
Browser automation service for opening websites and searching
"""
import platform
import shutil
import webbrowser
import subprocess
from typing import Dict, Any, List, Optional
from urllib.parse import quote_plus
from backend.config.settings import settings
from backend.utils.logger import log


class BrowserService:
    """Service for browser automation tasks"""

    def __init__(self):
        """Initialize browser service"""
        self.default_browser = settings.default_browser
        self._platform = platform.system()  # "Linux", "Windows", "Darwin"
        self.search_engine = "https://www.google.com/search?q="

        # Common website shortcuts
        self.website_shortcuts = {
            "youtube": "https://www.youtube.com",
            "github": "https://www.github.com",
            "gmail": "https://mail.google.com",
            "google": "https://www.google.com",
            "twitter": "https://www.twitter.com",
            "x": "https://www.x.com",
            "linkedin": "https://www.linkedin.com",
            "reddit": "https://www.reddit.com",
            "stackoverflow": "https://stackoverflow.com",
            "stack overflow": "https://stackoverflow.com",
            "amazon": "https://www.amazon.com",
            "netflix": "https://www.netflix.com",
            "facebook": "https://www.facebook.com",
        }

        log.info(f"Browser service initialized (browser={self.default_browser}, platform={self._platform})")

    async def execute(self, action: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute browser action

        Args:
            action: Action to perform
            parameters: Action parameters

        Returns:
            Result dictionary
        """
        try:
            if action == "open_website":
                return await self.open_website(parameters.get('query', ''))
            elif action == "search_web":
                return await self.search_web(parameters.get('query', ''))
            else:
                return {
                    "success": False,
                    "message": f"Unknown action: {action}"
                }
        except Exception as e:
            log.error(f"Error executing browser action {action}: {str(e)}")
            return {
                "success": False,
                "message": str(e)
            }

    async def open_website(self, query: str) -> Dict[str, Any]:
        """
        Open a website in the browser

        Args:
            query: Website name or URL

        Returns:
            Result dictionary
        """
        try:
            url = self._parse_url(query)
            self._open_in_browser(url)

            log.info(f"Opened website: {url}")
            return {
                "success": True,
                "message": f"Opened {url}",
                "url": url
            }
        except Exception as e:
            log.error(f"Error opening website: {str(e)}")
            return {
                "success": False,
                "message": f"Failed to open website: {str(e)}"
            }

    async def search_web(self, query: str) -> Dict[str, Any]:
        """
        Perform a web search

        Args:
            query: Search query

        Returns:
            Result dictionary
        """
        try:
            search_url = self.search_engine + quote_plus(query)
            self._open_in_browser(search_url)

            log.info(f"Performed web search: {query}")
            return {
                "success": True,
                "message": f"Searching for: {query}",
                "query": query,
                "url": search_url
            }
        except Exception as e:
            log.error(f"Error performing web search: {str(e)}")
            return {
                "success": False,
                "message": f"Failed to search: {str(e)}"
            }

    def _parse_url(self, query: str) -> str:
        """
        Parse query into a valid URL

        Args:
            query: User's website query

        Returns:
            Valid URL
        """
        query_lower = query.lower().strip()

        # Check if it's a shortcut
        if query_lower in self.website_shortcuts:
            return self.website_shortcuts[query_lower]

        # Check if it already has a protocol
        if query.startswith(('http://', 'https://')):
            return query

        # Check if it looks like a domain
        if '.' in query and ' ' not in query:
            return f"https://{query}"

        # Check for common patterns
        words = query_lower.split()
        if len(words) == 1 and words[0] in self.website_shortcuts:
            return self.website_shortcuts[words[0]]

        # Try to construct a URL
        # Remove common words
        clean_query = query_lower.replace('open ', '').replace('go to ', '').replace('browse ', '').strip()

        if clean_query in self.website_shortcuts:
            return self.website_shortcuts[clean_query]

        # Try as a domain — only add .com if single word with no TLD
        clean_query = clean_query.replace(' ', '')
        if '.' not in clean_query:
            clean_query += '.com'

        return f"https://{clean_query}"

    def _find_browser_binary(self, browser: str) -> Optional[str]:
        """Find a browser binary path cross-platform."""
        if browser == "firefox":
            candidates = ["firefox", "firefox.exe"]
        elif browser == "chrome":
            if self._platform == "Windows":
                candidates = ["chrome.exe", "chrome"]
            elif self._platform == "Darwin":
                candidates = [
                    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                    "chromium",
                ]
            else:
                candidates = [
                    "google-chrome", "google-chrome-stable",
                    "chromium-browser", "chromium",
                ]
        else:
            return None

        for name in candidates:
            found = shutil.which(name)
            if found:
                return found
        return None

    def _open_in_browser(self, url: str):
        """
        Open URL in the specified browser (cross-platform).

        Strategy: try the user-preferred browser binary first, fall back to
        Python's webbrowser module which is already cross-platform.
        """
        # If "default", skip binary lookup and use webbrowser directly
        if self.default_browser in ("default", ""):
            webbrowser.open(url)
            return

        binary = self._find_browser_binary(self.default_browser)
        if binary:
            try:
                subprocess.Popen(
                    [binary, url],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                return
            except Exception as e:
                log.warning(f"Failed to open {self.default_browser} via {binary}: {e}")

        # Fallback: system default browser (always works)
        log.info("Falling back to system default browser")
        webbrowser.open(url)

    def set_browser(self, browser: str):
        """
        Change the default browser

        Args:
            browser: Browser name (firefox, chrome, etc.)
        """
        self.default_browser = browser.lower()
        log.info(f"Default browser changed to: {self.default_browser}")

    def add_website_shortcut(self, name: str, url: str):
        """
        Add a custom website shortcut

        Args:
            name: Shortcut name
            url: Website URL
        """
        self.website_shortcuts[name.lower()] = url
        log.info(f"Added website shortcut: {name} -> {url}")
