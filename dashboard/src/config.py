import os
from dotenv import load_dotenv

load_dotenv()

APP_TITLE = "Student Performance Dashboard"
DATA_PATH = "./data/student.csv"
DEFAULT_PASSWORD = "MACSS"
OPENAI_MODEL = "gpt-4o"


def get_app_password() -> str:
    return os.getenv("APP_PASSWORD", DEFAULT_PASSWORD)


def get_openai_api_key() -> str | None:
    return os.getenv("OPENAI_API_KEY")
