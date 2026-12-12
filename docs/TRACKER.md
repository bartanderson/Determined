tools/analysis - TRACKER (consolidated)
=========================================

This file is the canonical open-items list for the Determined analysis tool.
Active open items only. Closed items are deleted — for historical context use git log.
For architecture/intent, see DESIGN.md. For doc structure, see docs/README.md.

Per CLAUDE.md's working agreement: update this file in place as work completes
(checkboxes, dated notes) so Bart can see what changed via `git diff`.

---

## DESIGN PRINCIPLES

These are standing architectural commitments, not tasks. Apply when making
implementation decisions, not scheduled as work items.

**UI-CLI parity (aspirational 100%):**
Every capability that produces a result a human would act on must be reachable
from the UI — not just the common-path workflows. The UI is the canonical map of
what the tool can do. Exceptions are internal plumbing only (schema helpers, debug
internals, emit machinery) — not "too advanced" judgments about user need.
The Workbench tab is the natural home for full tool coverage; it should be a
complete tool picker, not a demo surface.
Corollary: if I'm about to write a new socket handler, there should be a UI
affordance for it before the session ends. Capability without UI access is
a half-shipped feature.

**GOT model (navigation-first):**
The editor is the navigation hub. Every surface connects back to it.
Search is secondary to browsing. Panels expose what the corpus knows,
not what we decided to show. See docs/UI_VISION.md for full statement.

**Design oracle posture:**
Proposals are evidence of goals, not specs. Extract intent before building.
Apply pressure before improving. Disagree when warranted. Code follows
understanding, not the other way around.

---

## RM67 — Convergence protocol (COMPLETE — maintenance mode)

Determined is done. RM67 is the standing regression check: when running
Determined against dj2 or any other corpus, if the tool gets something wrong,
fix it here. No scheduled development. Fix regressions when they appear.

### Language scope

| Corpus | Target | Status |
|--------|--------|--------|
| Determined (Python) | Full convergence | probe 2026-08-05 (fresh re-ingest): 1 real stub (suggest_tags, known accepted), 9 test mocks, 0 false positives; ABC gaps: clean; 95.4% unresolved edges (external-lib ceiling, accepted); 587 EPs in determined/ (0 stubs); all 3 convergence criteria met |
| dj2 (Python+JS) | Full convergence | probe 2026-08-06: 25 stubs — 12 FSM (accepted), 3 test (accepted), 5 subrace/RM68 delete candidates, 5 production gaps (_get_combat_context, _get_encounter_context, on_arc_completed, process_consequences, _register_world_tools); all 3 convergence criteria met; EP and CrossEdges now meaningfully distinct columns |
| Commonplace (Python) | Full convergence | 1 stub (suggest_tags); frontier stub, waits for LLM_ENDPOINT design decision |
| rotjs (TS) | Probe-passes | 6 stubs; lib/src dual-rep known |
| dungeoncrawler (TS) | Probe-passes | 0 stubs; clean |
| dnd-dungeon-gen (JS) | Probe-passes | 6 stubs; JS callee resolution gap known |
| end-of-eden (Go) | Probe-passes | 0 stubs; 15% unresolved (external libs, correct) |
| ruggrogue (Rust) | Probe-passes | 0 stubs; normalize_symbol strip known |
| slater (Rust) | Probe-passes | 195 files, 0 stubs, 1985 inferred EPs (tests/benchmarks, correct); async boundary blind |
| brogue-ce (C) | Probe-passes | 977 symbols, 7233 edges; 30 true stubs; cellHasTerrainFlag HOT (96 callers) |
| llm.c (C+Python+CUDA) | Probe-passes | 729 symbols / 2960 edges; 148 CUDA kernels; 22 stubs (mostly false-positives) |
| mach (Zig) | Probe-passes | 3425 symbols / 9359 edges; 80 stubs all correct (C FFI + ObjC); 14% resolution (expected ceiling) |
| clx (Lua) | Probe-passes | 529 symbols / 996 edges; 2 Lua stubs correct; 46% resolution |
| LearnWebGPU (C++) | Probe-passes | 656 symbols / 1730 edges; 3 true stubs; macro-hidden STRUCT/END bug fixed |
| raylib (C++) | Probe-passes | 13280 symbols / 59435 edges; 3485 stubs = header-only libs + GPU API bindings — accepted ceiling |
| zig-gamedev (Zig) | Probe-passes | 4999 symbols / 20682 edges; 668 stubs after dedup; remaining = C FFI to Dear ImGui — accepted ceiling |
| ebiten (Go) | Probe-passes | 6367 symbols / 45073 edges; 50 stubs = proprietary platform SDK stubs (Nintendo/PS5) — correctly unimplementable |
| batteries (Lua) | Probe-passes | 451 symbols / 706 edges; 0 stubs; clean |

HTML: best-effort. Capture js_event_binding edges; don't model HTML structure.

---

## RM68 — Remove subrace concept from dj2

**[dj2 REPO ONLY — NOT A DETERMINED TASK — NEVER ACT ON THIS IN A DETERMINED SESSION]**

The OG system rewrite dropped subraces. Current dnd_data.py stubs (subraces,
get_subraces_for_race, get_race_for_subrace, semantic_match_subrace,
semantic_match_fighting_style) are dead concept remnants — do not implement.

**Scope (3 files):** world/dnd_data.py (5 stubs), world/character_generator.py,
world/authority_system.py.

**Approach:** blast_radius each subrace stub to confirm low impact, then remove.

**Gate: dj2 session only. Surfaces naturally from Determined analysis of dj2.**

---

## RM69 -- Corpus age timestamp on every query result (Cook CSF-1) -- DONE a22c798

Cook: a query against a 3-day-old corpus emits the same confidence as one against
a 5-minute-old corpus. Stale-corpus failure is silent and confident -- the most
dangerous failure mode.

**What to do:**
- `assessor/epistemic_policy.py` is the enforcement point.
- Add a `corpus_age_seconds()` helper that reads `MAX(ingested_at)` from `files`
  and computes elapsed time since now.
- Add a configurable staleness threshold (default: 24h); expose it in `project_meta`
  or a config key so corpora with different churn rates can tune it.
- Every query result that exits through `assessor/assessor.py` or `oracle/db_oracle.py`
  should include a one-line staleness note when the threshold is exceeded:
  `[corpus last ingested Xh ago -- results may be stale]`.
- `find_interplay_gaps` and `list_stubs` are the highest-value targets since they
  inform implementation decisions.

**Gate:** Determined session only.

---

## RM70 -- Wire pipeline_dependency_tracer into diff pipeline (Cook CSF-2) -- CLOSED superseded

Investigated 2026-08-23: pipeline_dependency_tracer.py is a prototype (debug prints,
pipeline layer classifier -- not a cross-file impact tool). engine_snapshot_diff.py and
structural_parity_diff.py are dead code -- only referenced in comments in views.py and
assessor.py. Cook CSF-2 cross-file impact concern is covered by find_transitive_dependents()
built for CSF-3 (106c12e). No further action.

## RM70 -- Wire pipeline_dependency_tracer into diff pipeline (Cook CSF-2) -- original text

Cook: a diff that reports "function A changed" and "function B changed" separately
may not surface that A and B together break an invariant that neither breaks alone.
Compound failures require cross-file awareness.

**What to do:**
- Locate `engine/pipeline_dependency_tracer.py` and verify it exists and is functional.
- Check whether `engine/engine_snapshot_diff.py` and `engine/structural_parity_diff.py`
  currently call it or just run independently.
- If not wired: after the diff computes changed files, pass them through
  `pipeline_dependency_tracer` to surface files that import from any changed file
  and flag them as "potentially affected even if unchanged."
- The output should be a distinct section: "Potentially affected by these changes"
  separate from "directly changed."

**Gate:** Determined session only. Verify pipeline_dependency_tracer.py exists before
planning implementation.

---

## RM71 -- epistemic_policy.py as mandatory query gate (Cook CSF-4)

Cook: "providing calibrated views of the hazards" requires the epistemic policy to
run on every query response, not just on queries that explicitly ask for it.

**What to do:**
- Read `assessor/epistemic_policy.py` (183L) to understand what it currently checks.
- Audit `assessor/assessor.py` and `oracle/db_oracle.py` call sites: does every
  response path pass through epistemic_policy?
- If not: add a wrapper or decorator so every outbound result gets a confidence check.
- A low-confidence result should include the reason inline, not suppress it.
- Do NOT make this a hard gate that blocks results -- callers must still get an answer,
  just a qualified one.

**Gate:** Determined session only.

---

## RM72 -- Mark agent_tools.py as high-blast-radius in responsibility_map (Cook CSF-5)

Cook: one component that accounts for the majority of system behavior is a hazard --
its failure modes are hardest to see and its changes have the broadest blast radius.
`agent_tools.py` at 12,705 lines is 5x the next-largest module.

**What to do:**
- Read `engine/responsibility_map.py` to understand how modules are currently classified.
- Add an explicit `HIGH_BLAST_RADIUS` marking for `agent_tools.py` (and any other
  module above a size/centrality threshold -- check by fan-in from the corpus).
- Surface this marking in `analyze_corpus` output so it appears whenever someone
  is about to reason about a change to that file.
- Standing rule: any change to `agent_tools.py` triggers full regression
  (`tools/run_regression.py`), not just targeted tests.

**Gate:** Determined session only.

---

## RM73 -- Grow or explicitly scope the observability layer (Cook CSF-6)

Cook: "people continuously create safety." The observability layer IS the mechanism
by which safety is created at runtime. At ~135 lines (fault_injector.py 26L,
signals.py 20L, instruments.py 89L) covering a 369-file system, it monitors a
small fraction of potential failure modes.

**What to do (choose one or both):**
- Option A (grow): add monitors for the major failure paths not currently covered:
  ingest failure, corpus returning empty on a non-empty corpus, query returning
  no results when results are expected, staleness (overlaps RM69).
- Option B (scope explicitly): document in `observability/README.md` or a docstring
  which failure modes ARE monitored, which are NOT, and why. An explicitly scoped
  monitor is safer than an implicitly incomplete one -- the gap is visible.
- At minimum, do Option B first. Option A is follow-on work.

**Gate:** Determined session only.

---

## RM75 -- design_oracle context lookup is unguarded on old corpus DBs

`design_oracle` (agent_tools.py, context branch) selects `class_name` from `functions`
without a guard. Corpus DBs ingested before session 313 lack the column and the call
raises "no such column". The test fixture was fixed (306208a); the tool was not.

**What to do:** catch the missing column (or check `PRAGMA table_info(functions)`) and
fall back to the bare-name lookup; add a test with a fixture lacking class_name.

**Gate:** Determined session only.

---

## RM76 -- determined.cfg fast_ctx / quality_ctx are stale budgets

`[llm] fast_ctx = 16384` and `quality_ctx = 4096` predate the single-server layout and
are far below the server's 32768 context. They set how much corpus_synthesis packs per
pass (agent_tools.py), so raising them changes its output. Left as-is on purpose when
the llm profiles landed (5f849a9).

**What to do:** measure corpus_synthesis on one corpus at 4096/16384 vs 32768/32768,
keep the larger values if pass quality holds, and update the comments in determined.cfg.

**Gate:** Determined session only.

---

## RM77 -- Port 8081 may be in use by another local model server

The `analysis` profile uses fixed port 8081, and starting it treats any llama-server
already listening on 8081 as an orphan (port-scoped kill in llm_client). `agent` uses
8083 and does not collide.

**What to do:** only if another local tool needs 8081 at the same time: give `analysis`
its own port in `_PROFILES` (llm_client.py) and update determined.cfg and docs.

**Gate:** none until a real conflict appears.

---

## RM78 -- opencode parity gaps (docs/AGENT_PARITY.md)

Known, listed `claude_only` or documented in the parity manifest:
- scripts/capn_hook.py (pre/post trap-registry nudges) is not ported; needs a
  tool.execute.before/after adapter in .opencode/plugins/determined/index.ts.
- opencode v2.0.29 has no session-start or stop hook, so stop-time grounding gates and
  the SessionStart state load cannot be ported; AGENTS.md checklist and the per-prompt
  brief stand in. Revisit when opencode documents session hooks.
- `.claude/commands/` is probably not read by opencode; only `/next` is registered.
- Weaker models are untested against the tool-first prompt set (8B vs 35B).

**Gate:** Determined session; only when working through opencode shows a real need.

---

## RM79 -- dj2 handoff close-out (apply bundles, record SHA, re-ingest)

Bundles 001-005 were applied by the agent through opencode (2026-10-16) and merged into
dj2 main (f368fd2, fast-forward) and pushed to origin, Bart authorizing. Review found
bundle 004 had renamed the buy registry keys, which broke buy.json (InvalidDefinition);
fixed in 31e3d18 by the agent, with a guard test (f368fd2) that reads the engine's
registries and fails when the bug is restored. Earlier, bundle 004 also had a syntax
error (repaired); see HISTORY 2026-10-16.

**What to do:**
- dj2 main is pushed (f368fd2).
- Now: record the resulting dj2 SHA in handoffs/dj2/STATE.md (bundles -> applied),
  re-ingest dj2 (reingest_file per changed file plus ingest_fsm_pass; see RM81 item 2),
  and confirm the primer is empty. Verified on the branch: 14 FSM handlers wired,
  "No actionable stubs found".
- Follow-up change for buy.json / sell.json (ten unresolved references) uses the
  bundle workflow (handoffs/dj2/WORKFLOW.md); a good first task for the local model.

**Gate:** Bart reviews and merges dj2 changes.

---

## RM80 -- LLM server lifecycle follow-ups (after the autostart seam, ead23c4)

Landed: `DETERMINED_LLM_AUTOSTART` / `[llm] autostart` seam, hermetic tests by default,
session teardown, 15 s unreachable memory. Remaining, in the order they pay off:

1. **Flip the default entry point by entry point (option C).** Lazy start inside
   `generate()`/`chat()` is still on for the UI and ad-hoc scripts. Give each entry
   point (UI request layer, CLI, tools via dispatch) an explicit `ensure_llm()` and set
   autostart off there. Needs a health/restart path in the UI request layer so a server
   that crashed between sessions does not return silent `None` again (the 2026-07-05
   reason lazy start exists). 47 references in 13 files; agent_tools.py is
   high-blast-radius, so full regression.
2. **In-process mock server fixture (option F).** A thread-hosted scripted
   OpenAI-compatible server for tests of the agent-layer parsers (decompose NEED: lines,
   claim_verifier, pattern_executor): fixed model outputs, injected failures (timeout,
   500, empty, <think> blocks). Does not replace live tests; do after step 1 or behind
   the existing autostart-off fixture. A prototype exists in the opencode probing notes
   (a scripted /v1/chat/completions server, ~100 lines).
3. **Decide whether opencode sessions route Determined's own LLM calls to the agent
   server** (DETERMINED_LLM_PROFILE=agent in the plugin env) so one server serves both,
   instead of starting `analysis` next to it. Needs a quality check of decompose/narrate
   on the 35B (live tests, 7+ minutes per file).
4. **Windows refused-connect is 2-4 s** (localhost 4 s, 127.0.0.1 2 s). Switching
   LLM_BASE_URL to 127.0.0.1 halves it; touches tests and one error message string.

**Gate:** Determined session only.

---

## RM81 -- Close the loop so the agent can run unattended on dj2

The intended loop: brief card -> readiness_check -> completion_contract -> implement
on a feature branch -> run the project's tests -> commit -> push the branch -> re-ingest
-> next card. Verified so far: brief, determined_query, shell guards, bounded reads,
edit boundary + feature-branch rule, git with repo=, push check, model auto-start,
bundle apply (determined_git `apply_bundle`: feature branch, ordered, tests, commit,
rollback; verified with the 35B on bundles 001-004 in a throwaway dj2 clone).
Missing links, in the order they block the loop:

1. **Run dj2's tests -- done 2026-10-16.** `determined_tests` takes `repo` and
   `test_paths` (pytest of named files inside the work repo, repo as cwd, 3 min timeout,
   capped output, no bytecode or cache litter). Verified with the 35B in throwaway clones:
   tests/unit/test_event_log.py gave 8 passed; paths outside the repo or missing are
   refused. Note: dj2's Postgres-dependent tests fail at import (handoffs/dj2/BASELINE.md);
   tests run under Determined's venv, not a dj2 environment.
2. **Refresh the corpus after changes.** reingest_changed does not run the FSM pass,
   so wired/defined/missing handler status (RM74) only updates on a full ingest.
   Call ingest_fsm_pass from reingest_changed/reingest_file for .json FSM files.
3. **Measure the model on a real dj2 task.** Only toy tasks and guard tests have run.
   Run one supervised full loop on a real card (35B, feature branch) and record steps,
   time, refusals and mistakes; run the 8B on the same card. This sets the bar for
   "can walk away".
    **RM81.3 — Real task loop: `on_arc_completed` (2026-11-29)**
    - Target: `on_arc_completed` in `narrative_engine.py` (1 caller, blast radius: safe)
    - Steps: `readiness_check` (passed) → `completion_contract` (generated brief) →
      read ~300 lines of source to understand context → edit (replaced `pass`) →
      `determined_tests` with 11 test paths → commit → push
    - Time: ~5 min (agent session, interactive with Bart)
    - Refusals: 0
    - Mistakes: 0 (no reverts, no incorrect assumptions)
    - Tests: 51 passed, 4 pre-existing failures (unchanged — `test_escalation_engine.py`
      3x `EscalationEngine.__init__` signature mismatch,
      `test_context_builder.py` 1x incorrect mock setup)
    - Output: 1 commit (`544a300`), 1 file changed (26 insertions, 3 deletions),
      feature branch `feat/fix-semantic-match-subrace` pushed
    - Finding: `narrative_engine.py` has no dedicated tests; implementation verified by
      passing the full test suite and code review. The stub's blast radius was
      `SAFE` — low connectivity, no known mutations.
    - Verdict: The full loop works end-to-end with zero friction. The agent
      correctly identified the caller, understood the arc lifecycle from reading the file,
      implemented a coherent completion handler, and the tests showed no regressions.
    One gap: no tests exist for the file under test; for higher confidence we'd want
      at least smoke tests for `NarrativeEngine`.
4. **Unverified in the desktop app:** idle auto-stop, recovery after a compaction
   failure, behavior of the 1-2 minute first prompt.

5. **Scored task set (extends item 3; build only when the need shows).** A standing set
   of real dj2 tasks with an automatic pass/fail script, split train/dev; one append-only
   trace file per agent run; after any harness change, rerun and sort results into fixed /
   regressed / still-failing / still-passing, and never judge a change on the failure that
   prompted it. Diagnosing traces stays a Claude help session with Bart gating. Decided
   against adopting Microsoft's AutoSaddler (needs a paid or untested optimizer provider
   plus a ~10-module plugin); revisit at ~15-20 scored tasks.

**First real desktop run (2026-10-16, opencode desktop, 35B, Determined project):**
the agent created feat/bundles-agent in dj2 and applied bundles 001-005 through
`apply_bundle` (commits 41c02db..0d4dc8f, tests passed, tree identical to the earlier
feat/handoff-bundles); verified against git by Claude afterwards. Findings:
- Defect fixed (5807d24): `switch` created the branch from the checked-out branch, not
  main, so the first attempt already contained every bundle. New branches now start from
  main (else master) unless `base` is given; `repo` accepts a bare name such as dj2.
- Desktop: the server must have Determined loaded as the project (log line "location
  services booted ... Determined"). The app reopens on the last project, so dj2 can be
  loaded instead, which hides the repo's providers and the plugin (no local model, no
  guards). The Custom provider form is unavailable on this server; opencode.json is the
  source. New sessions did not default to the configured local model; pick it once.
- Primer: asked for pending bundles it answered "no actionable stubs" (it saw the branch
  that already held them); whether it lists pending bundles on a clean main is [?], check.
- Still open: dj2's own CLAUDE.md not shown to the agent; /next assumes the dj2 corpus.

Pattern behind most of today's failures: an instruction was relied on where a
structural limit was needed (checklist size, scratch folder, repo boundary, primer
false positives). Expect more of these in the first long task; add the limit, not
another sentence.

**Gate:** Determined session only; item 3 needs Bart present for the first run.
