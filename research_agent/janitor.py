import shutil
import os
import logging
import psutil

logger = logging.getLogger(__name__)

class Janitor:
    """
    Handles ensuring the agent stays within disk usage limits and cleans up workspaces.
    """
    
    def __init__(self, workspace_path: str, max_usage_gb: int = 10):
        self.workspace_path = workspace_path
        self.max_usage_gb = max_usage_gb
        self.managed_pids = set() # Track processes started by this session

    def register_process(self, pid: int):
        """Registers a PID for automated cleanup."""
        if pid:
            self.managed_pids.add(pid)
            logger.info(f"JANITOR: Registered process {pid} for management.")

    def check_disk_space(self):
        """
        Checks if the current disk usage exceeds the limit.
        Returns True if safe, False if space is critical.
        """
        # Check free space on the drive where workspace resides
        try:
            target_for_usage = self.workspace_path
            if not os.path.exists(target_for_usage):
                # If workspace doesn't exist, check parent or current drive
                target_for_usage = os.path.dirname(os.path.abspath(target_for_usage))
            
            total, used, free = shutil.disk_usage(target_for_usage)
            # Convert to GB
            free_gb = free / (1024**3)
            
            logger.info(f"Disk Check: {free_gb:.2f} GB free on target drive.")
            
            # This is a bit interpretation-heavy. 
            # "A hard 10GB storage limit" usually means the agent shouldn't USE more than 10GB.
            # But we can also check if we have enough space to operate.
            
            # Let's check the size of the workspace itself
            workspace_size = 0
            if os.path.exists(self.workspace_path):
                workspace_size = self.get_directory_size(self.workspace_path)
            
            workspace_gb = workspace_size / (1024**3)
            
            if workspace_gb > self.max_usage_gb:
                logger.warning(f"CRITICAL: Workspace size ({workspace_gb:.2f} GB) exceeds limit ({self.max_usage_gb} GB).")
                return False
                
            return True
        except Exception as e:
            logger.error(f"Failed to check disk space: {e}")
            return False

    def get_directory_size(self, start_path):
        total_size = 0
        for dirpath, dirnames, filenames in os.walk(start_path):
            for f in filenames:
                fp = os.path.join(dirpath, f)
                # skip if it is symbolic link
                if not os.path.islink(fp):
                    total_size += os.path.getsize(fp)
        return total_size

    def cleanup_workspace(self):
        """
        Deletes the entire workspace directory. 
        Must be called after successful GitHub push.
        """
        logger.info(f"JANITOR: Initiating cleanup of {self.workspace_path}...")
        if os.path.exists(self.workspace_path):
            import time
            import subprocess
            
            # 1. Force kill git, managed PIDs, and any processes locking the workspace
            try:
                subprocess.run(["taskkill", "/F", "/IM", "git.exe"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                
                # Kill tracked processes first
                for pid in list(self.managed_pids):
                    try:
                        p = psutil.Process(pid)
                        logger.info(f"JANITOR: Explicitly terminating managed process {pid} ({p.name()})")
                        p.kill()
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        pass
                    self.managed_pids.discard(pid)

                # Then search for any remaining process using the workspace path
                abs_workspace = os.path.abspath(self.workspace_path).lower()
                current_pid = os.getpid()
                
                for proc in psutil.process_iter(['pid', 'name', 'open_files', 'cmdline', 'cwd']):
                    try:
                        # 1. Never kill ourselves
                        if proc.info['pid'] == current_pid:
                            continue
                            
                        # 2. Check CWD (Current Working Directory)
                        # This is the most common reason for [WinError 32] on directories
                        proc_cwd = proc.info.get('cwd')
                        if proc_cwd and proc_cwd.lower().startswith(abs_workspace):
                            logger.info(f"JANITOR: Killing process {proc.info['pid']} ({proc.info['name']}) because its CWD is inside the workspace.")
                            proc.kill()
                            continue

                        # 3. Check cmdline for streamlit targeting the workspace
                        cmdline = proc.info.get('cmdline')
                        if cmdline and any("streamlit" in arg.lower() for arg in cmdline):
                             cmd_str = " ".join(cmdline).lower()
                             
                             # ONLY kill if it mentions our workspace OR looks like a sandbox
                             is_in_workspace = abs_workspace in cmd_str
                             is_sandbox_port = "--server.port 8502" in cmd_str # Our hardcoded sandbox port
                             
                             if is_in_workspace or is_sandbox_port:
                                 logger.info(f"JANITOR: Terminating rogue sandbox streamlit process: {proc.info['pid']}")
                                 proc.kill()
                                 continue
                        
                        # 4. Check open files for locks
                        open_files = proc.info.get('open_files')
                        if open_files:
                            for f in open_files:
                                if f.path.lower().startswith(abs_workspace):
                                    logger.info(f"JANITOR: Killing process {proc.info['pid']} ({proc.info['name']}) locking {f.path}")
                                    proc.kill()
                                    break
                    except (psutil.NoSuchProcess, psutil.AccessDenied, Exception):
                        pass
            except Exception as e:
                logger.warning(f"JANITOR: Lock detection failed: {e}")
            
            # 2. Python-level GC to release internal handles
            import gc
            gc.collect()

            # 3. Aggressive Delete Loop (v27.1: Rename-before-Delete Strategy)
            import datetime
            trash_path = f"{self.workspace_path}_trash_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            try:
                if os.path.exists(self.workspace_path):
                    os.rename(self.workspace_path, trash_path)
                    logger.info(f"JANITOR: Workspace renamed to {trash_path} to bypass locks.")
            except Exception as e:
                logger.warning(f"JANITOR: Initial rename failed ({e}). Proceeding with direct delete attempt.")
                trash_path = self.workspace_path # Fallback to direct delete

            if not os.path.exists(trash_path):
                return # Already gone or rename worked and we're done for now

            retries = 3
            for i in range(retries):
                try:
                    # Try Python's shutil first with permission handler
                    def handle_remove_readonly(func, path, exc):
                        import stat
                        try:
                            os.chmod(path, stat.S_IWRITE)
                            func(path)
                        except Exception:
                            pass
                    
                    if trash_path == self.workspace_path:
                        # If rename failed, try to delete children individually
                        logger.info("JANITOR: Performing granular deletion of workspace contents.")
                        for item in os.listdir(self.workspace_path):
                            item_path = os.path.join(self.workspace_path, item)
                            try:
                                if os.path.isdir(item_path):
                                    shutil.rmtree(item_path, ignore_errors=False, onerror=handle_remove_readonly)
                                else:
                                    os.chmod(item_path, stat.S_IWRITE)
                                    os.remove(item_path)
                            except Exception as e:
                                logger.warning(f"JANITOR: Could not delete {item}: {e}")
                    else:
                        shutil.rmtree(trash_path, ignore_errors=False, onerror=handle_remove_readonly)
                    
                    logger.info(f"JANITOR: {trash_path} nuked successfully.")
                    break
                except Exception as e:
                    logger.warning(f"JANITOR: Cleanup attempt {i+1} failed: {e}")
                    if i < retries - 1:
                        time.sleep(1)
                    else:
                        logger.error(f"JANITOR: FAILED to nuke {trash_path}. Check for manual CWD locks.")
        else:
            logger.info("JANITOR: Workspace does not exist, nothing to clean.")

    def ensure_workspace_dir(self):
        if not os.path.exists(self.workspace_path):
            os.makedirs(self.workspace_path)
