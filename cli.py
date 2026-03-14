#!/usr/bin/env python3
"""
CSV Database Importer CLI Application

A command-line tool for importing CSV data into a database.
Supports multiple database backends through an abstraction layer.
"""
import argparse
import sys
from pathlib import Path

from config import Config
from database import SQLiteAdapter
from importer import CSVImporter


def create_parser() -> argparse.ArgumentParser:
    """Create and configure the argument parser."""
    parser = argparse.ArgumentParser(
        prog="csv-importer",
        description="Import CSV files into a database",
        epilog="Examples:\n"
               "  %(prog)s data.csv --table users\n"
               "  %(prog)s data.csv --table products --db products.db\n"
               "  %(prog)s data.csv --table users --config config.json\n"
               "  %(prog)s --generate-config config.json",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "csv_file",
        nargs="?",
        help="Path to the CSV file to import",
    )

    parser.add_argument(
        "-t",
        "--table",
        help="Name of the database table to import into",
    )

    parser.add_argument(
        "-c",
        "--config",
        help="Path to configuration file (JSON)",
    )

    parser.add_argument(
        "-d",
        "--db",
        help="Path to the database file (overrides config)",
    )

    parser.add_argument(
        "--db-type",
        choices=["sqlite"],
        help="Type of database backend to use (overrides config)",
    )

    parser.add_argument(
        "--no-auto-create",
        action="store_true",
        help="Do not automatically create table if it doesn't exist",
    )

    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Enable verbose output",
    )

    parser.add_argument(
        "--generate-config",
        action="store_true",
        help="Generate an example configuration file",
    )

    return parser


def get_database_adapter(db_type: str) -> type:
    """
    Get the appropriate database adapter class.

    Args:
        db_type: Type of database

    Returns:
        Database adapter class

    Raises:
        ValueError: If db_type is not supported
    """
    adapters = {
        "sqlite": SQLiteAdapter,
    }

    if db_type not in adapters:
        raise ValueError(f"Unsupported database type: {db_type}")

    return adapters[db_type]


def merge_config_with_args(args, config_data: dict) -> dict:
    """
    Merge configuration file values with command-line arguments.
    Command-line arguments take precedence over config file values.

    Args:
        args: Parsed command-line arguments
        config_data: Configuration dictionary from config file

    Returns:
        Merged configuration dictionary
    """
    merged = {}

    # Get database config from file
    db_config = config_data.get("database", {})

    # Database type
    merged["db_type"] = args.db_type or db_config.get("type") or "sqlite"

    # Database path
    merged["db"] = args.db or db_config.get("path") or "data/database.db"

    # Import config
    import_config = config_data.get("import", {})
    auto_create = import_config.get("auto_create", True)
    merged["auto_create"] = auto_create and not args.no_auto_create

    # Table name
    merged["table"] = args.table

    # Other settings
    merged["verbose"] = args.verbose
    merged["csv_file"] = args.csv_file

    return merged


def main():
    """Main entry point for the CLI application."""
    parser = create_parser()
    args = parser.parse_args()

    try:
        # Handle generate-config command
        if args.generate_config:
            if not args.csv_file:
                print("Error: Please specify config file path as positional argument")
                print("Usage: csv-importer --generate-config config.json")
                return 1

            Config.create_example_config(args.csv_file)
            print(f"✓ Example config file created: {args.csv_file}")
            return 0

        # Validate required arguments for import
        if not args.csv_file:
            print("Error: CSV file is required for import operation")
            parser.print_help()
            return 1

        if not args.table:
            print("Error: --table is required for import operation")
            parser.print_help()
            return 1

        # Load config file if provided
        config_data = {}
        if args.config:
            config = Config()
            try:
                config_data = config.load_config_file(args.config)
                if args.verbose:
                    print(f"Loaded config from: {args.config}")
            except FileNotFoundError as e:
                print(f"Error: {e}", file=sys.stderr)
                return 1
            except ValueError as e:
                print(f"Error: {e}", file=sys.stderr)
                return 1

        # Merge config with command-line arguments
        config = merge_config_with_args(args, config_data)

        # Validate CSV file exists
        csv_path = Path(config["csv_file"])
        if not csv_path.exists():
            print(f"Error: CSV file not found: {config['csv_file']}", file=sys.stderr)
            return 1

        if config["verbose"]:
            print(f"Importing CSV: {config['csv_file']}")
            print(f"Table: {config['table']}")
            print(f"Database: {config['db']}")
            print(f"Database type: {config['db_type']}")

        # Initialize database adapter
        adapter_class = get_database_adapter(config["db_type"])
        db = adapter_class()
        db.connect(config["db"])

        # Import CSV
        importer = CSVImporter(db)
        rows_imported, warnings = importer.import_csv(
            csv_path=config["csv_file"],
            table_name=config["table"],
            auto_create=config["auto_create"],
        )

        # Print results
        print(f"✓ Successfully imported {rows_imported} rows into '{config['table']}'")

        if warnings:
            for warning in warnings:
                print(f"⚠ {warning}", file=sys.stderr)

        if config["verbose"]:
            row_count = db.get_row_count(config["table"])
            print(f"Total rows in table: {row_count}")

        db.close()
        return 0

    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
