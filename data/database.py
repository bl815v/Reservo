"""Database module for managing a singleton MongoDB client connection.

This module provides the `Database` class, which encapsulates the logic for establishing,
retrieving, and closing a MongoDB client connection using the `pymongo` library. The connection
parameters are configurable via environment variables (`MONGO_URI` and `MONGO_DB`), with sensible
defaults provided. The class ensures that only one client instance exists throughout the
application's lifetime, and verifies connectivity by pinging the database upon initialization.
Classes:
	Database: Singleton class for MongoDB client connection management.
Usage:
	- Use `Database.get_connection()` to obtain the MongoClient instance.
	- Use `Database.get_database(db_name)` to retrieve a specific database.
	- Use `Database.close_connection()` to properly close the connection when done.
Environment Variables:
	MONGO_URI: MongoDB connection URI (default: 'mongodb://localhost:27017').
	MONGO_DB: Default database name (default: 'reservo_db').

"""

import os
from typing import Optional

from pymongo import MongoClient
from pymongo.errors import ConnectionFailure


class Database:
	"""Database class for managing a singleton MongoDB client connection.

	Class Attributes:
		_instance (Optional[MongoClient]): Singleton instance of the MongoClient.

	Class Methods:
		get_connection() -> MongoClient:
			Returns the singleton MongoClient instance. Establishes a new connection if one does not
			  exist, using environment variables 'MONGO_URI' and 'MONGO_DB' for configuration. Pings
			  the database to verify connectivity.
		get_database(db_name: str = None):
			Returns a reference to the specified MongoDB database. If no name is provided, uses the
			'MONGO_DB' environment variable or defaults to 'reservo_db'.
		close_connection():
			Closes the MongoDB client connection and resets the singleton instance.

	"""

	_instance: Optional[MongoClient] = None

	@classmethod
	def get_connection(cls) -> MongoClient:
		"""Establish and return a singleton MongoDB client connection.

		If the connection does not exist, it initializes a new MongoClient using
		environment variables 'MONGO_URI' and 'MONGO_DB', with defaults provided.
		It verifies the connection by issuing a 'ping' command to the admin database.
		If the connection fails, it prints an error message and raises the exception.

		Returns:
			MongoClient: An instance of the MongoDB client.

		Raises:
			ConnectionFailure: If unable to connect to the MongoDB server.

		"""
		if cls._instance is None:
			try:
				mongo_uri = os.getenv('MONGO_URI', 'mongodb://localhost:27017')
				database_name = os.getenv('MONGO_DB', 'reservo_db')

				cls._instance = MongoClient(mongo_uri)
				cls._instance.admin.command('ping')
				print(f'Conectado a MongoDB: {database_name}')

			except ConnectionFailure as e:
				print(f'Error conectando a MongoDB: {e}')
				raise

		return cls._instance

	@classmethod
	def get_database(cls, db_name: str = None):
		"""Retrieve a MongoDB database instance.

		Args:
			db_name (str, optional): The name of the database to retrieve. If not provided,
				the value of the MONGO_DB environment variable is used, or 'reservo_db' as default.

		Returns:
			Database: A MongoDB database instance corresponding to the specified or default name.

		"""
		if db_name is None:
			db_name = os.getenv('MONGO_DB', 'reservo_db')

		client = cls.get_connection()
		return client[db_name]

	@classmethod
	def close_connection(cls):
		"""Close the MongoDB connection if it exists and resets the instance to None.

		This method should be called to properly close the database connection
		and release resources when the connection is no longer needed.

		Prints a confirmation message upon successful closure.
		"""
		if cls._instance:
			cls._instance.close()
			cls._instance = None
			print('Conexión a MongoDB cerrada')
