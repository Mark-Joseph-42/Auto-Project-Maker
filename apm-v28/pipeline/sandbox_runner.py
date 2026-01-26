"""
Sandbox Runner with pre-installed base venv for faster startup.
"""
import subprocess
import os
import sys
import logging
from PyQt6.QtCore import QProcess, pyqtSignal, QObject
import config
from core.port_utils import find_available_port

logger = logging.getLogger(__name__)

# Base packages to pre-install in sandbox venv
BASE_PACKAGES = [
    "streamlit",
    "pandas",
    "numpy",
    "scikit-learn",
    "plotly",
    "matplotlib",
    "altair",
    "pillow",
]


class SandboxRunner(QObject):
    """
    Runs the generated project in a sandbox.
    Uses a persistent base venv with pre-installed packages for faster startup.
    """
    output_received = pyqtSignal(str)
    finished = pyqtSignal(int)
    port_assigned = pyqtSignal(int)
    setup_progress = pyqtSignal(str)

    # Class-level flag to track if base venv is ready
    _base_venv_ready = False

    def __init__(self, workspace_path: str):
        super().__init__()
        self.workspace_path = workspace_path
        self.process = None
        
        # Base venv lives in .conductor directory (persistent across builds)
        self.base_venv_path = os.path.join(config.CONDUCTOR_DIR, "sandbox_venv")
        self.venv_python = os.path.join(self.base_venv_path, "Scripts", "python.exe")
        self.venv_pip = os.path.join(self.base_venv_path, "Scripts", "pip.exe")

    def start(self, script_name: str = "app.py"):
        if self.process and self.process.state() != QProcess.ProcessState.NotRunning:
            return False

        # Ensure base venv exists with pre-installed packages
        self._ensure_base_venv()

        # Install only project-specific delta requirements
        self._install_delta_requirements()

        # Launch Streamlit
        self.process = QProcess()
        self.process.setWorkingDirectory(self.workspace_path)
        self.process.readyReadStandardOutput.connect(self._handle_stdout)
        self.process.readyReadStandardError.connect(self._handle_stderr)
        self.process.finished.connect(self.finished.emit)

        # Find available port
        self.port = find_available_port(config.SANDBOX_PORT)
        self.port_assigned.emit(self.port)

        # Use base venv Python
        args = [
            "-m", "streamlit", "run", script_name,
            "--server.port", str(self.port),
            "--server.headless", "true"
        ]

        # Add workspace to PYTHONPATH so imports work
        env = QProcess.systemEnvironment()
        env.append(f"PYTHONPATH={self.workspace_path}")
        self.process.setEnvironment(env)

        logger.info(f"Starting Sandbox: {self.venv_python} {' '.join(args)}")
        self.process.start(self.venv_python, args)
        return True

    def stop(self):
        if self.process:
            self.process.terminate()
            if not self.process.waitForFinished(3000):
                self.process.kill()

    def _ensure_base_venv(self):
        """Create base venv with pre-installed packages if it doesn't exist."""
        if SandboxRunner._base_venv_ready and os.path.exists(self.venv_python):
            logger.info("Base venv already ready, skipping setup.")
            return

        if not os.path.exists(self.venv_python):
            self.setup_progress.emit("Creating sandbox environment...")
            logger.info(f"Creating base venv at {self.base_venv_path}")
            
            # Create venv
            subprocess.run(
                [sys.executable, "-m", "venv", self.base_venv_path],
                check=True
            )
            
            # Install base packages
            self.setup_progress.emit("Installing base packages (first-time only)...")
            logger.info(f"Installing base packages: {BASE_PACKAGES}")
            
            subprocess.run(
                [self.venv_pip, "install", "--upgrade", "pip"],
                capture_output=True
            )
            
            subprocess.run(
                [self.venv_pip, "install"] + BASE_PACKAGES,
                check=True
            )
            
            self.setup_progress.emit("Base environment ready!")
            logger.info("Base venv setup complete.")
        
        SandboxRunner._base_venv_ready = True

    def _install_delta_requirements(self):
        """Install only packages not already in base venv."""
        req_file = os.path.join(self.workspace_path, "requirements.txt")
        if not os.path.exists(req_file):
            return

        # Read project requirements
        with open(req_file, 'r') as f:
            project_reqs = {
                line.strip().split('>=')[0].split('==')[0].split('<')[0].lower()
                for line in f.readlines()
                if line.strip() and not line.startswith('#')
            }

        # Calculate delta (packages not in base)
        base_set = {pkg.lower() for pkg in BASE_PACKAGES}
        delta = project_reqs - base_set

        if delta:
            self.setup_progress.emit(f"Installing project packages: {', '.join(delta)}")
            logger.info(f"Installing delta requirements: {delta}")
            
            # Install only the delta packages
            subprocess.run(
                [self.venv_pip, "install"] + list(delta),
                cwd=self.workspace_path,
                capture_output=True
            )
        else:
            logger.info("No additional packages needed.")

    def _handle_stdout(self):
        data = self.process.readAllStandardOutput().data().decode()
        self.output_received.emit(data)

    def _handle_stderr(self):
        data = self.process.readAllStandardError().data().decode()
        self.output_received.emit(data)

    @classmethod
    def reset_base_venv(cls):
        """Force recreation of base venv on next run."""
        cls._base_venv_ready = False
