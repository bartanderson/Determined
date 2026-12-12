#!/usr/bin/env python
"""
Formal check: EscalationEngine conflict detector.

For each pair of rules that could match the same event type (approximate
via known event types list), check if they have conflicting actions
(same action name but different params). Reports severity:
  - HIGH: Same action name, different params on overlapping rules
  - MEDIUM: Same action name, same params on overlapping rules (redundant)
  - LOW: Overlapping patterns but different actions (depends on priority)

Usage:
    python escalation_conflict_check.py <yaml_path> <event_type1> [event_type2 ...]

Exit codes:
    0 - No conflicts found
    1 - Conflicts found (report on stdout, exit 1)
"""
import argparse
import fnmatch
import sys
import yaml


def load_yaml(path: str) -> dict:
    with open(path, "r") as f:
        return yaml.safe_load(f)


def matches_pattern(event_type: str, pattern: str) -> bool:
    return fnmatch.fnmatch(event_type, pattern)


def detect_conflicts(yaml_path: str, event_types: list) -> list:
    try:
        data = load_yaml(yaml_path)
    except (FileNotFoundError, yaml.YAMLError) as e:
        return [{"error": str(e)}]

    if not isinstance(data, dict) or "rules" not in data:
        return [{"error": "Missing top-level 'rules' key in YAML"}]

    rules = data["rules"]
    conflicts = []

    for i, r1 in enumerate(rules):
        if not isinstance(r1, dict):
            continue
        p1 = r1.get("event_pattern")
        if not p1:
            continue
        a1 = r1.get("actions", [])

        for j, r2 in enumerate(rules):
            if j <= i or not isinstance(r2, dict):
                continue
            p2 = r2.get("event_pattern")
            if not p2:
                continue
            a2 = r2.get("actions", [])

            # Check overlap
            shared = [e for e in event_types if matches_pattern(e, p1) and matches_pattern(e, p2)]
            if not shared:
                continue

            # Extract action sets
            act1_names = {a.get("name") for a in a1 if a.get("name")}
            act2_names = {a.get("name") for a in a2 if a.get("name")}

            common_actions = act1_names & act2_names
            if not common_actions:
                # Different actions, but overlapping patterns — still notable
                conflicts.append({
                    "type": "pattern_overlap",
                    "severity": "LOW",
                    "rule_a": r1.get("name", f"rule-{i}"),
                    "rule_b": r2.get("name", f"rule-{j}"),
                    "pattern_a": p1,
                    "pattern_b": p2,
                    "shared_events": shared,
                    "action_a": r1.get("actions"),
                    "action_b": r2.get("actions"),
                })
                continue

            for action_name in common_actions:
                # Compare params for the same action name
                def find_action(params_list, name):
                    for a in params_list:
                        if a.get("name") == name:
                            return a.get("params", {})
                    return {}

                params1 = find_action(a1, action_name)
                params2 = find_action(a2, action_name)

                if params1 == params2:
                    severity = "MEDIUM"  # Redundant
                else:
                    severity = "HIGH"  # Same action, different params

                conflicts.append({
                    "type": "action_conflict",
                    "severity": severity,
                    "rule_a": r1.get("name", f"rule-{i}"),
                    "rule_b": r2.get("name", f"rule-{j}"),
                    "action": action_name,
                    "params_a": params1,
                    "params_b": params2,
                    "shared_events": shared,
                })

    return conflicts


def main():
    parser = argparse.ArgumentParser(
        description="Detect conflicts in EscalationEngine rules"
    )
    parser.add_argument("yaml_path", help="Path to escalation_rules.yaml")
    parser.add_argument(
        "event_types",
        nargs="*",
        help="Known event types to check for overlaps",
    )
    args = parser.parse_args()

    conflicts = detect_conflicts(args.yaml_path, args.event_types)

    if any("error" in c for c in conflicts):
        for c in conflicts:
            if "error" in c:
                print(f"ERROR: {c['error']}", file=sys.stderr)
        sys.exit(1)

    high = [c for c in conflicts if c.get("severity") == "HIGH"]
    medium = [c for c in conflicts if c.get("severity") == "MEDIUM"]
    low = [c for c in conflicts if c.get("severity") == "LOW"]

    print(f"Conflicts found: {len(conflicts)}")
    print(f"  HIGH (different params): {len(high)}")
    print(f"  MEDIUM (redundant): {len(medium)}")
    print(f"  LOW (pattern overlap): {len(low)}")

    if conflicts:
        print()
        for c in conflicts:
            print(f"  [{c['severity']}] {c['rule_a']} vs {c['rule_b']}")
            if c.get("action"):
                print(f"    Action '{c['action']}' with different params:")
                print(f"      {c['rule_a']}: {c.get('params_a', {})}")
                print(f"      {c['rule_b']}: {c.get('params_b', {})}")
            else:
                print(f"    Patterns match: {', '.join(c.get('shared_events', []))}")

        sys.exit(1)

    print("OK: No conflicts detected")
    sys.exit(0)


if __name__ == "__main__":
    main()
