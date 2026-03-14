"""
SQLite implementation of the DatabaseAdapter.
"""
import sqlite3
from pathlib import Path
from typing import List, Dict, Any

from .adapter import DatabaseAdapter


class SQLiteAdapter(DatabaseAdapter):
    """SQLite database adapter implementation."""

    def __init__(self):
        self.connection = None
        self.cursor = None

    def connect(self, connection_string: str) -> None:
        """
        Connect to SQLite database.

        Args:
            connection_string: Path to the SQLite database file
        """
        # Create directory if it doesn't exist
        db_path = Path(connection_string)
        db_path.parent.mkdir(parents=True, exist_ok=True)

        self.connection = sqlite3.connect(str(db_path))
        self.cursor = self.connection.cursor()

    def close(self) -> None:
        """Close the database connection."""
        if self.connection:
            self.connection.close()
            self.connection = None
            self.cursor = None

    def create_table(
        self, table_name: str, columns: Dict[str, str]
    ) -> None:
        """
        Create a table in SQLite.

        Args:
            table_name: Name of the table to create
            columns: Dict mapping column names to SQL types
        """
        if not columns:
            raise ValueError("At least one column must be defined")

        column_defs = ", ".join(
            [f"{name} {sql_type}" for name, sql_type in columns.items()]
        )
        sql = f"CREATE TABLE IF NOT EXISTS {table_name} ({column_defs})"
        self.cursor.execute(sql)
        self.connection.commit()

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
        if not rows:
            return 0

        # All rows should have the same keys
        keys = list(rows[0].keys())
        placeholders = ", ".join(["?" for _ in keys])
        sql = f"INSERT INTO {table_name} ({', '.join(keys)}) VALUES ({placeholders})"

        values = [tuple(row.get(key) for key in keys) for row in rows]
        self.cursor.executemany(sql, values)
        self.connection.commit()

        return len(rows)

    def table_exists(self, table_name: str) -> bool:
        """
        Check if a table exists in SQLite.

        Args:
            table_name: Name of the table to check

        Returns:
            True if table exists, False otherwise
        """
        sql = "SELECT name FROM sqlite_master WHERE type='table' AND name=?"
        self.cursor.execute(sql, (table_name,))
        return self.cursor.fetchone() is not None

    def get_row_count(self, table_name: str) -> int:
        """
        Get the number of rows in a table.

        Args:
            table_name: Name of the table

        Returns:
            Number of rows in the table
        """
        sql = f"SELECT COUNT(*) FROM {table_name}"
        self.cursor.execute(sql)
        return self.cursor.fetchone()[0]
