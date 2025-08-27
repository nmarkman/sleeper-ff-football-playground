#!/usr/bin/env python3
"""
Sleeper Keeper Lottery Analysis Script

This script fetches current rosters and last year's draft results to identify
players eligible for keeper lottery based on draft position.
"""

import requests
import json
import csv
import os
import sys
from datetime import datetime
import time

# Add parent directory to path to import config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import get_config

# Get configuration
config = get_config()

# Configuration - will be set from config file
LEAGUE_ID = None
DRAFT_ID = None
PLAYERS_CACHE_FILE = "../data/cache/sleeper_players_cache.json"
OUTPUT_CSV = "../data/processed/bonerslam-2025-players-by-roster.csv"

# Sleeper API endpoints
SLEEPER_BASE_URL = "https://api.sleeper.app/v1"
PLAYERS_ENDPOINT = f"{SLEEPER_BASE_URL}/players/nfl"

def initialize_league_config(league_name: str = None):
    """Initialize league configuration from config file"""
    global LEAGUE_ID, DRAFT_ID, LEAGUE_ROSTERS_ENDPOINT, DRAFT_PICKS_ENDPOINT, LEAGUE_USERS_ENDPOINT
    
    # Get league configuration
    if league_name:
        league_config = config.get_league_config(league_name)
        if not league_config:
            print(f"❌ League '{league_name}' not found in configuration")
            return False
    else:
        # Use default league
        league_config = config.get_default_league_config()
        if not league_config:
            print("❌ No default league configured")
            print("Available leagues:")
            config.list_leagues()
            return False
    
    LEAGUE_ID = league_config['league_id']
    DRAFT_ID = league_config['draft_id']
    
    # Update endpoints
    LEAGUE_ROSTERS_ENDPOINT = f"{SLEEPER_BASE_URL}/league/{LEAGUE_ID}/rosters"
    DRAFT_PICKS_ENDPOINT = f"{SLEEPER_BASE_URL}/draft/{DRAFT_ID}/picks"
    LEAGUE_USERS_ENDPOINT = f"{SLEEPER_BASE_URL}/league/{LEAGUE_ID}/users"
    
    print(f"✅ Using league: {league_config.get('description', 'Unknown')} (ID: {LEAGUE_ID})")
    return True

def fetch_all_players():
    """Fetch all NFL players from Sleeper API and cache locally"""
    print("Fetching all NFL players from Sleeper API...")
    
    try:
        response = requests.get(PLAYERS_ENDPOINT)
        response.raise_for_status()
        
        players_data = response.json()
        
        # Save to local cache
        with open(PLAYERS_CACHE_FILE, 'w') as f:
            json.dump(players_data, f)
        
        print(f"✅ Successfully cached {len(players_data)} players to {PLAYERS_CACHE_FILE}")
        return players_data
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Error fetching players: {e}")
        return None

def load_cached_players():
    """Load players from local cache if it exists and is recent (< 24 hours)"""
    if not os.path.exists(PLAYERS_CACHE_FILE):
        return None
    
    # Check if cache is less than 24 hours old
    file_age = time.time() - os.path.getmtime(PLAYERS_CACHE_FILE)
    if file_age > 86400:  # 24 hours in seconds
        print("Cache is older than 24 hours, will refresh...")
        return None
    
    try:
        with open(PLAYERS_CACHE_FILE, 'r') as f:
            players_data = json.load(f)
        print(f"✅ Loaded {len(players_data)} players from cache")
        return players_data
    except (json.JSONDecodeError, FileNotFoundError):
        print("Cache file corrupted, will refresh...")
        return None

def get_league_rosters():
    """Fetch current rosters for the league"""
    print(f"Fetching rosters for league {LEAGUE_ID}...")
    
    try:
        response = requests.get(LEAGUE_ROSTERS_ENDPOINT)
        response.raise_for_status()
        
        rosters = response.json()
        print(f"✅ Successfully fetched {len(rosters)} rosters")
        return rosters
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Error fetching rosters: {e}")
        return None

def get_league_users():
    """Fetch league users to get team names"""
    print(f"Fetching users for league {LEAGUE_ID}...")
    
    try:
        response = requests.get(LEAGUE_USERS_ENDPOINT)
        response.raise_for_status()
        
        users = response.json()
        print(f"✅ Successfully fetched {len(users)} users")
        return users
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Error fetching users: {e}")
        return None

def get_draft_picks():
    """Fetch last year's draft picks"""
    print(f"Fetching draft picks for draft {DRAFT_ID}...")
    
    try:
        response = requests.get(DRAFT_PICKS_ENDPOINT)
        response.raise_for_status()
        
        picks = response.json()
        print(f"✅ Successfully fetched {len(picks)} draft picks")
        return picks
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Error fetching draft picks: {e}")
        return None

def create_player_roster_csv(players_data, rosters, users, draft_picks):
    """Create CSV with player roster information"""
    print("Creating CSV with player roster information...")
    
    # Create roster_id to team_name mapping
    roster_to_team = {}
    roster_to_manager = {}
    for user in users:
        roster_id = None
        # Find the roster for this user
        for roster in rosters:
            if roster.get('owner_id') == user['user_id']:
                roster_id = roster['roster_id']
                break
        
        if roster_id is not None:
            team_name = user.get('metadata', {}).get('team_name', user.get('display_name', f'Team {roster_id}'))
            manager_name = user.get('display_name', user.get('username', f'Manager {roster_id}'))
            roster_to_team[roster_id] = team_name
            roster_to_manager[roster_id] = manager_name
    
    # Create draft pick lookup (player_id -> round, kept)
    draft_lookup = {}
    for pick in draft_picks:
        player_id = pick.get('player_id')
        if player_id:
            round_num = pick.get('round', 0)
            is_keeper = pick.get('is_keeper', False)
            draft_lookup[player_id] = {
                'round': round_num,
                'kept': is_keeper
            }
    
    # Prepare CSV data
    csv_data = []
    
    for roster in rosters:
        roster_id = roster['roster_id']
        team_name = roster_to_team.get(roster_id, f'Team {roster_id}')
        manager_name = roster_to_manager.get(roster_id, 'Unknown Manager')
        
        for player_id in roster.get('players', []):
            # Skip team defenses (they start with letters)
            if isinstance(player_id, str) and player_id.isalpha():
                continue
            
            # Get player info
            player_info = players_data.get(str(player_id))
            if not player_info:
                print(f"⚠️  Warning: No player info found for ID {player_id}")
                continue
            
            # Get draft info
            draft_info = draft_lookup.get(str(player_id))
            if draft_info:
                round_num = draft_info['round']
                kept = draft_info['kept']
                # If drafted in round 9+, set to 8
                if round_num >= 9:
                    round_num = 8
            else:
                # Player not in last year's draft
                round_num = 8
                kept = False
            
            csv_data.append({
                'player_id': player_id,
                'player_name': f"{player_info.get('first_name', '')} {player_info.get('last_name', '')}".strip(),
                'player_position': player_info.get('position', ''),
                'team': team_name,
                'round': round_num,
                'kept': kept,
                'manager_name': manager_name
            })
    
    # Write CSV
    with open(OUTPUT_CSV, 'w', newline='', encoding='utf-8') as f:
        fieldnames = ['player_id', 'player_name', 'player_position', 'team', 'round', 'kept', 'manager_name']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        
        writer.writeheader()
        writer.writerows(csv_data)
    
    print(f"✅ Successfully created {OUTPUT_CSV} with {len(csv_data)} players")
    return csv_data

def main():
    """Main execution function"""
    print("🏈 Sleeper Keeper Lottery Analysis")
    print("=" * 50)
    
    # Initialize league configuration
    if not initialize_league_config():
        print("\n💡 To configure leagues, run: python configure_leagues.py")
        return
    
    # Step 1: Get or load players data
    players_data = load_cached_players()
    if not players_data:
        players_data = fetch_all_players()
        if not players_data:
            print("❌ Failed to get players data. Exiting.")
            return
    
    # Step 2: Get league rosters
    rosters = get_league_rosters()
    if not rosters:
        print("❌ Failed to get rosters. Exiting.")
        return
    
    # Step 3: Get league users (for team names)
    users = get_league_users()
    if not users:
        print("❌ Failed to get users. Exiting.")
        return
    
    # Step 4: Get draft picks
    draft_picks = get_draft_picks()
    if not draft_picks:
        print("❌ Failed to get draft picks. Exiting.")
        return
    
    # Step 5: Create CSV
    csv_data = create_player_roster_csv(players_data, rosters, users, draft_picks)
    
    print("\n🎉 Analysis Complete!")
    print(f"📊 Total players analyzed: {len(csv_data)}")
    print(f"📁 Output file: {OUTPUT_CSV}")
    print(f"💾 Players cache: {PLAYERS_CACHE_FILE}")
    
    # Show some stats
    rounds_count = {}
    for row in csv_data:
        round_num = row['round']
        rounds_count[round_num] = rounds_count.get(round_num, 0) + 1
    
    print("\n📈 Round Distribution:")
    for round_num in sorted(rounds_count.keys()):
        count = rounds_count[round_num]
        print(f"   Round {round_num}: {count} players")

if __name__ == "__main__":
    main()
