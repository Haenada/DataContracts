import pytest
import pandas as pd
from datacontracts.adapters.postgres import PostgresAdapter
from datacontracts.metadata.store import MetadataStore
from datacontracts.publishing.publish import publish_dataset
from datacontracts.publishing.append import append_data
from datacontracts.publishing.deprecate import deprecate_dataset
from datacontracts.exceptions import BreakingSchemaChange, ImmutableDatasetError
import psycopg2

DB_PARAMS = {
    "dbname": "postgres",
    "user": "postgres",
    "password": "psql",
    "host": "localhost",
    "port": 5432
}

sample_schema_v1 = {
    "id": {"type": "INT", "nullable": False},
    "name": {"type": "TEXT", "nullable": True},
}

sample_schema_v2_nonbreaking = {
    "id": {"nullable": False, "type": "INT"},
    "name": {"nullable": True, "type": "TEXT"},
    "amount": {"nullable": True, "type": "DECIMAL(10,2)"},
}

sample_schema_v2_breaking = {
    "id": {"type": "BIGINT", "nullable": False,},
    "name": {"type": "TEXT", "nullable": False,},
}

sample_df = pd.DataFrame([
    {"id": 1, "name": "Alice"},
    {"id": 2, "name": "Bob"},
])


@pytest.fixture(scope="module")
def conn():
    connection = psycopg2.connect(**DB_PARAMS)
    yield connection
    connection.close()


@pytest.fixture(scope="module")
def setup_metadata_tables(conn):
    """Create the metadata tables for testing."""
    with conn.cursor() as cur:
        cur.execute("""
        CREATE TABLE IF NOT EXISTS datasets (
            dataset_id SERIAL PRIMARY KEY,
            name TEXT NOT NULL UNIQUE,
            description TEXT,
            created_at TIMESTAMP DEFAULT NOW()
        );
        CREATE TABLE IF NOT EXISTS dataset_versions (
            dataset_version_id SERIAL PRIMARY KEY,
            dataset_id INT REFERENCES datasets(dataset_id),
            version TEXT NOT NULL,
            schema_json JSONB NOT NULL,
            breaking BOOLEAN DEFAULT FALSE,
            status TEXT DEFAULT 'active',
            created_at TIMESTAMP DEFAULT NOW()
        );
        CREATE TABLE IF NOT EXISTS dataset_tables (
            dataset_table_id SERIAL PRIMARY KEY,
            dataset_version_id INT REFERENCES dataset_versions(dataset_version_id),
            table_name TEXT NOT NULL,
            row_count INT DEFAULT 0,
            last_append_at TIMESTAMP
        );
        """)
        conn.commit()
    yield
    # Optional: clean up after tests
    with conn.cursor() as cur:
        cur.execute("""
        DROP TABLE IF EXISTS dataset_tables;
        DROP TABLE IF EXISTS dataset_versions;
        DROP TABLE IF EXISTS datasets;
        """)
        conn.commit()

@pytest.fixture(autouse=True)
def cleanup_tables(conn):
    """
    Drop test tables before each test to keep DB clean.
    """
    yield
    with conn.cursor() as cur:
        cur.execute("""
            DROP TABLE IF EXISTS
                test_dataset__v1_0_0,
                test_dataset__v1_1_0,
                test_dataset__v2_0_0
            CASCADE
        """)
        cur.execute("""
            DELETE FROM dataset_tables;
            DELETE FROM dataset_versions;
            DELETE FROM datasets;
        """)
        conn.commit()

@pytest.fixture
def adapter(conn):
    return PostgresAdapter(conn)


@pytest.fixture
def metadata_store(conn):
    return MetadataStore(conn)


def test_publish_first_version(adapter, metadata_store, setup_metadata_tables):
    dataset_version = publish_dataset(
        adapter,
        metadata_store,
        "test_dataset",
        sample_schema_v1,
        "1.0.0",
        description="Test dataset"
    )
    assert dataset_version.version == "1.0.0"


def test_publish_nonbreaking_update(adapter, metadata_store, setup_metadata_tables):
    dataset_version = publish_dataset(
        adapter,
        metadata_store,
        "test_dataset",
        sample_schema_v2_nonbreaking,
        "1.1.0"
    )
    assert dataset_version.version == "1.1.0"


def test_publish_breaking_update_raises(adapter, metadata_store, setup_metadata_tables):
    publish_dataset(
        adapter,
        metadata_store,
        "test_dataset",
        sample_schema_v1,
        "1.0.0"
    )

    with pytest.raises(BreakingSchemaChange):
        publish_dataset(
            adapter,
            metadata_store,
            "test_dataset",
            sample_schema_v2_breaking,
            "2.0.0"
        )


def test_append_and_deprecate(adapter, metadata_store, setup_metadata_tables):
    publish_dataset(
        adapter,
        metadata_store,
        "test_dataset",
        sample_schema_v2_nonbreaking,
        "1.1.0",
        description="Test dataset"
    )
    append_data(adapter, metadata_store, "test_dataset", "1.1.0", sample_df)
    deprecate_dataset(metadata_store, "test_dataset", "1.1.0")
    with pytest.raises(ImmutableDatasetError):
        append_data(adapter, metadata_store, "test_dataset", "1.1.0", sample_df)
