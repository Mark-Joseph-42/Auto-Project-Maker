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

    def run_strategist(self, paper_content: str, user_idea: str = "") -> dict:
        """
        Phase 1: Strategic Research (The Strategist)
        """
        logger.info("PIPELINE: Phase 1 Strategist Started")
        self.status_reporter.update("Strategist", "Brainstorming with Gemma-3-27b...")
        
        # Call LLM Strategist logic
        return self.llm.run_strategist_persona(paper_content, user_idea, self.status_reporter)

    def run_assembly_line(self, proposal: dict, status_reporter=None) -> dict:
        """
        Phase 2: The 6-Specialist Assembly Line
        """
        project_name = proposal.get("project_name", "generated_app")
        spec = proposal.get("spec_markdown", "")
        
        logger.info(f"PIPELINE: Phase 2 Assembly Line Summary for {project_name}")
        
        # 1. Clean Workspace
        self.janitor.ensure_workspace_dir() # Create if missing BEFORE cleanup checks
        self.janitor.cleanup_workspace()
        self.janitor.ensure_workspace_dir() # Re-create after cleanup
        
        # 2. Call Assembly Line (Sequential)
        reporter = status_reporter or self.status_reporter
        if reporter: reporter.update("Assembly", "Mobilizing Specialists...")
        
        # Calls the Sequential Chain in LLM Client
        files = self.llm.run_sequential_assembly(project_name, spec, reporter)
        
        # 3. Verify & Repair (Phase 3 Iterative Repair) (v23.1)
        import ast
        for filename, content in files.items():
            if filename.endswith(".py"):
                try:
                    ast.parse(content)
                except SyntaxError as e:
                    logger.warning(f"PIPELINE: SyntaxError in {filename}. Initiating Repair...")
                    if reporter: reporter.update("Repair", f"Fixing Syntax Error in {filename}...")
                    
                    # Call Repair Loop (Max 2 retries)
                    for _ in range(2):
                        try:
                            content = self.llm.repair_code(content, str(e), reporter)
                            ast.parse(content) # Check again
                            files[filename] = content # Update if fixed
                            logger.info(f"PIPELINE: {filename} repaired successfully.")
                            break
                        except SyntaxError as e2:
                             e = e2 # Update error for next retry
                        except Exception:
                             break

        # 4. Write Files to Disk
        for filename, content in files.items():
            filepath = os.path.join(self.janitor.workspace_path, filename)
            # Ensure dir exists
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)
        
        return {"project_name": project_name, "files": files, "workspace": self.janitor.workspace_path}

    def deploy_project(self, build_result: dict, repo_name: str, clean_local: bool = False) -> str:
        """
        Phase 4: Deployment
        """
        self.status_reporter.update("Deploy", "Initializing Git...")
        
        workspace = build_result["workspace"]
        name = repo_name if repo_name else build_result["project_name"]
        
        # Instantiate Gops
        git_ops = GitOps(workspace, name, self.github_token, self.user_name if hasattr(self, "user_name") else "CollaborativeArchitect")
        
        # Init -> Add -> Commit -> Push
        success = git_ops.init_and_push(commit_message="Verified Assembly-Line Build (v22.0)")
        
        if success:
            url = git_ops.remote_url.replace(f"{self.github_token}@", "") # Clean URL for display
            
            if clean_local:
                 self.status_reporter.update("Janitor", "Auto-cleaning local files...")
                 self.janitor.cleanup_workspace()
                 
            return url
        return ""

    def refactor_file(self, filename: str, error_message: str) -> bool:
        """
        Phase 3: Logic Doctor (Manual Trigger)
        Reads the broken file, calls repair_code, and overwrites it.
        Handles MISSING files by asking LLM to create them.
        """
        filepath = os.path.join(self.janitor.workspace_path, filename)
        
        content = ""
        if os.path.exists(filepath):
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            action_verb = "Refactoring"
        else:
            logger.warning(f"File {filename} missing. Attempting to generate from error context.")
            content = "# MISSING FILE"
            action_verb = "Generating Missing"
            
        self.status_reporter.update("Doctor", f"{action_verb} {filename}...")
        
        # Call LLM Repair
        new_content = self.llm.repair_code(content, error_message, self.status_reporter)
        
        if new_content:
             # Ensure dir exists in case it's a new directory
             os.makedirs(os.path.dirname(filepath), exist_ok=True)
             with open(filepath, "w", encoding="utf-8") as f:
                f.write(new_content)
             return True
        return False
