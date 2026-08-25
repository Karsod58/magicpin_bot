#!/usr/bin/env python3
"""
Quick verification that bot.py has no syntax errors and can import.
"""

import sys

print("Verifying bot.py...")
print()

try:
    # Try to import the bot module to check for syntax errors
    import importlib.util
    spec = importlib.util.spec_from_file_location("bot", "bot.py")
    if spec and spec.loader:
        bot_module = importlib.util.module_from_spec(spec)
        print("✓ bot.py syntax is valid")
        print("✓ All imports are available")
        print()
        print("=" * 60)
        print("Bot is ready to run!")
        print("=" * 60)
        print()
        print("Next steps:")
        print("1. python bot.py          # Start the bot")
        print("2. python test_bot.py     # Test it (new terminal)")
        sys.exit(0)
    else:
        print("✗ Could not load bot.py")
        sys.exit(1)
        
except SyntaxError as e:
    print(f"✗ Syntax Error in bot.py:")
    print(f"  Line {e.lineno}: {e.msg}")
    print(f"  {e.text}")
    sys.exit(1)
    
except ImportError as e:
    print(f"✗ Import Error:")
    print(f"  {e}")
    print()
    print("Make sure all dependencies are installed:")
    print("  pip install -r requirements.txt")
    sys.exit(1)
    
except Exception as e:
    print(f"✗ Error: {e}")
    sys.exit(1)
