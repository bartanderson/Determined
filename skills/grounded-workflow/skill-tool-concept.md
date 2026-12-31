# Skill Tool Concept — Division of Duties

## Problem

Today, subagent launches are ad-hoc: any agent can spawn any other agent with no
structured division of labor. The main conversation carries all context; subagents
inherit it all. There's no "permissions model" for what a subagent is allowed to do.

The **skill tool** is a prototype for a future OpenCode feature where agents define
structured roles with explicit capabilities and constraints.

## Concept: Skill as Agent Role Definition

A "skill" in this context is not just instructions (like SKILL.md). It's a **role
definition** that says:

```
Skill: Investigator
  - Can run: determined_query, grep, read, glob, determined_tests
  - Cannot run: determined_git (commit/push), shell (except limited commands)
  - Max steps: 6
  - Context budget: read with offset/limit, grep with filters
  - Purpose: Investigate code without modifying anything
```

```
Skill: Implementer
  - Can run: determined_git (switch/add/commit), edit, determined_tests
  - Cannot run: determined_git (push), shell, webfetch
  - Max steps: 10
  - Context: receives findings from Investigator as structured brief
  - Purpose: Write code based on investigation results
```

```
Skill: Reviewer
  - Can run: determined_git (diff/log), determined_tests, read, grep
  - Cannot run: determined_git (commit/push/switch), edit, shell
  - Max steps: 4
  - Purpose: Validate changes, run tests, report issues
```

## How It Works in Practice

### 1. Skill Registration

The user (or system) defines skills in `opencode.json`:

```json
{
  "skills": {
    "investigator": {
      "agent": "explore",
      "tools": ["determined_query", "grep", "read", "glob", "determined_tests"],
      "deny": ["determined_git", "shell", "edit", "webfetch", "websearch"],
      "steps": 6,
      "prompt_template": "Investigate: {brief}",
      "return_format": "structured"
    },
    "implementer": {
      "agent": "general",
      "tools": ["edit", "determined_git", "determined_tests", "determined_query"],
      "deny": ["shell", "webfetch", "websearch"],
      "steps": 10,
      "prompt_template": "Implement based on: {investigation_results}",
      "return_format": "summary"
    }
  }
}
```

### 2. Skill Invocation

```
// Main agent receives task: "Add a feature to X"
// Main agent decides which skills to use:
1. Launch "investigator" to research X
2. Receive structured findings
3. Launch "implementer" with findings as input
4. Launch "reviewer" to validate
```

### 3. Context Passing

- Main agent keeps the high-level plan
- Subagents only see: their skill's allowed tools + the brief
- Briefs are structured, not verbose conversation dumps
- Each subagent's context is bounded by its skill's constraints

## Key Design Decisions

### What a skill defines:
1. **Which agent type** (`explore` vs `general`)
2. **Tool allowlist/denylist** — what it can and cannot do
3. **Step limit** — prevents unbounded context growth
4. **Prompt template** — how the brief is formatted
5. **Return format** — what the subagent should output (structured, summary, raw)

### What a skill does NOT define:
- The actual task logic (that's the agent's job)
- How to coordinate between skills (that's the main agent's job)
- Permissions beyond tools (file write restrictions come from workspace)

## Testing Plan

Test one realistic scenario: **grounded-workflow parallel investigation**

Scenario: User asks "Add trade state machine handoff support to the dj2 project"

1. Main agent identifies 2+ subsystems to investigate
2. Spawns "investigator" skill (explore agent, read-only tools, 6 steps)
3. Investigator runs parallel queries to map the landscape
4. Results come back as structured brief
5. Main agent then spawns "implementer" skill (general agent, write tools, 10 steps)

**Success criteria:**
- No context overflow
- Investigation finds correct files and patterns
- Implementer can work from the brief without additional context

## Lessons Learned (Post-Test)

- [ ] Can we pass a structured brief without context explosion?
- [ ] Does tool denylist actually reduce system prompt size?
- [ ] Is 6 steps enough for thorough investigation?
- [ ] Can the implementer work from just the brief, or does it need more context?
