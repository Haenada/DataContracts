# datacontracts/publishing/append.py

from datacontracts.metadata.store import MetadataStore
from datacontracts.adapters.base import WarehouseAdapter
from datacontracts.exceptions import ImmutableDatasetError

def append_data(
    adapter: WarehouseAdapter,
    metadata_store: MetadataStore,
    dataset_name: str,
    version: str,
    dataframe
):
    """
    Append rows to a dataset version:
    - Enforces append-only rule
    - Uses table mapping from metadata
    """
    dataset = metadata_store.get_dataset(dataset_name)
    if not dataset:
        raise ValueError(f"Dataset not found: {dataset_name}")

    latest_version = metadata_store.get_latest_version(dataset.dataset_id)
    if not latest_version or latest_version.version != version:
        raise ValueError(f"Dataset version not found: {dataset_name} v{version}")

    if latest_version.status != "active":
        raise ImmutableDatasetError(f"Cannot append to deprecated dataset version: {dataset_name} v{version}")

    # Get physical tables
    tables = metadata_store.get_tables(latest_version.dataset_version_id)
    if not tables:
        raise ValueError(f"No physical tables found for {dataset_name} v{version}")

    # Append to all tables (usually one)
    for table in tables:
        adapter.append_rows(table.table_name, dataframe)
