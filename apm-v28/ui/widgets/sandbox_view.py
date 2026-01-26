from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QTextEdit, QPushButton, 
                             QHBoxLayout, QComboBox, QFrame, QProgressBar)
from PyQt6.QtCore import Qt, pyqtSignal, QProcess, QThread
import os
import sys
import subprocess
import re
import config
from core.port_utils import find_available_port


class SandboxSetupWorker(QThread):
    """Worker thread for non-blocking venv setup and dependency installation."""
    progress = pyqtSignal(str)
    finished = pyqtSignal(bool)
    error = pyqtSignal(str)
    
    def __init__(self, venv_path, workspace_path):
        super().__init__()
        self.venv_path = venv_path
        self.workspace_path = workspace_path

    def run(self):
        try:
            pip_exe = os.path.join(self.venv_path, "Scripts", "pip.exe") if os.name == "nt" else os.path.join(self.venv_path, "bin", "pip")
            
            # Create venv if not exists
            if not os.path.exists(self.venv_path):
                self.progress.emit(f"Creating venv at {self.venv_path}...")
                subprocess.run([sys.executable, "-m", "venv", self.venv_path], 
                             cwd=self.workspace_path, check=True)
            
            # Always install streamlit first (required for sandbox)
            self.progress.emit("Installing base dependencies (streamlit)...")
            subprocess.run([pip_exe, "install", "streamlit", "--quiet"], 
                         cwd=self.workspace_path, check=False)
            
            # Install project dependencies with flexible versioning
            req_file = os.path.join(self.workspace_path, "requirements.txt")
            if os.path.exists(req_file):
                self.progress.emit("Installing project dependencies...")
                
                # Read and fix requirements
                fixed_reqs = self._fix_requirements(req_file)
                fixed_req_path = os.path.join(self.workspace_path, "requirements_fixed.txt")
                with open(fixed_req_path, "w") as f:
                    f.write(fixed_reqs)
                
                # Install with --prefer-binary and ignore errors for unavailable versions
                result = subprocess.run(
                    [pip_exe, "install", "-r", fixed_req_path, "--prefer-binary", "--no-cache-dir"],
                    cwd=self.workspace_path,
                    capture_output=True,
                    text=True
                )
                if result.returncode != 0:
                    self.progress.emit(f"⚠️ Some deps may have failed (non-blocking)")
                else:
                    self.progress.emit("✅ Dependencies installed successfully")
            
            self.finished.emit(True)
        except Exception as e:
            self.error.emit(str(e))

    def _fix_requirements(self, req_file):
        """
        Removes strict version pins (==) and replaces with flexible (>=) or no version.
        This prevents version-not-found errors.
        """
        fixed_lines = []
        with open(req_file, "r") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    fixed_lines.append(line)
                    continue
                
                # Remove == version pins, keep >= or no version
                # e.g., "tensorflow==2.12.0" -> "tensorflow"
                # e.g., "numpy>=1.20" stays as is
                if "==" in line:
                    package_name = line.split("==")[0].strip()
                    fixed_lines.append(package_name)
                else:
                    fixed_lines.append(line)
        
        return "\n".join(fixed_lines)

class SandboxTab(QWidget):
    """
    Tab for running generated projects in a virtual environment before deployment.
    """
    sandbox_started = pyqtSignal()
    sandbox_stopped = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.process = None
        self.setup_worker = None
        self.venv_path = os.path.join(config.WORKSPACE_DIR, ".venv")
        self.current_port = config.SANDBOX_PORT
        self.setup_ui()


    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(20)
        
        title = QLabel("Sandbox Environment")
        title.setStyleSheet("font-size: 14pt; font-weight: bold;")
        layout.addWidget(title)
        
        desc = QLabel("Test your generated project in an isolated virtual environment before deploying.")
        desc.setStyleSheet("color: #8b949e; font-size: 10pt;")
        layout.addWidget(desc)
        
        # Status
        self.status_label = QLabel("Status: Idle")
        self.status_label.setStyleSheet("color: #60a5fa; font-weight: bold; font-size: 11pt;")
        layout.addWidget(self.status_label)
        
        # Progress Bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0)  # Indeterminate
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)
        
        # Controls
        controls = QHBoxLayout()
        
        self.entry_select = QComboBox()
        self.entry_select.addItems(["app.py", "main.py"])
        self.entry_select.setFixedWidth(200)
        controls.addWidget(QLabel("Entry Point:"))
        controls.addWidget(self.entry_select)
        
        controls.addStretch()
        
        self.start_btn = QPushButton("🚀 Start Sandbox")
        self.start_btn.setFixedHeight(40)
        self.start_btn.clicked.connect(self.start_sandbox)
        controls.addWidget(self.start_btn)
        
        self.stop_btn = QPushButton("🛑 Stop")
        self.stop_btn.setFixedHeight(40)
        self.stop_btn.setEnabled(False)
        self.stop_btn.clicked.connect(self.stop_sandbox)
        controls.addWidget(self.stop_btn)
        
        layout.addLayout(controls)
        
        # Log Output
        self.log_output = QTextEdit()
        self.log_output.setReadOnly(True)
        self.log_output.setStyleSheet("background-color: #0d1117; font-family: 'Consolas', monospace; font-size: 10pt;")
        layout.addWidget(self.log_output)
        
        # URL
        url_frame = QFrame()
        url_frame.setStyleSheet("background-color: #161b22; border: 1px solid #30363d; border-radius: 6px; padding: 10px;")
        url_layout = QHBoxLayout(url_frame)
        self.url_label = QLabel(f"http://localhost:{self.current_port}")
        self.url_label.setStyleSheet("color: #58a6ff; border: none; font-size: 10pt;")
        url_layout.addWidget(QLabel("Access URL:"))
        url_layout.addWidget(self.url_label)

        url_layout.addStretch()
        
        open_btn = QPushButton("Open in Browser")
        open_btn.clicked.connect(self.open_in_browser)
        url_layout.addWidget(open_btn)
        
        layout.addWidget(url_frame)

    def start_sandbox(self):
        if self.process and self.process.state() != QProcess.ProcessState.NotRunning:
            return
        if self.setup_worker and self.setup_worker.isRunning():
            return
            
        self.log_output.clear()
        self.append_log("--- Setting up Virtual Environment (Background) ---")
        self.status_label.setText("Status: Setting up venv...")
        self.start_btn.setEnabled(False)
        self.progress_bar.setVisible(True)
        
        # Run setup in background thread
        self.setup_worker = SandboxSetupWorker(self.venv_path, config.WORKSPACE_DIR)
        self.setup_worker.progress.connect(self.append_log)
        self.setup_worker.finished.connect(self._on_setup_complete)
        self.setup_worker.error.connect(self._on_setup_error)
        self.setup_worker.start()

    def _on_setup_complete(self, success):
        self.progress_bar.setVisible(False)
        if not success:
            self.start_btn.setEnabled(True)
            return
            
        # Start App
        self.append_log("--- Starting Application ---")
        self.status_label.setText("Status: Running")
        
        python_exe = os.path.join(self.venv_path, "Scripts", "python.exe") if os.name == "nt" else os.path.join(self.venv_path, "bin", "python")
        entry = self.entry_select.currentText()
        
        self.process = QProcess()
        self.process.setWorkingDirectory(config.WORKSPACE_DIR)
        self.process.readyReadStandardOutput.connect(self._handle_stdout)
        self.process.readyReadStandardError.connect(self._handle_stderr)
        self.process.finished.connect(self._on_finished)
        
        # Find available port
        self.current_port = find_available_port(config.SANDBOX_PORT)
        self.url_label.setText(f"http://localhost:{self.current_port}")
        self.append_log(f"Selected Port: {self.current_port}")
        
        self.process.start(python_exe, ["-m", "streamlit", "run", entry, "--server.port", str(self.current_port), "--server.headless", "true"])

        
        self.stop_btn.setEnabled(True)
        self.sandbox_started.emit()

    def _on_setup_error(self, error_msg):
        self.progress_bar.setVisible(False)
        self.append_log(f"ERROR: {error_msg}")
        self.status_label.setText("Status: Setup Failed")
        self.start_btn.setEnabled(True)

    def stop_sandbox(self):
        if self.process:
            self.append_log("--- Stopping Sandbox ---")
            self.process.terminate()
            if not self.process.waitForFinished(3000):
                self.process.kill()
        
        self.status_label.setText("Status: Stopped")
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.sandbox_stopped.emit()

    def _handle_stdout(self):
        data = self.process.readAllStandardOutput().data().decode(errors='ignore')
        self.append_log(data)

    def _handle_stderr(self):
        data = self.process.readAllStandardError().data().decode(errors='ignore')
        self.append_log(data)

    def _on_finished(self, exit_code):
        self.append_log(f"--- Process exited with code {exit_code} ---")
        self.status_label.setText("Status: Stopped")
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)

    def append_log(self, text):
        self.log_output.append(text.strip())
        self.log_output.verticalScrollBar().setValue(self.log_output.verticalScrollBar().maximum())

    def open_in_browser(self):
        import webbrowser
        webbrowser.open(f"http://localhost:{self.current_port}")

