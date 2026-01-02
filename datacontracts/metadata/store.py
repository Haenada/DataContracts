# datacontracts/metadata/store.py

import psycopg2
from psycopg2.extras import RealDictCursor, Json
from datacontracts.metadata.models import Dataset, DatasetVersion, DatasetTable
from typing import Optional, List


class MetadataStore:
    def __init__(self, conn):
        self.conn = conn

    # --------------------------
    # Dataset CRUD
    # --------------------------
    def create_dataset(self, name: str, description: Optional[str] = None) -> Dataset:
        with self.conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO datasets (name, description)
                VALUES (%s, %s)
                RETURNING dataset_id, name, description, created_at
                """,
                (name, description)
            )
            row = cur.fetchone()
            self.conn.commit()
        return Dataset(*row)

    def get_dataset(self, name: str) -> Optional[Dataset]:
        with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                "SELECT * FROM datasets WHERE name = %s", (name,)
            )
            row = cur.fetchone()
        return Dataset(**row) if row else None

    # --------------------------
    # Dataset Version CRUD
    # --------------------------
    def create_dataset_version(
        self,
        dataset_id: int,
        version: str,
        schema: dict,
        breaking: bool = False,
        status: str = "active"
    ) -> DatasetVersion:
        schema_json = schema
        with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                INSERT INTO dataset_versions (dataset_id, version, schema_json, breaking, status)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING *
                """,
                (dataset_id, version, Json(schema_json), breaking, status)
            )
            row = cur.fetchone()
            self.conn.commit()
        return DatasetVersion(**row)

    def get_latest_version(self, dataset_id: int) -> Optional[DatasetVersion]:
        with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                SELECT *
                FROM dataset_versions
                WHERE dataset_id = %s
                ORDER BY dataset_version_id DESC
                LIMIT 1
                """,
                (dataset_id,)
            )
            row = cur.fetchone()
        return DatasetVersion(**row) if row else None

    # --------------------------
    # Dataset Table Mapping
    # --------------------------
    def add_table(
        self,
        dataset_version_id: int,
        table_name: str
    ) -> DatasetTable:
        with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                INSERT INTO dataset_tables (dataset_version_id, table_name)
                VALUES (%s, %s)
                RETURNING *
                """,
                (dataset_version_id, table_name)
            )
            row = cur.fetchone()
            self.conn.commit()

        return DatasetTable(**row)

    # --------------------------
    # Dataset Table Mapping
    # --------------------------
    def get_tables(self, dataset_version_id: int) -> List[DatasetTable]:
        """Return all tables associated with a dataset version."""
        with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                SELECT *
                FROM dataset_tables
                WHERE dataset_version_id = %s
                """,
                (dataset_version_id,)
            )
            rows = cur.fetchall()
        return [DatasetTable(**row) for row in rows]
