import os
import logging
from dotenv import load_dotenv

# Base directory for JARVIS storage
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Application maps (unchanged)
APP_MAP = {
    "chrome": "chrome.exe",
    "edge": "msedge.exe",
    "microsoft edge": "msedge.exe",
    "msedge": "msedge.exe",
    "notepad": "notepad.exe",
    "calculator": "calc.exe",
    "calc": "calc.exe",
    "paint": "mspaint.exe",
    "mspaint": "mspaint.exe"
}

PROCESS_MAP = {
    "chrome": "chrome.exe",
    "edge": "msedge.exe",
    "microsoft edge": "msedge.exe",
    "msedge": "msedge.exe",
    "notepad": "notepad.exe",
    "calculator": "calc.exe",
    "calc": "calc.exe",
    "paint": "mspaint.exe",
    "mspaint": "mspaint.exe"
}

# Directory configurations
SCREENSHOT_DIR = os.path.join(BASE_DIR, "screenshots")
FILE_SANDBOX_DIR = os.path.join(BASE_DIR, "workspace_files")
LOG_FILE = os.path.join(BASE_DIR, "jarvis.log")

# Load the environment variables from the .env file
load_dotenv()
# Groq Cloud LLM Configuration
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = "llama-3.1-8b-instant"

# Wake word configuration
WAKE_WORD = "hello"