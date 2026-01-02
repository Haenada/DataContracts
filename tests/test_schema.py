import pytest
from datacontracts.contracts.schema import Column, normalize_schema
from datacontracts.contracts.diff import diff_schema

def test_diff_no_change():
    old = {
        "id": Column("int", False),
        "name": Column("text", True)
    }
    new = {
        "id": Column("int", False),
        "name": Column("text", True)
    }
    result = diff_schema(old, new)
    assert not result.breaking
    assert result.reasons == []


def test_diff_removed_column_is_breaking():
    old = {
        "id": Column("int", False),
        "name": Column("text", True)
    }
    new = {
        "id": Column("int", False)
    }
    result = diff_schema(old, new)
    assert result.breaking
    assert "Removed columns" in result.reasons[0]


def test_diff_added_non_nullable_column_is_breaking():
    old = {
        "id": Column("int", False)
    }
    new = {
        "id": Column("int", False),
        "amount": Column("decimal(10,2)", False)
    }
    result = diff_schema(old, new)
    assert result.breaking
    assert "Added non-nullable column: amount" in result.reasons[0]

def test_diff_added_nullable_column_is_nonbreaking():
    old = {
        "id": Column("int", False)
    }
    new = {
        "id": Column("int", False),
        "amount": Column("decimal(10,2)", True)
    }
    result = diff_schema(old, new)
    assert not result.breaking
