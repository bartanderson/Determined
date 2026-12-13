# Tasks

## 1. Create Integration Test Module Structure (in dj2)

- [ ] 1.1 Create `tools/test_game_integration.py` in dj2 with basic class structure and imports
  - Verification: File exists in dj2 and can be imported without errors
  - Who: Claude creates via handoff bundle, user verifies with `python -c "from tools.test_game_integration import GameIntegrationTester"` in dj2

- [ ] 1.2 Add command-line interface with argparse for scenario selection and isolation modes
  - Verification: Running `python tools/test_game_integration.py --help` in dj2 shows usage information
  - Who: Claude creates via handoff bundle, user verifies by running help command in dj2

## 2. Implement Combat Encounter Testing

- [ ] 2.1 Add method to test combat encounters using actual CombatSystem
  - Verification: Method exists and can be called with party and monster list
  - Who: Claude creates, user verifies by running combat scenario

- [ ] 2.2 Create combat scenario definitions (goblin ambush, bandit encounter, etc.)
  - Verification: Scenarios are defined as data structures with party, monsters, decisions
  - Who: Claude creates, user verifies scenarios can be loaded

- [ ] 2.3 Implement combat event tracking and validation
  - Verification: Events are collected and validated (combat.initiation.triggered, combat.attack.resolved, combat.ended)
  - Who: Claude creates, user verifies events are emitted correctly

## 3. Implement Skill Challenge Testing

- [ ] 3.1 Add method to test skill challenges using actual ActionResolver
  - Verification: Method exists and can be called with party and challenge definition
  - Who: Claude creates, user verifies by running skill challenge scenario

- [ ] 3.2 Create skill challenge scenario definitions (athletics checks, perception checks, etc.)
  - Verification: Scenarios are defined as data structures with checks, DCs, characters
  - Who: Claude creates, user verifies scenarios can be loaded

- [ ] 3.3 Implement skill check event tracking and validation
  - Verification: Events are collected and validated (action.skill_check.resolved)
  - Who: Claude creates, user verifies events are emitted correctly

## 4. Implement Mixed Encounter Testing

- [ ] 4.1 Add method to test mixed encounters (combat + skill checks + social)
  - Verification: Method exists and can execute multiple phases in sequence
  - Who: Claude creates, user verifies by running mixed encounter scenario

- [ ] 4.2 Create mixed encounter scenario definitions
  - Verification: Scenarios are defined with multiple phases and expected outcomes
  - Who: Claude creates, user verifies scenarios can be loaded

- [ ] 4.3 Implement event tracking across multiple phases
  - Verification: Events from all phases are tracked and validated
  - Who: Claude creates, user verifies events are collected correctly

## 5. Implement Isolation Testing Support

- [ ] 5.1 Add isolation mode support to filter scenarios by system type
  - Verification: `--isolated combat` runs only combat scenarios, `--isolated actions` runs only action scenarios
  - Who: Claude creates, user verifies isolation modes work

- [ ] 5.2 Test isolation modes with existing scenarios
  - Verification: Isolated testing produces correct results for each system type
  - Who: Claude creates, user verifies by running isolated tests

## 6. Implement Results Reporting

- [ ] 6.1 Add result collection and summary reporting
  - Verification: Output shows pass/fail counts and scenario names
  - Who: Claude creates, user verifies output format

- [ ] 6.2 Add detailed failure reporting with game state
  - Verification: Failed scenarios show error details and relevant game state
  - Who: Claude creates, user verifies failure output

- [ ] 6.3 Add warning reporting for notable events
  - Verification: Output includes warnings for unusual events or conditions
  - Who: Claude creates, user verifies warning output

## 7. Create Documentation

- [ ] 7.1 Add usage documentation to test_game_integration.py docstring
  - Verification: Docstring explains how to run scenarios, isolation modes, and add new scenarios
  - Who: Claude creates, user verifies docstring is clear

- [ ] 7.2 Create example scenarios file showing how to define scenarios
  - Verification: Example file demonstrates scenario structure and usage
  - Who: Claude creates, user verifies examples are accurate

## 8. Verify Integration

- [ ] 8.1 Run all scenarios and verify they execute without errors
  - Verification: All scenarios complete successfully or show clear failure messages
  - Who: Claude runs, user verifies output

- [ ] 8.2 Verify no mocks or test doubles are used in test code
  - Verification: Code review confirms only production imports, no unittest.mock
  - Who: Claude verifies, user confirms via code review

- [ ] 8.3 Verify events are emitted correctly for all scenarios
  - Verification: Event tracking shows expected events for each scenario type
  - Who: Claude verifies, user confirms event output

## 9. Create and Apply Handoff Bundle for dj2

- [ ] 9.1 Create handoff bundle with test_game_integration.py and scenario definitions
  - Verification: Bundle is created in handoffs/dj2/ with change.patch, MANIFEST.json, rationale.md, verify.md
  - Who: Claude creates, user verifies bundle structure

- [ ] 9.2 Verify bundle applies cleanly to dj2 base_sha (0c2a321)
  - Verification: Bundle applies without conflicts in throwaway clone
  - Who: Claude verifies, user confirms bundle is valid

- [ ] 9.3 Apply bundle to dj2 feat/combat-system branch
  - Verification: Bundle applies successfully and test file exists in dj2
  - Who: User applies bundle, Claude verifies file exists

- [ ] 9.4 Document bundle usage and application instructions
  - Verification: Bundle rationale.md explains what it does and how to apply it
  - Who: Claude creates, user verifies documentation is clear