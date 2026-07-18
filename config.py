import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """
    Application settings.
    Reads DATABASE_URL from environment variable (.env file).
    Falls back to SQLite if not set — perfect for local development.
   
    """
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "sqlite:///./payout_system.db"
    )


settings = Settings()
