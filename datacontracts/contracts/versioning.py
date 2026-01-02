# datacontracts/contracts/versioning.py

import re
from dataclasses import dataclass

SEMVER_REGEX = r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$"

@dataclass(frozen=True)
class Version:
    major: int
    minor: int
    patch: int

    @classmethod
    def parse(cls, s: str) -> "Version":
        m = re.match(SEMVER_REGEX, s)
        if not m:
            raise ValueError(f"Invalid semantic version: {s}")
        return cls(int(m.group(1)), int(m.group(2)), int(m.group(3)))

    def bump_major(self) -> "Version":
        return Version(self.major + 1, 0, 0)

    def bump_minor(self) -> "Version":
        return Version(self.major, self.minor + 1, 0)

    def bump_patch(self) -> "Version":
        return Version(self.major, self.minor, self.patch + 1)

    def __str__(self) -> str:
        return f"{self.major}.{self.minor}.{self.patch}"

    def __lt__(self, other: "Version") -> bool:
        return (self.major, self.minor, self.patch) < (other.major, other.minor, other.patch)

    def __eq__(self, other: "Version") -> bool:
        return (self.major, self.minor, self.patch) == (other.major, other.minor, other.patch)
