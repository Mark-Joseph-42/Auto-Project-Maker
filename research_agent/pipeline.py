import os
import json
import logging
import time
from research_agent.janitor import Janitor
from research_agent.llm_client import LLMClient
from research_agent.github_ops import GitOps
from research_agent.paper_finder import PaperFinder
from research_agent.status_reporter import StatusReporter

logger = logging.getLogger(__name__)

class ResearchPipeline:
    def __init__(self, github_token: str):
        self.workspace_root = os.path.abspath("cloud_workspace")
        self.janitor = Janitor(self.workspace_root)
        self.llm = LLMClient()
        self.github_token = github_token
        self.paper_finder = PaperFinder()
        self.status_reporter = StatusReporter()
        
    def set_user(self, user_name: str):
        self.user_name = user_name

    def generate_proposal(self, paper_content: str, status_reporter=None) -> dict:
        """
        Phase 1: Strategic Consultation (Interactive)
        Uses Pro model to generate a development proposal.
        """
        logger.info("PIPELINE: Generating Proposal (Phase 1)...")
        if status_reporter:
            status_reporter.update("Think", "Analyzing Paper & Drafting Proposal (Gemini Pro)...")
        elif self.status_reporter:
            self.status_reporter.update("Think", "Analyzing Paper & Drafting Proposal (Gemini Pro)...")
            
        proposal = self.llm.analyze_paper_and_generate_idea(paper_content, status_reporter)
        return proposal

    def build_project(self, spec_markdown: str, project_name: str, status_reporter=None) -> str:
        """
        Phase 2: Autonomous Build & Deploy
        Uses Flash model to generate code, test, and deploy.
        """
        logger.info(f"PIPELINE: Building {project_name} (Phase 2)...")
        
        # 1. Generate Code (Flash)
        required_files = ["main.py", "requirements.txt", "README.md", "app.py", "test_logic.py"]
        
        reporter = status_reporter or self.status_reporter
        if reporter:
            reporter.update("Act", "Generating Codebase (Gemini Flash)...")
            
        files_dict = self.llm.generate_code(spec_markdown, required_files, reporter)
        
        if not files_dict:
            logger.error("PIPELINE: No code generated.")
            return None

        # 2. Write to Workspace
        self.janitor.ensure_workspace_dir()
        self.janitor.cleanup_workspace() # Ensure clean start
        self.janitor.ensure_workspace_dir()

        for filename, content in files_dict.items():
            self._write_file(filename, content)
            
        # 3. Create Repo & Push
        if reporter:
             reporter.update("Deploy", "Pushing to GitHub...")
             
        # Instantiate GitOps here
        self.git_ops = GitOps(self.janitor.workspace_path, project_name, self.github_token, self.user_name if hasattr(self, 'user_name') else "CollaborativeArchitect")
        
        existing_url = self.git_ops.create_repo()
        self.git_ops.init_and_push(commit_message="Initial commit by Collaborative Architect")
        
        # 4. Cleanup
        # self.janitor.cleanup_workspace() 
        # Leaving workspace for debugging/inspection in interactive mode? 
        # Directive says "Janitor Protocol: Automatically delete... to protect 10GB".
        self.janitor.cleanup_workspace()
        
        return existing_url

    def _write_file(self, filename: str, content: str):
        path = os.path.join(self.janitor.workspace_path, filename)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
