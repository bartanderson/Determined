# CORRECT WORKFLOW - Determined and dj2

## The Right Way to Work

**Determined** = Planning and documentation repo
**dj2** = Work repo where actual game code lives

## What Goes Where

### In Determined (C:\Users\bartl\dev\Determined)
- **Planning artifacts**: OpenSpec changes, proposals, designs, tasks
- **Documentation**: About the work, not the actual code
- **Handoff metadata**: MANIFEST.json, rationale.md, verify.md
- **Analysis code**: Orchestration and analysis tools

### In dj2 (C:\Users\artl\dev\dj2)
- **Actual game code**: world/, tools/, tests/
- **Feature branches**: feat/combat-system, feat/encounter-fsm-connectivity
- **The code that runs the game**

## The Correct Workflow

### 1. Plan in Determined
```bash
# Create OpenSpec change
openspec new change "feature-name"
# Write proposal.md, specs/, design.md, tasks.md
# These stay in Determined
```

### 2. Implement in dj2
```bash
# Work on feature branch in dj2
determined_git action="switch" repo="C:/Users/bartl/dev/dj2" branch="feat/feature-name"
# Write actual code in dj2
# Test in dj2
```

### 3. Document in Determined
```bash
# Write documentation about the work
# This stays in Determined
# Don't put actual code in Determined
```

### 4. Use determined_git for dj2
```bash
# Always use determined_git with repo parameter for dj2
determined_git action="add" repo="C:/Users/bartl/dev/dj2" paths=["tools/file.py"]
determined_git action="commit" repo="C:/Users/bartl/dev/dj2" message="message"
# Never use shell git for dj2
```

## What I Did Wrong

❌ **Wrong**: Created actual code files in Determined repo
❌ **Wrong**: Used shell git commands instead of determined_git
❌ **Wrong**: Didn't work on feature branches in dj2
❌ **Wrong**: Put planning artifacts and code in the same place

✅ **Right**: Plan in Determined, implement in dj2
✅ **Right**: Use determined_git for all dj2 operations
✅ **Right**: Work on feature branches in dj2
✅ **Right**: Keep planning and code separate

## Current Correct State

### Determined (main branch)
- ✅ Planning artifacts committed
- ✅ Documentation about work committed
- ✅ No actual code files
- ✅ OpenSpec changes for planning

### dj2 (feat/combat-system branch)
- ✅ Actual code committed (bd84e55)
- ✅ test_game_integration.py working
- ✅ 5/5 scenarios passing
- ✅ Feature branch for combat system work

## Rules to Follow Persistently

1. **Planning in Determined, code in dj2**
2. **Use determined_git for dj2 operations** (never shell git)
3. **Work on feature branches in dj2** (never main/master)
4. **Never put actual code in Determined**
5. **Documentation about work goes in Determined**
6. **OpenSpec changes go in Determined**
7. **Handoff bundles: metadata in Determined, code in dj2**

## Example: Integrated Game Testing System

### What Went Where

**In Determined:**
- `openspec/changes/integrated-game-testing-system/` - Planning artifacts
- `handoffs/dj2/integrated-game-testing/` - Documentation about the work
- `handoffs/dj2/integrated-game-testing/README.md` - Summary and guidance

**In dj2:**
- `tools/test_game_integration.py` - Actual code (commit bd84e55)
- `feat/combat-system` branch - Feature branch for this work

### Why This Separation Matters

1. **Clear organization**: Planning separate from code
2. **Proper version control**: Code versioned with the game
3. **Easy to find**: Know where to look for what
4. **Correct workflow**: Follow the established process
5. **Avoid confusion**: Don't mix planning and implementation

## Next Time

When starting new work:

1. **Plan in Determined** with OpenSpec
2. **Create feature branch in dj2** with determined_git
3. **Implement in dj2** on the feature branch
4. **Document in Determined** about the work
5. **Commit properly** using determined_git for dj2

This keeps everything organized and follows the correct process.