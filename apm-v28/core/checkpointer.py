import os
import json
import logging

logger = logging.getLogger(__name__)

class Checkpointer:
    """
    Handles state persistence for recovery after TPM cooldowns or failures.
    """
    def __init__(self, checkpoint_dir: str):
        self.checkpoint_dir = checkpoint_dir
        os.makedirs(self.checkpoint_dir, exist_ok=True)

    def save_checkpoint(self, checkpoint_id: str, data: dict):
        """Saves current state to a JSON file."""
        path = os.path.join(self.checkpoint_dir, f"{checkpoint_id}.json")
        try:
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=4)
            logger.info(f"Checkpoint saved: {checkpoint_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to save checkpoint {checkpoint_id}: {e}")
            return False

    def load_checkpoint(self, checkpoint_id: str) -> dict:
        """Loads state from a JSON file."""
        path = os.path.join(self.checkpoint_dir, f"{checkpoint_id}.json")
        if not os.path.exists(path):
            return {}
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load checkpoint {checkpoint_id}: {e}")
            return {}

    def list_checkpoints(self) -> list:
        """Returns a list of all available checkpoints."""
        return [f.replace('.json', '') for f in os.listdir(self.checkpoint_dir) if f.endswith('.json')]
