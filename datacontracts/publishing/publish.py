# datacontracts/publishing/publish.py

from datacontracts.contracts.schema import normalize_schema
from datacontracts.contracts.diff import diff_schema
from datacontracts.contracts.versioning import Version
from datacontracts.exceptions import BreakingSchemaChange
from datacontracts.metadata.store import MetadataStore
from datacontracts.adapters.base import WarehouseAdapter

def publish_dataset(
    adapter: WarehouseAdapter,
    metadata_store: MetadataStore,
    dataset_name: str,
    schema: dict,
    version: str,
    description: str = None
):
    """
    Publish a new dataset version:
    - Validate schema against latest version
    - Create a new dataset if needed
    - Create dataset version in metadata
    - Create physical table
    """
    # Normalize schema
    schema_norm = normalize_schema(schema)

    # Check or create dataset
    dataset = metadata_store.get_dataset(dataset_name)
    if dataset is None:
        dataset = metadata_store.create_dataset(dataset_name, description)

    # Check for breaking changes against latest version
    latest_version = metadata_store.get_latest_version(dataset.dataset_id)
    breaking = False
    if latest_version:
        from datacontracts.contracts.diff import diff_schema
        latest_schema_raw = latest_version.schema()
        latest_schema_norm = normalize_schema(latest_schema_raw)
        diff_result = diff_schema(latest_schema_norm, schema_norm)
        if diff_result.breaking:
            breaking = True
            raise BreakingSchemaChange(f"Breaking change detected: {diff_result.reasons}")

    # Record new version
    dataset_version = metadata_store.create_dataset_version(
        dataset_id=dataset.dataset_id,
        version=version,
        schema={k: col.__dict__ for k, col in schema_norm.items()},
        breaking=breaking
    )

    # Create physical table
    table_name = f"{dataset_name}__v{version.replace('.', '_')}"
    adapter.create_table(table_name, schema_norm)

    # Add table mapping in metadata
    metadata_store.add_table(dataset_version.dataset_version_id, table_name)

    return dataset_version
