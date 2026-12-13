# Spec Delta

## Purpose

Integrated testing framework for exercising multiple game systems (combat, action resolution, characters, events) together in realistic scenarios. Supports isolated system testing and full integration testing using actual production code without mocks.

## ADDED Requirements

### Requirement: Integrated test runner executes game scenarios
The system SHALL provide a single integrated test runner that can execute game scenarios using actual production code (CombatSystem, ActionResolver, Character, EventLog).

#### Scenario: Run all scenarios
- **WHEN** user runs `python tools/test_game_integration.py`
- **THEN** all defined scenarios execute using real game systems
- **THEN** results are printed showing success/failure for each scenario

#### Scenario: Run specific scenario
- **WHEN** user runs `python tools/test_game_integration.py --scenario goblin_ambush`
- **THEN** only the specified scenario executes
- **THEN** detailed results are printed for that scenario

### Requirement: Combat encounter testing
The system SHALL test combat encounters using the actual CombatSystem with real initiative rolls, attack resolution, and damage calculation.

#### Scenario: Test combat with party vs monsters
- **WHEN** combat scenario is executed with a party of characters vs monsters
- **THEN** CombatSystem.start_combat() is called with real Character objects
- **THEN** initiative is rolled using actual DiceRoller
- **THEN** attacks are resolved using real attack resolution mechanics
- **THEN** combat outcomes (victory/defeat/fled) are determined correctly

#### Scenario: Verify combat events are emitted
- **WHEN** combat encounter completes
- **THEN** combat.initiation.triggered event is emitted
- **THEN** combat.attack.resolved events are emitted for each attack
- **THEN** combat.ended event is emitted with correct outcome

### Requirement: Skill challenge testing
The system SHALL test skill challenges using the actual ActionResolver with real skill checks, saving throws, and contested checks.

#### Scenario: Test skill check scenario
- **WHEN** skill challenge scenario is executed
- **THEN** ActionResolver.resolve_skill_check() is called with real Character objects
- **THEN** ability modifiers and proficiency bonuses are applied correctly
- **THEN** success/failure is determined by DC comparison
- **THEN** critical success/failure outcomes are tracked

#### Scenario: Verify skill check events are emitted
- **WHEN** skill check completes
- **THEN** action.skill_check.resolved event is emitted
- **THEN** event includes roll, total, DC, success, and outcome data

### Requirement: Mixed encounter testing
The system SHALL test mixed encounters that combine combat, skill checks, and social interactions in sequence.

#### Scenario: Test encounter with multiple phases
- **WHEN** mixed encounter scenario is executed
- **THEN** each phase (combat, skill check, social) executes in order
- **THEN** events from all phases are tracked and emitted
- **THEN** overall encounter outcome is determined correctly

### Requirement: Isolated system testing
The system SHALL support testing individual game systems in isolation while still using real production code.

#### Scenario: Test combat system in isolation
- **WHEN** user runs `python tools/test_game_integration.py --isolated combat`
- **THEN** only combat-related scenarios execute
- **THEN** other systems (skill checks, social encounters) are not tested

#### Scenario: Test action resolver in isolation
- **WHEN** user runs `python tools/test_game_integration.py --isolated actions`
- **THEN** only action resolution scenarios execute
- **THEN** combat scenarios are not tested

### Requirement: Scenario definitions are data-driven
The system SHALL define scenarios as data structures (not hardcoded logic) to enable easy extension and maintenance.

#### Scenario: Add new scenario
- **WHEN** developer adds a new scenario definition
- **THEN** it can be executed without modifying the test runner code
- **THEN** scenario includes party composition, encounter type, and expected outcomes

#### Scenario: Scenario includes party characters
- **WHEN** scenario is defined
- **THEN** it specifies party members with full character stats (abilities, skills, proficiencies)
- **THEN** it specifies equipment and resources available to the party

### Requirement: Results are actionable
The system SHALL produce results that clearly indicate what succeeded, what failed, and why.

#### Scenario: Scenario fails
- **WHEN** a scenario fails during execution
- **THEN** output shows which scenario failed
- **THEN** output shows the specific error or assertion that failed
- **THEN** output includes relevant game state at time of failure

#### Scenario: All scenarios pass
- **WHEN** all scenarios complete successfully
- **THEN** output shows summary with count of passed scenarios
- **THEN** output shows any warnings or notable events

### Requirement: No mocks or test doubles
The system SHALL use actual production code for all game systems, not mocks or test doubles.

#### Scenario: Verify real systems are used
- **WHEN** integration test runs
- **THEN** CombatSystem instance is the actual production CombatSystem
- **THEN** ActionResolver instance is the actual production ActionResolver
- **THEN** Character objects are actual Character instances from world.character
- **THEN** EventLog is the actual production EventLog

#### Scenario: No mock imports
- **WHEN** test code is reviewed
- **THEN** it does not import unittest.mock or create Mock objects
- **THEN** it does not use MagicMock, Patch, or similar test doubles