# Proposal

## Why

The dj2 game project has built core systems (combat, action resolution) but lacks an integrated testing approach that exercises these systems together in realistic game scenarios. Without this, integration issues remain hidden until manual playtesting, and there's no way to automatically validate that systems work together correctly. A lightweight integrated testing system is needed to harden infrastructure through realistic scenarios before expanding further.

## What Changes

- Create a single integrated testing module (`tools/test_game_integration.py` in dj2) that exercises multiple game systems together
- Add scenario definitions for combat encounters, skill challenges, social encounters, and mixed gameplay
- Enable both isolated system testing and full integration testing using actual production code (no mocks)
- Provide command-line interface for running specific scenarios or all scenarios
- Document the testing approach and usage patterns
- Deliver via handoff bundle to dj2 repository

## Capabilities

### New Capabilities

- `game-integration-testing`: Integrated testing framework for exercising multiple game systems (combat, action resolution, characters, events) together in realistic scenarios. Supports isolated system testing and full integration testing using actual production code.

### Modified Capabilities

None - this is a new testing capability that doesn't modify existing game system behavior.

## Impact

- **New files in dj2**: `tools/test_game_integration.py` (integration tester), scenario definition files
- **Dependencies**: Uses existing game systems (CombatSystem, ActionResolver, Character, EventLog, EncounterGenerator)
- **Testing**: Provides automated validation of system integration without requiring manual playtesting
- **Documentation**: Adds testing guide and usage examples
- **No breaking changes**: This is additive - existing game systems remain unchanged
- **Delivery**: Changes delivered to dj2 via handoff bundle (per project rules)

## Non-goals

- Not creating a separate testing framework or complex test infrastructure
- Not modifying existing game systems (combat, action resolution, characters)
- Not adding mocking or test doubles - tests use actual production code
- Not creating multiple separate testing systems - one integrated approach
- Not implementing full game AI or narration testing (focus on mechanics)

## Base SHA

Facts measured at dj2 commit `0c2a321` (current HEAD on `feat/combat-system` branch).