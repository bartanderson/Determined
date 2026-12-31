---
name: grounded-workflow
description: How to work grounded on any real implementation task — especially in the Determined/dj2 project. Triggers whenever the user asks you to implement, build, fix, or modify something in a real codebase (not just brainstorm). This skill enforces a structured investigation → design → implement flow that prevents wasted effort, missing blockers, and half-understood requirements. Use it for every non-trivial task that touches real code. If the user says "do this", "implement", "fix", "add", "build", "change", "refactor", or any real coding task — use this skill. Do not skip steps for "simple" tasks; the cost of getting it wrong is higher than the cost of being thorough.
---

# Grounded Workflow

A reliable, repeatable flow for turning a user request into correctly-implemented code.

## When to use

Trigger this skill whenever the user asks you to do any of the following in a codebase:
- Implement a feature, stub, or endpoint
- Fix a bug or issue
- Add or modify functionality in any project
- Refactor existing code
- Anything involving real changes to source files

Do **not** use for: reading files, answering questions, brainstorming architecture (use `explore` mode instead), or one-line trivial edits (e.g., fixing a typo in a comment).

## The Flow

There are four phases. Follow them in order. Do not skip phases.

---

### Phase 1: Ground Yourself

Before writing any code or planning implementation, understand what exists.

**If working in the Determined project (AGENTS.md context):**
1. Read `docs/session-context.md` for current work orientation.
2. Run `work_session_primer` to see active cards and pending bundles.
3. If a card is assigned, run `readiness_check` on the symbol before proceeding.
4. If bundles are "pending apply", apply them in ascending ID order **before** any other work.

**For any project:**
1. Identify the entry point — what function, file, or module is the user asking you to work on?
2. Map the scope: What files touch this? What depends on it? What calls it?
3. Use available project tools (Determined queries, grep, glob) to understand the landscape.
4. Look at existing tests for similar functionality — they're your spec.

**Parallel investigation (when worth it):**
- If the task touches **2+ subsystems**, spawn subagents to investigate each in parallel.
- Each subagent gets a specific, independent question (e.g., "What tests cover module X?" / "What are the callers of function Y?").
- Synthesize results before proceeding.
- If the task is contained to a single module or file, investigate serially — parallel overhead isn't worth it.

---

### Phase 2: Design Decisions

Before implementation, make and document the key decisions. Don't implement blind.

**For each task, answer these questions:**
- **What changes?** Which files, which functions, which tests?
- **What stays the same?** What existing behavior must be preserved?
- **What are the tradeoffs?** Option A vs Option B — which do you pick and why?
- **What could break?** What are the risks?

**Decision frameworks:**

| Situation | Approach |
|-----------|----------|
| Adding a new function/method | Follow existing patterns in the codebase. Check how similar functions are structured. |
| Modifying existing code | Minimize surface area. Change one thing at a time. Update tests. |
| Fixing a bug | Understand the root cause first. Write a test that reproduces it. Fix, verify. |
| Refactoring | Ensure tests pass before and after. Large refactors should be incremental. |

**If working in the Determined/dj2 project:**
- Use `completion_contract` to get the structured implementation brief (this is the "spec").
- Use `implementation_order` to understand wave ordering — what needs to exist before what.
- Use `blast_radius` or `list_callers` to understand impact.
- Create a feature branch first (`determined_git switch`, repo=dj2, branch=`feat/<name>`).

---

### Phase 3: Implement

Write the code. Follow the design from Phase 2.

**Rules:**
- Make small, focused commits.
- One logical change per commit.
- Always update tests alongside code changes.
- Run tests before committing.
- In dj2: never commit to main/master; always use feature branches.
- In dj2: use `determined_git` for all git operations (pre-push checks, no force pushes).
- If a Determined bundle is pending apply, apply it first.

**Test strategy:**
- Look at existing tests for the same module — mirror their patterns.
- If there's a test for a similar function, add a parallel test case.
- If there are no tests and the codebase has them elsewhere, add tests.
- If the codebase has no tests at all, note that as a risk.

---

### Phase 4: Verify

Before finishing, confirm the work is solid.

1. **Tests pass** — Run the targeted tests for changed files.
2. **No regressions** — Verify related existing tests still pass.
3. **Style consistency** — Code matches the surrounding style, naming conventions, patterns.
4. **Documentation** — If the change affects public APIs or user-facing behavior, update relevant docs.

**In the Determined/dj2 project:**
- Run `determined_tests` with the changed source files.
- Push with `determined_git push` (runs pre-push check automatically).
- Never force-push. The pre-push check catches secrets, DB/binary/large files, and ensures fast-forward.

---

## Decision Summary

At the end of any task, provide the user with a brief summary:
- What you changed
- Why you made each design decision
- What tests cover the changes
- Any risks or follow-ups

Keep it concise — they want results, not a novel.
