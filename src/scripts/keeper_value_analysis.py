#!/usr/bin/env python3
"""
Keeper Value Analysis Script

Compares current ADP with last year's draft position to identify value keepers.
Uses smart name matching to handle slight differences between files.
"""

import csv
import re
from difflib import SequenceMatcher

def normalize_name(name):
    """Normalize player names for better matching"""
    if not name:
        return ""
    
    # Remove common suffixes and prefixes
    name = re.sub(r'\s+(Jr\.|Sr\.|II|III|IV|V)$', '', name, flags=re.IGNORECASE)
    
    # Remove punctuation and convert to lowercase
    name = re.sub(r'[^\w\s]', '', name).lower().strip()
    
    # Remove extra spaces
    name = re.sub(r'\s+', ' ', name)
    
    return name

def calculate_similarity(name1, name2):
    """Calculate similarity between two names (0-1)"""
    if not name1 or not name2:
        return 0
    
    # Exact match gets highest score
    if name1 == name2:
        return 1.0
    
    # Use sequence matcher for similarity
    similarity = SequenceMatcher(None, name1, name2).ratio()
    
    # Boost score for names that contain each other
    if name1 in name2 or name2 in name1:
        similarity += 0.2
    
    return min(similarity, 1.0)

def find_best_match(player_name, adp_players, threshold=0.8):
    """Find the best matching player in ADP data"""
    normalized_name = normalize_name(player_name)
    
    best_match = None
    best_score = 0
    
    for adp_player in adp_players:
        adp_name = adp_player['player_name']
        normalized_adp_name = normalize_name(adp_name)
        
        similarity = calculate_similarity(normalized_name, normalized_adp_name)
        
        if similarity > best_score and similarity >= threshold:
            best_score = similarity
            best_match = adp_player
    
    return best_match, best_score

def analyze_keeper_value():
    """Main analysis function"""
    
    adp_file = "../data/processed/2025-ppr-adp-clean.csv"
    roster_file = "../data/processed/bonerslam-2025-players-by-roster.csv"
    output_file = "../output/keeper-value-analysis.csv"
    
    print("🏈 Keeper Value Analysis")
    print("=" * 40)
    
    # Load ADP data
    print("📊 Loading ADP data...")
    adp_players = []
    with open(adp_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            adp_players.append(row)
    
    print(f"✅ Loaded {len(adp_players)} ADP players")
    
    # Load roster data
    print("📋 Loading roster data...")
    roster_players = []
    with open(roster_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            roster_players.append(row)
    
    print(f"✅ Loaded {len(roster_players)} roster players")
    
    # Analyze each roster player
    print("\n🔍 Analyzing keeper value...")
    
    analysis_results = []
    matched_count = 0
    unmatched_players = []
    
    for roster_player in roster_players:
        player_name = roster_player['player_name']
        
        # Find best match in ADP data
        best_match, similarity_score = find_best_match(player_name, adp_players)
        
        if best_match:
            matched_count += 1
            
            # Extract data
            current_adp = int(best_match['adp'])
            current_adp_round = int(best_match['round'])
            last_year_round = int(roster_player['round'])
            
            # Determine if this is a value keeper
            is_value = current_adp_round <= last_year_round
            
            # Create analysis row
            analysis_row = {
                'player_id': roster_player['player_id'],
                'player_name': roster_player['player_name'],
                'player_position': roster_player['player_position'],
                'team': roster_player['team'],
                'manager_name': roster_player['manager_name'],
                'last_year_draft_round': last_year_round,
                'current_adp': current_adp,
                'current_adp_round': current_adp_round,
                'value_keeper': is_value,
                'similarity_score': round(similarity_score, 3),
                'adp_player_name': best_match['player_name']  # For verification
            }
            
            analysis_results.append(analysis_row)
            
            # Show progress for first few matches
            if matched_count <= 10:
                status = "✅ VALUE" if is_value else "❌ OVERVALUED"
                print(f"{status} {player_name:<20} | Last: R{last_year_round} | ADP: R{current_adp_round} | {current_adp:3d} overall")
        
        else:
            # Player not found in ADP data - still include them
            unmatched_players.append({
                'player_name': player_name,
                'team': roster_player['team'],
                'manager': roster_player['manager_name']
            })
            
            # Create analysis row with no ADP data
            last_year_round = int(roster_player['round'])
            analysis_row = {
                'player_id': roster_player['player_id'],
                'player_name': roster_player['player_name'],
                'player_position': roster_player['player_position'],
                'team': roster_player['team'],
                'manager_name': roster_player['manager_name'],
                'last_year_draft_round': last_year_round,
                'current_adp': None,
                'current_adp_round': None,
                'value_keeper': None,  # Can't determine without ADP data
                'similarity_score': None,
                'adp_player_name': None
            }
            
            analysis_results.append(analysis_row)
            
            # Show progress for unmatched players
            if len(unmatched_players) <= 10:
                print(f"❓ NO ADP  {player_name:<20} | Last: R{last_year_round} | No ADP data found")
    
    # Write results to CSV
    print(f"\n💾 Writing analysis to {output_file}...")
    
    fieldnames = [
        'player_id', 'player_name', 'player_position', 'team', 'manager_name',
        'last_year_draft_round', 'current_adp', 'current_adp_round', 'value_keeper',
        'similarity_score', 'adp_player_name'
    ]
    
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(analysis_results)
    
    # Summary statistics
    print(f"\n🎉 Analysis Complete!")
    print(f"📊 Total roster players: {len(roster_players)}")
    print(f"✅ Successfully matched: {matched_count}")
    print(f"❌ Unmatched players: {len(unmatched_players)}")
    print(f"📁 Output file: {output_file}")
    
    # Value keeper statistics (only for matched players)
    matched_results = [r for r in analysis_results if r['current_adp'] is not None]
    value_keepers = [r for r in matched_results if r['value_keeper']]
    overvalued = [r for r in matched_results if not r['value_keeper']]
    
    print(f"\n💰 Value Analysis (for matched players only):")
    print(f"   ✅ Value Keepers: {len(value_keepers)} players")
    print(f"   ❌ Overvalued: {len(overvalued)} players")
    print(f"   ❓ No ADP Data: {len(unmatched_players)} players")
    
    # Show unmatched players
    if unmatched_players:
        print(f"\n⚠️  Unmatched Players ({len(unmatched_players)}):")
        for player in unmatched_players[:20]:  # Show first 20
            print(f"   {player['player_name']:<20} | {player['team']:<15} | {player['manager']}")
        if len(unmatched_players) > 20:
            print(f"   ... and {len(unmatched_players) - 20} more")
    
    # Show some value keepers
    if value_keepers:
        print(f"\n🏆 Top Value Keepers (first 10):")
        # Sort by value (biggest improvement first)
        sorted_value = sorted(value_keepers, key=lambda x: x['last_year_draft_round'] - x['current_adp_round'], reverse=True)
        for player in sorted_value[:10]:
            improvement = player['last_year_draft_round'] - player['current_adp_round']
            print(f"   {player['player_name']:<20} | Last: R{player['last_year_draft_round']} → ADP: R{player['current_adp_round']} | +{improvement} round improvement")
    
    return analysis_results

if __name__ == "__main__":
    analyze_keeper_value()
