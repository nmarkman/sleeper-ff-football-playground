#!/usr/bin/env python3
import csv
import os
import time
import json
from openai import OpenAI
from typing import List, Dict, Optional

def get_openai_client() -> OpenAI:
    """Initialize OpenAI client with API key from environment or user input"""
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        api_key = input("Please enter your OpenAI API key: ").strip()
        if not api_key:
            raise ValueError("OpenAI API key is required")
    
    return OpenAI(api_key=api_key)

def generate_player_fact(client: OpenAI, player_name: str) -> Optional[str]:
    """Generate a fun fact for a given player using OpenAI API"""
    prompt = f"""Generate a concise, interesting fun fact about NFL player {player_name}. 
Focus on unique achievements, records, personal background, or anything else that is interesting and relevant to the player.
Keep it to 1-2 sentences maximum. Make it engaging for fantasy football fans.
The fact should be verifiable.
Only return the fact, no additional text or formatting."""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a knowledgeable NFL expert who provides concise, interesting facts about players."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=100,
            temperature=0.7
        )
        
        fact = response.choices[0].message.content.strip()
        return fact
    
    except Exception as e:
        print(f"Error generating fact for {player_name}: {e}")
        return None

def backup_original_file(filename: str) -> str:
    """Create a backup of the original file"""
    backup_filename = f"{filename}.backup"
    try:
        with open(filename, 'r', newline='', encoding='utf-8') as original:
            with open(backup_filename, 'w', newline='', encoding='utf-8') as backup:
                backup.write(original.read())
        print(f"Backup created: {backup_filename}")
        return backup_filename
    except Exception as e:
        print(f"Error creating backup: {e}")
        raise

def load_players_from_csv(filename: str) -> List[Dict]:
    """Load players from CSV file"""
    players = []
    with open(filename, 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            players.append(row)
    return players

def save_progress(players: List[Dict], filename: str):
    """Save current progress to CSV file"""
    fieldnames = ['Player', 'Last Season Value', '2022 Keeper Value', 'Notes', 'Message', 'year', 'fact']
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for player in players:
            writer.writerow(player)

def save_progress_log(completed_players: List[str], failed_players: List[str]):
    """Save progress log for resuming if needed"""
    progress = {
        'completed': completed_players,
        'failed': failed_players,
        'timestamp': time.time()
    }
    
    with open('../data/cache/fact_generation_progress.json', 'w') as f:
        json.dump(progress, f, indent=2)

def load_progress_log() -> tuple:
    """Load progress log if it exists"""
    try:
        with open('../data/cache/fact_generation_progress.json', 'r') as f:
            progress = json.load(f)
            return progress.get('completed', []), progress.get('failed', [])
    except FileNotFoundError:
        return [], []

def main():
    print("🏈 NFL Player Fact Generator")
    print("=" * 40)
    
    # Initialize
    csv_filename = '../data/processed/elite-league-updated.csv'
    
    # Create backup
    print("Creating backup of original file...")
    backup_filename = backup_original_file(csv_filename)
    
    # Load players
    print("Loading players from CSV...")
    players = load_players_from_csv(csv_filename)
    total_players = len(players)
    print(f"Found {total_players} players")
    
    # Load previous progress if any
    completed_players, failed_players = load_progress_log()
    
    # Filter players that need facts
    players_needing_facts = []
    for player in players:
        player_name = player['Player']
        current_fact = player.get('fact', '').strip()
        
        if not current_fact and player_name not in completed_players:
            players_needing_facts.append(player)
    
    print(f"Players needing facts: {len(players_needing_facts)}")
    print(f"Previously completed: {len(completed_players)}")
    print(f"Previously failed: {len(failed_players)}")
    
    if not players_needing_facts:
        print("All players already have facts!")
        return
    
    # Initialize OpenAI client
    print("\nInitializing OpenAI client...")
    try:
        client = get_openai_client()
    except Exception as e:
        print(f"Failed to initialize OpenAI client: {e}")
        return
    
    # Generate facts
    print(f"\nGenerating facts for {len(players_needing_facts)} players...")
    print("This may take a few minutes due to API rate limiting...")
    
    updated_count = 0
    failed_count = 0
    
    for i, player_row in enumerate(players):
        player_name = player_row['Player']
        current_fact = player_row.get('fact', '').strip()
        
        # Skip if player already has a fact or was previously completed
        if current_fact or player_name in completed_players:
            continue
        
        print(f"\n[{i+1}/{total_players}] Generating fact for: {player_name}")
        
        # Generate fact
        fact = generate_player_fact(client, player_name)
        
        if fact:
            player_row['fact'] = fact
            completed_players.append(player_name)
            updated_count += 1
            print(f"✅ Generated: {fact}")
        else:
            failed_players.append(player_name)
            failed_count += 1
            print(f"❌ Failed to generate fact")
        
        # Save progress every 10 players
        if (updated_count + failed_count) % 10 == 0:
            print(f"\n💾 Saving progress... ({updated_count} completed, {failed_count} failed)")
            save_progress(players, csv_filename)
            save_progress_log(completed_players, failed_players)
        
        # Rate limiting - wait 1 second between requests
        time.sleep(1)
    
    # Final save
    print(f"\n💾 Saving final results...")
    save_progress(players, csv_filename)
    save_progress_log(completed_players, failed_players)
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 SUMMARY")
    print("=" * 50)
    print(f"Total players: {total_players}")
    print(f"Facts generated this session: {updated_count}")
    print(f"Failed this session: {failed_count}")
    print(f"Total completed: {len(completed_players)}")
    print(f"Total failed: {len(failed_players)}")
    
    if failed_players:
        print(f"\n⚠️  Failed players:")
        for player in failed_players:
            print(f"  - {player}")
        print(f"\nYou can re-run the script to retry failed players.")
    
    print(f"\n✅ Updated CSV saved as: {csv_filename}")
    print(f"📄 Backup available at: {backup_filename}")
    
    # Clean up progress file if everything completed successfully
    if not failed_players and len(completed_players) == total_players:
        try:
            os.remove('../data/cache/fact_generation_progress.json')
            print("🗑️  Cleaned up progress file")
        except:
            pass

if __name__ == "__main__":
    main() 