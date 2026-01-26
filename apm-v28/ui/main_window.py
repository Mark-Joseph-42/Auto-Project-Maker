from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QTabWidget, QLabel, QProgressBar, QStatusBar, QMessageBox,
                             QApplication)
from PyQt6.QtCore import Qt, pyqtSlot
from PyQt6.QtGui import QScreen
import os
import shutil
import config
from ui.widgets.sidebar import Sidebar
from ui.widgets.paper_input import PaperInputTab
from ui.widgets.proposal_view import ProposalTab
from ui.widgets.construction_view import ConstructionTab
from ui.widgets.history_view import HistoryTab
from ui.widgets.sandbox_view import SandboxSetupWorker
from ui.widgets.setup_wizard import SetupWizard, save_config_to_env, needs_setup
from core.document_parser import DocumentParser
from core.workers import AnalysisWorker, BuildWorker, DeployWorker
from agents.agent_coordinator import AgentCoordinator
from pipeline.assembly_line import AssemblyLine

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(config.APP_NAME)
        
        # Responsive sizing based on screen
        self._setup_responsive_size()
        
        # Backend Setup
        self.coordinator = AgentCoordinator(config.CHECKPOINT_DIR)
        self.assembly_line = AssemblyLine(config.WORKSPACE_DIR, self.coordinator)
        
        # Worker references (prevent garbage collection)
        self.current_worker = None
        
        self.setup_ui()
        self.connect_signals()
        self.update_history_list()
        
        # Check for first-time setup
        self._check_first_launch()
    
    def _setup_responsive_size(self):
        """Set window size based on screen geometry."""
        screen = QApplication.primaryScreen()
        if screen:
            geometry = screen.availableGeometry()
            # Use 80% of screen, but respect min/max
            width = max(960, min(int(geometry.width() * 0.8), 1600))
            height = max(600, min(int(geometry.height() * 0.8), 1000))
            self.resize(width, height)
            # Center on screen
            self.move(
                (geometry.width() - width) // 2,
                (geometry.height() - height) // 2
            )
        else:
            self.resize(config.WINDOW_WIDTH, config.WINDOW_HEIGHT)
        
        self.setMinimumSize(960, 600)
    
    def _check_first_launch(self):
        """Show setup wizard on first launch."""
        env_path = os.path.join(config.ROOT_DIR, "..", ".env")
        if needs_setup(env_path):
            wizard = SetupWizard(self)
            wizard.setup_complete.connect(lambda cfg: self._on_setup_complete(cfg, env_path))
            wizard.exec()
    
    def _on_setup_complete(self, cfg, env_path):
        """Save wizard configuration."""
        save_config_to_env(cfg, env_path)
        self.statusBar().showMessage("Setup complete! Ready to use.")
        
    def setup_ui(self):
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QHBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Sidebar
        self.sidebar = Sidebar()
        main_layout.addWidget(self.sidebar)
        
        # Content Area
        content_container = QWidget()
        content_layout = QVBoxLayout(content_container)
        content_layout.setContentsMargins(20, 20, 20, 20)
        
        # Header
        header_layout = QHBoxLayout()
        title_label = QLabel(config.APP_NAME)
        title_label.setStyleSheet("font-size: 18pt; font-weight: bold; color: #60a5fa;")
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        
        self.tpm_bar = QProgressBar()
        self.tpm_bar.setMaximum(config.TPM_LIMIT)
        self.tpm_bar.setValue(0)
        self.tpm_bar.setFormat("TPM Usage: %v / %m")
        self.tpm_bar.setFixedWidth(300)
        header_layout.addWidget(self.tpm_bar)
        
        content_layout.addLayout(header_layout)
        
        # Tabs (Sandbox merged into Construction)
        self.tabs = QTabWidget()
        self.paper_tab = PaperInputTab()
        self.proposal_tab = ProposalTab()
        self.construction_tab = ConstructionTab()
        self.history_tab = HistoryTab()
        
        self.tabs.addTab(self.paper_tab, "1. Research Input")
        self.tabs.addTab(self.proposal_tab, "2. Proposals")
        self.tabs.addTab(self.construction_tab, "3. Construction")
        self.tabs.addTab(self.history_tab, "4. History")
        
        content_layout.addWidget(self.tabs)
        main_layout.addWidget(content_container, 1)
        
        self.setStatusBar(QStatusBar())
        self.statusBar().showMessage("Ready")

    def connect_signals(self):
        self.paper_tab.analyze_btn.clicked.connect(self.start_analysis)
        self.proposal_tab.project_selected.connect(self.handle_project_selection)
        self.construction_tab.build_btn.clicked.connect(self.start_build)
        # New post-build signals
        self.construction_tab.run_requested.connect(self.launch_sandbox)
        self.construction_tab.save_local_requested.connect(self.save_project_locally)
        self.construction_tab.save_github_requested.connect(self.start_deploy)
        self.construction_tab.back_to_proposals.connect(self.handle_back_to_proposals)
        self.history_tab.restore_requested.connect(self.handle_restore)
        self.sidebar.reset_btn.clicked.connect(self.handle_reset)


    # ===== ANALYSIS (THREADED) =====
    @pyqtSlot()
    def start_analysis(self):
        file_path = getattr(self.paper_tab, "selected_file", None)
        if not file_path:
            QMessageBox.warning(self, "Missing Input", "Please upload a research paper first.")
            return
        
        # Show visual feedback
        self.paper_tab.show_progress("Analyzing research paper...")
        self.statusBar().showMessage("🧠 Gemini is analyzing your research (this may take 15-30 seconds)...")
        
        text = DocumentParser.parse(file_path)
        vision = self.paper_tab.vision_input.toPlainText()
        
        self.current_worker = AnalysisWorker(self.coordinator, text, vision)
        self.current_worker.signals.progress.connect(self._on_analysis_progress)
        self.current_worker.signals.finished.connect(self._on_analysis_complete)
        self.current_worker.signals.error.connect(self._on_worker_error)
        self.current_worker.start()

    def _on_analysis_progress(self, msg):
        self.paper_tab.update_progress_message(msg)
        self.statusBar().showMessage(f"🧠 {msg}")

    def _on_analysis_complete(self, proposals):
        self.paper_tab.hide_progress()
        self.proposal_tab.clear_proposals()
        for p in proposals:
            self.proposal_tab.add_proposal(p.get("project_name", "Unnamed"), p.get("user_story", ""), "")
        self.update_tpm(self.coordinator.get_tpm_usage())
        self.tabs.setCurrentIndex(1)
        self.update_history_list()
        self.statusBar().showMessage(f"✅ Analysis complete! Generated {len(proposals)} proposals.")

    # ===== BUILD (THREADED) =====
    @pyqtSlot()
    def start_build(self):
        if not hasattr(self, "selected_proposal"): return
        
        self.construction_tab.build_btn.setEnabled(False)
        self.construction_tab.append_log(f"--- Starting Build for {self.selected_proposal['project_name']} ---")
        
        self.current_worker = BuildWorker(self.assembly_line, self.selected_proposal)
        self.current_worker.signals.progress.connect(lambda msg: self.construction_tab.append_log(msg))
        self.current_worker.signals.finished.connect(self._on_build_complete)
        self.current_worker.signals.error.connect(self._on_worker_error)
        self.current_worker.start()

    def _on_build_complete(self, success):
        self.construction_tab.append_log("--- ✅ Assembly Line Complete ---")
        self.statusBar().showMessage("Build complete. Choose: Run in Sandbox or Save Project.")
        self.update_tpm(self.coordinator.get_tpm_usage())
        self.update_history_list()
        # Show post-build options
        self.construction_tab.show_post_build_options()

    # ===== DEPLOY (THREADED) =====
    @pyqtSlot()
    def start_deploy(self):
        username = self.sidebar.gh_user.text()
        repo_name = self.sidebar.gh_repo.text() or self.selected_proposal["project_name"]
        token = config.GITHUB_TOKEN or os.getenv("GITHUB_TOKEN")
        
        if not username or not token:
            QMessageBox.warning(self, "Missing Config", "Please set GitHub username and token.")
            return

        self.construction_tab.deploy_btn.setEnabled(False)
        self.construction_tab.append_log(f"--- Deploying {repo_name} to GitHub ---")
        
        self.current_worker = DeployWorker(self.assembly_line, repo_name, token, username)
        self.current_worker.signals.progress.connect(lambda msg: self.construction_tab.append_log(msg))
        self.current_worker.signals.finished.connect(self._on_deploy_complete)
        self.current_worker.signals.error.connect(self._on_worker_error)
        self.current_worker.start()

    def _on_deploy_complete(self, url):
        self.construction_tab.deploy_btn.setEnabled(True)
        if url:
            self.construction_tab.append_log(f"SUCCESS: Deployed to {url}")
            QMessageBox.information(self, "Success", f"Project deployed to:\n{url}")
        else:
            self.construction_tab.append_log("FAILED: Git Operations failed.")

    # ===== COMMON ERROR HANDLER =====
    def _on_worker_error(self, error_msg):
        self.paper_tab.hide_progress()
        self.construction_tab.build_btn.setEnabled(True)
        self.statusBar().showMessage("Error occurred.")
        QMessageBox.critical(self, "Error", error_msg)
        self.construction_tab.append_log(f"ERROR: {error_msg}")

    # ===== LAUNCH SANDBOX (Run in venv) =====
    @pyqtSlot()
    def launch_sandbox(self):
        """Launch the generated project in an isolated venv."""
        from ui.widgets.sandbox_view import SandboxTab
        
        self.sandbox_dialog = SandboxTab()
        self.sandbox_dialog.setWindowTitle("🔬 Sandbox Environment")
        self.sandbox_dialog.resize(800, 600)
        self.sandbox_dialog.show()
        self.sandbox_dialog.start_sandbox()

    # ===== SAVE PROJECT LOCALLY =====
    @pyqtSlot(str)
    def save_project_locally(self, destination_path):
        """Copy the workspace to a user-selected folder."""
        try:
            # Copy entire workspace to destination
            project_name = self.selected_proposal.get("project_name", "project")
            safe_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in project_name)
            final_path = os.path.join(destination_path, safe_name)
            
            shutil.copytree(config.WORKSPACE_DIR, final_path, dirs_exist_ok=True)
            
            self.construction_tab.append_log(f"✅ Project saved to: {final_path}")
            QMessageBox.information(self, "Saved", f"Project saved to:\n{final_path}")
            self.statusBar().showMessage(f"Project saved locally to {final_path}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save: {e}")
            self.construction_tab.append_log(f"ERROR: {e}")

    # ===== PROJECT SELECTION =====
    @pyqtSlot(str)
    def handle_project_selection(self, name):
        proposal = next((p for p in self.coordinator.current_state["proposals"] if p["project_name"] == name), None)
        if proposal:
            self.selected_proposal = proposal
            self.construction_tab.project_label.setText(f"Building: {name}")
            self.construction_tab.build_btn.setEnabled(True)
            self.construction_tab.hide_post_build_options()
            self.tabs.setCurrentIndex(2)
            self.statusBar().showMessage(f"Selected {name}. Ready to build.")

    # ===== RESTORE =====
    @pyqtSlot(str)
    def handle_restore(self, checkpoint_id):
        self.statusBar().showMessage(f"Restoring {checkpoint_id}...")
        state = self.coordinator.checkpointer.load_checkpoint(checkpoint_id)
        if state:
            self.coordinator.current_state = state
            self.coordinator.current_project_id = checkpoint_id
            self.proposal_tab.clear_proposals()
            for p in state.get("proposals", []):
                self.proposal_tab.add_proposal(p["project_name"], p["user_story"], "")
            self.tabs.setCurrentIndex(1)
            QMessageBox.information(self, "Restored", f"Restored project: {checkpoint_id}")
        else:
            QMessageBox.warning(self, "Error", "Failed to load checkpoint.")

    # ===== RESET =====
    def handle_reset(self):
        reply = QMessageBox.question(self, 'Reset Application', 
                                    "This will clear the workspace and all history. Proceed?",
                                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            self.assembly_line.file_manager.clear_workspace()
            self.construction_tab.hide_post_build_options()
            for f in os.listdir(config.CHECKPOINT_DIR):
                os.remove(os.path.join(config.CHECKPOINT_DIR, f))
            self.update_history_list()
            self.statusBar().showMessage("Application reset.")

    # ===== BACK TO PROPOSALS =====
    @pyqtSlot()
    def handle_back_to_proposals(self):
        """Go back to proposals tab to try a different project."""
        # Clear workspace for fresh build
        self.assembly_line.file_manager.clear_workspace()
        
        # Reset construction tab state
        self.construction_tab.hide_post_build_options()
        self.construction_tab.build_btn.setEnabled(True)
        self.construction_tab.log_output.clear()
        self.construction_tab.project_label.setText("No project selected.")
        
        # Clear selected proposal
        if hasattr(self, 'selected_proposal'):
            del self.selected_proposal
        
        # Navigate to proposals tab
        self.tabs.setCurrentIndex(1)
        self.statusBar().showMessage("Select a different proposal to build.")

    # ===== UTILS =====
    def update_history_list(self):
        checkpoints = self.coordinator.checkpointer.list_checkpoints()
        self.history_tab.update_history(checkpoints)

    def update_tpm(self, value):
        self.tpm_bar.setValue(value)
        if value > config.TPM_CHECKPOINT_THRESHOLD:
            self.statusBar().showMessage("⚠️ High TPM Usage: Throttling active")
