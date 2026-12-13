# Verification Steps

## Pre-Application Verification

1. **Check base SHA**: Ensure dj2 is at commit `0c2a321`
   ```bash
   git -C C:\Users\bartl\dev\dj2 log --oneline -1
   ```
   Expected: `0c2a321 Add session preservation and readiness documents`

2. **Check branch**: Ensure on `feat/combat-system` branch
   ```bash
   git -C C:\Users\bartl\dev\dj2 branch --show-current
   ```
   Expected: `feat/combat-system`

3. **Check clean state**: Ensure working tree is clean
   ```bash
   git -C C:\Users\bartl\dev\dj2 status
   ```
   Expected: `nothing to commit, working tree clean`

## Application Verification

1. **Apply patch**: Apply the bundle patch
   ```bash
   cd C:\Users\bartl\dev\dj2
   git apply ..\Determined\handoffs\dj2\integrated-game-testing\change.patch
   ```

2. **Verify file exists**: Check that the test file was created
   ```bash
   Test-Path C:\Users\bartl\dev\dj2\tools\test_game_integration.py
   ```
   Expected: `True`

3. **Verify imports work**: Test that the module can be imported
   ```bash
   cd C:\Users\bartl\dev\dj2
   python -c "from tools.test_game_integration import GameIntegrationTester; print('Import successful')"
   ```
   Expected: `Import successful`

## Post-Application Verification

1. **Help command**: Verify CLI help works
   ```bash
   cd C:\Users\bartl\dev\dj2
   python tools/test_game_integration.py --help
   ```
   Expected: Shows usage information with examples

2. **List scenarios**: Verify scenario listing works
   ```bash
   cd C:\Users\bartl\dev\dj2
   python tools/test_game_integration.py --list
   ```
   Expected: Lists 5 scenarios (goblin_ambush, bandit_encounter, swamp_navigation, village_negotiation, dungeon_crawl)

3. **Run combat scenario**: Verify combat testing works
   ```bash
   cd C:\Users\bartl\dev\dj2
   python tools/test_game_integration.py --scenario goblin_ambush
   ```
   Expected: Combat scenario runs successfully, shows combat log, events emitted

4. **Run skill challenge**: Verify skill challenge testing works
   ```bash
   cd C:\Users\bartl\dev\dj2
   python tools/test_game_integration.py --scenario swamp_navigation
   ```
   Expected: Skill challenge runs successfully, shows check results

5. **Run all scenarios**: Verify full test suite works
   ```bash
   cd C:\Users\bartl\dev\dj2
   python tools/test_game_integration.py
   ```
   Expected: All scenarios run, summary shows pass/fail counts

6. **Verify no mocks**: Check that test uses real systems
   ```bash
   cd C:\Users\bartl\dev\dj2
   Select-String -Path tools\test_game_integration.py -Pattern "import.*mock|MagicMock|Mock\("
   ```
   Expected: No matches (no mock imports)

## Success Criteria

Bundle is successfully applied when:
- ✅ File `tools/test_game_integration.py` exists in dj2
- ✅ Module can be imported without errors
- ✅ Help command shows usage information
- ✅ Scenario listing works
- ✅ Combat scenario runs successfully
- ✅ Skill challenge scenario runs successfully
- ✅ All scenarios run with summary output
- ✅ No mock imports detected in test code

## Rollback

If verification fails, rollback:
```bash
cd C:\Users\bartl\dev\dj2
git checkout -- tools/test_game_integration.py
# Or if file was newly created:
Remove-Item tools\test_game_integration.py
```