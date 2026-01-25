import os
import logging
from pipeline.file_manager import FileManager
from pipeline.validator import ProjectValidator
from pipeline.sandbox_runner import SandboxRunner
from github.git_ops import GitOps

logger = logging.getLogger(__name__)

class AssemblyLine:
    """
    Orchestrates the project generation pipeline from agent output to sandbox.
    """
    def __init__(self, workspace_path: str, coordinator):
        self.workspace_path = workspace_path
        self.coordinator = coordinator
        self.file_manager = FileManager(workspace_path)
        self.validator = ProjectValidator()
        self.sandbox = SandboxRunner(workspace_path)

    def build_project(self, proposal: dict, on_progress=None):
        """
        Runs the full build pipeline.
        """
        if on_progress: on_progress("Phase 2: Sequential Assembly started...")
        
        # 1. Run Agents via Coordinator
        files = self.coordinator.run_assembly(proposal)
        
        # 2. Write files to disk
        if on_progress: on_progress("Writing files to workspace...")
        self.file_manager.clear_workspace()
        for filename, content in files.items():
            self.file_manager.write_file(filename, content)
            
        # 3. Validate & Auto-Repair (Phase 3)
        if on_progress: on_progress("Starting Validation & Auto-Repair...")
        import_errors = self.validator.validate(files)
        
        for filename, error in import_errors.items():
            if on_progress: on_progress(f"Repairing {filename}: {error}")
            success = self.coordinator.run_repair(filename, error)
            if success:
                # Update file on disk
                new_code = self.coordinator.current_state["files"][filename]
                self.file_manager.write_file(filename, new_code)
        
        if on_progress: on_progress("Assembly Line complete.")
        return True

    def run_sandbox(self, script_name="app.py"):
        return self.sandbox.start(script_name)

    def deploy(self, repo_name, token, username):
        git_ops = GitOps(self.workspace_path, repo_name, token, username)
        return git_ops.init_and_push()
