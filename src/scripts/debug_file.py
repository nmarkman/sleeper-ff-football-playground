#!/usr/bin/env python3
"""
Debug script to examine the ADP file structure
"""

def debug_file():
    input_file = "../data/raw/2025-ppr-adp.txt"
    
    print("🔍 DEBUGGING ADP FILE STRUCTURE")
    print("=" * 40)
    
    with open(input_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    lines = content.split('\n')
    print(f"Total lines: {len(lines)}")
    print(f"File size: {len(content)} characters")
    
    print("\n📋 FIRST 50 LINES (with line numbers):")
    for i, line in enumerate(lines[:50]):
        # Show the raw line with visible characters
        raw_repr = repr(line)
        print(f"{i+1:3d}: {raw_repr}")
        
        # Also show if it has tabs
        if '\t' in line:
            print(f"     TABS: {line.count('\\t')} tabs found")
            parts = line.split('\t')
            print(f"     PARTS: {len(parts)} parts: {parts}")
    
    print("\n🔍 LOOKING FOR TAB-SEPARATED LINES:")
    tab_lines = []
    for i, line in enumerate(lines):
        if '\t' in line:
            tab_lines.append((i+1, line))
    
    print(f"Found {len(tab_lines)} lines with tabs")
    for line_num, line in tab_lines[:10]:  # Show first 10
        parts = line.split('\t')
        print(f"Line {line_num}: {len(parts)} parts")
        for j, part in enumerate(parts):
            print(f"  Part {j}: '{part}'")

if __name__ == "__main__":
    debug_file()
