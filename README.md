# Votes Analysis

A Python application that analyzes voting data to generate reports on legislator voting patterns and bill support/opposition counts.

## Prerequisites

- Python 3.14 or higher
- [uv](https://github.com/astral-sh/uv) - A fast Python package installer and resolver

## Installing uv

### macOS and Linux

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### Windows

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### Alternative: Using pip

```bash
pip install uv
```

For more installation options, visit the [uv documentation](https://github.com/astral-sh/uv).

## Setup

1. Clone or navigate to the project directory:
   ```bash
   cd votes
   ```

2. Install dependencies using uv:
   ```bash
   uv sync
   ```

   This will:
   - Create a virtual environment (if it doesn't exist)
   - Install all project dependencies (pandas, pytest, etc.)

## Usage

Run the main script with the required CSV files:

```bash
uv run python main.py \
  --bills_file votes/fixtures/bills.csv \
  --legislators_file votes/fixtures/legislators.csv \
  --vote_results_file votes/fixtures/vote_results.csv \
  --votes_file votes/fixtures/votes.csv
```

### Arguments

- `--bills_file`: Path to the bills CSV file (contains bill id, title, sponsor_id)
- `--legislators_file`: Path to the legislators CSV file (contains legislator id, name)
- `--vote_results_file`: Path to the vote results CSV file (contains vote results with legislator_id, vote_id, vote_type)
- `--votes_file`: Path to the votes CSV file (contains vote id, bill_id)

### Output

The script generates two CSV files:

1. **`legislators-support-oppose-count.csv`**: Contains for each legislator:
   - `id`: Legislator ID
   - `name`: Legislator name
   - `num_supported_bills`: Number of bills supported
   - `num_opposed_bills`: Number of bills opposed

2. **`bills.csv`**: Contains for each bill:
   - `id`: Bill ID
   - `title`: Bill title
   - `support_count`: Number of support votes
   - `opposer_count`: Number of oppose votes
   - `primary_sponsor`: Name of the primary sponsor

## Running Tests

To run the test suite:

```bash
uv run pytest tests/test_results.py -v
```

To run all tests in the project:

```bash
uv run pytest
```

## Project Structure

```
votes/
├── main.py                 # Main entry point
├── votes/
│   ├── results.py         # VotesResults class implementation
│   └── fixtures/          # Sample CSV data files
│       ├── bills.csv
│       ├── legislators.csv
│       ├── vote_results.csv
│       └── votes.csv
├── tests/
│   └── test_results.py    # Test suite
├── pyproject.toml         # Project configuration and dependencies
└── README.md              # This file
```

## Development

### Activating the Virtual Environment

If you want to activate the virtual environment manually:

```bash
source .venv/bin/activate  # On macOS/Linux
# or
.venv\Scripts\activate     # On Windows
```

### Adding Dependencies

To add a new dependency:

```bash
uv add package-name
```

### Updating Dependencies

To update all dependencies:

```bash
uv sync --upgrade
```

## Requirements

- Python >= 3.14
- pandas >= 2.3.3
- pytest >= 8.0.0 (for testing)

