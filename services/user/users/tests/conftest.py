import os
import sys

# Allow running tests from repo root
SERVICE_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.abspath(os.path.join(SERVICE_ROOT, "../..")))
