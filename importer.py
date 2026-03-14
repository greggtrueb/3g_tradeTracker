"""
CSV import functionality.
"""
import csv
from pathlib import Path
from typing import List, Dict, Any, Tuple

from database import DatabaseAdapter


class CSVImporter:
    """Handles importing CSV files into the database."""

    def __init__(self, db: DatabaseAdapter):
        self.db = db

    def import_csv(
        self,
        csv_path: str,
        table_name: str,
        auto_create: bool = True,
    ) -> Tuple[int, List[str]]:
        """
        Import a CSV file into the database.

        Args:
            csv_path: Path to the CSV file
            table_name: Name of the table to import into
            auto_create: If True, create table if it doesn't exist

        Returns:
            Tuple of (rows_imported, warnings)

        Raises:
            FileNotFoundError: If CSV file doesn't exist
            ValueError: If CSV is empty or has issues
            Exception: If the table does not exist
        """
        csv_file = Path(csv_path)
        if not csv_file.exists():
            raise FileNotFoundError(f"CSV file not found: {csv_path}")

        rows = self._read_csv(csv_path)
        if not rows:
            raise ValueError("CSV file is empty")

        warnings = []

        # Check if table exists
        if not self.db.table_exists(table_name):
            raise Exception(f"Table '{table_name}' does not exist.")

        # Insert rows
        rows_inserted = self.db.insert_rows(table_name, rows)

        return rows_inserted, warnings

    def _read_csv(self, csv_path: str) -> List[Dict[str, Any]]:
        """
        Read CSV file and return rows as list of dicts.

        Args:
            csv_path: Path to the CSV file

        Returns:
            List of dictionaries representing rows
        """
        rows = []
        with open(csv_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                rows.append(row)
        return rows

    def _create_table_from_csv(
        self, table_name: str, first_row: Dict[str, Any]
    ) -> None:
        """
        (Unused method since table creation functionality is removed.)
        Create a table based on CSV headers.

        Args:
            table_name: Name of the table to create
            first_row: First row of CSV to infer column names
        """
        pass
