class DatabaseException(Exception):
	pass


class NotFoundException(DatabaseException):
	pass


class DuplicateException(DatabaseException):
	pass


class ValidationException(DatabaseException):
	pass
