import subprocess
import os
import logging
from PyQt6.QtCore import QProcess, pyqtSignal, QObject

logger = logging.getLogger(__name__)

class SandboxRunner(QObject):
    """
    Runs the generated project in a sandbox.
    Uses PyQt6's QProcess for non-blocking execution and log streaming.
    """
    output_received = pyqtSignal(str)
    finished = pyqtSignal(int)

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

        cmd = "python"
        args = ["-m", "streamlit", "run", script_name, "--server.port", "8502", "--server.headless", "true"]
        
        logger.info(f"Starting Sandbox: {cmd} {' '.join(args)}")
        self.process.start(cmd, args)
        return True

    def stop(self):
        if self.process:
            self.process.terminate()
            if not self.process.waitForFinished(3000):
                self.process.kill()

    def _install_dependencies(self):
        req_file = os.path.join(self.workspace_path, "requirements.txt")
        if os.path.exists(req_file):
            logger.info("Installing dependencies...")
            subprocess.run(["pip", "install", "-r", "requirements.txt"], cwd=self.workspace_path)

    def _handle_stdout(self):
        data = self.process.readAllStandardOutput().data().decode()
        self.output_received.emit(data)

    def _handle_stderr(self):
        data = self.process.readAllStandardError().data().decode()
        self.output_received.emit(data)
