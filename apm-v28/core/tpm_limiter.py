import time
import logging

logger = logging.getLogger(__name__)

class TPMLimiter:
    """
    Manages TPM limits and triggers checkpoints when approaching thresholds.
    """
    def __init__(self, limit=15000, checkpoint_threshold=12000):
        self.limit = limit
        self.checkpoint_threshold = checkpoint_threshold
        self.tokens_used = 0
        self.window_start = time.time()

    def check_and_wait(self, estimated_tokens: int, on_checkpoint=None):
        current_time = time.time()
        elapsed = current_time - self.window_start
        
        # Reset window if minute passed
        if elapsed > 60:
            self.tokens_used = 0
            self.window_start = current_time
            elapsed = 0
            
        # Check if approaching checkpoint threshold
        if self.tokens_used + estimated_tokens > self.checkpoint_threshold:
            if on_checkpoint:
                logger.info(f"TPM Limiter: Triggering checkpoint at {self.tokens_used} tokens.")
                on_checkpoint()
                
        # Check if addition would exceed hard limit
        if self.tokens_used + estimated_tokens > self.limit:
            wait_time = int(61 - elapsed)
            logger.warning(f"TPM Limit Reached ({self.tokens_used}/{self.limit}). Waiting {wait_time}s...")
            
            # Use chunks of sleep to remain responsive if needed (though here it's blocking)
            time.sleep(wait_time)
            
            # Reset after wait
            self.tokens_used = 0
            self.window_start = time.time()
            
    def add_usage(self, token_count: int):
        self.tokens_used += token_count
        
    def get_usage(self):
        # Reset if window passed without check_and_wait call
        if time.time() - self.window_start > 60:
            self.tokens_used = 0
            self.window_start = time.time()
        return self.tokens_used
