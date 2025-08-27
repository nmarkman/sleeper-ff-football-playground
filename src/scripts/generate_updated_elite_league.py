import csv
import re

# Helper to normalize player names for matching
def normalize_name(name):
    # Remove all non-alphanumeric characters, including spaces and hyphens
    return re.sub(r'[^a-zA-Z0-9]', '', name).lower()

def get_year_from_row(row):
    """Extract the actual year value from a row, handling duplicate column names"""
    # Check all possible year-related fields
    for key, value in row.items():
        if 'year' in key.lower() and value and value.strip():
            try:
                return int(value)
            except ValueError:
                continue
    return 1

# Read elite league prior year data
prior_year_rows = []
with open('../data/processed/elite-league-prior-year.csv', newline='', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        row['normalized'] = normalize_name(row['Player'])
        prior_year_rows.append(row)

# Read draft results
draft_players = {}
with open('../data/processed/draft_results.csv', newline='', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        name = normalize_name(row['Player Name'])
        draft_players[name] = row

# Prepare output
output_rows = []
output_fields = ['Player', 'Last Season Value', '2022 Keeper Value', 'Notes', 'Message', 'year', 'fact']

for name, draft_row in draft_players.items():
    player_name = draft_row['Player Name']
    amount = int(draft_row['Amount'])
    kept = draft_row['Keeper'].strip().lower() == 'yes'
    norm_name = normalize_name(player_name)

    # Fuzzy match: find all prior year rows with similar normalized names
    max_year = 1
    fact = ''
    matched_prior_year = False
    
    for row in prior_year_rows:
        if norm_name in row['normalized'] or row['normalized'] in norm_name:
            matched_prior_year = True
            year_val = get_year_from_row(row)
            if year_val > max_year:
                max_year = year_val
                if row.get('') and row.get('').strip():  # The fact is in the empty column
                    fact = row.get('').strip()

    notes = ''
    message = ''

    if matched_prior_year:
        # Player found in prior year file (any variant)
        if kept:
            keeper_year = max_year + 1
            new_salary = amount + (keeper_year * 4)
            if keeper_year <= 3:
                if keeper_year == 1:
                    notes = 'is a 1st-year keeper this season'
                    message = f'{player_name} is a 1st-year keeper this season. His keeper value is ${new_salary}.'
                elif keeper_year == 2:
                    notes = 'is a 2nd-year keeper this season'
                    message = f'{player_name} is a 2nd-year keeper this season. His keeper value is ${new_salary}.'
                elif keeper_year == 3:
                    notes = 'is a 3rd-year keeper this season'
                    message = f'{player_name} is a 3rd-year keeper this season. His keeper value is ${new_salary}.'
            else:
                # Ineligible (year > 3)
                notes = 'was a 3rd-year keeper last season so cannot be kept again this year.'
                message = f'{player_name} was a 3rd-year keeper last season so cannot be kept again this year.'
                keeper_year = max_year + 1  # Still increment to show true year
        else:
            # Not kept, reset to 1st year keeper
            keeper_year = 1
            new_salary = amount + 4
            notes = 'is a 1st-year keeper this season'
            message = f'{player_name} is a 1st-year keeper this season. His keeper value is ${new_salary}.'
    else:
        # New player logic (not in prior year file)
        if kept:
            # New player who was kept last year - they're now 2nd year
            keeper_year = 2
            new_salary = amount + 8
            notes = 'is a 2nd-year keeper this season'
            message = f'{player_name} is a 2nd-year keeper this season. His keeper value is ${new_salary}.'
        else:
            # New player not kept - they're 1st year
            keeper_year = 1
            new_salary = amount + 4
            notes = 'is a 1st-year keeper this season'
            message = f'{player_name} is a 1st-year keeper this season. His keeper value is ${new_salary}.'

    output_rows.append({
        'Player': player_name,
        'Last Season Value': f'${amount}',
        '2022 Keeper Value': f'${new_salary}',
        'Notes': notes,
        'Message': message,
        'year': keeper_year,
        'fact': fact
    })

# Write output
with open('../data/processed/elite-league-updated.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=output_fields)
    writer.writeheader()
    for row in output_rows:
        writer.writerow(row) 