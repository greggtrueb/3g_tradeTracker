# CSV Database Importer

A Python CLI application for importing CSV files into a database with an abstracted database layer.

## Features

- **Abstracted Database Layer**: Easy to extend with new database backends
- **CSV Importing**: Read CSV files and import into database tables
- **Auto Table Creation**: Automatically creates tables based on CSV headers
- **Configuration Files**: Load database settings from JSON config files
- **Command-Line Override**: CLI arguments override configuration file settings
- **SQLite Support**: Built-in SQLite database adapter
- **Verbose Mode**: Optional detailed output for debugging
- **Proper --help**: Full help menu with examples

## Project Structure

```
├── cli.py                 # Main CLI application entry point
├── config.py              # Configuration file management
├── database/
│   ├── __init__.py       # Database module exports
│   ├── adapter.py        # Abstract base class for database adapters
│   └── sqlite.py         # SQLite implementation
├── importer.py           # CSV import logic
├── sample_data.csv       # Example CSV file
├── config.json           # Example configuration file
└── requirements.txt      # Python dependencies
```

## Installation

```bash
# No external dependencies required for basic functionality
# (Uses only Python standard library)

# Optional: Create a virtual environment
python3 -m venv venv
source venv/bin/activate
```

## Usage

### Help Menu

```bash
python3 cli.py --help
```

### Basic Import

```bash
# Import CSV into a table (creates table automatically)
python3 cli.py sample_data.csv --table transactions
```

### Custom Database Path

```bash
python3 cli.py data.csv --table users --db mydb.db
```

### Verbose Output

```bash
python3 cli.py data.csv --table users --verbose
```

### Prevent Auto-Create

```bash
# Fail if table doesn't exist instead of creating it
python3 cli.py data.csv --table users --no-auto-create
```

## Configuration Files

Configuration files allow you to define default database settings in JSON format.

### Generate Example Configuration

```bash
python3 cli.py --generate-config config.json
```

This creates a configuration file with default settings:

```json
{
  "database": {
    "type": "sqlite",
    "path": "data/database.db"
  },
  "import": {
    "auto_create": true
  }
}
```

### Using Configuration Files

```bash
# Use configuration from config.json
python3 cli.py data.csv --table users --config config.json
```

### Override Configuration with Command-Line Arguments

Command-line arguments take precedence over configuration file settings:

```bash
# Config specifies data/database.db, but use custom_db.db instead
python3 cli.py data.csv --table users --config config.json --db custom_db.db
```

## Database Abstraction

The application uses a `DatabaseAdapter` abstract base class that defines the interface for all database backends:

- `connect()`: Initialize database connection
- `close()`: Close connection
- `create_table()`: Create a new table
- `insert_rows()`: Bulk insert rows
- `table_exists()`: Check if table exists
- `get_row_count()`: Get row count

### Adding a New Database Backend

1. Create a new adapter class in `database/` that inherits from `DatabaseAdapter`
2. Implement all abstract methods
3. Register it in the `get_database_adapter()` function in `cli.py`
4. Update the `--db-type` choices in the argument parser

Example:

```python
# database/postgresql.py
from .adapter import DatabaseAdapter

class PostgreSQLAdapter(DatabaseAdapter):
    def connect(self, connection_string: str) -> None:
        # Implementation
        pass
    # ... implement other methods
```

## Testing

The application comes with a `sample_data.csv` file. Test it:

```bash
python3 cli.py sample_data.csv --table test_transaction --verbose
```

Then verify the data:

```bash
sqlite3 data/database.db "SELECT * FROM test_transaction;"
```

## Exit Codes

- `0`: Success
- `1`: Error (file not found, database error, etc.)

## Error Handling

The CLI provides clear error messages for:
- Missing CSV files
- Invalid database types
- Empty CSV files
- Database connection failures
- SQL errors
