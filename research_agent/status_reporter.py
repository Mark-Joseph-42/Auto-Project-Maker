import json
import os
import time

class StatusReporter:
    def __init__(self, status_file: str = "c:/agent/dashboard/status.json"):
        self.status_file = status_file
        # Ensure dir exists
        os.makedirs(os.path.dirname(status_file), exist_ok=True)
        # Init file if not exists
        if not os.path.exists(status_file):
            self.update("Idle", "Agent initialized.")

    def update(self, phase: str, message: str, tpm_usage: int = 0, tpm_limit: int = 15000):
        """
        Updates the status file with current phase, message, and timestamp.
        """
        data = {
            "phase": phase,
            "message": message,
            "timestamp": time.time(),
            "time_string": time.strftime("%H:%M:%S"),
            "tpm_usage": tpm_usage,
            "tpm_limit": tpm_limit
        }
        try:
            with open(self.status_file, "w", encoding='utf-8') as f:
                json.dump(data, f)
        except Exception:
            pass # Silent fail to avoid crashing the agent loop
