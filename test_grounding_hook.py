#!/usr/bin/env python3
"""
Test script to demonstrate what the grounding hook would check.
This simulates the enforcement mechanism for repository grounding.
"""

import os
import sys
from pathlib import Path

def get_repo_context():
    """Determine which repository we're in and what the context is."""
    cwd = Path.cwd()
    
    # Check if we're in Determined or dj2
    if "Determined" in str(cwd):
        repo = "Determined"
        expected_docs = ["docs/", "tools/", "determined/"]
        game_code = ["world/", "tools/"]  # These should NOT be in Determined
    elif "dj2" in str(cwd):
        repo = "dj2"
        expected_docs = ["docs/", "config/"]
        game_code = ["world/", "tools/", "config/"]
    else:
        repo = "Unknown"
        expected_docs = []
        game_code = []
    
    return {
        "cwd": str(cwd),
        "repo": repo,
        "expected_docs": expected_docs,
        "game_code": game_code
    }

def check_grounding():
    """Check if we're properly grounded before doing work."""
    context = get_repo_context()
    
    print("=== GROUNDING CHECK ===")
    print(f"Current directory: {context['cwd']}")
    print(f"Repository: {context['repo']}")
    print(f"Expected documentation: {context['expected_docs']}")
    print(f"Game code locations: {context['game_code']}")
    
    # Check for common grounding issues
    issues = []
    
    # Check if we're trying to create documentation in the wrong repo
    if context['repo'] == "Determined":
        # Check for documentation files that should be in dj2
        doc_files = list(Path(".").glob("*.md"))
        for doc_file in doc_files:
            if doc_file.name.lower() in ["session_state.md", "session_state_summary.md"]:
                issues.append(f"Session state file '{doc_file}' should be in dj2, not Determined")
            elif any(keyword in doc_file.name.lower() for keyword in ["character", "creation", "persona", "dm"]):
                issues.append(f"Game documentation file '{doc_file}' should be in dj2, not Determined")
    
    # Check if we're trying to create game code in Determined
    if context['repo'] == "Determined":
        if Path("world").exists():
            issues.append("Found 'world/' directory in Determined - game code should be in dj2")
        if Path("config").exists():
            issues.append("Found 'config/' directory in Determined - game code should be in dj2")
    
    # Check for session state files
    if not Path("SESSION_STATE.md").exists():
        issues.append("SESSION_STATE.md not found - no session context available")
    
    if issues:
        print("\n=== GROUNDING ISSUES FOUND ===")
        for issue in issues:
            print(f"❌ {issue}")
        print("\n⚠️  GROUNDING CHECK FAILED - Review these issues before proceeding")
        return False
    else:
        print("\n✅ GROUNDING CHECK PASSED - Safe to proceed")
        return True

if __name__ == "__main__":
    check_grounding()