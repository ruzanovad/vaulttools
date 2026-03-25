#!/usr/bin/env python3
"""
Entry point for running the Anki MCP server
This script ensures proper Python path setup
"""
import sys
import os

# Add the project root to Python path
project_root = os.path.dirname(os.path.abspath(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Now import and run the server
if __name__ == "__main__":
    from src.mcp_anki_server import mcp
    mcp.run()

