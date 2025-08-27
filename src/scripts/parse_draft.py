import json
import csv
import os

# Remove existing CSV file if it exists
if os.path.exists('../data/processed/draft_results.csv'):
    os.remove('../data/processed/draft_results.csv')

# Read the JSON file
with open('../data/cache/draft-results.json', 'r') as f:
    draft_data = json.load(f)

# Create a CSV file
with open('../data/processed/draft_results.csv', 'w', newline='') as f:
    writer = csv.writer(f)
    # Write header
    writer.writerow(['Player Name', 'Amount', 'Keeper'])
    
    # Write data rows
    for pick in draft_data:
        player_name = f"{pick['metadata']['first_name']} {pick['metadata']['last_name']}"
        amount = pick['metadata']['amount']
        keeper = 'Yes' if pick.get('is_keeper', False) else 'No'
        writer.writerow([player_name, amount, keeper])

print("CSV file has been created successfully!") 