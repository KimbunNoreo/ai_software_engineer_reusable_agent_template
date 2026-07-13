"""
Agent version management.

This module provides semantic versioning information for the agent.
Version follows the format: MAJOR.MINOR.PATCH
"""

# Semantic versioning
__version__ = "1.0.0"
__version_info__ = (1, 0, 0)

# Version metadata
__release_date__ = "2026-07-13"
__compatible_api_version__ = (1, 0, 0)
__minimum_python_version__ = (3, 9)


def get_version() -> str:
    """
    Get the agent version as a string.

    Returns:
        str: Semantic version string
    """
    return __version__


def get_version_info() -> tuple:
    """
    Get the agent version as a tuple.

    Returns:
        tuple: (major, minor, patch)
    """
    return __version_info__


def is_compatible(version: tuple) -> bool:
    """
    Check if a given version is compatible with this agent.

    Args:
        version: Version tuple (major, minor, patch)

    Returns:
        bool: True if compatible, False otherwise
    """
    if len(version) != 3:
        return False

    # Major version must match
    if version[0] != __version_info__[0]:
        return False

    # Minor version must be <= current minor
    if version[1] > __version_info__[1]:
        return False

    return True
