from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QTextEdit, QPushButton, 
                             QHBoxLayout, QFrame, QProgressBar, QFileDialog, QStackedWidget)
from PyQt6.QtCore import Qt, pyqtSignal

class ConstructionTab(QWidget):
    """
    Redesigned Construction tab with clear post-build branching:
    - Phase 1: Build the project
    - Phase 2: Choose what to do (Run in Sandbox OR Save)
    """
    run_requested = pyqtSignal()
    save_local_requested = pyqtSignal(str)  # path
    save_github_requested = pyqtSignal()
    back_to_proposals = pyqtSignal()  # New signal for proposal swapping

    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(20)
        
        title = QLabel("Phase 3: Construction & Verification")
        title.setStyleSheet("font-size: 14pt; font-weight: bold;")
        layout.addWidget(title)
        
        self.project_label = QLabel("No project selected.")
        self.project_label.setStyleSheet("color: #60a5fa; font-weight: bold;")
        layout.addWidget(self.project_label)
        
        self.progress_msg = QLabel("Ready to build.")
        self.progress_msg.setStyleSheet("color: #8b949e;")
        layout.addWidget(self.progress_msg)
        
        # Build Log
        self.log_output = QTextEdit()
        self.log_output.setReadOnly(True)
        self.log_output.setStyleSheet("background-color: #0d1117; font-family: 'Consolas', monospace; font-size: 10pt;")
        layout.addWidget(self.log_output)
        
        # Build Button
        self.build_btn = QPushButton("🚀 Start Assembly Line")
        self.build_btn.setFixedHeight(50)
        self.build_btn.setEnabled(False)
        layout.addWidget(self.build_btn)
        
        # ===== POST-BUILD OPTIONS (Hidden until build complete) =====
        self.post_build_frame = QFrame()
        self.post_build_frame.setStyleSheet("background-color: #161b22; border: 1px solid #30363d; border-radius: 8px;")
        self.post_build_frame.setVisible(False)
        post_layout = QVBoxLayout(self.post_build_frame)
        post_layout.setContentsMargins(20, 20, 20, 20)
        post_layout.setSpacing(15)
        
        post_title = QLabel("✅ Build Complete! What would you like to do?")
        post_title.setStyleSheet("color: #60a5fa; font-size: 12pt; font-weight: bold; border: none;")
        post_layout.addWidget(post_title)
        
        # Option 1: Run in Sandbox
        run_section = QFrame()
        run_section.setStyleSheet("background-color: #1e293b; border: 1px solid #334155; border-radius: 6px;")
        run_layout = QVBoxLayout(run_section)
        run_layout.setContentsMargins(15, 15, 15, 15)
        
        run_title = QLabel("🔬 Run in Sandbox")
        run_title.setStyleSheet("font-weight: bold; color: #10b981; font-size: 11pt; border: none;")
        run_layout.addWidget(run_title)
        
        run_desc = QLabel("Test the generated project in an isolated virtual environment.")
        run_desc.setStyleSheet("color: #8b949e; font-size: 10pt; border: none;")
        run_layout.addWidget(run_desc)
        
        self.run_sandbox_btn = QPushButton("🚀 Launch Sandbox")
        self.run_sandbox_btn.setStyleSheet("background-color: #059669; color: white; font-weight: bold;")
        self.run_sandbox_btn.setFixedHeight(40)
        self.run_sandbox_btn.clicked.connect(lambda: self.run_requested.emit())
        run_layout.addWidget(self.run_sandbox_btn)
        
        post_layout.addWidget(run_section)
        
        # Option 2: Save Project
        save_section = QFrame()
        save_section.setStyleSheet("background-color: #1e293b; border: 1px solid #334155; border-radius: 6px;")
        save_layout = QVBoxLayout(save_section)
        save_layout.setContentsMargins(15, 15, 15, 15)
        
        save_title = QLabel("💾 Save Project")
        save_title.setStyleSheet("font-weight: bold; color: #3b82f6; font-size: 11pt; border: none;")
        save_layout.addWidget(save_title)
        
        save_desc = QLabel("Export the generated project to your local machine or push to GitHub.")
        save_desc.setStyleSheet("color: #8b949e; font-size: 10pt; border: none;")
        save_layout.addWidget(save_desc)
        
        save_btns = QHBoxLayout()
        
        self.save_local_btn = QPushButton("📁 Save Locally")
        self.save_local_btn.setFixedHeight(40)
        self.save_local_btn.clicked.connect(self.handle_save_local)
        save_btns.addWidget(self.save_local_btn)
        
        self.save_github_btn = QPushButton("🐙 Push to GitHub")
        self.save_github_btn.setStyleSheet("background-color: #2563eb; color: white; font-weight: bold;")
        self.save_github_btn.setFixedHeight(40)
        self.save_github_btn.clicked.connect(lambda: self.save_github_requested.emit())
        save_btns.addWidget(self.save_github_btn)
        
        save_layout.addLayout(save_btns)
        post_layout.addWidget(save_section)
        
        # Option 3: Try Another Proposal
        back_section = QFrame()
        back_section.setStyleSheet("background-color: #1e293b; border: 1px solid #334155; border-radius: 6px;")
        back_layout = QVBoxLayout(back_section)
        back_layout.setContentsMargins(15, 15, 15, 15)
        
        back_title = QLabel("🔄 Try Another Proposal")
        back_title.setStyleSheet("font-weight: bold; color: #f59e0b; font-size: 11pt; border: none;")
        back_layout.addWidget(back_title)
        
        back_desc = QLabel("Go back and select a different project proposal to build.")
        back_desc.setStyleSheet("color: #8b949e; font-size: 10pt; border: none;")
        back_layout.addWidget(back_desc)
        
        self.back_btn = QPushButton("← Back to Proposals")
        self.back_btn.setFixedHeight(40)
        self.back_btn.clicked.connect(lambda: self.back_to_proposals.emit())
        back_layout.addWidget(self.back_btn)
        
        post_layout.addWidget(back_section)
        
        layout.addWidget(self.post_build_frame)

    def handle_save_local(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Save Location")
        if folder:
            self.save_local_requested.emit(folder)

    def show_post_build_options(self):
        self.post_build_frame.setVisible(True)
        self.build_btn.setVisible(False)

    def hide_post_build_options(self):
        self.post_build_frame.setVisible(False)
        self.build_btn.setVisible(True)

    def append_log(self, text):
        self.log_output.append(text.strip())
        self.log_output.verticalScrollBar().setValue(self.log_output.verticalScrollBar().maximum())
