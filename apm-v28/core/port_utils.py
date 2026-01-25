import socket
import logging

logger = logging.getLogger(__name__)

def is_port_available(port: int) -> bool:
    """Check if a port is available on all interfaces."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind(("", port))  # Bind to all interfaces (0.0.0.0)
            return True
        except socket.error:
            return False


def find_available_port(start_port: int, max_attempts: int = 10) -> int:
    """Find the next available port starting from start_port."""
    for port in range(start_port, start_port + max_attempts):
        if is_port_available(port):
            logger.info(f"Found available port: {port}")
            return port
        logger.warning(f"Port {port} is in use, trying next...")
    
    logger.error(f"Could not find an available port after {max_attempts} attempts starting from {start_port}.")
    return start_port  # Fallback to start_port and let the app fail gracefully
