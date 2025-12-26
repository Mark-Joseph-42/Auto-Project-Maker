import logging
import os
from research_agent.sandbox_runner import SandboxRunner

# Setup logging to see the output
logging.basicConfig(level=logging.INFO)

workspace = os.path.abspath("test_workspace")
os.makedirs(workspace, exist_ok=True)

# Create a dummy requirements file
with open(os.path.join(workspace, "requirements.txt"), "w") as f:
    f.write("yfinance\n")

# Create a dummy app.py
with open(os.path.join(workspace, "app.py"), "w") as f:
    f.write("import yfinance\nprint('yfinance imported successfully')\n")

runner = SandboxRunner(workspace)

print("Starting sandbox (this should trigger pip install)...")
if runner.start(is_streamlit=False):
    # Wait a bit for it to run
    time_waited = 0
    while runner.is_running() and time_waited < 10:
        import time
        time.sleep(1)
        time_waited += 1
    
    logs = runner.get_logs()
    print("LOGS:")
    print("".join(logs))
    runner.stop()
else:
    print("Failed to start sandbox.")

# Cleanup
# os.remove(os.path.join(workspace, "requirements.txt"))
# os.remove(os.path.join(workspace, "app.py"))
# os.rmdir(workspace)
