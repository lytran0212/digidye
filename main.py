import sys
import os

# Add attached_assets to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'attached_assets'))

# Import main function from run_app.py
from run_app import main

if __name__ == "__main__":
    main()