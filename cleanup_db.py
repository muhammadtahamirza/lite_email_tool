import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    print("Error: DATABASE_URL not found in .env")
    exit(1)

if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)
elif DATABASE_URL.startswith("postgres+psycopg://"):
    DATABASE_URL = DATABASE_URL.replace("postgres+psycopg://", "postgresql+psycopg://", 1)

# If postgresql+psycopg:// is specified but psycopg (v3) is not installed, fall back to psycopg2
if DATABASE_URL.startswith("postgresql+psycopg://"):
    try:
        import psycopg  # noqa: F401
    except ImportError:
        DATABASE_URL = DATABASE_URL.replace("postgresql+psycopg://", "postgresql+psycopg2://", 1)

engine = create_engine(DATABASE_URL)

with engine.connect() as conn:
    print("Dropping old 'sheet_configs' table if it exists...")
    conn.execute(text("DROP TABLE IF EXISTS sheet_configs CASCADE;"))
    conn.commit()
    print("Successfully dropped 'sheet_configs'!")

    # Show remaining tables
    print("\nActive tables in your database:")
    res = conn.execute(text(
        "SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' ORDER BY table_name;"
    ))
    for row in res:
        print(f"  - {row[0]}")
