import logging
import time
from core.tpm_limiter import TPMLimiter
from core.checkpointer import Checkpointer
from agents.strategist import StrategistAgent
from agents.architect import ArchitectAgent
from agents.backend_engineer import BackendEngineerAgent
from agents.frontend_designer import FrontendDesignerAgent
from agents.qa_lead import QALeadAgent

logger = logging.getLogger(__name__)

class AgentCoordinator:
    """
    Orchestrates the multi-agent pipeline and manages checkpoints.
    """
    def __init__(self, checkpoint_dir: str):
        self.tpm_limiter = TPMLimiter()
        self.checkpointer = Checkpointer(checkpoint_dir)
        
        self.strategist = StrategistAgent(self.tpm_limiter)
        self.architect = ArchitectAgent(self.tpm_limiter)
        self.backend = BackendEngineerAgent(self.tpm_limiter)
        self.frontend = FrontendDesignerAgent(self.tpm_limiter)
        self.qa = QALeadAgent(self.tpm_limiter)
        
        self.current_project_id = None
        self.current_state = {}

    def start_research(self, paper_text: str, user_vision: str = ""):
        """Phase 1: Strategizing."""
        self.current_project_id = f"project_{int(time.time())}"
        self.current_state = {
            "id": self.current_project_id,
            "phase": "strategist",
            "paper_text": paper_text,
            "user_vision": user_vision,
            "proposals": [],
            "selected_proposal": None,
            "files": {}
        }
        
        context = {
            "paper_text": paper_text,
            "user_vision": user_vision,
            "on_checkpoint": self._trigger_checkpoint
        }
        
        result = self.strategist.run(context)
        
        if "proposals" in result:
            self.current_state["proposals"] = result["proposals"]
        elif "proposal" in result:
            self.current_state["proposals"] = [result["proposal"]]
            
        self._trigger_checkpoint()
        return self.current_state["proposals"]

    def run_assembly(self, proposal: dict):
        """Phase 2: Sequential Assembly."""
        self.current_state["phase"] = "assembly"
        self.current_state["selected_proposal"] = proposal
        self._trigger_checkpoint()
        
        # 1. Architect
        logger.info("Coordinating Architect...")
        arch_files = self.architect.run({
            "project_name": proposal["project_name"],
            "spec_markdown": proposal["spec_markdown"],
            "on_checkpoint": self._trigger_checkpoint
        })
        self.current_state["files"].update(arch_files)
        self._trigger_checkpoint()
        
        # 2. Backend
        logger.info("Coordinating Backend Engineer...")
        backend_files = self.backend.run({
            "project_name": proposal["project_name"],
            "spec_markdown": proposal["spec_markdown"],
            "on_checkpoint": self._trigger_checkpoint
        })
        self.current_state["files"].update(backend_files)
        self._trigger_checkpoint()
        
        # 3. Frontend
        logger.info("Coordinating Frontend Designer...")
        backend_exports = "\n".join([f"File: {k}\n{v[:1000]}" for k, v in backend_files.items()])
        frontend_files = self.frontend.run({
            "project_name": proposal["project_name"],
            "spec_markdown": proposal["spec_markdown"],
            "backend_exports": backend_exports,
            "on_checkpoint": self._trigger_checkpoint
        })
        self.current_state["files"].update(frontend_files)
        
        self.current_state["phase"] = "qa"
        self._trigger_checkpoint()
        return self.current_state["files"]

    def run_repair(self, filename: str, error_msg: str):
        """Phase 3: QA Repair."""
        code = self.current_state["files"].get(filename, "")
        available_exports = "\n".join([f"{k}: {v[:500]}" for k, v in self.current_state["files"].items()])
        
        repair_result = self.qa.run({
            "filename": filename,
            "code": code,
            "error_msg": error_msg,
            "available_exports": available_exports,
            "on_checkpoint": self._trigger_checkpoint
        })
        
        if filename in repair_result:
            self.current_state["files"][filename] = repair_result[filename]
            self._trigger_checkpoint()
            return True
        return False

    def _trigger_checkpoint(self):
        """Callback to save state when approaching TPM limit or finishing phase."""
        if self.current_project_id:
            self.checkpointer.save_checkpoint(self.current_project_id, self.current_state)

    def get_tpm_usage(self):
        return self.tpm_limiter.get_usage()


