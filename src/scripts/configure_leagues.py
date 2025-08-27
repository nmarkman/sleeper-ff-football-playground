#!/usr/bin/env python3
"""
League Configuration Script

This script helps users discover and configure their Sleeper leagues.
It can automatically fetch all leagues for a user and allow them to
select which ones to configure.
"""

import sys
import os
import requests
import json
from typing import List, Dict, Optional

# Add root directory to path to import config
root_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, root_dir)
from config import get_config

def get_user_by_username(username: str) -> Optional[Dict]:
    """
    Get user details by username from Sleeper API
    
    Args:
        username: Sleeper username
    
    Returns:
        User object or None if not found
    """
    url = f"https://api.sleeper.app/v1/user/{username}"
    
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"❌ Error fetching user: {e}")
        return None

def get_user_leagues(user_id: str, sport: str = "nfl", season: str = None) -> List[Dict]:
    """
    Fetch all leagues for a user from Sleeper API
    
    Args:
        user_id: Sleeper user ID
        sport: Sport (default: nfl)
        season: Season year (default: current year)
    
    Returns:
        List of league objects
    """
    if season is None:
        from datetime import datetime
        season = str(datetime.now().year)
    
    url = f"https://api.sleeper.app/v1/user/{user_id}/leagues/{sport}/{season}"
    
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"❌ Error fetching leagues: {e}")
        return []

def get_league_drafts(league_id: str) -> List[Dict]:
    """
    Fetch all drafts for a league
    
    Args:
        league_id: Sleeper league ID
    
    Returns:
        List of draft objects
    """
    url = f"https://api.sleeper.app/v1/league/{league_id}/drafts"
    
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"❌ Error fetching drafts for league {league_id}: {e}")
        return []

def display_leagues(leagues: List[Dict]) -> None:
    """Display leagues in a formatted way"""
    if not leagues:
        print("❌ No leagues found")
        return
    
    print(f"\n🏈 Found {len(leagues)} leagues:")
    print("-" * 80)
    
    for i, league in enumerate(leagues, 1):
        print(f"{i:2d}. {league.get('name', 'Unknown')}")
        print(f"    League ID: {league.get('league_id', 'Unknown')}")
        print(f"    Status: {league.get('status', 'Unknown')}")
        print(f"    Season: {league.get('season', 'Unknown')}")
        print()

def select_leagues_to_configure(leagues: List[Dict]) -> List[Dict]:
    """Let user select which leagues to configure"""
    if not leagues:
        return []
    
    print("Select leagues to configure (enter numbers separated by commas, or 'all' for all):")
    selection = input("> ").strip()
    
    if selection.lower() == 'all':
        return leagues
    
    try:
        indices = [int(x.strip()) - 1 for x in selection.split(',')]
        selected = [leagues[i] for i in indices if 0 <= i < len(leagues)]
        return selected
    except (ValueError, IndexError):
        print("❌ Invalid selection")
        return []

def configure_league_drafts(league: Dict) -> Optional[Dict]:
    """Configure drafts for a league"""
    league_id = league.get('league_id')
    if not league_id:
        print("❌ No league ID found")
        return None
    
    drafts = get_league_drafts(league_id)
    if not drafts:
        print(f"❌ No drafts found for league {league.get('name', 'Unknown')}")
        return None
    
    print(f"\n📋 Drafts for {league.get('name', 'Unknown')}:")
    for i, draft in enumerate(drafts, 1):
        status = draft.get('status', 'Unknown')
        draft_type = draft.get('type', 'Unknown')
        print(f"{i:2d}. {draft_type} Draft - Status: {status} (ID: {draft.get('draft_id', 'Unknown')})")
    
    # For now, use the most recent draft (last in list)
    if drafts:
        selected_draft = drafts[-1]
        print(f"\n✅ Using draft: {selected_draft.get('type', 'Unknown')} (ID: {selected_draft.get('draft_id')})")
        return {
            'league_id': league_id,
            'draft_id': selected_draft.get('draft_id'),
            'league_name': league.get('name', 'Unknown')
        }
    
    return None

def main():
    """Main configuration function"""
    print("🏈 Sleeper League Configuration")
    print("=" * 40)
    
    config = get_config()
    
    # Check if user ID is set
    user_id = config.get_user_id()
    if not user_id:
        print("❌ No user ID configured")
        print("\nEnter your Sleeper username:")
        username = input("> ").strip()
        
        if not username:
            print("❌ No username provided")
            return
        
        # Get user details by username
        print(f"🔍 Looking up user: {username}")
        user_data = get_user_by_username(username)
        
        if not user_data:
            print("❌ User not found. Please check your username.")
            return
        
        user_id = user_data.get('user_id')
        if not user_id:
            print("❌ Could not find user ID for this username")
            return
        
        print(f"✅ Found user: {user_data.get('display_name', username)} (ID: {user_id})")
        config.set_user_id(user_id)
    
    print(f"✅ Using user ID: {user_id}")
    
    # Fetch leagues
    print("\n🔍 Fetching your leagues...")
    leagues = get_user_leagues(user_id)
    
    if not leagues:
        print("❌ No leagues found for this user")
        return
    
    # Display leagues
    display_leagues(leagues)
    
    # Let user select leagues to configure
    selected_leagues = select_leagues_to_configure(leagues)
    
    if not selected_leagues:
        print("❌ No leagues selected")
        return
    
    # Configure each selected league
    configured_count = 0
    for league in selected_leagues:
        print(f"\n⚙️  Configuring: {league.get('name', 'Unknown')}")
        
        league_config = configure_league_drafts(league)
        if league_config:
            league_name = league_config['league_name']
            league_id = league_config['league_id']
            draft_id = league_config['draft_id']
            
            # Ask for description
            print(f"Enter description for '{league_name}' (optional):")
            description = input("> ").strip()
            
            # Add to config
            config.add_league(league_name, league_id, draft_id, description)
            configured_count += 1
    
    print(f"\n✅ Successfully configured {configured_count} leagues")
    
    # Ask if user wants to set a default league
    if configured_count > 1:
        print("\nWould you like to set a default league? (y/n):")
        set_default = input("> ").strip().lower()
        
        if set_default in ['y', 'yes']:
            print("Available leagues:")
            all_leagues = config.get_all_leagues()
            for i, name in enumerate(all_leagues.keys(), 1):
                print(f"{i}. {name}")
            
            print("Enter the number of the default league:")
            try:
                choice = int(input("> ").strip()) - 1
                league_names = list(all_leagues.keys())
                if 0 <= choice < len(league_names):
                    config.set_default_league(league_names[choice])
                else:
                    print("❌ Invalid selection")
            except ValueError:
                print("❌ Invalid input")
    
    # Show final configuration
    print("\n📋 Final Configuration:")
    config.list_leagues()

if __name__ == "__main__":
    main()
