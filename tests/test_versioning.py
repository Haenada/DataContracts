import pytest
from datacontracts.contracts.versioning import Version

def test_parse_valid_version():
    v = Version.parse("1.2.3")
    assert v.major == 1
    assert v.minor == 2
    assert v.patch == 3

def test_parse_invalid_version_raises():
    with pytest.raises(ValueError):
        Version.parse("1.2")

def test_bump_methods():
    v = Version(1, 2, 3)
    assert str(v.bump_major()) == "2.0.0"
    assert str(v.bump_minor()) == "1.3.0"
    assert str(v.bump_patch()) == "1.2.4"

def test_comparisons():
    v1 = Version.parse("1.2.3")
    v2 = Version.parse("1.2.4")
    assert v1 < v2
    assert v2 > v1
    assert v1 == Version(1,2,3)
