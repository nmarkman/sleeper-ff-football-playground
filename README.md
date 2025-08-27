# Sleeper Draft Keepers

A Python-based fantasy football analysis tool for Sleeper leagues, specifically designed to analyze keeper values and draft strategies.

## Project Structure

```
sleeper-draft-keepers/
├── src/
│   └── scripts/           # Main Python scripts
│       ├── keeper_value_analysis.py      # Analyzes keeper values vs ADP
│       ├── sleeper_keeper_lottery.py     # Fetches Sleeper API data
│       ├── generate_updated_elite_league.py  # Updates league data
│       ├── generate_player_facts.py      # Generates player facts
│       ├── parse_adp_data.py            # Parses ADP data
│       ├── working_adp_parser.py        # Alternative ADP parser
│       ├── simple_adp_parser.py         # Simple ADP parser
│       ├── parse_draft.py               # Converts draft JSON to CSV
│       ├── parse_auction_pdf.py         # Parses auction data from PDF
│       ├── test_fact_generation.py      # Tests fact generation
│       └── debug_file.py                # Debug utilities
├── data/
│   ├── raw/              # Original/raw data files
│   │   └── 2025-ppr-adp.txt
│   ├── processed/        # Cleaned/processed data files
│   │   ├── 2025-ppr-adp-clean.csv
│   │   ├── bonerslam-2025-players-by-roster.csv
│   │   ├── draft_results.csv
│   │   ├── elite-league-prior-year.csv
│   │   ├── elite-league-updated.csv
│   │   ├── elite-league-updated.csv.backup
│   │   └── keeper-value-analysis.csv
│   └── cache/           # Cached data files
│       ├── draft-results.json
│       └── sleeper_players_cache.json
├── output/              # Generated output files
├── docs/               # Documentation
│   └── plan.md
├── requirements.txt    # Python dependencies
├── run_script.py       # Helper script to run other scripts
├── config.py          # Configuration management
├── manage_config.py   # Configuration CLI tool
└── README.md          # This file
```

## Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up your environment:**
   - Ensure you have Python 3.7+ installed
   - Create a virtual environment (recommended)

## Usage

### Running Scripts

**Option 1: Using the helper script (recommended)**
```bash
python3 run_script.py <script_name>
```

**Option 2: Direct execution**
All scripts are located in `src/scripts/`. To run them, navigate to the scripts directory:

```bash
cd src/scripts
python3 script_name.py
```

**Available scripts:**
- `keeper_value_analysis` - Analyzes keeper values vs ADP
- `sleeper_keeper_lottery` - Fetches Sleeper API data
- `generate_updated_elite_league` - Updates league data
- `generate_player_facts` - Generates player facts
- `parse_adp_data` - Parses ADP data
- `working_adp_parser` - Alternative ADP parser
- `simple_adp_parser` - Simple ADP parser
- `parse_draft` - Converts draft JSON to CSV
- `parse_auction_pdf` - Parses auction data from PDF
- `test_fact_generation` - Tests fact generation
- `debug_file` - Debug utilities

### Key Scripts

1. **Keeper Value Analysis** (`keeper_value_analysis.py`)
   - Compares current ADP with last year's draft position
   - Identifies potential value keepers
   - Outputs analysis to `output/keeper-value-analysis.csv`

2. **Sleeper Data Fetching** (`sleeper_keeper_lottery.py`)
   - Fetches current rosters and draft results from Sleeper API
   - Caches player data locally
   - Generates roster analysis

3. **League Data Updates** (`generate_updated_elite_league.py`)
   - Updates player keeper status and salaries
   - Processes draft results
   - Maintains league continuity

4. **ADP Data Processing** (`parse_adp_data.py`, `working_adp_parser.py`)
   - Parses raw ADP data from text files
   - Converts to clean CSV format
   - Handles various data formats

5. **Auction Data Processing** (`parse_auction_pdf.py`)
   - Parses auction draft data from PDF files
   - Extracts player names, positions, tiers, and prices
   - Creates CSV for auction draft planning

## Data Flow

1. **Raw Data** → `data/raw/`
   - Original ADP text files
   - Sleeper API responses

2. **Processing** → `src/scripts/`
   - Python scripts clean and transform data
   - Generate analysis and insights

3. **Processed Data** → `data/processed/`
   - Clean CSV files ready for analysis
   - Updated league data

4. **Output** → `output/`
   - Final analysis results
   - Reports and insights

## Configuration

The project now uses a configuration-driven approach to manage multiple Sleeper leagues.

### Initial Setup

1. **Configure your leagues:**
   ```bash
   python3 manage_config.py configure
   ```
   This will:
   - Ask for your Sleeper user ID
   - Fetch all your leagues from Sleeper API
   - Let you select which leagues to configure
   - Automatically find draft IDs for each league

2. **Or set up manually:**
   ```bash
   # Set your username (recommended)
   python3 manage_config.py set-username <your_username>
   
   # Or set your user ID directly
   python3 manage_config.py set-user <your_user_id>
   
   # Add leagues manually
   python3 manage_config.py add "League Name" <league_id> <draft_id> "Description"
   
   # Set a default league
   python3 manage_config.py set-default "League Name"
   
   # Update season to current year
   python3 manage_config.py update-season
   ```

### Managing Configuration

```bash
# List all configured leagues
python3 manage_config.py list

# Set a different default league
python3 manage_config.py set-default "League Name"

# Remove a league
python3 manage_config.py remove "League Name"

# Add a league manually
python3 manage_config.py add "League Name" <league_id> <draft_id> "Description"
```

### Finding Your Sleeper User ID

**Option 1: Use your username (recommended)**
```bash
python3 manage_config.py set-username <your_username>
```

**Option 2: Use interactive configuration**
```bash
python3 manage_config.py configure
```
This will ask for your username and automatically look up your user ID.

**Option 3: Manual lookup**
1. Go to https://sleeper.app/
2. Log in and go to your profile
3. The user ID is in the URL or profile settings

### Configuration File

The configuration is stored in `config.json` in the root directory. You can edit this file directly if needed, but using the management scripts is recommended.

## Notes

- All file paths in scripts have been updated to use relative paths from the `src/scripts/` directory
- Large cache files are stored in `data/cache/` to avoid cluttering the main directory
- Backup files are automatically created during processing
- Scripts include error handling and progress tracking

## Dependencies

- `requests>=2.31.0` - For API calls to Sleeper
- Standard Python libraries: `csv`, `json`, `os`, `time`, `re`

## Contributing

When adding new scripts or modifying existing ones:
1. Place scripts in `src/scripts/`
2. Use relative paths for file references
3. Update this README if adding new functionality
4. Follow the existing naming conventions
