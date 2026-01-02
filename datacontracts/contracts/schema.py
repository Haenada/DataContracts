# datacontracts/contracts/schema.py

from dataclasses import dataclass
from typing import Optional, Dict

@dataclass
class Column:
    type: str
    nullable: bool = True
    default: Optional[any] = None

def normalize_schema(schema: dict) -> Dict[str, Column]:
    if not isinstance(schema, dict):
        raise ValueError("Schema must be a dictionary")
    normalized = {}
    for col_name, col_def in schema.items():
        if not isinstance(col_def, dict):
            raise ValueError(f"Invalid column definition for '{col_name}': must be dict")
        if "type" not in col_def:
            raise ValueError(f"Column '{col_name}' is missing required 'type' field")
        normalized[col_name] = Column(
            type=str(col_def["type"]).lower(),
            nullable=bool(col_def.get("nullable", True)),
            default=col_def.get("default")
        )
    return normalized
