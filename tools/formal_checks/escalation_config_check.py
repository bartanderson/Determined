#!/usr/bin/env python
"""
Formal check: EscalationEngine configuration validator.

Reads escalation_rules.yaml and validates structural invariants:
  1. Every rule has 'event_pattern' (non-empty string)
  2. event_pattern compiles to a valid regex (via fnmatch.translate)
  3. Priority values are integers (default 0)
  4. stop_on_match is boolean (default False)
  5. All referenced action names are in the provided registry

Usage:
    python escalation_config_check.py <yaml_path> [action1 action2 ...]

Exit codes:
    0 - All checks pass
    1 - Structural issues found (report on stdout, exit 1)
"""
import argparse
import fnmatch
import re
import sys
import yaml


def load_yaml(path: str) -> dict:
    with open(path, "r") as f:
        return yaml.safe_load(f)


def check_rule(rule: dict, idx: int, registry: set, issues: list) -> None:
    name = rule.get("name", f"rule-{idx}")
    pattern = rule.get("event_pattern")

    # Check 1: event_pattern exists and is a non-empty string
    if pattern is None:
        issues.append(f"Rule '{name}' (index {idx}): missing 'event_pattern'")
        return
    if not isinstance(pattern, str) or not pattern.strip():
        issues.append(
            f"Rule '{name}' (index {idx}): 'event_pattern' must be a non-empty string, got {type(pattern).__name__}"
        )
        return

    # Check 2: event_pattern compiles to a valid regex
    translated = fnmatch.translate(pattern)
    try:
        re.compile(translated)
    except re.error as e:
        issues.append(
            f"Rule '{name}' (index {idx}): invalid regex pattern '{pattern}': {e}"
        )

    # Check 3: priority is an integer
    priority = rule.get("priority", 0)
    if not isinstance(priority, (int, float)):
        issues.append(
            f"Rule '{name}' (index {idx}): 'priority' must be numeric, got {type(priority).__name__}"
        )

    # Check 4: stop_on_match is boolean
    stop = rule.get("stop_on_match", False)
    if not isinstance(stop, bool):
        issues.append(
            f"Rule '{name}' (index {idx}): 'stop_on_match' must be boolean, got {type(stop).__name__}"
        )

    # Check 5: all referenced actions exist in registry
    actions = rule.get("actions", [])
    for act in actions:
        action_name = act.get("name")
        if action_name and action_name not in registry:
            issues.append(
                f"Rule '{name}' (index {idx}): references unregistered action '{action_name}'"
            )


def check_conditions(rule: dict, idx: int, issues: list) -> None:
    """Check that conditions only reference 'event' and 'world' (sandbox audit)."""
    import ast

    name = rule.get("name", f"rule-{idx}")
    conditions = rule.get("conditions", [])
    if not conditions:
        return

    allowed_names = {"event", "world"}
    for ci, cond in enumerate(conditions):
        if not isinstance(cond, str):
            issues.append(
                f"Rule '{name}' (index {idx}): condition[{ci}] must be a string, got {type(cond).__name__}"
            )
            continue

        try:
            tree = ast.parse(cond, mode="eval")
        except SyntaxError:
            issues.append(
                f"Rule '{name}' (index {idx}): condition[{ci}] has invalid Python syntax: {cond!r}"
            )
            continue

        for node in ast.walk(tree):
            if isinstance(node, ast.Name) and node.id not in allowed_names:
                issues.append(
                    f"Rule '{name}' (index {idx}): condition[{ci}] references disallowed name '{node.id}' "
                    f"(allowed: {', '.join(sorted(allowed_names))})"
                )


def main():
    parser = argparse.ArgumentParser(
        description="Validate EscalationEngine configuration"
    )
    parser.add_argument("yaml_path", help="Path to escalation_rules.yaml")
    parser.add_argument(
        "actions",
        nargs="*",
        help="List of registered action names (from AdjudicationEngine or caller)",
    )
    args = parser.parse_args()

    try:
        data = load_yaml(args.yaml_path)
    except FileNotFoundError:
        print(f"ERROR: File not found: {args.yaml_path}", file=sys.stderr)
        sys.exit(1)
    except yaml.YAMLError as e:
        print(f"ERROR: Invalid YAML: {e}", file=sys.stderr)
        sys.exit(1)

    if not isinstance(data, dict) or "rules" not in data:
        print(
            "ERROR: Missing top-level 'rules' key in YAML",
            file=sys.stderr,
        )
        sys.exit(1)

    registry = set(args.actions)
    issues = []
    rules = data["rules"]

    for idx, rule in enumerate(rules):
        if not isinstance(rule, dict):
            issues.append(f"Rule at index {idx}: must be a mapping/dict")
            continue
        check_rule(rule, idx, registry, issues)
        check_conditions(rule, idx, issues)

    # Report
    if not issues:
        print("OK: All checks passed")
        sys.exit(0)

    print(f"Issues found: {len(issues)}")
    for issue in issues:
        print(f"  - {issue}")
    sys.exit(1)


if __name__ == "__main__":
    main()
