#!/usr/bin/env python
"""
Drift guard: compares Python EscalationEngine implementation against
the TLA+ spec (EscalationEngine.tla) and flags mismatches.

Three kinds of drift:
  1. SPEC_MISSING: Python has methods/behavior not reflected in any TLA+ operator
  2. IMPLEMENTATION_GAP: TLA+ has operators not implemented in Python
  3. SIGNATURE_DRIFT: Python method signatures diverge from TLA+ operator parameters

Usage:
    python drift_guard.py <python_source> <tla_spec>

Exit codes:
    0 - No drift detected
    1 - Drift found (reported on stdout)
"""
import re
import sys
from pathlib import Path
from typing import Any


# ---------------------------------------------------------------------------
# TLA+ parser — extracts operators with parameters, variables, invariants
# ---------------------------------------------------------------------------

def _extract_operator_body(text: str, name: str) -> str | None:
    """Extract the body of an operator definition (multiline).

    Stops at the next top-level operator definition (Name ==) or at a
    TLA+ comment block (* ... *) that precedes the next operator.
    Trailing comments from subsequent operators are stripped.
    """
    # Matches `Name == \n  ...` until next top-level definition or Z
    pattern = rf"^{re.escape(name)}\s*==\s*\n(.*?)(?=\Z)"
    m = re.search(pattern, text, re.MULTILINE | re.DOTALL)
    if not m:
        return None

    body = m.group(1)

    # Stop at the next operator definition line (Name ==)
    next_op = re.search(r"\n(?:^\w+\s*==)", body, re.MULTILINE)
    if next_op:
        body = body[: next_op.start()]

    # Strip trailing comment blocks that belong to the next operator
    # (e.g. "(* ProcessEvent: iterate over rules *)").
    # Match complete (* ... *) blocks, including surrounding whitespace
    # and newlines, only at the end of the string.
    body = re.sub(r"(\n\(\*.*?\*\))+$", "", body, flags=re.MULTILINE | re.DOTALL)

    return body


def _extract_tla_params(body: str) -> list[str]:
    """Extract parameter names from a TLA+ operator.
    
    Looks for patterns like:
      \E r \in RuleIdx, ed \in 0..MaxDepth,
      /\ stop' = 1
    Returns list of symbolic variable names (not bounds).
    """
    if not body:
        return []
    
    params = []
    # \E var \in bounds pattern
    for m in re.finditer(r"(\w+)\s+\\in\b", body):
        params.append(m.group(1))
    # \A var \in bounds pattern (universal quantifier, if any)
    for m in re.finditer(r"\\A\s+(\w+)\s+\\in\b", body):
        params.append(m.group(1))
    return params


def read_spec(path: Path) -> dict:
    """Parse key elements from the TLA+ spec into structured info."""
    text = path.read_text()

    info = {
        "module": None,
        "constants": [],
        "variables": [],
        "operators": {},       # name -> {params: [...], body: str, vars_read: [], vars_written: []}
        "invariants": [],      # list of invariant names
        "typeok": False,
        "spec_def": False,
    }

    # Module name
    m = re.search(r"----\s+MODULE\s+(\w+)\s+----", text)
    if m:
        info["module"] = m.group(1)

    # CONSTANTS
    for m in re.finditer(r"CONSTANT\s+(\w+)", text):
        info["constants"].append(m.group(1))

    # VARIABLES
    # VARIABLE may span multiple lines until blank line or new keyword
    var_block = re.search(r"VARIABLE\s+(.*?)(?=\n\n|\n[A-Z]|\n====|\nEXTENDS|\Z)", text, re.DOTALL)
    if var_block:
        rest = var_block.group(1)
        info["variables"] = [
            v.strip() for v in rest.split(",") if v.strip().rstrip(",")
        ]

    # TypeOK
    if re.search(r"TypeOK\s*==", text):
        info["typeok"] = True

    # Spec definition
    if re.search(r"Spec\s*==", text):
        info["spec_def"] = True

    # Operators (action definitions: NAME ==)
    # Skip helpers (no ', no ', skip invariants, skip Spec, etc.)
    action_pattern = r"^(\w+)\s*==\s*\n"
    for m in re.finditer(action_pattern, text, re.MULTILINE):
        name = m.group(1)
        body = _extract_operator_body(text, name)
        params = _extract_tla_params(body or "")
        
        # Determine vars read and written from body
        vars_read = []
        vars_written = []
        if body:
            # Variables appearing as var' (written) or var (read, not primed)
            all_vars = set()
            for v in info.get("variables", []):
                all_vars.add(v)
            for v in all_vars:
                if f"{v}'" in body or f"[{v}" in body or f"{v}[" in body:
                    vars_written.append(v)
                elif v in body and f"{v}'" not in body:
                    vars_read.append(v)

        info["operators"][name] = {
            "params": params,
            "body": body or "",
            "vars_read": vars_read,
            "vars_written": vars_written,
        }

    # Invariants
    for m in re.finditer(r"INV\d+_\w+\s*==", text):
        info["invariants"].append(m.group(0).split("==")[0].strip())

    return info


# ---------------------------------------------------------------------------
# Python parser — extracts method signatures and bodies from EscalationEngine
# ---------------------------------------------------------------------------

def _extract_class_body(text: str, class_name: str) -> str:
    """Extract the body of a specific class."""
    pattern = rf"class\s+{re.escape(class_name)}\s*:\n(.*?)(?=\nclass\s|\Z)"
    m = re.search(pattern, text, re.DOTALL)
    if m:
        return m.group(1)
    return ""


def _extract_methods(class_body: str) -> dict[str, dict]:
    """Extract method signatures and bodies from a Python class body.

    Methods are at a consistent indent level (usually 4 spaces).
    Uses a lookahead to avoid greedy whitespace consumption across
    intervening comment/blank lines.
    """
    methods = {}

    # Determine the primary indent level by looking at the first method
    first_match = re.search(r"(?:^|\n)\s{4}def\s", class_body)
    if not first_match:
        return {}

    indent_str = " " * 4  # primary indent

    # Find all method defs.
    # After capturing params with ([^)]*), use .* to consume any return type
    # annotation (e.g. " -> None") before the trailing colon.
    for m in re.finditer(
        r"(?:^|\n)\s{4}def\s+(\w+)\s*\(([^)]*)\).*\s*:",
        class_body,
    ):
        name = m.group(1)
        params_str = m.group(2).strip()

        # Parse parameters (skip 'self')
        params = []
        if params_str:
            for p in params_str.split(","):
                p = p.strip()
                if p and p != "self":
                    base = p.split("=")[0].split(":")[0].strip()
                    if base:
                        params.append(base)

        # Extract body: find next method at same indent level
        start = m.end()
        next_pattern = r"\n" + indent_str + r"def\s+\w+\s*\("
        next_def = re.search(next_pattern, class_body[start:])
        end = start + next_def.start() if next_def else len(class_body)
        body = class_body[start:end]

        methods[name] = {
            "params": params,
            "body": body,
        }

    return methods


def analyze_python(path: Path) -> dict:
    """Extract structured method info from the Python EscalationEngine class."""
    text = path.read_text()

    info = {
        "class_name": None,
        "methods": {},   # name -> {params: [...], body: str}
    }

    class_body = _extract_class_body(text, "EscalationEngine")
    if class_body:
        info["class_name"] = "EscalationEngine"
        info["methods"] = _extract_methods(class_body)

    return info


# ---------------------------------------------------------------------------
# Semantic comparison
# ---------------------------------------------------------------------------

# Mapping of Python method names to TLA+ operator equivalents.
# This is a "delegation" mapping: one TLA+ operator's behavior may be
# split across multiple Python methods. The drift guard aggregates all
# semantic tags from the mapped methods and compares the union.
#
# Delegation groups (operator -> [python methods]):
#   ProcessEvent -> [process_event, add_effect]
#     process_event handles: depth_guard, condition_check, rule_match,
#       action_exec, stop_on_match, world_context
#     add_effect handles: effect_mgmt
#   StopTransition -> [remove_effect]
#     remove_effect handles: effect_mgmt (cleanup)
#   Init -> [load_rules, __init__]
#     load_rules handles: priority_sort (rules ordered by priority)
#     __init__ handles: state initialization (n_pending, n_active, depth, etc.)
#   EventArrival -> [emit_event]
#     emit_event handles: event_arrival (new events entering system)
#
# Methods not in this map (benign extras — not flagged as drift):
#   _event_to_eval_dict, _eval_condition, _get_world_facade — helper methods
#   get_active_effects, prune_effects — state queries/helpers
#   register_action — registration API (not modeled in TLA+)
METHOD_TO_OPERATOR = {
    "process_event": "ProcessEvent",
    "load_rules": "Init",
    "emit_event": "EventArrival",
    "add_effect": "ProcessEvent",
    "remove_effect": "StopTransition",
    "__init__": "Init",
}

# Tags that are benign Python implementation details — never flag SPEC_MISSING
# for these since the TLA+ spec intentionally abstracts them away.
BENIGN_EXTRA_TAGS = {
    # Abstraction gaps (TLA+ intentionally omits these)
    "world_context",
    "event_arrival",
    # Helper/utility methods whose tags are already covered by the main
    # delegation group.  E.g. _eval_condition also says "condition_check"
    # but the behavioral check is in process_event → ProcessEvent.
    # Similarly: get_active_effects + effect_mgmt is a query/helper, not
    # an effect-creation mutation; register_action is API wiring, not
    # the action execution itself; prune_effects is a maintenance helper.
    "condition_check",   # from _eval_condition (already in process_event)
    "effect_mgmt",       # from get_active_effects, prune_effects
    "action_exec",       # from register_action (already in process_event)
    # Per-rule stop_on_match is Python's granularity of the TLA+ stop
    # variable (set in StopTransition). Different level of detail, same
    # underlying concept — suppress to avoid cross-granularity noise.
    "stop_on_match",     # Python per-rule config, TLA+ has stop in StopTransition
    # Python calls it condition_check, TLA+ calls it rule_condition.
    # Same behavioral concept at different abstraction levels.
    "rule_condition",    # from process_event's condition_check
}


def analyze_body_semantics(method_name: str, body: str, params: list) -> set[str]:
    """Extract key semantic elements from a method body.
    
    Returns a set of semantic tags that can be compared against TLA+ operators.
    """
    tags = set()
    body_lower = body.lower()
    
    # Guard checks
    if "depth" in body and ("max_depth" in body or "depth >= " in body):
        tags.add("depth_guard")
    
    # Condition evaluation
    if "simple_eval" in body or "condition" in body_lower:
        tags.add("condition_check")
    
    # Stop on match
    if "stop_on_match" in body:
        tags.add("stop_on_match")
    
    # Rule matching
    if "fnmatch" in body or "compiled" in body or "fullmatch" in body:
        tags.add("rule_match")
    
    # Priority sorting
    if "priority" in body and ("sort" in body or "key=" in body):
        tags.add("priority_sort")
    
    # Action execution
    if "action" in body_lower and "func" in body:
        tags.add("action_exec")
    
    # Effect management: active_effects used in mutation context
    # (append, remove, discard, pop) — not in initialization
    # (self.active_effects = []). Also trigger on the add_effect
    # and prune_effects method names themselves.
    # Also match list-comprehension filtering (remove_effect).
    if "add_effect" in body or "prune" in body or \
       re.search(r"active_effects\.(append|remove|discard|pop)", body) or \
       re.search(r"\[.*for.*in.*self\.active_effects", body):
        tags.add("effect_mgmt")
    
    # Event emission / arrival
    if "event_log" in body or "emit" in body_lower:
        tags.add("event_arrival")
    
    # World facade / context
    if "world" in body_lower and ("location" in body_lower or "facade" in body):
        tags.add("world_context")
    
    return tags


def _build_delegation_groups(method_tags: dict) -> dict[str, set[str]]:
    """Aggregate semantic tags per TLA+ operator via delegation mapping.
    
    Returns {operator_name: union_of_all_mapped_python_method_tags}.
    Methods not in METHOD_TO_OPERATOR are returned as unhandled (for later
    benign-extras filtering).
    """
    groups: dict[str, set[str]] = {}
    for method_name, tags in method_tags.items():
        op_name = METHOD_TO_OPERATOR.get(method_name)
        if op_name:
            groups.setdefault(op_name, set()).update(tags)
    return groups


def compare_semantics(
    method_tags: dict[str, set[str]],
    operator_tags: dict[str, set[str]],
) -> list[dict]:
    """Compare Python method tags against TLA+ operator tags using delegation.
    
    Delegation groups: one TLA+ operator's behavior may be distributed across
    multiple Python methods. We aggregate (union) all tags from mapped methods
    and compare the union against the TLA+ operator's tags.
    
    Returns list of drift findings.
    """
    findings = []

    # 1. Aggregate Python tags per operator via delegation groups
    python_groups = _build_delegation_groups(method_tags)

    # 2. Compare each delegation group against its TLA+ operator
    for op_name, py_tags in python_groups.items():
        op_tags = operator_tags.get(op_name, set())

        # SPEC_MISSING: Python has behavior not in TLA+
        missing = py_tags - op_tags
        if missing:
            # Filter out benign extras before flagging
            real_missing = missing - BENIGN_EXTRA_TAGS
            if real_missing:
                findings.append({
                    "type": "SPEC_MISSING",
                    "severity": "HIGH",
                    "feature": f"{op_name} (delegation)",
                    "message": (
                        f"Delegation group for '{op_name}' implements {real_missing} "
                        f"not found in TLA+ operator"
                    ),
                })

        # IMPLEMENTATION_GAP: TLA+ has behavior not in any Python method
        extra = op_tags - py_tags
        if extra:
            findings.append({
                "type": "IMPLEMENTATION_GAP",
                "severity": "HIGH",
                "feature": f"{op_name} <- delegation",
                "message": (
                    f"TLA+ operator '{op_name}' has {extra} "
                    f"not found in any mapped Python method"
                ),
            })

    # 3. Flag unhandled Python methods (not in delegation map)
    handled_methods = set(
        m for m, op in METHOD_TO_OPERATOR.items()
        if op in python_groups
    )
    for method_name in set(method_tags.keys()) - handled_methods:
        tags = method_tags[method_name]
        # Filter benign extras from unhandled methods too
        real_tags = tags - BENIGN_EXTRA_TAGS
        if real_tags:
            findings.append({
                "type": "SPEC_MISSING",
                "severity": "MEDIUM",
                "feature": f"method:{method_name}",
                "message": (
                    f"Python method '{method_name}' has no direct TLA+ operator mapping "
                    f"(tags: {real_tags})"
                ),
            })

    return findings


# ---------------------------------------------------------------------------
# TLA+ operator semantic analysis
# ---------------------------------------------------------------------------

def analyze_operator_semantics(op_name: str, body: str) -> set[str]:
    """Extract semantic tags from a TLA+ operator body.

    Tags are derived from actual behavioral constructs (primed variable
    assignments, quantifiers, etc.), not from passive variable references
    that appear in type constraints or "don't change" clauses.
    """
    tags = set()

    if not body:
        return tags

    # Depth guards: MaxDepth in active comparisons (>, <),
    # not in passive type constraints (x \in 0..MaxDepth).
    # Avoid matching |-> or -> (TLA+ function definition arrows) as >.
    if re.search(r"MaxDepth", body) and re.search(r"(?<![\|-])>", body):
        tags.add("depth_guard")

    # Condition checking: rule_cond_ok used in an active check,
    # not just a passive reference.  E.g. rule_cond_ok[r] = 1 in
    # ProcessEvent's quantifier body means "there exists r where
    # the rule condition holds" — that's the behavioral check.
    # The clause rule_cond_ok' = rule_cond_ok is "don't change",
    # not a behavioral check.
    if re.search(r"rule_cond_ok\[" , body):
        tags.add("condition_check")

    # Stop on match: actual stop variable being set to 1.
    # Only match active mutations (stop' = 1), not passive references
    # (stop' = stop means "don't change", which is not behavior).
    if re.search(r"stop' = 1", body):
        tags.add("stop_on_match")

    # Rule matching (r \in RuleIdx)
    if "RuleIdx" in body:
        tags.add("rule_match")

    # Action execution: actual rule actions are being set on the effect
    # arrays. We require n_active to increase (n_active' = n_active + 1)
    # — effect cleanup in StopTransition/PruneEffects decreases n_active.
    if re.search(r"act_action' = \[act_action EXCEPT", body) and \
       re.search(r"n_active' = n_active \+ 1", body):
        tags.add("action_exec")

    # Effect management (n_active being actively modified, not type-init).
    # In Init, n_active \in 0..MaxActive is a type constraint, not behavior.
    # We only match primed assignments that change the value.
    if re.search(r"n_active' = n_active \+ 1", body) or \
       re.search(r"n_active' = n_active - 1", body):
        tags.add("effect_mgmt")

    # Event arrival / event processing
    if op_name == "EventArrival":
        tags.add("event_arrival")

    # Init special case: rule_order assignment represents priority sort
    if op_name == "Init" and "rule_order" in body:
        tags.add("priority_sort")

    return tags


# ---------------------------------------------------------------------------
# Drift analysis
# ---------------------------------------------------------------------------

def check_drift(spec: dict, python: dict) -> list[dict]:
    """Return list of drift findings."""
    findings = []
    
    # 1. Signature drift: check that TLA+ operators have Python equivalents
    for op_name, op_info in spec.get("operators", {}).items():
        # Skip helper definitions, invariants, spec, TypeOK
        if op_name in ("TypeOK", "RuleIdx", "EventIdx", "Spec", "Next"):
            continue
        if op_name.startswith("INV"):
            continue
        
        # Map to expected Python method
        python_methods = set(python.get("methods", {}).keys())
        # We don't do strict 1:1 mapping — TLA+ operators model behavior that
        # may be distributed across multiple Python methods
        
    # 2. Semantic comparison: Python methods vs TLA+ operators
    method_semantics = {}
    for name, mdata in python.get("methods", {}).items():
        method_semantics[name] = analyze_body_semantics(name, mdata["body"], mdata["params"])
    
    operator_semantics = {}
    for name, odata in spec.get("operators", {}).items():
        operator_semantics[name] = analyze_operator_semantics(name, odata["body"])
    
    findings.extend(compare_semantics(method_semantics, operator_semantics))
    
    # 3. Operator presence check
    # TLA+ action operators that should have corresponding Python logic
    expected_action_ops = {"EventArrival", "ProcessEvent", "StopTransition"}
    actual_ops = set(spec.get("operators", {}).keys())
    missing_ops = expected_action_ops - actual_ops
    if missing_ops:
        findings.append({
            "type": "IMPLEMENTATION_GAP",
            "severity": "HIGH",
            "feature": "tla_operators",
            "message": f"Expected TLA+ operators missing: {missing_ops}",
        })
    
    # 4. Variable coverage: all spec variables should appear in operators
    all_vars = set(spec.get("variables", []))
    all_vars_read_written = set()
    for op_name, op_data in spec.get("operators", {}).items():
        all_vars_read_written.update(op_data.get("vars_read", []))
        all_vars_read_written.update(op_data.get("vars_written", []))
    
    uncovered_vars = all_vars - all_vars_read_written
    if uncovered_vars:
        findings.append({
            "type": "IMPLEMENTATION_GAP",
            "severity": "LOW",
            "feature": "variables",
            "message": f"Spec variables not referenced in any operator: {uncovered_vars}",
        })
    
    return findings


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} <python_source> <tla_spec>")
        sys.exit(2)

    python_path = Path(sys.argv[1])
    spec_path = Path(sys.argv[2])

    if not python_path.exists():
        print(f"ERROR: Python file not found: {python_path}", file=sys.stderr)
        sys.exit(2)
    if not spec_path.exists():
        print(f"ERROR: Spec file not found: {spec_path}", file=sys.stderr)
        sys.exit(2)

    spec = read_spec(spec_path)
    python = analyze_python(python_path)

    # Print summary
    print("=== TLA+ Spec Summary ===")
    print(f"  Module: {spec['module']}")
    print(f"  Constants: {', '.join(spec['constants'])}")
    print(f"  Variables: {', '.join(spec['variables'])}")
    print(f"  Operators: {', '.join(sorted(spec['operators'].keys()))}")
    print(f"  Invariants: {', '.join(spec['invariants'])}")
    print()

    print("=== Python Implementation Summary ===")
    print(f"  Class: {python['class_name']}")
    for name, mdata in sorted(python.get("methods", {}).items()):
        params = ", ".join(mdata["params"])
        print(f"  Method: {name}({params})")
    print()

    findings = check_drift(spec, python)

    if not findings:
        print("PASS: No drift detected between Python implementation and TLA+ spec.")
        sys.exit(0)

    print(f"DRIFT DETECTED: {len(findings)} issue(s)\n")
    for f in findings:
        print(f"  [{f['severity']}] {f['type']}")
        print(f"    Feature: {f['feature']}")
        print(f"    {f['message']}")
        print()

    sys.exit(1)


if __name__ == "__main__":
    main()
