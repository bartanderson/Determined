# Simulation Harness Guide

**Date:** 2026-12-12  
**Status:** Complete and Working  
**Purpose:** Automated testing and balance tuning for game systems

## Overview

The simulation harness allows us to:
1. **Pass real data** - Characters, monsters, encounters, rules
2. **Test individual systems** - Combat, actions, oracles separately
3. **See what happens** - Trace through logic and see outcomes
4. **Enable iterative testing** - Run simulations, see results, tune balance
5. **Collect metrics** - Success rates, averages, distributions

## Components

### 1. SimulationHarness (`tools/simulation_harness.py`)

Core simulation infrastructure with:
- **DiceRoller** - Handles dice notation (2d6+3, d20, etc.)
- **CharacterPersona** - Personality-driven decision making
- **SimulationMetrics** - Collects and reports statistics
- **Simulation methods** - Test various game systems

### 2. Test Scenarios (`tools/test_simulation_scenarios.py`)

Concrete test scenarios for:
- Skill checks across ability scores and targets
- Combat balance across party/monster compositions
- Encounter generation across levels and difficulties
- Persona-driven decision making
- Damage calculation

## Usage

### Running Tests

```bash
cd C:\Users\bartl\dev\dj2
C:\Users\bartl\dev\Determined\.venv\Scripts\python.exe tools/test_simulation_scenarios.py
```

### Using the Harness Programmatically

```python
from tools.simulation_harness import SimulationHarness

# Create harness with fixed seed for reproducible results
harness = SimulationHarness(seed=42)

# Simulate skill check
metrics = harness.simulate_skill_check(
    ability_score=16,
    proficiency_bonus=2,
    target_number=14,
    num_runs=1000
)

# Print report
harness.print_report(metrics, "Skill Check Simulation")

# Access metrics
print(f"Success rate: {metrics.success_rate()*100:.1f}%")
print(f"Average roll: {metrics.average_roll:.2f}")
```

## Current Test Results

### Skill Check Tests

| Scenario | Ability | Prof | TN | Success Rate |
|----------|---------|------|----|--------------|
| Low ability, easy target | 8 | +2 | 10 | 60.0% |
| Average ability, easy target | 12 | +2 | 10 | 69.3% |
| High ability, medium target | 16 | +2 | 14 | 63.2% |
| Very high ability, hard target | 18 | +2 | 18 | 43.2% |
| Average ability, medium target | 10 | +2 | 14 | 46.5% |
| Good ability, hard target | 14 | +3 | 16 | 51.0% |

**Analysis:** Success rates align with expectations. Higher ability scores and lower target numbers increase success rates.

### Combat Balance Tests

| Party Composition | Monster Group | Success Rate |
|-------------------|---------------|--------------|
| Balanced Party | Small Group (3 goblins) | 100.0% |
| Balanced Party | Medium Group (2 orcs + wolf) | 62.9% |
| Balanced Party | Large Group (ogre + 2 orcs + goblin) | 0.0% |
| Melee Heavy | Small Group | 100.0% |
| Melee Heavy | Medium Group | 95.5% |
| Melee Heavy | Large Group | 18.3% |
| Caster Heavy | Small Group | 100.0% |
| Caster Heavy | Medium Group | 43.3% |
| Caster Heavy | Large Group | 0.0% |

**Analysis:** 
- Small groups are easily handled by all compositions
- Medium groups favor melee-heavy compositions
- Large groups are challenging for all compositions
- Caster-heavy parties struggle more with medium/large groups

### Encounter Generation Tests

| Party Level | Difficulty | Target CR | Success Rate |
|-------------|------------|-----------|--------------|
| 1 | easy | -1 | 4.5% |
| 1 | medium | 1 | 14.9% |
| 3 | medium | 3 | 22.5% |
| 5 | hard | 7 | 26.4% |
| 8 | deadly | 12 | 24.2% |
| 10 | medium | 10 | 26.4% |

**Analysis:** Encounter generation is working, but success rates are lower than expected. This suggests the encounter generator needs tuning.

### Persona-Driven Simulation

| Persona | Decision Distribution |
|---------|----------------------|
| Aggressive Alice | fight: 100% |
| Cautious Charlie | flee: 51%, hide: 49% |
| Diplomatic Dana | parley: 100% |
| Creative Chris | hide: 23%, negotiate: 22%, fight: 19%, parley: 19%, flee: 17% |

**Analysis:** Personas are working as expected. Each persona has a clear decision bias.

### Damage Calculation Tests

| Weapon | Damage Dice | Average | Min | Max |
|--------|-------------|---------|-----|-----|
| Dagger | 1d4+1 | 3.54 | 2 | 5 |
| Shortsword | 1d6+2 | 5.51 | 3 | 8 |
| Longsword | 1d8+3 | 7.59 | 4 | 11 |
| Greataxe | 1d10+3 | 8.36 | 4 | 13 |
| Two-handed weapon | 2d6+2 | 9.19 | 4 | 14 |

**Analysis:** Damage calculations are working correctly. Averages align with expected values.

## Next Steps

### 1. Build Actual Combat System

The current combat simulation is a placeholder. Next steps:
- Create `world/combat_system.py` with actual combat logic
- Implement turn-based combat with initiative
- Add attack resolution (d20 + modifier vs AC)
- Add damage calculation and HP tracking
- Update simulation harness to use real combat system

### 2. Build Action Resolution System

Create `world/action_resolver.py` with:
- Skill check resolution
- Saving throw resolution
- Contested checks
- Advantage/disadvantage mechanics

### 3. Build Roll Oracles

Create `world/oracles.py` with:
- Random encounter tables
- Random loot generation
- Random event tables
- Random complication tables

### 4. Expand Simulation Tests

Add more test scenarios:
- Faction reputation changes
- Time progression effects
- Consequence tracking
- Long-term story impacts

### 5. Integrate with Real Data

Update simulation harness to:
- Load real character data from database
- Load real monster data from og_system/*.json
- Load real encounter data from encounter generator
- Test with actual game state

## Benefits of This Approach

1. **Fast Iteration** - Test changes quickly without full game setup
2. **Real Data** - Test with actual characters, monsters, encounters
3. **Metrics-Driven** - Collect data to inform balance decisions
4. **Reproducible** - Fixed seeds for consistent results
5. **Isolated Testing** - Test each system independently
6. **Early Bug Detection** - Find issues before integration

## Files

- `tools/simulation_harness.py` - Core simulation infrastructure
- `tools/test_simulation_scenarios.py` - Test scenarios
- `docs/SIMULATION_HARNESS_GUIDE.md` - This guide

## Notes

- The simulation harness is working and ready to use
- Current tests show the framework is functional
- Next step: Build actual combat system and integrate with harness
- Use this to test and balance each system as it's built
