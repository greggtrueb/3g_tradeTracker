"""
Seed script to initialize the database schema with a trades table.
Creates the initial database structure for tracking trades.
"""
import sys
from pathlib import Path

# Add parent directory to path so we can import modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from database import SQLiteAdapter


def create_trades_table():
    """Create the trades table schema."""
    trades_schema = {
        "id": "INTEGER PRIMARY KEY AUTOINCREMENT",
        "symbol": "TEXT NOT NULL",
        "trade_type": "TEXT NOT NULL",
        "entry_price": "REAL NOT NULL",
        "entry_date": "DATE NOT NULL",
        "entry_time": "TIME",
        "quantity": "REAL NOT NULL",
        "exit_price": "REAL",
        "exit_date": "DATE",
        "exit_time": "TIME",
        "status": "TEXT DEFAULT 'open'",
        "profit_loss": "REAL",
        "profit_loss_percent": "REAL",
        "broker": "TEXT",
        "strategy": "TEXT",
        "notes": "TEXT",
        "created_at": "TIMESTAMP DEFAULT CURRENT_TIMESTAMP",
        "updated_at": "TIMESTAMP DEFAULT CURRENT_TIMESTAMP",
    }

    return trades_schema


def seed_database(db_path="data/database.db"):
    """
    Initialize the database with the trades schema.

    Args:
        db_path: Path to the database file

    Returns:
        bool: True if successful, False otherwise
    """
    try:
        # Initialize database adapter
        db = SQLiteAdapter()
        db.connect(db_path)

        # Create trades table
        trades_schema = create_trades_table()
        db.create_table("trades", trades_schema)

        print(f"✓ Successfully initialized database: {db_path}")
        print(f"✓ Created 'trades' table with {len(trades_schema)} columns")

        # Display schema information
        print("\nTrades Table Schema:")
        print("-" * 50)
        for column, col_type in trades_schema.items():
            print(f"  {column:20} {col_type}")

        db.close()
        return True

    except Exception as e:
        print(f"✗ Error initializing database: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Seed the database with initial schema"
    )
    parser.add_argument(
        "--db",
        default="data/database.db",
        help="Path to the database file (default: %(default)s)",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Enable verbose output",
    )

    args = parser.parse_args()

    if args.verbose:
        print(f"Seeding database at: {args.db}")

    success = seed_database(args.db)
    sys.exit(0 if success else 1)
