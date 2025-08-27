#!/usr/bin/env python3
"""
Simple ADP Data Parser

A straightforward approach to parse the messy ADP text file.
"""

import csv

def parse_adp_simple():
    """Simple parsing approach - just find lines with player data"""
    
    input_file = "../data/raw/2025-ppr-adp.txt"
    output_file = "../data/processed/2025-ppr-adp-clean.csv"
    
    print("🏈 Simple ADP Parser")
    print("=" * 30)
    
    players = []
    current_rank = 0
    
    with open(input_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Split by lines and process
    lines = content.split('\n')
    
    print(f"Total lines in file: {len(lines)}")
    
    for i, line in enumerate(lines):
        line = line.strip()
        
        # Skip empty lines
        if not line:
            continue
            
        # Skip header lines
        if any(header in line for header in ['Rank', 'Change', 'Player', 'Position', 'Team']):
            continue
            
        # Skip rank numbers
        if line.isdigit():
            continue
            
        # Skip change indicators
        if line in ['-', '1', '-1', '2', '-2', '3', '-3', '4', '-4', '5', '-5']:
            continue
            
        # Look for lines that have multiple parts (likely player data)
        parts = line.split('\t')
        
        if len(parts) >= 3:
            # This looks like player data
            player_name = parts[0].strip()
            position_info = parts[1].strip()
            team = parts[2].strip()
            
            # Basic validation
            if player_name and position_info and team:
                current_rank += 1
                round_num = ((current_rank - 1) // 10) + 1
                
                # Extract position (first part before space)
                position = position_info.split()[0] if position_info else ""
                
                players.append({
                    'player_name': player_name,
                    'adp': current_rank,
                    'round': round_num,
                    'position': position,
                    'team': team
                })
                
                print(f"✅ {current_rank:3d}. {player_name:<20} {position:<3} {team}")
    
    print(f"\n📊 Found {len(players)} players")
    
    if players:
        # Write CSV
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            fieldnames = ['player_name', 'adp', 'round', 'position', 'team']
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(players)
        
        print(f"📁 CSV saved to: {output_file}")
        
        # Show sample
        print("\n🔍 First 10 players:")
        for player in players[:10]:
            print(f"   {player['adp']:3d}. {player['player_name']:<20} {player['position']:<3} {player['team']:<3} (Round {player['round']})")
    else:
        print("❌ No players found. Let me show you what the file looks like:")
        print("\nFirst 30 lines:")
        for i, line in enumerate(lines[:30]):
            print(f"{i+1:3d}: {repr(line)}")

if __name__ == "__main__":
    parse_adp_simple()
