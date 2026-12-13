
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

# Read database credentials from .env
from pathlib import Path

import test_connection

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")
password = os.getenv("DB_PASSWORD")

print("Password loaded:", bool(password))
print("Database:", os.getenv("DB_NAME"))

db_url = URL.create(
    drivername="postgresql+psycopg",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", "5432")),
    database=os.getenv("DB_NAME"),
)

# Create database connection engine
engine = create_engine(db_url)

# Test the connection
with engine.connect() as connection:
    result = connection.execute(
        text("SELECT current_database(), current_user;")
    )

    for row in result:
        print("Database:", row[0])
        print("Connected as:", row[1])

print("Connection successful!")