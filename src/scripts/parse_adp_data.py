#!/usr/bin/env python3
"""
ADP Data Parser Script

This script parses the messy 2025-ppr-adp.txt file and outputs a clean CSV
with player name, ADP (average draft position), and calculated round for a 10-team league.
"""

import csv
import re

def parse_adp_file(input_file, output_file):
    """Parse the messy ADP text file and create a clean CSV"""
    
    print(f"Parsing ADP data from {input_file}...")
    
    players = []
    current_rank = 0
    
    with open(input_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # The file has a pattern: rank number, empty line or change indicator, then player data
    # We need to find the player data lines which contain tab-separated data
    
    for i, line in enumerate(lines):
        line = line.strip()
        
        # Skip empty lines and header lines
        if not line or line.startswith('Rank') or line.startswith('Change') or line.startswith('Player') or line.startswith('Position') or line.startswith('Team'):
            continue
        
        # Skip lines that are just numbers (rank numbers)
        if line.isdigit():
            continue
        
        # Skip lines that are just "-" or change indicators
        if line in ['-', '1', '-1', '2', '-2', '3', '-3', '4', '-4', '5', '-5', '6', '-6', '7', '-7', '8', '-8', '9', '-9', '10', '-10']:
            continue
        
        # Now check if this line contains tab-separated data (player info)
        if '\t' in line:
            parts = line.split('\t')
            
            # We expect: PlayerName\tPosition\tTeam
            if len(parts) >= 3:
                player_name = parts[0].strip()
                position_info = parts[1].strip()
                team = parts[2].strip()
                
                # Skip if any part is empty
                if not player_name or not position_info or not team:
                    continue
                
                # Extract position from "WR 1", "RB 2", etc.
                position = position_info.split()[0] if position_info else ""
                
                # Increment rank (ADP)
                current_rank += 1
                
                # Calculate round for 10-team league
                # ADP 1-10 = Round 1, 11-20 = Round 2, etc.
                round_num = ((current_rank - 1) // 10) + 1
                
                players.append({
                    'player_name': player_name,
                    'adp': current_rank,
                    'round': round_num,
                    'position': position,
                    'team': team
                })
                
                print(f"Parsed: {current_rank}. {player_name} ({position}, {team}) - Round {round_num}")
    
    # Write to CSV
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        fieldnames = ['player_name', 'adp', 'round', 'position', 'team']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        
        writer.writeheader()
        writer.writerows(players)
    
    print(f"✅ Successfully parsed {len(players)} players")
    print(f"📁 Output file: {output_file}")
    
    if len(players) == 0:
        print("❌ No players were parsed. Let me debug this...")
        print("First 50 lines of the file:")
        for i, line in enumerate(lines[:50]):
            print(f"{i+1:3d}: {repr(line.strip())}")
    
    # Show some stats
    rounds_count = {}
    for player in players:
        round_num = player['round']
        rounds_count[round_num] = rounds_count.get(round_num, 0) + 1
    
    print("\n📈 Round Distribution:")
    for round_num in sorted(rounds_count.keys()):
        count = rounds_count[round_num]
        print(f"   Round {round_num}: {count} players")
    
    # Show first few players as sample
    if players:
        print("\n🔍 Sample of parsed data:")
        for i, player in enumerate(players[:5]):
            print(f"   {player['adp']:3d}. {player['player_name']:<20} {player['position']:<3} {player['team']:<3} (Round {player['round']})")
    
    return players

def main():
    """Main execution function"""
    input_file = "../data/raw/2025-ppr-adp.txt"
    output_file = "../data/processed/2025-ppr-adp-clean.csv"
    
    print("🏈 ADP Data Parser")
    print("=" * 40)
    
    try:
        players = parse_adp_file(input_file, output_file)
        print(f"\n🎉 Parsing complete! Found {len(players)} players.")
        
    except FileNotFoundError:
        print(f"❌ Error: Could not find {input_file}")
    except Exception as e:
        print(f"❌ Error parsing file: {e}")

if __name__ == "__main__":
    main()
