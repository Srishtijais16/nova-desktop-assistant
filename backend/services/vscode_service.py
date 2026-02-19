"""
VS Code automation service (cross-platform)
"""
import os
import re
import platform
import subprocess
from typing import Dict, Any, List
from pathlib import Path
from backend.config.settings import settings
from backend.utils.logger import log


class VSCodeService:
    """Service for VS Code automation"""

    def __init__(self):
        """Initialize VS Code service"""
        self._platform = platform.system()  # "Linux", "Windows", "Darwin"
        self.vscode_path = settings.vscode_path
        configured = Path(settings.projects_dir)
        # Fall back to ~/projects if the configured parent path doesn't exist
        # (e.g. the .env still has the template placeholder /home/user/projects)
        if not configured.parent.exists():
            self.projects_dir = Path.home() / "projects"
            log.warning(f"Configured projects_dir parent doesn't exist, using {self.projects_dir}")
        else:
            self.projects_dir = configured
        log.info(f"VS Code service initialized (platform={self._platform}, projects_dir={self.projects_dir})")

    async def execute(self, action: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute VS Code action

        Args:
            action: Action to perform
            parameters: Action parameters

        Returns:
            Result dictionary
        """
        try:
            if action == "open_vscode":
                return await self.open_vscode()
            elif action == "list_projects":
                return await self.list_projects()
            elif action == "create_project":
                return await self.create_project(parameters.get('query', ''))
            elif action == "open_project":
                return await self.open_project(parameters.get('query', ''))
            else:
                return {
                    "success": False,
                    "message": f"Unknown action: {action}"
                }
        except Exception as e:
            log.error(f"Error executing VS Code action {action}: {str(e)}")
            return {
                "success": False,
                "message": str(e)
            }

    async def open_vscode(self, path: str = None) -> Dict[str, Any]:
        """
        Open VS Code

        Args:
            path: Optional path to open

        Returns:
            Result dictionary
        """
        try:
            cmd = [self.vscode_path]
            if path:
                cmd.append(path)

            subprocess.Popen(
                cmd,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )

            log.info(f"Opened VS Code{' with path: ' + path if path else ''}")

            return {
                "success": True,
                "message": f"Opened VS Code{' with ' + path if path else ''}",
                "path": path
            }

        except FileNotFoundError:
            log.error(f"VS Code not found at: {self.vscode_path}")
            return {
                "success": False,
                "message": f"VS Code not found. Please check the path: {self.vscode_path}"
            }
        except Exception as e:
            log.error(f"Error opening VS Code: {str(e)}")
            return {
                "success": False,
                "message": f"Failed to open VS Code: {str(e)}"
            }

    async def list_projects(self) -> Dict[str, Any]:
        """
        List available projects

        Returns:
            Result dictionary with projects
        """
        try:
            projects = self._scan_projects()

            log.info(f"Found {len(projects)} projects")

            return {
                "success": True,
                "message": f"Found {len(projects)} projects",
                "projects": projects,
                "count": len(projects)
            }

        except Exception as e:
            log.error(f"Error listing projects: {str(e)}")
            return {
                "success": False,
                "message": f"Failed to list projects: {str(e)}"
            }

    async def open_project(self, query: str) -> Dict[str, Any]:
        """
        Open a specific project in VS Code

        Args:
            query: Project name or path

        Returns:
            Result dictionary
        """
        try:
            # Find matching project
            projects = self._scan_projects()

            query_lower = query.lower()
            matching_project = None

            for project in projects:
                if query_lower in project['name'].lower():
                    matching_project = project
                    break

            if not matching_project and query_lower.strip():
                # Try direct path
                query_path = Path(query).expanduser()
                if query_path.exists():
                    matching_project = {
                        'name': query_path.name,
                        'path': str(query_path)
                    }

            if matching_project:
                result = await self.open_vscode(matching_project['path'])
                result['project'] = matching_project
                return result
            else:
                return {
                    "success": False,
                    "message": f"No project found matching: {query}"
                }

        except Exception as e:
            log.error(f"Error opening project: {str(e)}")
            return {
                "success": False,
                "message": f"Failed to open project: {str(e)}"
            }

    async def create_project(self, name: str) -> Dict[str, Any]:
        """
        Create a new project directory and open it in VS Code

        Args:
            name: Project name

        Returns:
            Result dictionary
        """
        try:
            if not name or not name.strip():
                return {
                    "success": False,
                    "message": "Please provide a project name"
                }

            # Sanitize: replace spaces/special chars with hyphens
            safe_name = re.sub(r'[^\w\-]', '-', name.strip())
            safe_name = re.sub(r'-+', '-', safe_name).strip('-')

            if not safe_name:
                return {
                    "success": False,
                    "message": f"Invalid project name: {name}"
                }

            # Ensure projects directory exists
            self.projects_dir.mkdir(parents=True, exist_ok=True)
            project_path = self.projects_dir / safe_name

            if project_path.exists():
                return {
                    "success": False,
                    "message": f"Project '{safe_name}' already exists at {project_path}"
                }

            # Create the project directory
            project_path.mkdir(parents=True)

            # Create .gitignore so _is_project_dir detects it immediately
            (project_path / '.gitignore').write_text(
                "# Created by Jarvis\n__pycache__/\n*.pyc\nnode_modules/\n.env\n"
            )

            # Create a minimal README
            (project_path / 'README.md').write_text(
                f"# {safe_name}\n\nProject created by Jarvis.\n"
            )

            log.info(f"Created project: {safe_name} at {project_path}")

            # Open the new project in VS Code
            await self.open_vscode(str(project_path))

            return {
                "success": True,
                "message": f"Created project '{safe_name}' at {project_path}",
                "project": {
                    "name": safe_name,
                    "path": str(project_path),
                    "type": "New Project"
                }
            }

        except Exception as e:
            log.error(f"Error creating project: {str(e)}")
            return {
                "success": False,
                "message": f"Failed to create project: {str(e)}"
            }

    def _scan_projects(self) -> List[Dict[str, Any]]:
        """
        Scan for projects in common locations

        Returns:
            List of project dictionaries
        """
        projects = []
        search_paths = []

        # Add configured projects directory
        if self.projects_dir.exists():
            search_paths.append(self.projects_dir)

        # Add home directory subdirectories (cross-platform)
        home = Path.home()
        common_dirs = [
            home / 'projects',
            home / 'workspace',
            home / 'dev',
            home / 'code',
            home / 'Documents' / 'projects',
            home / 'git',
        ]

        # Windows-specific locations
        if self._platform == "Windows":
            common_dirs.extend([
                home / 'source' / 'repos',       # Visual Studio default
                home / 'Documents' / 'GitHub',    # GitHub Desktop default
                home / 'Documents' / 'Visual Studio 2022' / 'Projects',
            ])

        for dir_path in common_dirs:
            if dir_path.exists() and dir_path not in search_paths:
                search_paths.append(dir_path)

        # Scan each search path
        for search_path in search_paths:
            if not search_path.exists():
                continue

            try:
                # Look for directories with common project indicators
                for item in search_path.iterdir():
                    if not item.is_dir():
                        continue

                    # Check if it's a project (has .git, package.json, etc.)
                    if self._is_project_dir(item):
                        projects.append({
                            'name': item.name,
                            'path': str(item),
                            'type': self._detect_project_type(item)
                        })

            except PermissionError:
                log.debug(f"Permission denied accessing: {search_path}")
                continue

        return sorted(projects, key=lambda x: x['name'])

    def _is_project_dir(self, path: Path) -> bool:
        """
        Check if directory is a project

        Args:
            path: Directory path

        Returns:
            True if it's a project directory
        """
        indicators = [
            '.git',
            '.gitignore',
            'package.json',
            'requirements.txt',
            'Cargo.toml',
            'go.mod',
            'pom.xml',
            'build.gradle',
            '.vscode',
            'pyproject.toml',
            'setup.py',
        ]

        for indicator in indicators:
            if (path / indicator).exists():
                return True

        return False

    def _detect_project_type(self, path: Path) -> str:
        """
        Detect project type

        Args:
            path: Project directory path

        Returns:
            Project type string
        """
        if (path / 'package.json').exists():
            return 'JavaScript/Node.js'
        elif (path / 'requirements.txt').exists() or (path / 'setup.py').exists():
            return 'Python'
        elif (path / 'Cargo.toml').exists():
            return 'Rust'
        elif (path / 'go.mod').exists():
            return 'Go'
        elif (path / 'pom.xml').exists():
            return 'Java'
        elif (path / 'build.gradle').exists():
            return 'Gradle'
        elif (path / '.git').exists():
            return 'Git Repository'
        else:
            return 'Unknown'
