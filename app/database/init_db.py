from sqlalchemy import text

from app.database.base import Base
from app.database.connection import engine
from app.models.reconciliation_run import ReconciliationRun
from app.models.transaction import Transaction

def create_tables():
    Base.metadata.create_all(bind=engine)

    with engine.connect() as connection:
        database = connection.execute(
            text("SELECT current_database()")
        ).scalar()

        print("Connected database:", database)

    print("Database tables created successfully!")


if __name__ == "__main__":
    create_tables()