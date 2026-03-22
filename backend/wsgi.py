import os
import sys

# Add the app directory to Python path
sys.path.insert(0, os.path.dirname(__file__))

from app.main import app
