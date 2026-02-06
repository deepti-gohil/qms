import os

from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is not set. Add it to .env.")

EVIDENCE_STORAGE_DIR = os.getenv("EVIDENCE_STORAGE_DIR", "./data/evidence")
