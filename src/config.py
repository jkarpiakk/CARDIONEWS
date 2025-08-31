from dotenv import load_dotenv
import os

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./articles.db")
MAILERLITE_API_KEY = os.getenv("MAILERLITE_API_KEY", "")
MAILERLITE_GROUP_ID = os.getenv("MAILERLITE_GROUP_ID", "")
BREVO_API_KEY = os.getenv("BREVO_API_KEY", "")
FROM_EMAIL = os.getenv("FROM_EMAIL", "newsletter@example.com")
FROM_NAME = os.getenv("FROM_NAME", "CardioDigest")
PUBMED_EMAIL = os.getenv("PUBMED_EMAIL", "")