"""
Vercel entry point for the FastAPI application.
Vercel Python runtime expects the ASGI app to be importable from api/index.py.
"""
import sys
import os

# Ensure the backend root is on the path so all local imports resolve
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import app  # noqa: F401 — Vercel picks up `app` from this module
