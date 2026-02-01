"""
20-20-20 Eye Care Assistant - Modular Version
Entry point for the application
"""

import sys
from modules.app import main

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
