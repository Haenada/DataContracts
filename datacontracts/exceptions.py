# datacontracts/exceptions.py

class DataContractsError(Exception):
    """Base exception for datacontracts."""


class BreakingSchemaChange(DataContractsError):
    """Raised when a schema change is detected to be breaking."""


class ImmutableDatasetError(DataContractsError):
    """Raised when attempting to mutate an immutable/deprecated dataset."""


class VersionConflict(DataContractsError):
    """Raised when there is a conflict with dataset versioning."""
