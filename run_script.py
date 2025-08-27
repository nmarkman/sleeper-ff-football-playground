#!/usr/bin/env python3
"""
Helper script to run other scripts from the root directory.
Usage: python run_script.py <script_name>
"""

import sys
import os
import subprocess

def main():
    if len(sys.argv) != 2:
        print("Usage: python run_script.py <script_name>")
        print("\nAvailable scripts:")
        scripts_dir = "src/scripts"
        for file in os.listdir(scripts_dir):
            if file.endswith('.py'):
                print(f"  - {file[:-3]}")
        sys.exit(1)
    
    script_name = sys.argv[1]
    script_path = f"src/scripts/{script_name}.py"
    
    if not os.path.exists(script_path):
        print(f"❌ Script '{script_name}.py' not found in src/scripts/")
        sys.exit(1)
    
    print(f"🚀 Running {script_name}.py...")
    print("=" * 50)
    
    # Change to scripts directory and run the script
    os.chdir("src/scripts")
    try:
        subprocess.run([sys.executable, f"{script_name}.py"], check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Script failed with exit code {e.returncode}")
        sys.exit(e.returncode)
    except KeyboardInterrupt:
        print("\n⏹️  Script interrupted by user")
        sys.exit(1)

if __name__ == "__main__":
    main()
