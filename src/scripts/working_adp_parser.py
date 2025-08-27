#!/usr/bin/env python3
"""
Working ADP Data Parser

Based on the actual file structure we discovered.
"""

import csv

def parse_adp_working():
    """Parse the ADP file based on the actual structure"""
    
    input_file = "../data/raw/2025-ppr-adp.txt"
    output_file = "../data/processed/2025-ppr-adp-clean.csv"
    
    print("🏈 Working ADP Parser")
    print("=" * 30)
    
    players = []
    current_rank = 0
    
    with open(input_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    print(f"Total lines: {len(lines)}")
    
    for i, line in enumerate(lines):
        line = line.strip()
        
        # Skip empty lines
        if not line:
            continue
            
        # Skip header lines
        if any(header in line for header in ['Rank', 'Change', 'Player', 'Position', 'Team']):
            continue
            
        # Skip rank numbers (lines that are just numbers)
        if line.isdigit():
            continue
            
        # Skip change indicators
        if line in ['-', '1', '-1', '2', '-2', '3', '-3', '4', '-4', '5', '-5']:
            continue
            
        # Skip lines that end with just a number (like "17\t")
        if line.endswith('\t') or (len(line) <= 3 and line.replace('\t', '').isdigit()):
            continue
            
        # Now look for player data lines
        # These should have 3 parts when split by tabs
        parts = line.split('\t')
        
        if len(parts) == 3:
            player_name = parts[0].strip()
            position_info = parts[1].strip()
            team = parts[2].strip()
            
            # Validate that we have real data
            if (player_name and position_info and team and 
                len(player_name) > 1 and len(team) == 3):
                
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
        
        # Show round distribution
        rounds_count = {}
        for player in players:
            round_num = player['round']
            rounds_count[round_num] = rounds_count.get(round_num, 0) + 1
        
        print("\n📈 Round Distribution:")
        for round_num in sorted(rounds_count.keys()):
            count = rounds_count[round_num]
            print(f"   Round {round_num}: {count} players")
    else:
        print("❌ No players found!")

if __name__ == "__main__":
    parse_adp_working()
