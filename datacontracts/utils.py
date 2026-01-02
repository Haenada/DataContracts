# datacontracts/utils.py

import json
import hashlib
from datetime import datetime

def json_dumps(obj, **kwargs) -> str:
    """
    Canonical JSON serialization.
    """
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), **kwargs)


def hash_object(obj) -> str:
    """
    Return a SHA256 hash of a Python object.
    Useful for detecting changes in schema/data.
    """
    serialized = json_dumps(obj)
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


def now_iso() -> str:
    """
    Return current UTC timestamp in ISO format.
    """
    return datetime.utcnow().isoformat() + "Z"
