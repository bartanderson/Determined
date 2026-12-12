# Session Handover Skill

## Purpose
Create a comprehensive handover document at the end of a session to ensure continuity when starting a new session, especially when context compaction might occur.

## When to Use
- At the end of any session that did substantive work
- When the session is getting long (10+ tool calls, extended multi-step work)
- Before context compaction hits
- When you want to ensure the next session can continue smoothly

## Process

### 1. Gather Current State
- Run `git log --oneline -5` to see recent commits
- Run `determined_query` with `work_session_primer` to get current priorities
- Check what was accomplished this session

### 2. Create Handover Document
Create a file like `SESSION_HANDOVER_YYYY-MM-DD.md` with:

#### What Was Accomplished
- List all commits made this session
- Summarize key decisions and design choices
- Note any important context for future work

#### What Determined Is Tracking
- Current priorities from `work_session_primer`
- Critical path stubs and next steps
- Any gaps or issues discovered

#### Recommended Next Steps
- Prioritized list of what to work on next
- Specific commands or queries to run
- File locations and branch status

#### How to Resume
- Step-by-step instructions for continuing work
- What to read first
- What queries to run
- What to check before starting

### 3. Commit and Push
- Add the handover document to the repo
- Commit with message like "Add session handover document for compaction resilience"
- Push to remote if appropriate

### 4. Optional: Create Skill
If this process is used frequently, create a skill that automates the handover process.

## Template Structure

```markdown
# Session Handover — YYYY-MM-DD

## What Was Accomplished This Session

### [Main Work Area]
- [List of commits and decisions]
- [Key design choices made]
- [Important context]

## What Determined Is Tracking

### Current Priorities
- [List from work_session_primer]

### Critical Path Stubs
- [List of stubs that callers are waiting on]

### Other Gaps
- [Any issues discovered]

## Recommended Next Steps

### Priority 1: [Highest Priority Work]
1. [Specific task with commands]
2. [Next task]

### Priority 2: [Secondary Work]
1. [Task]

### Priority 3: [Future Work]
1. [Task]

## How to Resume After Compaction

1. Read this file first
2. Run `determined_query` with `work_session_primer`
3. Run `determined_query` with `readiness_check` on top priority
4. Run `determined_query` with `completion_contract` before implementing
5. Check `docs/design/` for relevant documents
6. [Branch status and file locations]

## File Locations
- [Key files and their locations]
- [Branch names and status]
- [Important documents]
```

## Benefits
- Ensures continuity across sessions
- Survives context compaction
- Provides clear resume instructions
- Captures important context that might be lost
- Helps avoid re-deriving settled decisions

## Example Usage
```bash
# At end of session
python tools/create_handover.py --session-date 2026-12-11

# Or manually create the document
# Then commit and push
```
