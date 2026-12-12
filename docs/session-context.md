# Session Context

> Auto-loaded at session start via OpenCode instructions.
> Keep this current so every session begins with full orientation.

## Current work

- Last merged: `feat/equip-agent-enhancements` (class-aware defaults, supplies, cost tracking, take defaults shortcut)
- All stale branches purged. Repo clean on main.

## Active priority

**World system first, dungeon later.** The world system needs to be functional enough for:
- Conversational character creation
- Encounters and character training
- Equipment and battles
- Quests and navigation
- Lore and story progression

Dungeons are discovered at the end of trails, through rock crevices, or under ruins — they're not the starting point. Focus on making the world system work first.

## Execution order

1. **World system functionality** (current priority)
   - Conversational character creation
   - Encounters and character training
   - Equipment and battles
   - Quests and navigation
   - Lore and story progression
2. **RM81.3** — Real dj2 task test (validate autonomous loop)
3. **RM75** — Corpus guard bug fix (design_oracle old DB compat)
4. **RM80.1** — LLM lifecycle refactor (explicit `ensure_llm()` per entry point)
5. **RM80.2** — In-process mock server fixture (follows from 80.1)
6. **RM81.4** — Desktop operational checks
7. **Dungeon integration** (when world system is functional)

## Next steps

Start with world system functionality: make character creation conversational, implement encounters and training, add equipment and battles, build quest and navigation systems, and develop lore/story progression. Dungeons come later — they're discovered at the end of trails or through rock crevices, not the starting point.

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

### Core project (Determind analysis tool)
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

### Configuration
- `opencode.json` — OpenCode config (model, providers, permissions)
- `determined.cfg` — Determined tool config (LLM profiles, work repos)
- `CLAUDE.md` — Agent entry point (read on new sessions)
- `AGENTS.md` — Agent instructions for this workspace

## Lessons Learned (Persistent Knowledge)

<!-- Key insights that should be remembered across sessions -->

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


---
*Last updated: 2026-11-12*
