#!/usr/bin/env python
"""
Formal check: EscalationEngine transition graph analyzer.

For each rule's event_pattern, matches it against the Event Log's known
event types (from a provided taxonomy list). Flags patterns that match
nothing as "potentially unused".

Also reports overlapping patterns: pairs of rules whose patterns could
match the same event type.

Usage:
    python escalation_graph_check.py <yaml_path> <event_type1> [event_type2 ...]

Exit codes:
    0 - All checks pass
    1 - Issues found (report on stdout, exit 1)
"""
import argparse
import fnmatch
import sys
import yaml


def load_yaml(path: str) -> dict:
    with open(path, "r") as f:
        return yaml.safe_load(f)


def matches_pattern(event_type: str, pattern: str) -> bool:
    """Check if event_type matches the fnmatch pattern."""
    return fnmatch.fnmatch(event_type, pattern)


def check_patterns(yaml_path: str, event_types: list, registry: set) -> dict:
    try:
        data = load_yaml(yaml_path)
    except FileNotFoundError:
        return {"error": f"File not found: {yaml_path}"}
    except yaml.YAMLError as e:
        return {"error": f"Invalid YAML: {e}"}

    if not isinstance(data, dict) or "rules" not in data:
        return {"error": "Missing top-level 'rules' key in YAML"}

    rules = data["rules"]
    results = {
        "rules": [],
        "unused_patterns": [],
        "overlapping_rules": [],
    }

    # Check each rule's pattern against known event types
    for idx, rule in enumerate(rules):
        if not isinstance(rule, dict):
            continue
        name = rule.get("name", f"rule-{idx}")
        pattern = rule.get("event_pattern")
        if not pattern:
            continue

        matched_events = [e for e in event_types if matches_pattern(e, pattern)]
        is_unused = len(matched_events) == 0

        results["rules"].append({
            "name": name,
            "pattern": pattern,
            "matched_events": matched_events,
            "is_unused": is_unused,
        })

        if is_unused:
            results["unused_patterns"].append({
                "rule": name,
                "pattern": pattern,
            })

    # Check for overlapping patterns
    for i, r1 in enumerate(rules):
        if not isinstance(r1, dict):
            continue
        for j, r2 in enumerate(rules):
            if j <= i or not isinstance(r2, dict):
                continue
            p1 = r1.get("event_pattern")
            p2 = r2.get("event_pattern")
            if not p1 or not p2:
                continue

            # Two patterns overlap if there exists at least one event type
            # that both would match (approximate: check against known events)
            shared = [e for e in event_types if matches_pattern(e, p1) and matches_pattern(e, p2)]
            if shared:
                results["overlapping_rules"].append({
                    "rule_a": r1.get("name", f"rule-{i}"),
                    "rule_b": r2.get("name", f"rule-{j}"),
                    "pattern_a": p1,
                    "pattern_b": p2,
                    "shared_events": shared,
                })

    return results


def main():
    parser = argparse.ArgumentParser(
        description="Analyze EscalationEngine transition graph"
    )
    parser.add_argument("yaml_path", help="Path to escalation_rules.yaml")
    parser.add_argument(
        "event_types",
        nargs="*",
        help="Known event types to match against (from Event Log taxonomy)",
    )
    parser.add_argument(
        "--registry",
        nargs="*",
        help="Registered action names (for completeness check)",
    )
    args = parser.parse_args()

    results = check_patterns(args.yaml_path, args.event_types, set(args.registry or []))

    if "error" in results:
        print(f"ERROR: {results['error']}", file=sys.stderr)
        sys.exit(1)

    issues = []

    # Report unused patterns
    for item in results["unused_patterns"]:
        issues.append(
            f"Potentially unused rule '{item['rule']}': "
            f"pattern '{item['pattern']}' matches no known event types"
        )

    # Report overlapping patterns
    for item in results["overlapping_rules"]:
        issues.append(
            f"Overlapping rules: '{item['rule_a']}' ({item['pattern_a']}) and "
            f"'{item['rule_b']}' ({item['pattern_b']}) match events: "
            f"{', '.join(item['shared_events'])}"
        )

    # Summary
    print(f"Rules analyzed: {len(results['rules'])}")
    print(f"Unused patterns: {len(results['unused_patterns'])}")
    print(f"Overlapping rules: {len(results['overlapping_rules'])}")

    if issues:
        print(f"\nIssues: {len(issues)}")
        for issue in issues:
            print(f"  - {issue}")
        sys.exit(1)

    print("OK: All checks passed")
    sys.exit(0)


if __name__ == "__main__":
    main()
