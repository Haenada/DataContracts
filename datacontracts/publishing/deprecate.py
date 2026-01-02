# datacontracts/publishing/deprecate.py

from datacontracts.metadata.store import MetadataStore

def deprecate_dataset(
    metadata_store: MetadataStore,
    dataset_name: str,
    version: str
):
    """
    Mark a dataset version as deprecated.
    """
    dataset = metadata_store.get_dataset(dataset_name)
    if not dataset:
        raise ValueError(f"Dataset not found: {dataset_name}")

    latest_version = metadata_store.get_latest_version(dataset.dataset_id)
    if not latest_version or latest_version.version != version:
        raise ValueError(f"Dataset version not found: {dataset_name} v{version}")

    with metadata_store.conn.cursor() as cur:
        cur.execute(
            """
            UPDATE dataset_versions
            SET status = 'deprecated'
            WHERE dataset_version_id = %s
            """,
            (latest_version.dataset_version_id,)
        )
        metadata_store.conn.commit()
