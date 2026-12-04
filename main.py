"""FitIndex — BMI Tracker app entry point."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.ui import FitIndexApp

if __name__ == '__main__':
    FitIndexApp().run()