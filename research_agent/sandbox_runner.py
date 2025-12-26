import subprocess
import os
import threading
import queue
import time
import logging

logger = logging.getLogger(__name__)

class SandboxRunner:
    """
    Manages subprocess execution for generated projects.
    Captures stdout/stderr in real-time.
    """
    def __init__(self, workspace_path: str, janitor=None):
        self.workspace_path = workspace_path
        self.janitor = janitor
        self.process = None
        self.output_queue = queue.Queue()
        self.stop_event = threading.Event()
        self._thread = None

    def start(self, script_name: str = "app.py", is_streamlit: bool = True):
        """Starts the process (either streamlit or plain python)."""
        # Phase 4: Auto-Dependency Sync (v27.0)
        self.install_dependencies()

        if self.process and self.process.poll() is None:
            logger.warning("Process already running. Stop it first.")
            return False

        cmd = []
        if is_streamlit:
            # streamlit run cloud_workspace/app.py --server.port 8502
            cmd = ["python", "-m", "streamlit", "run", script_name, "--server.port", "8502", "--server.headless", "true"]
        else:
            cmd = ["python", script_name]

        try:
            # We must use the workspace as CWD
            self.process = subprocess.Popen(
                cmd,
                cwd=self.workspace_path,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == 'nt' else 0
            )
            
            # Architecture v27.0: Register with Janitor for cleanup
            if self.janitor:
                self.janitor.register_process(self.process.pid)
            
            self.stop_event.clear()
            self._thread = threading.Thread(target=self._read_output, daemon=True)
            self._thread.start()
            
            logger.info(f"Sandbox started: {' '.join(cmd)}")
            return True
        except Exception as e:
            logger.error(f"Failed to start sandbox: {e}")
            return False

    def _read_output(self):
        """Reads output from the process and puts it in a queue."""
        while self.process and self.process.poll() is None and not self.stop_event.is_set():
            line = self.process.stdout.readline()
            if line:
                self.output_queue.put(line)
            else:
                time.sleep(0.1)
        
        # Capture remaining output
        if self.process and self.process.stdout:
            for line in self.process.stdout:
                self.output_queue.put(line)

    def get_logs(self, max_lines: int = 100) -> list:
        """Retrieves accumulated logs from the queue."""
        logs = []
        try:
            while not self.output_queue.empty() and len(logs) < max_lines:
                logs.append(self.output_queue.get_nowait())
        except queue.Empty:
            pass
        return logs

    def stop(self):
        """Terminates the running process."""
        self.stop_event.set()
        if self.process:
            logger.info("Stopping sandbox process...")
            try:
                # On Windows, we might need a more aggressive kill for process groups
                if os.name == 'nt':
                    subprocess.run(["taskkill", "/F", "/T", "/PID", str(self.process.pid)], capture_output=True)
                else:
                    self.process.terminate()
                    self.process.wait(timeout=5)
            except Exception as e:
                logger.warning(f"Error during sandbox termination: {e}")
                if self.process:
                    self.process.kill()
            
            self.process = None
        
        if self._thread:
            self._thread.join(timeout=2)
            self._thread = None

    def is_running(self) -> bool:
        return self.process is not None and self.process.poll() is None

    def install_dependencies(self):
        """Installs project dependencies from requirements.txt."""
        req_file = os.path.join(self.workspace_path, "requirements.txt")
        if os.path.exists(req_file):
            logger.info(f"SANDBOX: Installing dependencies from {req_file}")
            try:
                # Use --no-cache-dir to avoid some common pip issues in restricted envs
                # but might be slow, so let's stick to standard for now.
                result = subprocess.run(
                    ["pip", "install", "-r", "requirements.txt"],
                    cwd=self.workspace_path,
                    capture_output=True,
                    text=True,
                    check=False
                )
                if result.returncode != 0:
                    logger.warning(f"SANDBOX: pip install failed: {result.stderr}")
                else:
                    logger.info("SANDBOX: Dependencies installed successfully.")
            except Exception as e:
                logger.error(f"SANDBOX: Error running pip install: {e}")
        else:
            logger.info("SANDBOX: No requirements.txt found, skipping dependency install.")
