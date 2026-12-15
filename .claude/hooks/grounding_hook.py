#!/usr/bin/env python3
"""
Grounding enforcement hook for Determined.
Checks repository context and blocks work if grounding issues are found.
"""

import json
import os
import re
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
    
    return issues

def main():
    """Main entry point for the grounding hook."""
    try:
        # Read the input from stdin
        raw = sys.stdin.buffer.read().decode("utf-8-sig")
        data = json.loads(raw)
        tool_name = data.get("tool_name", "")
        
        # Only check grounding for file operations and work-related tools
        if tool_name in ["Write", "Edit", "Read", "Bash", "PowerShell"]:
            issues = check_grounding()
            
            if issues:
                # Block the operation and report grounding issues
                issue_text = "\n".join(f"❌ {issue}" for issue in issues)
                print(json.dumps({
                    "hookSpecificOutput": {
                        "hookEventName": "PreToolUse",
                        "permissionDecision": "deny",
                        "permissionDecisionReason": f"[grounding] Repository context issues found:\n{issue_text}\n\nPlease review the repository structure and ensure work is being done in the correct repository."
                    }
                }))
                sys.exit(2)
        
        # Allow the operation to proceed
        sys.exit(0)
        
    except Exception as e:
        # If there's an error in the hook, allow the operation to proceed
        # (better to allow work than block everything)
        sys.exit(0)

if __name__ == "__main__":
    main()