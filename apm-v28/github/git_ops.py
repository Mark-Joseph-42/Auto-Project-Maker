import os
import logging
import requests
from git import Repo, Actor

logger = logging.getLogger(__name__)

class GitOps:
    """
    Handles GitHub and local Git operations.
    """
    def __init__(self, workspace_path: str, repo_name: str, token: str, username: str):
        self.workspace_path = workspace_path
        self.repo_name = repo_name
        self.token = token
        self.username = username
        self.remote_url = f"https://{username}:{token}@github.com/{username}/{repo_name}.git"

    def create_github_repo(self):
        url = "https://api.github.com/user/repos"
        headers = {"Authorization": f"token {self.token}"}
        data = {"name": self.repo_name, "private": True}
        
        try:
            resp = requests.post(url, headers=headers, json=data)
            if resp.status_code == 201:
                return resp.json().get('html_url')
            elif resp.status_code == 422: # Already exists
                return f"https://github.com/{self.username}/{self.repo_name}"
        except Exception as e:
            logger.error(f"GitHub API Error: {e}")
        return None

    def init_and_push(self, branch="main"):
        repo_url = self.create_github_repo()
        if not repo_url:
            return False

        try:
            # Initialize or open repo
            if not os.path.exists(os.path.join(self.workspace_path, ".git")):
                repo = Repo.init(self.workspace_path)
            else:
                repo = Repo(self.workspace_path)

            # Configure remote
            if 'origin' not in [r.name for r in repo.remotes]:
                repo.create_remote('origin', self.remote_url)
            else:
                repo.remotes.origin.set_url(self.remote_url)

            # Stage all files
            repo.git.add(A=True)
            
            # Check if there are changes to commit
            if repo.is_dirty() or repo.untracked_files:
                author = Actor(self.username, f"{self.username}@agent.com")
                repo.index.commit("Build from Auto-Project-Maker v28.0", author=author, committer=author)
            elif not repo.head.is_valid():
                # No commits at all, create initial commit
                author = Actor(self.username, f"{self.username}@agent.com")
                repo.index.commit("Initial commit from Auto-Project-Maker v28.0", author=author, committer=author)
            
            # Ensure we are on the correct branch
            if repo.active_branch.name != branch:
                try:
                    repo.git.checkout(branch)
                except:
                    repo.git.checkout('-b', branch)
            
            # Push
            repo.git.push('origin', branch, force=True)
            return repo_url
        except Exception as e:
            logger.error(f"Git Operations Error: {e}")
            return False
