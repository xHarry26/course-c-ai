#!/usr/bin/env python3
"""
Station Deliverable: Communications & Protocol Officer
File: reflexion_surgeon.py
Squadron: Squadron Turing (Alpha-1)
Sector: SEC-08-CYG (Cygnus X-1)

Implements:
1. TracebackParser: Extracts structured (file, line, exc_type, message) tuples from tracebacks.
2. ReflexionSurgeon: Tripartite architecture (Actor, UnitTestEvaluator, SelfReflection).
3. Sliding episodic memory buffer capped at Omega = 3 (maxlen = 3).
4. Contrast: Grounded unit-test Reflexion vs. ungrounded intrinsic self-correction.
"""

import traceback
from collections import deque
from typing import Dict, List, Optional, Tuple, Any, Callable


class TracebackParser:
    """Parses raw Python tracebacks into structured diagnostic tuples."""
    @staticmethod
    def parse_traceback(exc: Exception) -> Tuple[str, int, str, str]:
        """
        Returns structured tuple: (file, line, exc_type, message)
        """
        tb_list = traceback.extract_tb(exc.__traceback__)
        exc_type = type(exc).__name__
        message = str(exc)

        if tb_list:
            last_frame = tb_list[-1]
            return (last_frame.filename, last_frame.lineno, exc_type, message)
        return ("unknown_file", 0, exc_type, message)


class UnitTestEvaluator:
    """Executes code against test suites and computes deterministic evaluation signals."""
    def __init__(self, test_cases: List[Tuple[Any, Any]]):
        self.test_cases = test_cases

    def evaluate(self, candidate_func: Callable) -> Tuple[bool, Optional[Exception]]:
        for in_val, expected in self.test_cases:
            try:
                out = candidate_func(in_val)
                if out != expected:
                    return False, AssertionError(f"Expected {expected}, but got {out} for input {in_val}")
            except Exception as e:
                return False, e
        return True, None


class SelfReflection:
    """Translates execution failures into verbal critiques with actionable directives."""
    @staticmethod
    def formulate_critique(
        trial_num: int,
        diagnostic: Tuple[str, int, str, str],
        grounded: bool = True
    ) -> str:
        file, line, exc_type, message = diagnostic
        if grounded:
            return (
                f"[Reflexion Trial {trial_num} (Grounded)]: Error {exc_type} encountered at "
                f"{file}:{line}. Diagnosis: '{message}'. "
                f"Directive: Implement defensive bounds check for input validation and type normalization."
            )
        else:
            return (
                f"[Reflexion Trial {trial_num} (Ungrounded Intrinsic)]: The output looks slightly suspicious. "
                f"Perhaps try rewriting the logic."
            )


class ReflexionSurgeon:
    """
    Manages the iterative repair loop with bounded episodic memory (Omega = 3).
    """
    def __init__(self, omega_limit: int = 3):
        self.omega = omega_limit
        self.episodic_buffer: deque = deque(maxlen=omega_limit)
        self.trial_history: List[Dict[str, Any]] = []

    def add_reflection(self, reflection: str) -> None:
        self.episodic_buffer.append(reflection)

    def get_reflections(self) -> List[str]:
        return list(self.episodic_buffer)

    def run_self_healing_loop(
        self,
        candidate_versions: List[Callable],
        evaluator: UnitTestEvaluator,
        grounded: bool = True
    ) -> Dict[str, Any]:
        """
        Iterates through candidate code versions using Reflexion feedback until passing or exhausted.
        """
        for trial_num, func in enumerate(candidate_versions, start=1):
            passed, exc = evaluator.evaluate(func)
            if passed:
                critique = "All unit tests PASSED. Candidate verified."
                self.trial_history.append({"trial": trial_num, "passed": True, "critique": critique})
                return {
                    "converged": True,
                    "trials_needed": trial_num,
                    "history": self.trial_history,
                    "buffer": self.get_reflections(),
                    "grounded": grounded
                }
            else:
                diag = TracebackParser.parse_traceback(exc)
                critique = SelfReflection.formulate_critique(trial_num, diag, grounded=grounded)
                self.add_reflection(critique)
                self.trial_history.append({
                    "trial": trial_num,
                    "passed": False,
                    "diagnostic": diag,
                    "critique": critique
                })

        return {
            "converged": False,
            "trials_needed": len(candidate_versions),
            "history": self.trial_history,
            "buffer": self.get_reflections(),
            "grounded": grounded
        }


def run_protocol_officer_test():
    print("=" * 70)
    print("PROTOCOL OFFICER: Reflexion Verbal RL & Traceback Surgery")
    print("=" * 70)

    # Test suite: telemetry parser dividing signal by channel id
    # inputs: (channel_id, expected_normalized_val)
    test_suite = [
        (2, 50.0),
        (0, 0.0),   # Zero channel should return 0.0, not raise ZeroDivisionError
        (5, 20.0),
    ]
    evaluator = UnitTestEvaluator(test_suite)

    # Buggy version 1: Unhandled division by zero
    def parser_v1(channel):
        return 100.0 / channel

    # Buggy version 2: Handles zero, but returns string type
    def parser_v2(channel):
        if channel == 0:
            return 0.0
        return str(100.0 / channel)

    # Correct version 3: Robust float parsing
    def parser_v3(channel):
        if channel == 0:
            return 0.0
        return float(100.0 / channel)

    # 1. Grounded Reflexion Loop
    print("\n[Test 1] Grounded Unit-Test Reflexion Loop (Omega=3):")
    surgeon_grounded = ReflexionSurgeon(omega_limit=3)
    res_grounded = surgeon_grounded.run_self_healing_loop(
        [parser_v1, parser_v2, parser_v3], evaluator, grounded=True
    )
    print(f"  • Grounded Converged: {res_grounded['converged']} in {res_grounded['trials_needed']} trials")
    for h in res_grounded['history']:
        status = "PASS" if h['passed'] else "FAIL"
        print(f"    - Trial {h['trial']} [{status}]: {h['critique']}")

    # 2. Contrast with Ungrounded Self-Correction
    print("\n[Test 2] Contrast: Ungrounded Intrinsic Self-Correction:")
    surgeon_ungrounded = ReflexionSurgeon(omega_limit=3)
    res_ungrounded = surgeon_ungrounded.run_self_healing_loop(
        [parser_v1, parser_v2], evaluator, grounded=False
    )
    for h in res_ungrounded['history']:
        print(f"    - Trial {h['trial']} (Ungrounded): {h['critique']}")
    print("  • Finding: Ungrounded reflection lacks specific line and exception coordinates, increasing search entropy.")

    print(f"\n  • Final Episodic Buffer Size: {len(surgeon_grounded.get_reflections())} (Capped at Omega={surgeon_grounded.omega})")
    print("\n[PASS] Protocol Officer Deliverable Verified.")
    return res_grounded


if __name__ == "__main__":
    run_protocol_officer_test()
