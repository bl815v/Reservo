"""Provide core data management functionality for the Reservo application.

Exports:
	- Database: Main interface for database operations.
	- DatabaseException: Base exception for database-related errors.
	- DuplicateException: Raised when attempting to create a duplicate entry.
	- NotFoundException: Raised when a requested entry is not found.
	- ValidationException: Raised when data validation fails.

"""

from .database import Database
from .exceptions import (
	DatabaseException,
	DuplicateException,
	NotFoundException,
	ValidationException,
)

__all__ = [
	'Database',
	'DatabaseException',
	'NotFoundException',
	'DuplicateException',
	'ValidationException',
]
