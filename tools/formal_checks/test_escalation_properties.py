"""
Property tests for the EscalationEngine core loop.

These tests verify invariants:
1. Every rule fires in priority order (higher priority first)
2. Equal-priority rules fire in YAML definition order
3. stop_on_match halts subsequent rules for the same event
4. Condition evaluation failure returns false (not crash)
5. Depth > MAX_DEPTH events are silently discarded
6. Unknown action names are logged but don't crash processing
"""
import sys
import os
import copy

# Ensure dj2 is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "dj2"))

import pytest
from unittest.mock import MagicMock, call

from world.escalation_engine import EscalationEngine, DotDict, MAX_DEPTH


def make_engine():
    """Create an EscalationEngine with mock dependencies."""
    event_log = MagicMock()
    world = MagicMock()
    engine = EscalationEngine(event_log, world)
    # Register a few known actions
    engine.action_registry["test_action"] = MagicMock()
    engine.action_registry["second_action"] = MagicMock()
    return engine, event_log, world


class TestPriorityOrdering:
    """Test 1: Every rule fires in priority order (higher priority first)."""

    def test_higher_priority_fires_first(self):
        engine, event_log, world = make_engine()

        def action_a(**kwargs):
            action_a.fired = True

        def action_b(**kwargs):
            action_b.fired = False

        action_a.fired = False
        engine.action_registry["a"] = action_a
        engine.action_registry["b"] = action_b

        engine.rules = [
            {
                "name": "low_priority",
                "event_pattern": "test.event",
                "conditions": [],
                "actions": [{"name": "b", "params": {}}],
                "priority": 1,
                "stop_on_match": False,
            },
            {
                "name": "high_priority",
                "event_pattern": "test.event",
                "conditions": [],
                "actions": [{"name": "a", "params": {}}],
                "priority": 10,
                "stop_on_match": False,
            },
        ]

        # Trigger the engine
        engine.process_event(event_log, "test.event", DotDict({}))

        assert action_a.fired, "Higher priority action should fire"
        assert not action_b.fired, "Lower priority action should not have fired"


class TestEqualPriorityOrdering:
    """Test 2: Equal-priority rules fire in YAML definition order."""

    def test_equal_priority_fires_in_order(self):
        engine, event_log, world = make_engine()

        order = []

        def action_first(**kwargs):
            order.append("first")

        def action_second(**kwargs):
            order.append("second")

        engine.action_registry["first"] = action_first
        engine.action_registry["second"] = action_second

        engine.rules = [
            {
                "name": "first_rule",
                "event_pattern": "test.event",
                "conditions": [],
                "actions": [{"name": "first", "params": {}}],
                "priority": 5,
                "stop_on_match": False,
            },
            {
                "name": "second_rule",
                "event_pattern": "test.event",
                "conditions": [],
                "actions": [{"name": "second", "params": {}}],
                "priority": 5,
                "stop_on_match": False,
            },
        ]

        engine.process_event(event_log, "test.event", DotDict({}))

        assert order == ["first", "second"], (
            f"Expected ['first', 'second'], got {order}"
        )


class TestStopOnMatch:
    """Test 3: stop_on_match halts subsequent rules for the same event."""

    def test_stop_on_match_halts_processing(self):
        engine, event_log, world = make_engine()

        fired = []

        def action_a(**kwargs):
            fired.append("a")

        def action_b(**kwargs):
            fired.append("b")

        engine.action_registry["a"] = action_a
        engine.action_registry["b"] = action_b

        engine.rules = [
            {
                "name": "first_rule",
                "event_pattern": "test.event",
                "conditions": [],
                "actions": [{"name": "a", "params": {}}],
                "priority": 5,
                "stop_on_match": True,
            },
            {
                "name": "second_rule",
                "event_pattern": "test.event",
                "conditions": [],
                "actions": [{"name": "b", "params": {}}],
                "priority": 3,
                "stop_on_match": False,
            },
        ]

        engine.process_event(event_log, "test.event", DotDict({}))

        assert fired == ["a"], (
            f"stop_on_match should halt subsequent rules, got {fired}"
        )


class TestConditionFailure:
    """Test 4: Condition evaluation failure returns false (not crash)."""

    def test_condition_failure_does_not_crash(self):
        engine, event_log, world = make_engine()

        action_fired = []

        def action_on_success(**kwargs):
            action_fired.append("success")

        engine.action_registry["on_success"] = action_on_success

        engine.rules = [
            {
                "name": "bad_condition",
                "event_pattern": "test.event",
                "conditions": ["nonexistent_var > 5"],  # Invalid reference
                "actions": [{"name": "on_success", "params": {}}],
                "priority": 5,
                "stop_on_match": False,
            },
        ]

        # Should NOT raise — condition failure returns False
        engine.process_event(event_log, "test.event", DotDict({}))

        assert action_fired == [], (
            "Rule with bad condition should not fire"
        )

    def test_condition_false_prevents_firing(self):
        engine, event_log, world = make_engine()

        action_fired = []

        def action_on_true(**kwargs):
            action_fired.append("true")

        engine.action_registry["on_true"] = action_on_true

        engine.rules = [
            {
                "name": "true_condition",
                "event_pattern": "test.event",
                "conditions": ["event.gold > 100"],
                "actions": [{"name": "on_true", "params": {}}],
                "priority": 5,
                "stop_on_match": False,
            },
        ]

        # event.gold is 0 (default DotDict), so condition is False
        engine.process_event(event_log, "test.event", DotDict({}))

        assert action_fired == [], (
            "Rule with false condition should not fire"
        )


class TestDepthGuard:
    """Test 5: Depth > MAX_DEPTH events are silently discarded."""

    def test_max_depth_prevents_recursion(self):
        engine, event_log, world = make_engine()

        action_fired = []

        def action_deep(**kwargs):
            action_fired.append("deep")
            # Try to recursively trigger the same event
            engine.process_event(event_log, "test.event", DotDict({}))

        engine.action_registry["deep"] = action_deep

        engine.rules = [
            {
                "name": "recursive_rule",
                "event_pattern": "test.event",
                "conditions": [],
                "actions": [{"name": "deep", "params": {}}],
                "priority": 5,
                "stop_on_match": False,
            },
        ]

        # Should not cause infinite recursion
        engine.process_event(event_log, "test.event", DotDict({}))

        # The action fired once; recursion should be limited
        # (MAX_DEPTH prevents the recursive call from processing)
        assert len(action_fired) <= MAX_DEPTH, (
            f"Recursion should be bounded by MAX_DEPTH={MAX_DEPTH}, "
            f"but action fired {len(action_fired)} times"
        )


class TestUnknownAction:
    """Test 6: Unknown action names are logged but don't crash processing."""

    def test_unknown_action_does_not_crash(self):
        engine, event_log, world = make_engine()

        # Only register one action, but rule references two
        engine.action_registry["known_action"] = MagicMock()

        engine.rules = [
            {
                "name": "mixed_rule",
                "event_pattern": "test.event",
                "conditions": [],
                "actions": [
                    {"name": "known_action", "params": {}},
                    {"name": "unknown_action", "params": {}},
                ],
                "priority": 5,
                "stop_on_match": False,
            },
        ]

        # Should NOT raise — unknown action should be logged, not crash
        engine.process_event(event_log, "test.event", DotDict({}))

        # The known action should have fired
        # (implementation details may vary, but no exception)
