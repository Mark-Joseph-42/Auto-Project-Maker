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
            
            # 1. Force kill git, streamlit and any processes locking the workspace
            try:
                subprocess.run(["taskkill", "/F", "/IM", "git.exe"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                
                # Search for any process using the workspace path
                abs_workspace = os.path.abspath(self.workspace_path).lower()
                for proc in psutil.process_iter(['pid', 'name', 'open_files', 'cmdline']):
                    try:
                        # Check cmdline for streamlit
                        cmdline = proc.info.get('cmdline')
                        if cmdline and "streamlit" in " ".join(cmdline).lower():
                             logger.info(f"JANITOR: Terminating streamlit process: {proc.info['pid']}")
                             proc.kill()
                             continue
                        
                        # Check open files for locks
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

            # 3. Aggressive Delete Loop
            retries = 5
            for i in range(retries):
                try:
                    # Try Python's shutil first with permission handler
                    def handle_remove_readonly(func, path, exc):
                        excvalue = exc[1]
                        if func in (os.rmdir, os.remove, os.unlink) and excvalue.errno == 5:
                            os.chmod(path, 0o777)
                            func(path)
                        else:
                            raise
                    
                    shutil.rmtree(self.workspace_path, ignore_errors=False, onerror=handle_remove_readonly)
                    logger.info("JANITOR: Workspace nuked successfully (shutil).")
                    break
                except Exception as e:
                    logger.warning(f"JANITOR: shutil failed ({e}). Trying Windows command line...")
                    
                    try:
                        # Fallback: Windows generic nuclear option
                        subprocess.run(["rmdir", "/s", "/q", self.workspace_path], shell=True, check=True)
                        if not os.path.exists(self.workspace_path):
                            logger.info("JANITOR: Workspace nuked successfully (rmdir).")
                            break
                    except Exception as cmd_e:
                         pass

                    if i < retries - 1:
                        logger.warning(f"JANITOR: Cleanup retry {i+1} in 3s...")
                        time.sleep(3)
                    else:
                        logger.error(f"JANITOR: FAILED to cleanup workspace after {retries} attempts.")
        else:
            logger.info("JANITOR: Workspace does not exist, nothing to clean.")

    def ensure_workspace_dir(self):
        if not os.path.exists(self.workspace_path):
            os.makedirs(self.workspace_path)
