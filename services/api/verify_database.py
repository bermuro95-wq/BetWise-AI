
import asyncio

from sqlalchemy import inspect
from app.db.session import engine
from app.db.base import Base
import app.models


async def verify_database():
    print("Checking PostgreSQL database...")

    async with engine.connect() as connection:
        database_tables = await connection.run_sync(
            lambda sync_connection: inspect(sync_connection).get_table_names()
        )

    model_tables = sorted(Base.metadata.tables.keys())
    database_tables = sorted(database_tables)

    print("\nSQLAlchemy model tables:", len(model_tables))
    print("PostgreSQL database tables:", len(database_tables))

    missing_tables = sorted(set(model_tables) - set(database_tables))
    extra_tables = sorted(set(database_tables) - set(model_tables))

    if not missing_tables and not extra_tables:
        print("\nSUCCESS: All model tables exist in PostgreSQL!")
    else:
        print("\nTables missing from PostgreSQL:", missing_tables)
        print("Additional database tables:", extra_tables)

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(verify_database())
