import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "skillsphere-default-secret-key-prod")
    COGNODB_URI = os.getenv("COGNODB_URI", "").strip()
    COGNODB_USER = os.getenv("COGNODB_USER", "cognodb").strip()
    COGNODB_PASSWORD = os.getenv("COGNODB_PASSWORD", "").strip()
    FLASK_ENV = os.getenv("FLASK_ENV", "development")
    PORT = int(os.getenv("PORT", 5000))

