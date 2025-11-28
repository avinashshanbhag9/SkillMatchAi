# config.py
import os
from dotenv import load_dotenv  # <<< ADD THIS LINE

load_dotenv()  # <<< ADD THIS LINE TO LOAD THE .ENV FILE

class Config:
    """Set Flask configuration from environment variables."""

    # General Config
    SECRET_KEY = os.environ.get('SECRET_KEY', 'a_very_secret_key')

    # Database
    MONGO_URI = os.environ.get('MONGO_URI')

    # AI Configuration
    GOOGLE_API_KEY = os.environ.get('GOOGLE_API_KEY')