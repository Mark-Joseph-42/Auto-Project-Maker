import os
import json
import time
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class Conductor:
    """
    The Central State Manager (Directive v25.0).
    Manages `.conductor/` persistence layer for context awareness.
    """
    
    def __init__(self, root_path: str):
        self.root_path = root_path
        self.conductor_dir = os.path.join(root_path, ".conductor")
        self.config_file = os.path.join(self.conductor_dir, "config.json")
        self.context_dir = os.path.join(self.conductor_dir, "context")
        self.tracks_dir = os.path.join(self.conductor_dir, "tracks")
        self.history_file = os.path.join(self.conductor_dir, "history.log")
        
        self._ensure_dirs()

    def _ensure_dirs(self):
        os.makedirs(self.conductor_dir, exist_ok=True)
        os.makedirs(self.context_dir, exist_ok=True)
        os.makedirs(self.tracks_dir, exist_ok=True)

    def setup(self, github_user: str, github_repo: str):
        """
        /conductor:setup
        Initializes the environment with user identity.
        """
        config = {
            "github_user": github_user,
            "github_repo": github_repo,
            "last_updated": time.time()
        }
        with open(self.config_file, "w") as f:
            json.dump(config, f, indent=4)
        self.log_activity(f"Setup complete for {github_user}/{github_repo}")

    def new_track(self, name: str = None) -> str:
        """
        /conductor:newTrack
        Creates a new development unit (track).
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        track_id = f"track_{timestamp}"
        if name:
            track_id += f"_{name}"
            
        track_path = os.path.join(self.tracks_dir, track_id)
        os.makedirs(track_path, exist_ok=True)
        
        # Initialize track status
        status = {
            "id": track_id,
            "status": "planned",
            "created_at": time.time(),
            "phases": {
                "strategist": "pending",
                "assembly": "pending",
                "verification": "pending"
            }
        }
        with open(os.path.join(track_path, "status.json"), "w") as f:
            json.dump(status, f, indent=4)
            
        self.log_activity(f"Created new track: {track_id}")
        return track_id

    def update_context(self, filename: str, content: str):
        """
        Writes to .conductor/context/ (e.g., product.md)
        """
        filepath = os.path.join(self.context_dir, filename)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        self.log_activity(f"Updated context: {filename}")

    def get_context(self, filename: str) -> str:
        filepath = os.path.join(self.context_dir, filename)
        if os.path.exists(filepath):
            with open(filepath, "r", encoding="utf-8") as f:
                return f.read()
        return ""

    def write_track_file(self, track_id: str, filename: str, content: str):
        """
        Writes to .conductor/tracks/{id}/ (e.g., spec.md)
        """
        track_path = os.path.join(self.tracks_dir, track_id)
        if not os.path.exists(track_path):
            logger.warning(f"Track {track_id} not found.")
            return

        filepath = os.path.join(track_path, filename)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        self.log_activity(f"Updated track {track_id}: {filename}")

    def update_track_status(self, track_id: str, phase: str, status: str):
        track_path = os.path.join(self.tracks_dir, track_id)
        status_file = os.path.join(track_path, "status.json")
        
        if os.path.exists(status_file):
            with open(status_file, "r") as f:
                data = json.load(f)
            
            data["phases"][phase] = status
            data["last_updated"] = time.time()
            
            with open(status_file, "w") as f:
                json.dump(data, f, indent=4)

    def log_activity(self, message: str):
        timestamp = datetime.now().strftime("[%Y-%m-%d %H:%M:%S]")
        with open(self.history_file, "a", encoding="utf-8") as f:
            f.write(f"{timestamp} {message}\n")

    def get_active_track(self):
        """
        Returns the most recently modified track.
        """
        try:
            tracks = [d for d in os.listdir(self.tracks_dir) if os.path.isdir(os.path.join(self.tracks_dir, d))]
            if not tracks:
                return None
            full_paths = [os.path.join(self.tracks_dir, d) for d in tracks]
            latest_track = max(full_paths, key=os.path.getmtime)
            return os.path.basename(latest_track)
        except Exception:
            return None

    def get_history(self) -> list:
        """
        Returns a list of all tracks with their status.
        """
        history = []
        try:
            tracks = [d for d in os.listdir(self.tracks_dir) if os.path.isdir(os.path.join(self.tracks_dir, d))]
            for tid in tracks:
                status = self.get_track_data(tid).get("status_json", {})
                history.append({
                    "id": tid,
                    "name": tid.replace("track_", ""),
                    "status": status.get("status", "unknown"),
                    "created_at": status.get("created_at", 0),
                    "phases": status.get("phases", {})
                })
            # Sort by created_at desc
            history.sort(key=lambda x: x["created_at"], reverse=True)
        except Exception as e:
            logger.error(f"Failed to get history: {e}")
        return history

    def get_track_data(self, track_id: str) -> dict:
        """
        Loads all persistent data for a track.
        """
        track_path = os.path.join(self.tracks_dir, track_id)
        data = {"id": track_id}
        
        if os.path.exists(track_path):
            # Load Status
            status_file = os.path.join(track_path, "status.json")
            if os.path.exists(status_file):
                with open(status_file, "r") as f:
                    data["status_json"] = json.load(f)
            
            # Load Common Files
            for filename in ["spec.md", "plan.md", "tech-stack.md"]:
                filepath = os.path.join(track_path, filename)
                if os.path.exists(filepath):
                    with open(filepath, "r", encoding="utf-8") as f:
                        data[filename.replace(".", "_")] = f.read()
                        
        return data
