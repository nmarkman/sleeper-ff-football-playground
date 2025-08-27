#!/usr/bin/env python3
"""
Auction PDF Parser

This script parses auction draft data from a PDF file and extracts:
- Player Name
- Position
- Tier
- Price

The data is then saved to a CSV file for use in auction draft planning.
"""

import sys
import os
import re
import csv
from typing import List, Dict, Optional

# Add parent directory to path to import config
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from config import get_config

def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extract text from PDF file
    
    Args:
        pdf_path: Path to the PDF file
    
    Returns:
        Extracted text content
    """
    try:
        import PyPDF2
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text()
            return text
    except ImportError:
        print("❌ PyPDF2 not installed. Installing...")
        os.system("pip install PyPDF2")
        try:
            import PyPDF2
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text()
                return text
        except Exception as e:
            print(f"❌ Error reading PDF: {e}")
            return ""
    except Exception as e:
        print(f"❌ Error reading PDF: {e}")
        return ""

def parse_auction_data(text: str) -> List[Dict]:
    """
    Parse auction data from extracted text
    
    Args:
        text: Raw text from PDF
    
    Returns:
        List of player dictionaries with name, position, tier, price
    """
    players = []
    
    # The text is all run together, so we need to parse it differently
    # Look for patterns like: $33Lamar Jackson (BAL)2.113.09.3
    
    current_position = ""
    current_tier = ""
    
    # Split by lines first to find position headers
    lines = text.split('\n')
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        # Look for position headers
        if 'Quarterbacks' in line:
            current_position = 'Quarterbacks'
            print(f"📋 Found position: {current_position}")
        elif 'Running Backs' in line:
            current_position = 'Running Backs'
            print(f"📋 Found position: {current_position}")
        elif 'Wide Receivers' in line:
            current_position = 'Wide Receivers'
            print(f"📋 Found position: {current_position}")
        elif 'Tight Ends' in line:
            current_position = 'Tight Ends'
            print(f"📋 Found position: {current_position}")
        elif 'Kickers' in line:
            current_position = 'Kickers'
            print(f"📋 Found position: {current_position}")
        elif 'Defenses' in line:
            current_position = 'Defenses'
            print(f"📋 Found position: {current_position}")
    
    # Now parse the entire text for player data
    # We need to determine which position each tier belongs to
    # by looking at the text before each tier
    
    # Find all tier markers first
    tier_pattern = r'TIER\s+(\d+)'
    tier_matches = list(re.finditer(tier_pattern, text))
    
    # Process each tier
    for i, tier_match in enumerate(tier_matches):
        tier_num = tier_match.group(1)
        current_tier = f"TIER {tier_num}"
        
        # Determine the position for this tier by looking at the text before it
        # Look back further to find the position header
        start_search = max(0, tier_match.start() - 1000)  # Look back 1000 chars
        text_before = text[start_search:tier_match.start()]
        
        # Check which position section this tier belongs to
        if 'Quarterbacks' in text_before:
            current_position = 'Quarterbacks'
        elif 'Running Backs' in text_before:
            current_position = 'Running Backs'
        elif 'Wide Receivers' in text_before:
            current_position = 'Wide Receivers'
        elif 'Tight Ends' in text_before:
            current_position = 'Tight Ends'
        elif 'Kickers' in text_before:
            current_position = 'Kickers'
        elif 'Defenses' in text_before:
            current_position = 'Defenses'
        else:
            # If we can't determine, try to infer from context
            # Look for the last position mentioned before this tier
            # But be more careful about the order
            positions_found = []
            for pos in ['Quarterbacks', 'Running Backs', 'Wide Receivers', 'Tight Ends', 'Kickers', 'Defenses']:
                pos_matches = list(re.finditer(pos, text[:tier_match.start()]))
                if pos_matches:
                    positions_found.append((pos, pos_matches[-1].start()))
            
            if positions_found:
                # Sort by position in text and take the last one
                positions_found.sort(key=lambda x: x[1])
                current_position = positions_found[-1][0]
                print(f"🏷️  Found tier: {current_tier} ({current_position}) - inferred")
            else:
                print(f"⚠️  Skipping tier: {current_tier} - could not determine position")
                continue
        
        print(f"🏷️  Found tier: {current_tier} ({current_position})")
        
        # Get text from this tier to the next tier (or end)
        start_pos = tier_match.end()
        if i + 1 < len(tier_matches):
            end_pos = tier_matches[i + 1].start()
        else:
            end_pos = len(text)
        
        tier_text = text[start_pos:end_pos]
        
        # Find all player entries in this tier
        # Pattern: $XXPlayerName (TEAM)ADPRISKUP
        # Need to be more specific about the number patterns
        player_pattern = r'\$(\d+)([^(]+?)\(([^)]+)\)(\d+\.\d+)(\d+\.\d+)(\d+\.\d+)'
        player_matches = re.finditer(player_pattern, tier_text)
        
        for player_match in player_matches:
            price = int(player_match.group(1))
            player_name = player_match.group(2).strip()
            team = player_match.group(3).strip()
            adp = float(player_match.group(4))
            risk = float(player_match.group(5))
            up = float(player_match.group(6))
            
            # Skip weird entries like "Budget)8/25/2025$1Dameon Pierce"
            if 'Budget' in player_name or '8/25/2025' in player_name:
                continue
            
            # Map position names to standard abbreviations
            position_map = {
                'quarterbacks': 'QB',
                'quarterback': 'QB',
                'running backs': 'RB',
                'running back': 'RB',
                'wide receivers': 'WR',
                'wide receiver': 'WR',
                'tight ends': 'TE',
                'tight end': 'TE',
                'kickers': 'K',
                'kicker': 'K',
                'defenses': 'DEF',
                'defense': 'DEF',
                'team defenses': 'DEF',
                'team defense': 'DEF'
            }
            
            position = position_map.get(current_position.lower(), current_position.upper())
            
            # Additional position validation based on player names
            # Some players are clearly RBs or WRs but might be misclassified
            rb_names = [
                'Raheem Mostert', 'Ty Johnson', 'Blake Corum', 'Brian Robinson Jr.', 
                'Samaje Perine', 'Jaylen Wright', 'Elijah Mitchell', 'Kenneth Gainwell',
                'Jaleel McLaughlin', 'Isaiah Davis', 'A.J. Dillon', 'Audric Estime',
                'Khalil Herbert', 'Devin Singletary', 'Keaton Mitchell', 'Xavier Legette'
            ]
            
            wr_names = [
                'Adam Thielen', 'Andrei Iosivas', 'Calvin Austin III', 'Alec Pierce',
                'Michael Wilson', 'Darius Slayton', 'Tyler Lockett', 'Ray-Ray McCloud III',
                'Jordan Whittington', 'Josh Reynolds', 'Jalen Coker', 'Tory Horton',
                'Malik Washington', 'Devaughn Vele', 'Allen Lazard', 'DeAndre Hopkins',
                'Joshua Palmer', 'Adonai Mitchell', 'Kayshon Boutte', 'Troy Franklin',
                'Dyami Brown', 'Jalen Nailor', 'Demarcus Robinson', 'Zay Jones',
                'Tre Tucker', 'Roman Wilson', 'Dontayvion Wicks', 'Jalen Tolbert',
                'Greg Dortch', 'Brandin Cooks', 'Jahan Dotson', 'Michael Gallup',
                'Jake Bobo', 'Ja\'Lynn Polk', 'Xavier Restrepo'
            ]
            
            # Override position if player name is in known lists
            if player_name in rb_names and position == 'TE':
                position = 'RB'
                print(f"🔄 Corrected {player_name} from TE to RB")
            elif player_name in wr_names and position == 'TE':
                position = 'WR'
                print(f"🔄 Corrected {player_name} from TE to WR")
            
            player_data = {
                'player_name': player_name,
                'position': position,
                'team': team,
                'tier': current_tier,
                'price': price,
                'adp': adp,
                'risk': risk,
                'up': up
            }
            
            players.append(player_data)
            print(f"✅ {player_name} ({position}) - {current_tier} - ${price}")
    
    return players

def save_to_csv(players: List[Dict], output_file: str) -> None:
    """
    Save player data to CSV file
    
    Args:
        players: List of player dictionaries
        output_file: Output CSV file path
    """
    if not players:
        print("❌ No players found to save")
        return
    
    fieldnames = ['player_name', 'position', 'team', 'tier', 'price', 'adp', 'risk', 'up']
    
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(players)
    
    print(f"📁 Saved {len(players)} players to: {output_file}")

def analyze_data(players: List[Dict]) -> None:
    """
    Analyze the parsed data and show statistics
    
    Args:
        players: List of player dictionaries
    """
    if not players:
        print("❌ No players to analyze")
        return
    
    print(f"\n📊 Data Analysis:")
    print("=" * 50)
    
    # Position breakdown
    positions = {}
    for player in players:
        pos = player['position']
        positions[pos] = positions.get(pos, 0) + 1
    
    print("Position Breakdown:")
    for pos, count in sorted(positions.items()):
        print(f"  {pos}: {count} players")
    
    # Tier breakdown
    tiers = {}
    for player in players:
        tier = player['tier']
        tiers[tier] = tiers.get(tier, 0) + 1
    
    print("\nTier Breakdown:")
    for tier, count in sorted(tiers.items()):
        print(f"  {tier}: {count} players")
    
    # Price ranges
    prices = [player['price'] for player in players]
    print(f"\nPrice Statistics:")
    print(f"  Min: ${min(prices)}")
    print(f"  Max: ${max(prices)}")
    print(f"  Average: ${sum(prices) / len(prices):.1f}")
    
    # Top players by price
    print(f"\nTop 10 Players by Price:")
    top_players = sorted(players, key=lambda x: x['price'], reverse=True)[:10]
    for i, player in enumerate(top_players, 1):
        print(f"  {i:2d}. {player['player_name']:<20} {player['position']:<3} ${player['price']:2d} ({player['tier']})")

def main():
    """Main execution function"""
    print("🏈 Auction PDF Parser")
    print("=" * 40)
    
    # File paths
    pdf_file = "../../data/raw/halfppr-auction.pdf"
    output_file = "../../data/processed/auction-players.csv"
    
    # Check if PDF exists
    if not os.path.exists(pdf_file):
        print(f"❌ PDF file not found: {pdf_file}")
        return
    
    print(f"📄 Reading PDF: {pdf_file}")
    
    # Extract text from PDF
    text = extract_text_from_pdf(pdf_file)
    if not text:
        print("❌ Failed to extract text from PDF")
        return
    
    print(f"✅ Extracted {len(text)} characters from PDF")
    
    # Parse auction data
    print("\n🔍 Parsing auction data...")
    players = parse_auction_data(text)
    
    if not players:
        print("❌ No players found in PDF")
        return
    
    print(f"\n✅ Found {len(players)} players")
    
    # Analyze data
    analyze_data(players)
    
    # Save to CSV
    print(f"\n💾 Saving to CSV...")
    save_to_csv(players, output_file)
    
    print(f"\n🎉 Parsing complete!")
    print(f"📁 Output file: {output_file}")
    print(f"📊 Total players: {len(players)}")

if __name__ == "__main__":
    main()
