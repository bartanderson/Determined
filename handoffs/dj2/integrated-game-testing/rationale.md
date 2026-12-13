# Integrated Game Testing System

## Purpose

This bundle adds an integrated testing system to dj2 that exercises multiple game systems (CombatSystem, ActionResolver, Character, EventLog) together in realistic scenarios using actual production code (no mocks).

## What This Adds

### New File: `tools/test_game_integration.py`

A single integrated testing module that provides:

1. **Combat Encounter Testing**
   - Tests combat using actual CombatSystem
   - Real initiative rolls, attack resolution, damage calculation
   - Event tracking and validation

2. **Skill Challenge Testing**
   - Tests skill checks using actual ActionResolver
   - Real ability modifiers, proficiency bonuses, DC checks
   - Event tracking and validation

3. **Mixed Encounter Testing**
   - Tests encounters with multiple phases (combat + skill checks)
   - Validates event flow across phases

4. **Isolation Testing Support**
   - Test individual systems in isolation
   - Command-line flags: `--isolated combat`, `--isolated actions`

5. **Data-Driven Scenarios**
   - Scenarios defined as Python dicts (not hardcoded logic)
   - Easy to extend with new scenarios
   - Includes party characters with full stats

## Usage

```bash
# Run all scenarios
python tools/test_game_integration.py

# Run specific scenario
python tools/test_game_integration.py --scenario goblin_ambush

# Test isolated systems
python tools/test_game_integration.py --isolated combat
python tools/test_game_integration.py --isolated actions

# List available scenarios
python tools/test_game_integration.py --list
```

## Key Features

- **No Mocks**: Uses actual production code (CombatSystem, ActionResolver, etc.)
- **Realistic Scenarios**: Party characters with full stats, abilities, proficiencies
- **Event Validation**: Tracks and validates events emitted during scenarios
- **Clear Results**: Pass/fail output with error details
- **Extensible**: Add new scenarios without modifying test runner

## Example Scenarios Included

1. **goblin_ambush**: Combat encounter with 3 goblins
2. **bandit_encounter**: Combat with defend action
3. **swamp_navigation**: Skill challenge with Athletics, Investigation, Acrobatics
4. **village_negotiation**: Social encounter with Persuasion, Insight
5. **dungeon_crawl**: Mixed encounter with trap avoidance + combat

## Verification

After applying this bundle, verify:

1. **File exists**: `tools/test_game_integration.py` in dj2
2. **Help works**: `python tools/test_game_integration.py --help`
3. **Scenarios list**: `python tools/test_game_integration.py --list`
4. **Scenario runs**: `python tools/test_game_integration.py --scenario goblin_ambush`

## Base SHA

This bundle is based on dj2 commit `0c2a321` (feat/combat-system branch).

## Dependencies

Uses existing game systems:
- `world.combat_system.CombatSystem`
- `world.action_resolver.ActionResolver`
- `world.character.Character`
- `world.bestiary.Monster`
- `world.encounter_models.MonsterInstance`
- `world.event_log.EventLog`

No new dependencies required.

## Application

Apply this bundle to dj2's `feat/combat-system` branch:

```bash
# In dj2 repository
git checkout feat/combat-system
# Apply the patch from this bundle
git apply handoffs/dj2/integrated-game-testing/change.patch
git add tools/test_game_integration.py
git commit -m "Add integrated game testing system"
```

## Notes

- This is additive - no existing game systems are modified
- Tests use actual production code, not mocks or test doubles
- Scenarios are data-driven and can be easily extended
- Event tracking validates integration between systems