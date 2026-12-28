
import os

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://user:password@localhost:5432/microblog",
)

MEDIA_DIR = os.getenv("MEDIA_DIR", "uploads")
