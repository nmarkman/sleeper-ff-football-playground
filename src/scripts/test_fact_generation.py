#!/usr/bin/env python3
import csv
import os
from openai import OpenAI

def get_openai_client() -> OpenAI:
    """Initialize OpenAI client with API key from environment or user input"""
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        api_key = input("Please enter your OpenAI API key: ").strip()
        if not api_key:
            raise ValueError("OpenAI API key is required")
    
    return OpenAI(api_key=api_key)

def generate_player_fact(client: OpenAI, player_name: str):
    """Generate a fun fact for a given player using OpenAI API"""
    prompt = f"""Generate a concise, interesting fun fact about NFL player {player_name}. 
Focus on unique achievements, records, college career highlights, or personal background. 
Keep it to 1-2 sentences maximum.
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

def main():
    print("🏈 Testing NFL Player Fact Generator")
    print("=" * 40)
    
    # Test with first 3 players from CSV
    test_players = []
    with open('../data/processed/elite-league-updated.csv', 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader):
            if i < 3:  # Only test first 3 players
                test_players.append(row['Player'])
            else:
                break
    
    print(f"Testing with players: {test_players}")
    
    # Initialize OpenAI client
    try:
        client = get_openai_client()
        print("✅ OpenAI client initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize OpenAI client: {e}")
        return
    
    # Test fact generation
    for player in test_players:
        print(f"\n🔍 Generating fact for: {player}")
        fact = generate_player_fact(client, player)
        if fact:
            print(f"✅ Success: {fact}")
        else:
            print(f"❌ Failed to generate fact")
    
    print("\n✅ Test completed!")

if __name__ == "__main__":
    main() 