import subprocess
import os
import logging
from PyQt6.QtCore import QProcess, pyqtSignal, QObject
import config
from core.port_utils import find_available_port


logger = logging.getLogger(__name__)

class SandboxRunner(QObject):
    """
    Runs the generated project in a sandbox.
    Uses PyQt6's QProcess for non-blocking execution and log streaming.
    """
    output_received = pyqtSignal(str)
    finished = pyqtSignal(int)
    port_assigned = pyqtSignal(int)


    def __init__(self, workspace_path: str):
        super().__init__()
        self.workspace_path = workspace_path
        self.process = None

    def start(self, script_name: str = "app.py"):
        if self.process and self.process.state() != QProcess.ProcessState.NotRunning:
            return False

        # Phase 1: Dependency Install
        self._install_dependencies()

        # Phase 2: Launch
        self.process = QProcess()
        self.process.setWorkingDirectory(self.workspace_path)
        self.process.readyReadStandardOutput.connect(self._handle_stdout)
        self.process.readyReadStandardError.connect(self._handle_stderr)
        self.process.finished.connect(self.finished.emit)

        # Find available port
        self.port = find_available_port(config.SANDBOX_PORT)
        self.port_assigned.emit(self.port)

        # Use venv Python if available, otherwise system Python
        venv_python = os.path.join(self.workspace_path, ".venv", "Scripts", "python.exe")
        cmd = venv_python if os.path.exists(venv_python) else "python"
        args = ["-m", "streamlit", "run", script_name, "--server.port", str(self.port), "--server.headless", "true"]

        
        logger.info(f"Starting Sandbox: {cmd} {' '.join(args)}")
        self.process.start(cmd, args)
        return True

    def stop(self):
        if self.process:
            self.process.terminate()
            if not self.process.waitForFinished(3000):
                self.process.kill()

    def _install_dependencies(self):
        """Install project-specific dependencies (streamlit and common libs are pre-installed in venv)."""
        req_file = os.path.join(self.workspace_path, "requirements.txt")
        if os.path.exists(req_file):
            # Use venv pip if available
            venv_pip = os.path.join(self.workspace_path, ".venv", "Scripts", "pip.exe")
            pip_cmd = venv_pip if os.path.exists(venv_pip) else "pip"
            logger.info("Installing project-specific dependencies...")
            subprocess.run([pip_cmd, "install", "-r", "requirements.txt"], cwd=self.workspace_path)

    def _handle_stdout(self):
        data = self.process.readAllStandardOutput().data().decode()
        self.output_received.emit(data)

    def _handle_stderr(self):
        data = self.process.readAllStandardError().data().decode()
        self.output_received.emit(data)
