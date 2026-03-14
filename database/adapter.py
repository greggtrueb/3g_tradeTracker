"""
Database abstraction layer to support multiple database backends.
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any


class DatabaseAdapter(ABC):
    """Abstract base class for database adapters."""

    @abstractmethod
    def connect(self, connection_string: str) -> None:
        """
        Connect to the database.

        Args:
            connection_string: Database connection string
        """
        pass

    @abstractmethod
    def close(self) -> None:
        """Close the database connection."""
        pass

    @abstractmethod
    def create_table(
        self, table_name: str, columns: Dict[str, str]
    ) -> None:
        """
        Create a table.

        Args:
            table_name: Name of the table to create
            columns: Dict mapping column names to SQL types
        """
        pass

    @abstractmethod
    def insert_rows(
        self, table_name: str, rows: List[Dict[str, Any]]
    ) -> int:
        """
        Insert multiple rows into a table.

        Args:
            table_name: Name of the table
            rows: List of dicts representing rows

        Returns:
            Number of rows inserted
        """
        pass

    @abstractmethod
    def table_exists(self, table_name: str) -> bool:
        """
        Check if a table exists.

        Args:
            table_name: Name of the table to check

        Returns:
            True if table exists, False otherwise
        """
        pass

    @abstractmethod
    def get_row_count(self, table_name: str) -> int:
        """
        Get the number of rows in a table.

        Args:
            table_name: Name of the table

        Returns:
            Number of rows in the table
        """
        pass
