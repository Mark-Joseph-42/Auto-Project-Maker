import os
import shutil
import logging
import subprocess
import stat

logger = logging.getLogger(__name__)

def force_remove_readonly(func, path, exc_info):
    """Error handler for shutil.rmtree to handle read-only files on Windows."""
    os.chmod(path, stat.S_IWRITE)
    func(path)

class FileManager:
    def __init__(self, workspace_path: str):
        self.workspace_path = workspace_path
        os.makedirs(self.workspace_path, exist_ok=True)

    def clear_workspace(self):
        """Aggressively clears the workspace, handling Windows file locks."""
        if not os.path.exists(self.workspace_path):
            return
            
        # Strategy 1: Try standard rmtree with error handler
        for filename in os.listdir(self.workspace_path):
            file_path = os.path.join(self.workspace_path, filename)
            try:
                if os.path.isfile(file_path) or os.path.islink(file_path):
                    os.unlink(file_path)
                elif os.path.isdir(file_path):
                    # Special handling for .git folder which often has locks
                    if filename == ".git":
                        self._force_delete_git(file_path)
                    else:
                        shutil.rmtree(file_path, onerror=force_remove_readonly)
            except Exception as e:
                logger.warning(f"Failed to delete {file_path}: {e}")
                # Strategy 2: Use Windows cmd to force delete
                self._windows_force_delete(file_path)

    def _force_delete_git(self, git_path):
        """Special handling for .git folder which has read-only files."""
        try:
            # Remove read-only attributes recursively
            for root, dirs, files in os.walk(git_path):
                for d in dirs:
                    os.chmod(os.path.join(root, d), stat.S_IRWXU)
                for f in files:
                    os.chmod(os.path.join(root, f), stat.S_IRWXU)
            shutil.rmtree(git_path)
        except Exception as e:
            logger.warning(f"Force delete .git failed: {e}. Trying Windows cmd...")
            self._windows_force_delete(git_path)

    def _windows_force_delete(self, path):
        """Use Windows cmd to force delete stubborn files/folders."""
        try:
            if os.path.isdir(path):
                # /s = recursive, /q = quiet
                subprocess.run(["cmd", "/c", "rmdir", "/s", "/q", path], 
                             capture_output=True, check=False)
            else:
                subprocess.run(["cmd", "/c", "del", "/f", "/q", path], 
                             capture_output=True, check=False)
        except Exception as e:
            logger.error(f"Windows force delete failed for {path}: {e}")

    def write_file(self, filename: str, content: str):
        filepath = os.path.join(self.workspace_path, filename)
        dir_path = os.path.dirname(filepath)
        if dir_path:
            os.makedirs(dir_path, exist_ok=True)
        try:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)
            return True
        except Exception as e:
            logger.error(f"Failed to write file {filename}: {e}")
            return False

    def list_files(self):
        files = []
        for root, _, filenames in os.walk(self.workspace_path):
            for f in filenames:
                rel_path = os.path.relpath(os.path.join(root, f), self.workspace_path)
                files.append(rel_path)
        return sorted(files)
