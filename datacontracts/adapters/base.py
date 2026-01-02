from abc import ABC, abstractmethod
from typing import Dict, Iterable
import pandas as pd


class WarehouseAdapter(ABC):
    """
    Abstract interface for all warehouse backends.

    Adapters are responsible for:
    - Creating physical tables
    - Appending rows (append-only)
    - Checking table existence
    """

    @abstractmethod
    def table_exists(self, table_name: str) -> bool:
        """Return True if the table exists."""
        raise NotImplementedError

    @abstractmethod
    def create_table(
        self,
        table_name: str,
        schema: Dict[str, dict]
    ) -> None:
        """
        Create a new table with the given schema.

        Schema format:
        {
            "column_name": {
                "type": "decimal(10,2)",
                "nullable": False
            }
        }
        """
        raise NotImplementedError

    @abstractmethod
    def append_rows(
        self,
        table_name: str,
        dataframe: pd.DataFrame
    ) -> None:
        """
        Append rows to an existing table.

        MUST NOT:
        - overwrite
        - upsert
        - mutate existing rows
        """
        raise NotImplementedError
