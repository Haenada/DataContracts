from typing import Dict
import pandas as pd
from psycopg2 import sql
from io import StringIO

from datacontracts.adapters.base import WarehouseAdapter


class PostgresAdapter(WarehouseAdapter):
    def __init__(self, connection, schema: str = "public"):
        """
        connection: psycopg2 connection
        schema: postgres schema (default: public)
        """
        self.conn = connection
        self.schema = schema

    def table_exists(self, table_name: str) -> bool:
        with self.conn.cursor() as cur:
            cur.execute(
                """
                SELECT EXISTS (
                    SELECT 1
                    FROM information_schema.tables
                    WHERE table_schema = %s
                      AND table_name = %s
                )
                """,
                (self.schema, table_name)
            )
            return cur.fetchone()[0]

    def create_table(self, table_name: str, schema: Dict[str, 'Column']):
        if self.table_exists(table_name):
            raise ValueError(f"Table already exists: {table_name}")

        columns_sql = []
        for col_name, col in schema.items():
            col_type = col.type
            nullable = col.nullable
            default = col.default
            sql = f"{col_name} {col_type}"
            if not nullable:
                sql += " NOT NULL"
            if default is not None:
                sql += f" DEFAULT {default}"
            columns_sql.append(sql)

        sql = f"CREATE TABLE {table_name} ({', '.join(columns_sql)})"
        with self.conn.cursor() as cur:
            cur.execute(sql)
            self.conn.commit()

    def append_rows(
        self,
        table_name: str,
        dataframe: pd.DataFrame
    ) -> None:
        if dataframe.empty:
            return

        buffer = StringIO()
        dataframe.to_csv(buffer, index=False, header=False)
        buffer.seek(0)

        columns = list(dataframe.columns)

        copy_stmt = sql.SQL("""
            COPY {}.{} ({})
            FROM STDIN WITH (FORMAT CSV)
        """).format(
            sql.Identifier(self.schema),
            sql.Identifier(table_name),
            sql.SQL(", ").join(map(sql.Identifier, columns))
        )

        with self.conn.cursor() as cur:
            cur.copy_expert(copy_stmt.as_string(cur), buffer)

        self.conn.commit()
