# datacontracts/metadata/models.py

from dataclasses import dataclass
from typing import Dict, Optional
from datetime import datetime
import json


@dataclass
class Dataset:
    dataset_id: int
    name: str
    description: Optional[str] = None
    created_at: Optional[datetime] = None


@dataclass
class DatasetVersion:
    dataset_version_id: int
    dataset_id: int
    version: str
    schema_json: dict
    breaking: bool = False
    status: str = "active"  # active | deprecated
    created_at: Optional[datetime] = None

    def schema(self) -> dict:
        return self.schema_json

@dataclass
class DatasetTable:
    dataset_table_id: int
    dataset_version_id: int
    table_name: str
    row_count: int = 0
    last_append_at: Optional[datetime] = None
