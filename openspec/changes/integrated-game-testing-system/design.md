# Design

## Context

The dj2 game project has built core systems (CombatSystem, ActionResolver) that are tested individually but not integrated. Current testing approach uses unit tests for individual systems, but there's no way to test how these systems work together in realistic game scenarios. This creates a gap where integration issues remain hidden until manual playtesting.

**Current state at dj2 commit `0c2a321`:**
- CombatSystem: Complete with 16 passing tests
- ActionResolver: Complete with 16 passing tests
- Character system: Complete with full stats, abilities, proficiencies
- EventLog: Complete with event emission and tracking
- EncounterGenerator: Complete for generating encounters
- No integrated testing approach exists

**Constraints:**
- Must use actual production code (no mocks or test doubles)
- Must be lightweight and maintainable (single integrated system)
- Must support both isolated and integration testing
- Must be extensible for new scenarios

## Goals / Non-Goals

**Goals:**
- Create a single integrated testing module that exercises multiple game systems together
- Enable automated validation of system integration without manual playtesting
- Support realistic game scenarios (combat, skill challenges, social encounters, mixed)
- Provide clear, actionable test results
- Keep the approach lightweight and maintainable

**Non-Goals:**
- Not creating a separate testing framework or complex infrastructure
- Not modifying existing game systems (combat, action resolution, characters)
- Not adding mocking or test doubles
- Not implementing full game AI or narration testing
- Not creating multiple separate testing systems

## Decisions

### Decision 1: Single Integrated Test Module in dj2

**Choice:** Create one `tools/test_game_integration.py` module in the dj2 repository that handles all integration testing.

**Rationale:**
- Game systems (CombatSystem, ActionResolver, etc.) live in dj2
- Test needs direct access to production code without complex imports
- Keeps all integration testing in one place
- Easy to extend with new scenarios
- Clear separation from production code
- Can be run from command line or as pytest
- Follows project rules: dj2 changes travel via handoff bundles

**Alternatives considered:**
- Test in Determined repo - rejected: would require complex imports from dj2, violates project structure
- Multiple separate test files (combat_tests.py, skill_tests.py, etc.) - rejected: creates maintenance burden
- Extending existing simulation harness - rejected: already has different purpose (balance testing)
- Adding test hooks to game modules - rejected: mixes test code with production code

### Decision 2: Data-Driven Scenario Definitions

**Choice:** Define scenarios as data structures (dicts/lists) rather than hardcoded logic.

**Rationale:**
- Easy to add new scenarios without modifying test runner
- Scenarios are readable and maintainable
- Can be validated separately from test execution
- Enables scenario reuse and composition

**Alternatives considered:**
- Hardcoded test functions - rejected: requires code changes for new scenarios
- External YAML/JSON files - rejected: adds complexity, Python dicts are sufficient
- Scenario builder pattern - rejected: overengineering for current needs

**Example scenario structure:**
```python
{
    "name": "goblin_ambush",
    "type": "combat",
    "party": [character1, character2, character3],
    "monsters": ["goblin_scout", "goblin_scout", "goblin_warrior"],
    "decisions": ["fight", "attack", "attack", "attack"],
    "expected_outcome": "victory"
}
```

### Decision 3: Use Actual Production Code

**Choice:** Import and use actual game systems (CombatSystem, ActionResolver, etc.) without mocks.

**Rationale:**
- Tests real integration, not mocked behavior
- Finds actual bugs in system integration
- No mock maintenance burden
- Tests same code that runs in production
- Realistic scenarios with real mechanics

**Alternatives considered:**
- Mock-based testing - rejected: doesn't test real integration
- Test doubles - rejected: creates maintenance burden and doesn't catch real bugs
- Partial mocking - rejected: inconsistent approach, unclear what's being tested

### Decision 4: Isolation and Integration Modes

**Choice:** Support both isolated system testing and full integration testing via command-line flags.

**Rationale:**
- Isolated testing helps identify which system has issues
- Integration testing validates systems work together
- Command-line flags keep it simple and discoverable
- No need for complex test selection logic

**Alternatives considered:**
- Separate test files for isolated vs integration - rejected: creates maintenance burden
- Test configuration file - rejected: adds complexity
- Automatic detection - rejected: unclear and unpredictable

**Usage:**
```bash
# Run all scenarios
python tools/test_game_integration.py

# Run specific scenario
python tools/test_game_integration.py --scenario goblin_ambush

# Test isolated systems
python tools/test_game_integration.py --isolated combat
python tools/test_game_integration.py --isolated actions
```

### Decision 5: Event Tracking and Validation

**Choice:** Track events emitted during scenario execution and validate they match expected patterns.

**Rationale:**
- Events are the integration point between systems
- Validates event flow is correct
- Helps debug integration issues
- Events are already emitted by production code

**Implementation:**
- Listen to EventLog during scenario execution
- Collect all events emitted
- Validate expected events were emitted
- Report missing or unexpected events

## Risks / Trade-offs

**Risk:** Tests may be slower than unit tests due to full system execution.
**Mitigation:** Scenarios are focused and lightweight; can run specific scenarios for quick testing.

**Risk:** Scenario definitions may become complex as more scenarios are added.
**Mitigation:** Keep scenarios simple and focused; use composition for complex scenarios.

**Risk:** Integration tests may fail due to random elements (dice rolls).
**Mitigation:** Focus on system integration, not specific outcomes; can run multiple times to validate consistency.

**Risk:** Test output may be verbose with many scenarios.
**Mitigation:** Provide summary output; detailed output only for failures or specific scenarios.

**Trade-off:** Using real systems means tests are coupled to production code changes.
**Acceptable:** This is intentional - we want to test real integration, not isolated mocks.

## Migration Plan

1. Create `tools/test_game_integration.py` with basic structure
2. Add scenario definitions for combat encounters
3. Add scenario definitions for skill challenges
4. Add scenario definitions for mixed encounters
5. Add command-line interface
6. Add event tracking and validation
7. Document usage patterns
8. Add to existing test suite (optional)

**Rollback strategy:** Delete the test file and any scenario definitions. No production code is modified.

## Open Questions

None - all decisions are resolved and can be implemented without further clarification.