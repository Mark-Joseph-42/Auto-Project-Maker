import os
from dotenv import load_dotenv

load_dotenv()

# Project Info
APP_NAME = "Auto-Project-Maker v28.0"
VERSION = "28.0.0"

# Paths
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
WORKSPACE_DIR = os.path.join(ROOT_DIR, "cloud_workspace")
CONDUCTOR_DIR = os.path.join(ROOT_DIR, ".conductor")
CHECKPOINT_DIR = os.path.join(CONDUCTOR_DIR, "checkpoints")

# API Config
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

# Agent Config
PRIMARY_MODEL = "gemma-3-27b-it"
TPM_LIMIT = 15000
TPM_CHECKPOINT_THRESHOLD = 12000

# UI Config
THEME_FILE = os.path.join(ROOT_DIR, "ui", "styles", "dark_theme.qss")
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 800

# Sandbox Config
SANDBOX_PORT = 8502
