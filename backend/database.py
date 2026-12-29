
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = "sqlite:///./transactions.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def update_database():
    with engine.connect() as connection:
        columns = [
            ("step", "INTEGER"),
            ("type", "VARCHAR"),
            ("nameOrig", "VARCHAR"),
            ("nameDest", "VARCHAR")
        ]

        existing_columns = [
            row[1] for row in
            connection.execute(text("PRAGMA table_info(transactions)"))
        ]

        for column_name, column_type in columns:
            if column_name not in existing_columns:
                connection.execute(
                    text(
                        f"ALTER TABLE transactions "
                        f"ADD COLUMN {column_name} {column_type}"
                    )
                )

        connection.commit()
