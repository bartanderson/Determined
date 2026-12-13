# Session Context

> Auto-loaded at session start via OpenCode instructions.
> Keep this current so every session begins with full orientation.

## Branch Management Discipline (CRITICAL)

**Rule: Finish and merge a branch before starting a new one.**

With limited context windows and repeated compaction, juggling multiple branches is risky. 
Always complete work on a feature branch, verify it works, and merge it before starting new work.

**Workflow:**
1. Create feature branch from main
2. Implement and test on that branch
3. Verify all tests pass
4. Merge to main (using `determined_git` merge action)
5. Delete feature branch
6. Only then start new work

**Never:**
- Start new branch while previous branch is unmerged
- Leave work in progress on multiple branches
- Assume branches can be "juggled" without risk

**Why:** Context compaction can lose track of which branch has what work. Clean branch management prevents divergent states and lost work.

## Repository Work Discipline (CRITICAL)

**Rule: dj2 is the work repository. Determined is for analysis and orchestration only.**

**What goes in dj2:**
- All actual game code (world/, tools/, tests/, config/)
- Feature branches for implementation work
- Handoff bundles (the actual code changes)
- Game system documentation that lives with the code

**What goes in Determined:**
- Analysis and orchestration code (determined/ directory)
- Tooling (tools/ directory)
- Session context and tracking docs
- High-level planning that informs dj2 work

**What does NOT go in Determined:**
- Game code (even "planning" code that will become game code)
- Game system documentation that should live in dj2
- Handoff bundles (these are dj2 artifacts)
- OpenSpec changes for dj2 features (these belong in dj2's openspec/)

**Why:** Mixing repositories causes confusion about where work lives and what state it's in. dj2 is the source of truth for the game. Determined is the tooling that helps build and analyze it.

## Current work

- **Last merged**: `feat/combat-system` and `feat/encounter-fsm-connectivity` (2026-12-13)
- **Repository state**: dj2 main is 31 commits ahead of origin/main (not pushed)
- **Integrated systems**: Combat system, action resolver, oracle system, simulation harness, integrated testing
- **World system functionality** is the current focus (character creation, encounters, training, equipment, quests, navigation, lore)
- **Dungeon integration** comes later (dungeons are discovered at the end of trails, not the starting point)
- **Branch discipline**: Documented and enforced (see Branch Management Discipline section)
- **Repository discipline**: Documented and enforced (see Repository Work Discipline section)

### Branch Management Issue (2026-12-13) - RESOLVED

**Problem discovered:** Two feature branches diverged from main without being merged:
- `feat/combat-system`: Combat system, action resolver, integrated testing (14 commits)
- `feat/encounter-fsm-connectivity`: Oracle system, simulation harness (6 commits)

**Root cause:** Started new work on `feat/combat-system` before merging `feat/encounter-fsm-connectivity`, violating branch management discipline.

**Resolution:** Both branches successfully merged into main via temporary branch (`temp-merge-test`). All work now integrated:
- Combat system, action resolver, integrated testing
- Oracle system, simulation harness, evaluation tools
- All tests and documentation

**Status:** ✅ Complete. Main is now 31 commits ahead of origin/main.

### Repository Work Issue (2026-12-13) - DOCUMENTED

**Problem discovered:** Planning artifacts for dj2 work were placed in Determined repository instead of dj2:
- OpenSpec changes for dj2 features were in `Determined/openspec/changes/`
- Handoff bundles were in `Determined/handoffs/dj2/`
- This violates the repository work discipline

**Correct location:** OpenSpec changes and handoff bundles for dj2 features belong in dj2 repository, not Determined.

**Status:** Documented in Repository Work Discipline section above. Future work must follow this rule.

## Active priority

**World system functionality** is the current focus. The world system needs to be functional enough for:
- Conversational character creation
- Encounters and character training
- Equipment and battles
- Quests and navigation
- Lore and story progression

**Dungeon integration** comes later - dungeons are discovered at the end of trails, through rock crevices, or under ruins. Focus on making the world system work first, then integrate dungeons when the world system is functional.

**Branch discipline reminder:** Finish and merge current work before starting new branches. Do not juggle multiple unmerged branches.

## Recent accomplishments

### Branch Merge Resolution (2026-12-13) - COMPLETE

**All feature branches merged into dj2 main:**
- ✅ Combat system (`world/combat_system.py`) - turn-based combat with FSM, dice rolling, event integration
- ✅ Action resolver (`world/action_resolver.py`) - skill checks, saves, contested checks
- ✅ Oracle system (`world/oracle_system.py`) - efficient outcome generation with O(1) lookup
- ✅ Simulation harness (`tools/simulation_harness.py`) - automated balance testing
- ✅ Integrated game testing (`tools/test_game_integration.py`) - multi-system scenario testing
- ✅ Oracle tables (`config/oracle_tables.yaml`) - combat, spell, social, exploration outcomes
- ✅ Combat FSM configuration (`config/fsms/combat.json`)
- ✅ All tests and documentation

**Status:** ✅ Complete. Main is 31 commits ahead of origin/main. Ready to push.

### Integrated Game Testing System (2026-12-13) - COMPLETE

**Created comprehensive integrated testing framework:**
- **Location:** `tools/test_game_integration.py` in dj2
- **Purpose:** Exercise multiple game systems together in realistic scenarios
- **Features:**
  - Uses actual production code (no mocks)
  - Data-driven scenarios (Python dicts)
  - Command-line interface with isolation modes
  - Event tracking and validation
  - 5 working scenarios: goblin_ambush, wolf_encounter, swamp_navigation, village_negotiation, dungeon_crawl
- **Status:** ✅ Complete and working (5/5 scenarios passing)
- **Next:** Wire into AdjudicationEngine and AuthoritySystem, expand coverage, character creation automation

### Formal Methods & Architecture Validation (2026-12-12) - COMPLETE
- **Created formal interface contracts**: `world/interfaces.py` defines architectural boundaries using Python Protocol classes
- **Identified architectural gap**: No formal verification that authority boundaries are respected
- **Key insight**: Need formal methods at architectural level, not just subsystem level
- **Files created**: `world/interfaces.py` with WorldStateInterface, EventLogInterface, AdjudicationInterface, etc.
- **Existing validation infrastructure**: AuthoritySystem, dnd_data validation functions, FSM guard registries, property tests
- **Formal verification infrastructure**: Created TLA+ specs for critical architectural boundaries (MutationAuthority, EventImmutability, VisibilityComputation)
- **Integration progress**: Connected formal verification to existing AuthoritySystem infrastructure

#### Warpspec TLA+ Integration Status (2026-12-12): COMPLETE
- **SUCCESS**: Formal verification infrastructure fully operational with all critical boundaries verified
- **Files created**: 
  - `EscalationEngineSimple.tla` and `.cfg` - working TLA+ spec for escalation engine
  - `ArchitecturalBoundaries.tla` and `.cfg` - architectural boundary verification spec
  - `run_formal_checks.py` - automated formal verification script
  - `MutationAuthority.tla` and `.cfg` - CRITICAL: verifies only AdjudicationEngine mutates WorldState ✓
  - `EventImmutability.tla` and `.cfg` - CRITICAL: verifies EventLog events cannot be modified ✓
  - `VisibilityComputation.tla` and `.cfg` - CRITICAL: verifies ContextBuilder computes visibility once ✓
- **Key achievement**: Successfully verified all critical architectural constraints using TLA+ model checking
- **Verification results**: All 7 specs passing (3 critical boundaries + 4 existing specs)
- **Critical boundaries covered**: Mutation authority, event immutability, visibility computation - all verified
- **Integration progress**: Connected formal verification to existing AuthoritySystem infrastructure
- **Status**: Formal verification infrastructure complete and merged to main

### Merge Infrastructure Enhancement (2026-12-12) - COMPLETE
- **Added merge action to `determined_git` tool**: Enables safe branch merging with safety checks
- **Implementation**: Modified `.opencode/plugins/determined/index.ts` to add merge functionality
- **Features**:
  - Supports no-ff, ff-only, and squash strategies
  - Verifies feature branch exists
  - Requires clean working tree
  - Automatically switches to target branch
  - Validates merge strategy parameter
- **Usage**: `determined_git action="merge" repo=<path> branch=<feature-branch> [target=<target-branch>] [strategy=<strategy>] [message=<message>]`
- **Status**: Tested and working, resolves workflow gap for agents

### Branch Cleanup (2026-12-12) - COMPLETE
- **Merged branches**: `feat/encounter-fsm-stubs` and `feat/visual-asset-system` into main
- **Deleted branches**: Both feature branches deleted after successful merge
- **Repository state**: Clean on main, all work integrated
- **Commits**: 8 commits ahead of remote (merge commits + feature branch commits)

### Corpus Tracking Update (2026-12-12)
- **Updated corpus tracking system** to accurately reflect actual code state
- **Reingested modified files** using `reingest_file` tool:
  - `world/ai_integration.py` - Updated `_register_world_tools` implementation
  - `world/ai_dungeon_master.py` - Updated `process_consequences` implementation
  - `world/dnd_data.py` - Updated all "stub" functions that were actually implemented
  - `world/narrative_engine.py` - Updated `on_arc_completed` implementation

### Stubs Actually Implemented (Were Stubs, Now Complete):
1. **`_register_world_tools`** (ai_integration.py:219-222)
   - **Implementation**: Registers all `@tool` decorated methods from WorldAI class using `self.tool_registry.register_from_class(self)`
   - **Pattern**: Followed the same pattern used in DungeonAI.__init__
   - **Impact**: Enables the `generate_location` and `create_quest` tools to be available to the AI

2. **`process_consequences`** (ai_dungeon_master.py:282-321)
   - **Implementation**: Processes unpaid choices and generates story complications using a three-layer approach (personal, local, ripple)
   - **Pattern**: Based on the ConsequenceTracker's structure and the comment about "three-layer approach"
   - **Impact**: Enables consequence processing for the AI Dungeon Master

### Corpus Status After Update:
- **Before**: 1443 implemented functions | 11 stubs
- **After**: 1458 implemented functions | 4 stubs
- **Shape**: Connectivity-dominant — 66% orphaned vs 4 stubs
- **Primary gap**: CONNECTIVITY — wire existing code, not stub completion

## Upcoming work

### Priority 1: Complete Integration and Push

1. **Push dj2 main to remote**
   - Main is 31 commits ahead of origin/main
   - All integrated work needs to be published
   - Verify remote state after push

2. **Run integration tests**
   - Verify all merged systems work together
   - Run combat system tests
   - Run action resolver tests
   - Run integrated game testing scenarios
   - Run simulation harness tests

3. **Clean up old branches**
   - Delete `feat/combat-system` (merged)
   - Delete `feat/encounter-fsm-connectivity` (merged)
   - Delete `temp-merge-test` (temporary)
   - Delete `verify-merge` (temporary)

### Priority 2: Wire Integrated Testing into Game Systems

1. **Integrate with AdjudicationEngine**
   - Add testing hooks to AdjudicationEngine
   - Enable testing system to validate actions during play
   - Provide testing context for scenario execution

2. **Integrate with AuthoritySystem**
   - Use ActionResolver for action validation
   - Use CombatSystem for combat action validation
   - Add testing-based validation rules

3. **Enable real player actions**
   - Wire testing system into actual gameplay
   - Provide feedback loops for player decisions
   - Validate actions with real game mechanics

### Priority 3: Character Creation Automation

1. **Enhance conversational character creation**
   - Improve existing `guide_character_creation()` in narrative_system
   - Add guided choices with options and paths
   - Probe interests and lock in decisions
   - Provide wrap-up description with name, background, particulars

2. **Add automated testing for character creation**
   - Test different character builds (fighter, wizard, rogue, cleric)
   - Test character creation with different choices
   - Validate character stats and equipment
   - Test edge cases

3. **Integrate with simulation harness**
   - Use simulation harness for automated character testing
   - Integrate oracle system for outcome generation
   - Test character builds with simulation scenarios

### Priority 4: Expand Integration Testing Coverage

1. **Add more combat scenarios**
   - Different enemy types (orc_warrior, dire_wolf, zombie, etc.)
   - Different party compositions (caster-heavy, melee-heavy, balanced)
   - Combat with flee mechanics, defend actions, healing items
   - Boss encounters (goblin_boss, orc_chieftain, etc.)

2. **Add more skill challenge scenarios**
   - All 18 D&D skills covered
   - Different ability score ranges
   - Advantage/disadvantage scenarios
   - Group skill checks, contested checks

3. **Add social and exploration scenarios**
   - Negotiation scenarios (Persuasion, Deception, Intimidation)
   - Insight checks (reading NPC intentions)
   - Animal handling, performance scenarios
   - Travel and navigation checks, survival checks

### Priority 5: World System Functionality (Ongoing)

1. **Conversational character creation**
   - Make character creation conversational and engaging
   - Integrate with existing character creation infrastructure
   - Connect to visual asset templates when ready

2. **Encounters and character training**
   - Implement encounter system for world exploration
   - Add character training and skill development
   - Wire encounter FSM stubs into caller chains

3. **Equipment and battles**
   - Implement equipment system
   - Add battle mechanics
   - Connect to character progression

4. **Quests and navigation**
   - Build quest system
   - Add navigation and travel mechanics
   - Connect to world map and locations

5. **Lore and story progression**
   - Develop lore system
   - Add story arc progression

### Priority 2: Formal Verification Integration
1. **Complete integration with existing validation infrastructure**
   - Connect formal verification to AuthoritySystem
   - Create practical workflow for using formal verification tools
   - Document how to run formal verification checks

2. **Extend formal verification coverage**
   - Add more architectural boundary specs
   - Create property tests for critical invariants
   - Integrate with CI/CD pipeline

### Priority 3: Repository Maintenance
1. **Push merged changes to remote**
   - Main is 8 commits ahead of remote
   - Push main to publish the merged work
   - Consider creating release tags

2. **Repository cleanup**
   - Review and clean up any remaining stale branches
   - Update documentation to reflect current state
   - Archive old session context files

### Priority 4: Rules System Implementation (NEW - 2026-12-12)
1. **Phase 1: Core Mechanics** (CRITICAL)
   - ✅ **Simulation harness complete** - enables automated testing
   - ✅ **Oracle system complete** - efficient outcome tables with O(1) lookup
   - **Next: Build combat system** (`world/combat_system.py`)
     - Implement turn-based combat with initiative
     - Add attack resolution (d20 + modifier vs AC)
     - Add damage calculation and HP tracking
     - Integrate with simulation harness and oracle system for testing
   - **Then: Action resolution** (`world/action_resolver.py`)
     - Implement skill checks, saves, contested checks
     - Wire into AuthoritySystem
     - Integrate oracle outcomes for graded results
   - **Then: Roll oracles** (`world/oracles.py`)
     - ✅ **Oracle system complete** - tables created and optimized
     - Integrate with encounter generator
     - Add more oracle tables as needed

2. **Phase 2: Story & Consequences** (HIGH PRIORITY)
   - Implement character persona system (`world/character_persona.py`)
   - Extend consequence tracking (`world/consequence_engine.py`)
   - Implement time and faction simulation (`world/time_system.py`)

3. **Phase 3: Balance & Testing** (MEDIUM PRIORITY)
   - ✅ **Simulation harness complete** - ready for use
   - ✅ **Oracle system complete** - efficient outcome generation
   - Automated playtesting with persona-driven characters
   - Balance tuning based on simulation data

**Key Documents:**
- `docs/RULES_SYSTEM_ASSESSMENT.md` - Complete rules gap analysis
- `docs/SIMULATION_HARNESS_GUIDE.md` - Simulation harness usage guide
- `docs/SIMULATION_EVALUATION_REPORT.md` - Analysis of simulation results
- `docs/ENCOUNTER_SYSTEM_ANALYSIS.md` - Encounter system analysis
- `docs/SESSION_PROGRESS.md` - Progress tracking log

**Key Code:**
- `tools/simulation_harness.py` - Simulation infrastructure
- `tools/test_simulation_scenarios.py` - Test scenarios
- `tools/evaluate_simulation_results.py` - Evaluation tool
- `world/oracle_system.py` - Efficient oracle system
- `config/oracle_tables.yaml` - Oracle table definitions

**Design Principles:**
- Simple to adjudicate (old school flavor, d20 + modifier vs TN)
- Roll-oracle driven mechanics with efficient lookup
- Story-rich consequences (factions, time, character lives)
- Simulation-driven balance
- Margin-based outcomes (graded success/failure)
- Hybrid approach: oracle tables + AI judgment
- Alignment with existing event/FSM architecture

**Current Focus:**
- Build combat system using simulation insights and oracle outcomes
- Test with simulation harness before full integration
- Iterate based on balance data
- Implement graded outcomes based on margin of success/failure

### Priority 3: Dungeon Integration (When World System is Functional)
- Integrate dungeon_neo subsystem into the main application
- Wire dungeon discovery into world exploration
- Connect dungeons to quest system and story progression

## Session State (2026-12-12)

### Completed This Session
- ✅ Created simulation harness with dice roller, metrics, and persona system
- ✅ Created test scenarios for skill checks, combat, encounter generation, damage
- ✅ Created evaluation tool for comprehensive analysis
- ✅ Fixed simulation accuracy (combat and encounter generation)
- ✅ Committed and pushed simulation harness to dj2 (feat/encounter-fsm-connectivity)
- ✅ Updated session context and progress documents

### Current Repository State
- **Determined**: main branch, clean, pushed to remote
- **dj2**: feat/encounter-fsm-connectivity branch, simulation harness complete
- **Next action**: Build combat system using simulation insights

### Next Session Priorities
1. **Build combat system** (`world/combat_system.py`)
   - Implement turn-based combat with initiative
   - Add attack resolution (d20 + modifier vs AC)
   - Add damage calculation and HP tracking
   - Integrate with simulation harness for testing
2. **Tune balance based on simulation data**
   - Address melee vs caster composition differences
   - Adjust encounter difficulty for better challenge
3. **Continue world system functionality** - Character creation, encounters, equipment, quests, navigation, lore
5. **NEW: Encounter System Completion** - Implement combat system, register event consumers, complete FSM integration (see docs/ENCOUNTER_SYSTEM_ANALYSIS.md)

## Recent decisions

<!-- Key choices and their rationale. Delete old entries that are no longer relevant. -->
- **Skip infrastructure improvements** (delegation, governance, isolation). Feature-branch pattern covers isolation; local models have no budget risk; already have the tools needed.
- **Durable execution** — only if a process-die scenario occurs in practice.
- **Branch management**: merge before accumulating, delete stale branches promptly.
- **Corpus tracking accuracy**: Always reingest files after implementing stubs to update the corpus tracking system. This prevents false positives where implemented functions are still marked as stubs.

## Open questions

<!-- Things to decide or investigate. -->
- N/A

## File map

<!-- Paths to files the agent should know about for this project. -->

### Core project (Determined analysis tool)
- `docs/session-context.md` — **Primary orientation document** (auto-loaded at session start, manage both short and long-term planning here)
- `docs/DESIGN.md` — Architecture and design principles
- `docs/TRACKER.md` — Active open items
- `docs/HISTORY.md` — Historical decisions (grep, don't read whole)
- `docs/GETTING_STARTED.md` — Setup instructions
- `docs/PRACTICES.md` — Working agreements
- `docs/AGENT_PARITY.md` — What each agent wires up

### Work repository (dj2)
- `C:/Users/bartl/dev/dj2/` — Determined game work repo (edit on feature branches only)
- `C:/Users/bartl/dev/dj2/world/equip_agent.py` — Equip agent logic
- `C:/Users/bartl/dev/dj2/world/dm_chat_handler.py` — DM chat handler, equip wiring
- `C:/Users/bartl/dev/dj2/world/narrative_system.py` — Narrative system, character finalization
- `C:/Users/bartl/dev/dj2/world/ai_integration.py` — AI integration, tool registration
- `C:/Users/bartl/dev/dj2/world/ai_dungeon_master.py` — AI Dungeon Master, consequence tracking
- `C:/Users/bartl/dev/dj2/world/dnd_data.py` — D&D data, semantic matching
- `C:/Users/bartl/dev/dj2/world/narrative_engine.py` — Narrative engine, story arcs

### Configuration
- `opencode.json` — OpenCode config (model, providers, permissions)
- `determined.cfg` — Determined tool config (LLM profiles, work repos)
- `CLAUDE.md` — Agent entry point (read on new sessions)
- `AGENTS.md` — Agent instructions for this workspace

## Lessons Learned (Persistent Knowledge)

<!-- Key insights that should be remembered across sessions -->

### Session Management
- **Update session-context.md after each unit of work** to prevent compaction issues and maintain continuity
- **Keep this file current** - it's the single source of truth for session orientation and progress tracking
- **Update "Recent accomplishments" section** as work progresses, not just at session end
- **Update "Next steps" section** to reflect current priorities and avoid stale guidance
- **Let completed items age out gracefully** - don't carry every completed task forward indefinitely
- **Completed work shows up in Determined** when we refresh the corpus, so session_context.md can focus on active work

### Avoiding Loop Patterns
- **Don't get stuck trying to fix one thing** - if you're repeating the same approach without progress, try something different
- **When warpspec config doesn't work** - don't keep trying variations, move on to other validation approaches
- **Focus on progress, not perfection** - the existing validation infrastructure (tests, guards, authority system) is more valuable than perfecting TLA+ specs
- **Use existing tools first** - leverage what's already built (property tests, guard registries, validation functions) before adding new formal methods

### Corpus Tracking System
- **Always reingest files after implementing stubs** using `reingest_file` tool to update corpus tracking
- **Corpus tracking can lag behind actual code state** - functions may be implemented but still marked as stubs
- **Use `list_stubs` and `readiness_check` together** to get accurate status - readiness_check shows "ALREADY COMPLETE" for implemented functions
- **Reingest changed files** with `reingest_changed` to sync corpus without full reingest

### Implementation Patterns
- **Follow existing patterns in the codebase** - use `scaffold_from_pattern` to find similar implementations
- **Check for similar functions** before implementing - many "stubs" may already be implemented
- **Use `completion_contract`** to understand what a function should do before implementing
- **Check `blast_radius`** before making changes to understand impact

### Work Process
- **Use Determined tools systematically** - don't rely on manual grep/search when tools exist
- **Verify implementations** by checking if functions are actually stubs or already implemented
- **Update corpus tracking** after code changes to maintain accurate state
- **Focus on connectivity** over stub completion when corpus analysis shows connectivity-dominant shape

### Tool Usage
- **`reingest_file`** - Update corpus tracking for specific files
- **`reingest_changed`** - Sync all changed files automatically  
- **`readiness_check`** - Shows actual implementation status vs stub tracking
- **`list_stubs`** - Shows functions marked as stubs (may include implemented functions)
- **`scaffold_from_pattern`** - Find similar implementations to follow patterns
- **`completion_contract`** - Understand what a function should do
- **`blast_radius`** - Assess impact of changes
- **`analyze_corpus`** - Get overall corpus analysis and shape assessment
- **`feature_shape`** - Analyze specific subsystem structure and connectivity

### Formal Methods & Architecture
- **warpspec is real and usable** - TLA+ model checker, GPU-accelerated, 4600x faster than TLC
- **Formal interface contracts** - Use Python Protocol classes to define architectural boundaries
- **Architectural verification** - Need formal methods at architectural level, not just subsystem level
- **Authority boundaries** - Formal interfaces make architectural constraints executable and verifiable
- **TLA+ simplification** - Complex specs need simplification to use only enumerable types for model checking
- **Automated verification** - Create scripts to run formal checks automatically and integrate with CI
- **Corpus tracking** - New files must be reingested with `reingest_file` to be tracked by corpus analysis


---
*Last updated: 2026-11-12*
