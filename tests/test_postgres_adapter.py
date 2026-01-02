import pytest
import pandas as pd
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from datacontracts.adapters.postgres import PostgresAdapter

# Connection parameters for test Postgres DB
DB_PARAMS = {
    "dbname": "postgres",
    "user": "postgres",
    "password": "psql",
    "host": "localhost",
    "port": 5432
}

# Sample schema
sample_schema = {
    "id": {"type": "INT", "nullable": False},
    "name": {"type": "TEXT", "nullable": True},
    "amount": {"type": "DECIMAL(10,2)", "nullable": False}
}

# Sample dataframe
sample_df = pd.DataFrame([
    {"id": 1, "name": "Alice", "amount": 10.50},
    {"id": 2, "name": "Bob", "amount": 25.00},
])


@pytest.fixture(scope="module")
def conn():
    # Connect to Postgres
    connection = psycopg2.connect(**DB_PARAMS)
    connection.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    yield connection
    connection.close()


@pytest.fixture
def adapter(conn):
    return PostgresAdapter(conn)


def test_table_creation_and_existence(adapter):
    table_name = "test_transactions"

    # Ensure table does not exist
    if adapter.table_exists(table_name):
        with adapter.conn.cursor() as cur:
            cur.execute(f"DROP TABLE public.{table_name}")
            adapter.conn.commit()

    # Table should not exist
    assert not adapter.table_exists(table_name)

    # Create table
    adapter.create_table(table_name, sample_schema)

    # Table should now exist
    assert adapter.table_exists(table_name)


def test_append_rows(adapter):
    table_name = "test_transactions"

    if not adapter.table_exists(table_name):
        adapter.create_table(table_name, sample_schema)

    adapter.append_rows(table_name, sample_df)

    with adapter.conn.cursor() as cur:
        cur.execute(f"SELECT COUNT(*) FROM public.{table_name}")
        count = cur.fetchone()[0]

    assert count == len(sample_df)



def test_append_empty_dataframe(adapter):
    table_name = "test_transactions"

    if not adapter.table_exists(table_name):
        adapter.create_table(table_name, sample_schema)

    empty_df = pd.DataFrame(columns=["id", "name", "amount"])
    adapter.append_rows(table_name, empty_df)

    with adapter.conn.cursor() as cur:
        cur.execute(f"SELECT COUNT(*) FROM public.{table_name}")
        count = cur.fetchone()[0]

    assert count >= 0


def test_create_existing_table_raises(adapter):
    table_name = "test_transactions"

    if not adapter.table_exists(table_name):
        adapter.create_table(table_name, sample_schema)

    with pytest.raises(ValueError):
        adapter.create_table(table_name, sample_schema)

