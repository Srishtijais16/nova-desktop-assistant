"""
File system handling service
"""
import os
import sys
import subprocess
from typing import Dict, Any, List
from pathlib import Path
from backend.config.settings import settings, search_paths_list
from backend.utils.logger import log


class FileService:
    """Service for file system operations"""

    def __init__(self):
        """Initialize file service"""
        self.search_paths = [Path(p).expanduser() for p in search_paths_list]
        log.info(f"File service initialized with {len(self.search_paths)} search paths")

    async def execute(self, action: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute file system action

        Args:
            action: Action to perform
            parameters: Action parameters

        Returns:
            Result dictionary
        """
        try:
            if action == "find_file":
                return await self.find_file(parameters.get('query', ''))
            elif action == "open_file":
                return await self.open_file(parameters.get('query', ''))
            else:
                return {
                    "success": False,
                    "message": f"Unknown action: {action}"
                }
        except Exception as e:
            log.error(f"Error executing file action {action}: {str(e)}")
            return {
                "success": False,
                "message": str(e)
            }

    async def find_file(self, query: str, max_results: int = 20) -> Dict[str, Any]:
        """
        Search for files matching query

        Args:
            query: Search query (filename or pattern)
            max_results: Maximum number of results

        Returns:
            Result dictionary with found files
        """
        try:
            files = []

            # Search in each configured path
            for search_path in self.search_paths:
                if not search_path.exists():
                    continue

                # Use glob pattern matching
                try:
                    # Search for files containing the query string
                    for file_path in search_path.rglob(f"*{query}*"):
                        if file_path.is_file():
                            files.append({
                                'name': file_path.name,
                                'path': str(file_path),
                                'size': file_path.stat().st_size,
                                'modified': file_path.stat().st_mtime
                            })

                            if len(files) >= max_results:
                                break

                except PermissionError:
                    log.debug(f"Permission denied accessing: {search_path}")
                    continue

                if len(files) >= max_results:
                    break

            # Sort by modification time (most recent first)
            files.sort(key=lambda x: x['modified'], reverse=True)

            log.info(f"Found {len(files)} files matching: {query}")

            return {
                "success": True,
                "message": f"Found {len(files)} files matching '{query}'",
                "files": files[:max_results],
                "count": len(files)
            }

        except Exception as e:
            log.error(f"Error finding files: {str(e)}")
            return {
                "success": False,
                "message": f"Failed to find files: {str(e)}"
            }

    async def open_file(self, query: str) -> Dict[str, Any]:
        """
        Open a file with the default application

        Args:
            query: Filename or path

        Returns:
            Result dictionary
        """
        try:
            # First, try to find the file
            find_result = await self.find_file(query, max_results=1)

            if not find_result['success'] or find_result['count'] == 0:
                return {
                    "success": False,
                    "message": f"File not found: {query}"
                }

            file_path = find_result['files'][0]['path']

            # Open with default application
            self._open_with_default_app(file_path)

            log.info(f"Opened file: {file_path}")

            return {
                "success": True,
                "message": f"Opened file: {Path(file_path).name}",
                "file": find_result['files'][0]
            }

        except Exception as e:
            log.error(f"Error opening file: {str(e)}")
            return {
                "success": False,
                "message": f"Failed to open file: {str(e)}"
            }

    def _open_with_default_app(self, file_path: str):
        """
        Open file with default application

        Args:
            file_path: Path to file
        """
        try:
            if os.name == 'nt':  # Windows
                os.startfile(file_path)
            elif os.name == 'posix':  # Linux/Mac
                if sys.platform == 'darwin':  # macOS
                    subprocess.Popen(['open', file_path])
                else:  # Linux
                    subprocess.Popen(['xdg-open', file_path],
                                   stdout=subprocess.DEVNULL,
                                   stderr=subprocess.DEVNULL)
        except Exception as e:
            log.error(f"Error opening file with default app: {str(e)}")
            raise

    def add_search_path(self, path: str):
        """
        Add a new search path

        Args:
            path: Directory path to add
        """
        new_path = Path(path).expanduser()
        if new_path.exists() and new_path not in self.search_paths:
            self.search_paths.append(new_path)
            log.info(f"Added search path: {new_path}")

    def remove_search_path(self, path: str):
        """
        Remove a search path

        Args:
            path: Directory path to remove
        """
        remove_path = Path(path).expanduser()
        if remove_path in self.search_paths:
            self.search_paths.remove(remove_path)
            log.info(f"Removed search path: {remove_path}")
