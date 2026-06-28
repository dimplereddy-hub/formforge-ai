"""Configuration settings for FormForge AI backend"""
import os
from pathlib import Path
from dotenv import load_dotenv


# Load environment variables from .env file
load_dotenv()

# Base directory
BASE_DIR = Path(__file__).resolve().parent.parent

# API Configuration
API_TITLE = "FormForge AI"
API_DESCRIPTION = "AI-powered form extraction using OCR and LLM"
API_VERSION = "1.0.0"

# Server Configuration
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", 8000))
DEBUG = os.getenv("DEBUG", "False").lower() == "true"
RELOAD = os.getenv("RELOAD", "False").lower() == "true"

# CORS Configuration
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:5173").split(",")
CORS_CREDENTIALS = True
CORS_METHODS = ["*"]
CORS_HEADERS = ["*"]

# Database Configuration
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./database/forms.db")
# Ensure sqlite:/// prefix for SQLite
if DATABASE_URL.startswith("sqlite:"):
    # Convert relative path to absolute if using sqlite
    if not ":///" in DATABASE_URL:
        DATABASE_URL = DATABASE_URL.replace("sqlite://", "sqlite:///")

# Folder Configuration
UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER", "uploads")
OUTPUT_FOLDER = os.getenv("OUTPUT_FOLDER", "output")
DATABASE_FOLDER = os.getenv("DATABASE_FOLDER", "database")

# Create full paths
UPLOAD_PATH = BASE_DIR / UPLOAD_FOLDER
OUTPUT_PATH = BASE_DIR / OUTPUT_FOLDER
DATABASE_PATH = BASE_DIR / DATABASE_FOLDER

# OCR Configuration
OCR_LANGUAGES = os.getenv("OCR_LANGUAGES", "en").split(",")
OCR_USE_ANGLE_CLS = os.getenv("OCR_USE_ANGLE_CLS", "True").lower() == "true"

# Allowed file extensions
ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "pdf", "bmp", "tiff", "tif"}
MAX_FILE_SIZE = int(os.getenv("MAX_FILE_SIZE", 50)) * 1024 * 1024  # 50MB default

# AI/Ollama Configuration
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "phi3:mini")
OLLAMA_TIMEOUT = int(os.getenv("OLLAMA_TIMEOUT", 120))

# Logging Configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
