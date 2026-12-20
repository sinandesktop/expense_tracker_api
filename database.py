from sqlalchemy import create_engine
from models import Base
from sqlalchemy.orm import sessionmaker
database_url = "sqlite:///expense_tracker.db"
engine = create_engine(database_url)
SessionLocal=sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)
Base.metadata.create_all(bind=engine)
with engine.connect() as connection:
    print("Database connection established successfully.")
    print("Database tables created successfully.")


def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()