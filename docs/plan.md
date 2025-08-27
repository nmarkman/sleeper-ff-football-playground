# Plan: Generate Updated Elite League Player Data File

## Objective
Create a new CSV file with the following columns:
- Player
- Last Season Value
- 2022 Keeper Value
- Notes
- Message
- year
- fact

The new file should update player data from the prior year's elite league CSV using last year's draft results, reflecting keeper status, salary, and eligibility for the upcoming season.

---

## Steps

### 1. **Load Input Files**
   - Read the "elite league" CSV (prior year player data).
   - Read the "draft results" CSV (last year's draft results, including keeper status).

### 2. **Normalize Player Names**
   - Standardize player names in both files to ensure accurate matching (e.g., handle extra spaces, punctuation, or case differences).

### 3. **Merge Data**
   - For each player in the elite league CSV:
     - Find the corresponding entry in the draft results CSV.
     - Determine if the player was kept last year (using the keeper flag in the draft results).

### 4. **Update Keeper Year and Salary**
   - If the player was kept:
     - Increment the "year" value by 1 (up to a max of 3).
     - Calculate the new salary:  
       `New Salary = Last Year's Salary + (Number of Years Kept * 4)`
     - Update the "Notes" and "Message" fields to reflect the new keeper year and eligibility.
   - If the player was not kept:
     - Reset the "year" value to 1.
     - Set the salary to the draft value from the draft results.
     - Update the "Notes" and "Message" fields accordingly.

### 5. **Handle New Players**
   - If a player appears in the draft results but not in the elite league CSV:
     - Add them as a new entry with "year" set to 1 and salary as per the draft results.

### 6. **Enforce Keeper Limits**
   - Ensure no player exceeds 3 years as a keeper.
   - If a player reaches 3 years, update "Notes" and "Message" to indicate they are no longer eligible to be kept.

### 7. **Retain/Update Facts**
   - Carry over the "fact" field from the elite league CSV for returning players.
   - For new players, leave the "fact" field blank or populate if data is available.

### 8. **Generate Output**
   - Write the updated data to a new CSV file with the specified columns and updated values.

---

## Additional Notes
- Ensure all monetary values are formatted consistently (e.g., with a dollar sign).
- Double-check for duplicate player entries due to name variations.
- Validate the final file for completeness and accuracy.

---

## Next Steps
- Implement the above plan in a Python script or similar tool.
- Test with a subset of data to ensure logic is correct before running on the full dataset.
