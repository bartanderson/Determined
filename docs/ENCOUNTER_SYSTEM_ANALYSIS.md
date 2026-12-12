# Encounter System Analysis

**Date:** 2026-12-11  
**Status:** In Progress  
**Last Updated:** 2026-12-11

## Overview

Analysis of the encounter/event system in dj2 to identify gaps and plan implementation work.

## Current State

### Event Flow Architecture

```
EMITTERS (Events Created)              CONSUMERS (Events Consumed)
======================================= ===============================================

✅ COMPLETE:
├─ FSM Builtins (world/fsm/builtins.py)
│  ├─ encounter.started               ✅ ContextBuilder._get_encounter_context()
│  ├─ encounter.updated               ✅ ContextBuilder._get_encounter_context()
│  ├─ encounter.ended                 ✅ ContextBuilder._get_encounter_context()
│  ├─ combat.initiation.triggered     ✅ ContextBuilder._get_combat_context()
│  ├─ interaction.trade.completed     ✅ (no consumers registered)
│  └─ state.resource.changed          ✅ (no consumers registered)
│
├─ AdjudicationEngine
│  ├─ economy.sell                   ✅ (no consumers registered)
│  ├─ economy.barter                 ✅ (no consumers registered)
│  └─ encounter.generated            ✅ (no consumers registered)
│
└─ WorldController
   └─ movement.entity.completed      ✅ (no consumers registered)

⚠️ PARTIAL (Infrastructure exists, incomplete wiring):
├─ GenericFSM.handle_input()         ⚠️ Only handles fight/flee/parley, not combat resolution
├─ DMChatHandler.process_message()   ⚠️ Routes to FSM but no combat completion logic
└─ EscalationEngine                  ⚠️ Processes events but no combat-related rules

❌ MISSING (No implementation):
├─ Combat System
│  ├─ Combat resolution loop         ❌ NOT IMPLEMENTED
│  ├─ Damage calculation             ❌ NOT IMPLEMENTED
│  ├─ Turn management                ❌ NOT IMPLEMENTED
│  └─ combat_ended event emission    ❌ NEVER TRIGGERED
│
└─ Event Consumers
   ├─ Combat system listeners        ❌ NOT REGISTERED
   ├─ Narrative system listeners     ❌ NOT REGISTERED
   └─ Quest system listeners         ❌ NOT REGISTERED
```

## Key Gaps Identified

### 1. Combat System (CRITICAL)

**Problem:** FSM transitions to `resolving_fight` state but never receives `combat_ended` event.

**Current Flow:**
1. Player chooses "fight" → FSM sends `fight` event
2. FSM transitions to `resolving_fight` state
3. FSM emits `combat.initiation.triggered` event
4. **DEAD END** - No combat system exists to run combat and send `combat_ended`

**What's Missing:**
- Combat resolution loop (turn-based combat)
- Damage calculation and HP tracking
- Turn management (player/monster turns)
- Combat end detection (all monsters dead or player flees)
- `combat_ended` event emission

### 2. Event Consumer Gaps

**Problem:** Events are emitted but no systems subscribe to them for side effects.

**Current Consumers:**
- ✅ ContextBuilder - reads events for context (no side effects)
- ✅ VisualManager - listens for scene changes (partial)
- ❌ Combat system - not implemented
- ❌ Narrative system - not registered
- ❌ Quest system - not registered

### 3. FSM Integration Gaps

**Problem:** FSM wiring incomplete for combat resolution.

**What's Missing:**
- Mechanism to send `combat_ended` when combat finishes
- Combat state tracking outside FSM context
- Integration between combat system and FSM

## Implementation Plan

### Phase 1: Combat System Foundation

**Files to Create:**
- `world/combat_system.py` - Core combat logic
- `tests/unit/test_combat_system.py` - Combat tests

**Components:**
1. `CombatState` - Tracks combat state (turns, HP, initiative)
2. `CombatEngine` - Runs combat rounds
3. `CombatResolver` - Handles damage, death, fleeing
4. Event emission for combat updates

**Integration Points:**
- Wire into `AdjudicationEngine` when FSM enters `resolving_fight`
- Listen for `combat.initiation.triggered` event
- Send `combat_ended` when combat completes

### Phase 2: Event Consumer Registration

**Files to Modify:**
- `world/narrative_system.py` - Add event listeners
- `world/quest_system.py` - Add event listeners (if exists)
- `world/combat_system.py` - Register as event consumer

**Components:**
1. Register listeners with `EventLog.on()` for relevant events
2. Implement side-effect handlers (narrative updates, quest progression)
3. Wire into application lifecycle

### Phase 3: FSM Completion

**Files to Modify:**
- `world/adjudication_engine.py` - Add `combat_ended` handling
- `world/fsm/generic_fsm.py` - Ensure proper state transitions
- `world/dm_chat_handler.py` - Route combat commands

**Components:**
1. Handle `combat_ended` event in `AdjudicationEngine.process()`
2. Transition FSM from `resolving_fight` to `completed`
3. Clean up FSM when combat ends

## Next Steps

1. **Review this analysis** - Confirm priorities and approach
2. **Start with combat system** - Most critical missing piece
3. **Incremental implementation** - Build and test each component
4. **Update this document** - Track progress and decisions

## Related Files

- `config/fsms/encounter.json` - FSM definition
- `world/fsm/builtins.py` - FSM action implementations
- `world/adjudication_engine.py` - Event routing and FSM management
- `world/context_builder.py` - Event consumption for context
- `tests/unit/test_encounter_fsm.py` - FSM tests

## Notes

- FSM infrastructure is solid and working
- Event system is functional but underutilized
- Combat system is the critical missing piece
- Incremental approach: combat first, then consumers, then polish
