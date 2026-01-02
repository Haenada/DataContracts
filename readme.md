# DataContracts

**DataContracts** is a lightweight Python framework for managing **dataset schemas as contracts**.  
It enforces schema versioning, detects breaking changes, and guarantees append-only behavior using metadata stored in Postgres.

---

## Core Concepts

### 1. Dataset Contracts
A dataset is defined by:
- A **name**
- One or more **versions**
- A **schema** per version

Schemas are explicit and versioned. Every schema change is validated.

---

### 2. Schema Normalization
Schemas are defined as Python dictionaries and normalized internally:

```python
{
    "id": {"type": "int", "nullable": False},
    "name": {"type": "text", "nullable": True}
}
```
Normalization ensures:

- Consistent casing
- Explicit nullability
- Deterministic diffs

---

### 3. Schema Diffing & Breaking Changes

When publishing a new version, schemas are diffed against the latest version.

Breaking changes include:
- Removing a column
- Changing a column’s type
- Adding a non-nullable column
- Breaking changes raise a BreakingSchemaChange exception and prevent publishing.
---
### 4. Versioning

Versions follow semantic versioning (MAJOR.MINOR.PATCH).
- New versions always create new physical tables
- Older versions remain queryable
- Breaking changes require a major version bump

---
### 5. Append-Only Guarantees

Once a dataset version is deprecated, it becomes immutable.
- Appending data to deprecated versions raises ImmutableDatasetError
- Active versions remain writable

```bash
datacontracts/
├── adapters/        # Warehouse adapters (Postgres)
├── contracts/       # Schema, diffing, versioning
├── metadata/        # Metadata models + store
├── publishing/      # publish, append, deprecate flows
├── exceptions.py
├── utils.py
```
---
### Metadata Model

Metadata is stored in Postgres:

- datasets
- dataset_versions
- dataset_tables
Schemas are stored as JSON for:
- Auditing
- Reproducibility
- Diffing

---
### Example Usage
Publish a dataset:
```python
publish_dataset(
    adapter,
    metadata_store,
    dataset_name="users",
    schema={
        "id": {"type": "int", "nullable": False},
        "email": {"type": "text", "nullable": False}
    },
    version="1.0.0",
    description="User master table"
)
```
Append Data
```python
append_data(
    adapter,
    metadata_store,
    "users",
    "1.0.0",
    dataframe
)
```
Deprecate a Version
```python
deprecate_dataset(
    metadata_store,
    "users",
    "1.0.0"
)
```
Further appends to this version will fail
