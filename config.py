import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # Telegram
    BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")
    ADMIN_IDS: list[int] = [
        int(x.strip())
        for x in os.getenv("ADMIN_IDS", "").split(",")
        if x.strip().isdigit()
    ]

    # API
    API_HOST: str = os.getenv("API_HOST", "0.0.0.0")
    # Railway uses PORT env variable, fallback to API_PORT for local dev
    API_PORT: int = int(os.getenv("PORT", os.getenv("API_PORT", "8080")))

    # Database
    DATABASE_PATH: str = os.getenv("DATABASE_PATH", "licenses.db")

    # Limits
    MAX_REQUESTS_PER_MINUTE: int = int(os.getenv("MAX_REQUESTS_PER_MINUTE", "60"))

    # License types config
    LICENSE_TYPES: dict = {
        "trial": {"max_profiles": 2, "default_days": 7},
        "basic": {"max_profiles": 5, "default_days": 30},
        "pro": {"max_profiles": 20, "default_days": 30},
        "enterprise": {"max_profiles": 999, "default_days": 30},
    }


config = Config()
