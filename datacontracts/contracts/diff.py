# datacontracts/contracts/diff.py

from datacontracts.contracts.schema import Column

class SchemaDiffResult:
    def __init__(self, breaking: bool, reasons: list[str]):
        self.breaking = breaking
        self.reasons = reasons

def diff_schema(old: dict, new: dict) -> "SchemaDiffResult":
    """
    Compare two schemas and detect breaking changes.
    """
    reasons = []
    breaking = False

    old_cols = set(old.keys())
    new_cols = set(new.keys())

    removed = old_cols - new_cols
    if removed:
        breaking = True
        reasons.append(f"Removed columns: {removed}")

    added = new_cols - old_cols
    for col in added:
        col_def = new[col]
        if not col_def.nullable:
            breaking = True
            reasons.append(f"Added non-nullable column: {col}")

    for col in old_cols & new_cols:
        old_def = old[col]
        new_def = new[col]

        if old_def.type != new_def.type:
            breaking = True
            reasons.append(f"Column {col} type changed: {old_def.type} → {new_def.type}")
        if old_def.nullable and not new_def.nullable:
            breaking = True
            reasons.append(f"Column {col} changed to non-nullable")

    return SchemaDiffResult(breaking=breaking, reasons=reasons)

