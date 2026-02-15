# Configuration module to manage application settings

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Setup paths
BASE_DIR=Path(__file__).resolve().parent.parent
UPLOADS_DIR=BASE_DIR/"uploads"
DATA_DIR=BASE_DIR/"data"

# Check if directories exist and if not create one
UPLOADS_DIR.mkdir(exist_ok=True)
DATA_DIR.mkdir(exist_ok=True)

# Retrieve API Keys from environment variables
OPENAI_API_KEY=os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY is not set in environment variables.")

# Check if API Key is a path to a file and if so read the key from the file
if OPENAI_API_KEY and Path(OPENAI_API_KEY).exists():
    with open(OPENAI_API_KEY, "r") as file:
        OPENAI_API_KEY=file.read().strip()

# Configure Model Parameters
OPENAI_MODEL=os.getenv("OPENAI_MODEL","gpt-3.5-turbo")
EMBEDDING_MODEL=os.getenv("EMBEDDING_MODEL","text-embedding-ada-002")

# MySQL Database Configuration
MYSQL_HOST=os.getenv("MYSQL_HOST", "localhost")
MYSQL_USER=os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD=os.getenv("MYSQL_PASSWORD")
MYSQL_DATABASE=os.getenv("MYSQL_DATABASE", "retail_db")
MYSQL_PORT=int(os.getenv("MYSQL_PORT", "3306"))

if not MYSQL_PASSWORD:
    raise ValueError("MYSQL_PASSWORD is not set in environment variables.")

# Retrieval Confirugration
TOP_K_RESULTS= 4

# Vector Store Configuration
VECTOR_STORE_PATH=DATA_DIR/"vector_store"
