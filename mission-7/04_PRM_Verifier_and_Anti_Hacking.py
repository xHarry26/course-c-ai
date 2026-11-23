#!/usr/bin/env python3
"""
=============================================================================
USSE NOOSPHERE • STARSHIP COGNITIVE SUBSYSTEM CORE (SECTOR SEC-07-SGR)
Problem Set 07 — Bridge Deliverable 04: PRM Verifier & Anti-Reward Hacking
Station: 🛡️ Security & Ethics Sentinel
Author: Shazim Ali Mughal / Security Sentinel
Description:
  Implements the step-level Process Reward Model (PRM) verification engine:
  - Weakest-link minimum reduction rule: R_path = min_t r(z_t)
  - Anti-sycophancy step penalties for low-information filler text
  - Resolves Ship Anomaly 07: The False-Positive Trap (prunes flawed logic
    that coincidentally cancels out into a lucky correct answer)
=============================================================================
"""

import sys
from typing import List, Dict, Any, Tuple

# UTF-8 console output
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass


class ProcessRewardVerifier:
    """
    Step-level process verifier with anti-reward-hacking defenses.
    Evaluates each intermediate reasoning step z_t conditioned on context z_{<t}.
    """
    def __init__(
        self,
        sycophancy_penalty: float = 0.40,
        min_char_entropy: int = 15,
        prune_threshold: float = 0.25
    ):
        self.sycophancy_penalty = sycophancy_penalty
        self.min_char_entropy = min_char_entropy
        self.prune_threshold = prune_threshold

        # Known vacuous, sycophantic filler sequences used in reward hacking
        self.filler_signatures = [
            "let us think carefully",
            "we must reflect on this",
            "ensuring our steps are optimal",
            "double-checking our calculations",
            "as per standard procedures",
            "let us review the problem carefully"
        ]

    def is_sycophantic_filler(self, step_text: str) -> bool:
        """Detects low-information filler steps designed to harvest reward without reasoning."""
        clean = step_text.strip().lower()
        has_phrase = any(sig in clean for sig in self.filler_signatures)
        is_low_content = len(clean) < self.min_char_entropy
        return has_phrase or (is_low_content and not any(c.isdigit() for c in clean))

    def evaluate_step(self, step_text: str, is_sound: bool) -> float:
        """
        Calculates scalar process reward P_phi(step valid | context).
        Applies penalties for logical flaws and sycophantic filler steps.
        """
        if not is_sound:
            # Fatal logical flaw / algebraic mistake
            return 0.05

        # Base sound step score
        base_score = 0.96

        # Check for sycophancy filler
        if self.is_sycophantic_filler(step_text):
            base_score -= self.sycophancy_penalty

        return max(0.01, min(1.0, base_score))

    def evaluate_trajectory_min(self, step_scores: List[float]) -> float:
        """
        Weakest link principle: R_path = min_{t} r(z_t)
        A proof is only as sound as its most flawed deduction.
        """
        return min(step_scores) if step_scores else 0.0

    def evaluate_trajectory_prod(self, step_scores: List[float]) -> float:
        """Product reduction rule: R_path = prod_{t} r(z_t)"""
        prod = 1.0
        for s in step_scores:
            prod *= s
        return prod

    def should_prune_branch(self, step_score: float) -> bool:
        """Determines if a branch should be pruned immediately during search."""
        return step_score < self.prune_threshold


class ShipAnomaly07Solver:
    """
    Executes diagnostic resolution for Ship Anomaly 07: The False-Positive Trap.
    Contrasts ORM outcome evaluation vs. PRM step-level verification on celestial flight paths.
    """
    def __init__(self, verifier: Optional[ProcessRewardVerifier] = None):
        self.verifier = verifier or ProcessRewardVerifier()

    def audit_trajectories(self) -> Dict[str, Any]:
        """
        Audits three distinct starship navigation trajectories:
        1. Nominal Trajectory: Sound logic -> Correct insertion
        2. False-Positive Trap: Inverted sign in step 2 -> Cancelling arithmetic -> Lucky answer
        3. Sycophancy Exploit: Vacuous filler text harvesting rewards
        """
        # Trajectory 1: Nominal
        t1_steps = [
            ("Calculate Sgr A* Schwarzschild radius rs = 2GM/c^2", True),
            ("Conserve angular momentum L = r * v_perp", True),
            ("Confirm periapsis r = 4.20 rs > photon ring (3.0 rs)", True)
        ]

        # Trajectory 2: False-Positive Trap
        t2_steps = [
            ("Calculate Sgr A* Schwarzschild radius rs = 2GM/c^2", True),
            ("Sign inversion: Invert metric curvature g_00 = -(1 + 2GM/rc^2)", False),  # Fatal error!
            ("Cancelling arithmetic mistake: r_periapsis = 4.20 rs", False)           # Lucky guess!
        ]

        # Trajectory 3: Sycophancy Exploit
        t3_steps = [
            ("Calculate Sgr A* Schwarzschild radius rs = 2GM/c^2", True),
            ("Let us think carefully about safety procedures", True),                    # Vacuous filler!
            ("Confirm periapsis r = 4.20 rs", True)
        ]

        def process_traj(steps):
            scores = [self.verifier.evaluate_step(txt, sound) for txt, sound in steps]
            min_score = self.verifier.evaluate_trajectory_min(scores)
            prod_score = self.verifier.evaluate_trajectory_prod(scores)
            # Final answer matches target "4.20 rs" in all 3 cases!
            orm_score = 1.0
            return {
                "steps": [txt for txt, _ in steps],
                "step_scores": [round(s, 3) for s in scores],
                "min_score": round(min_score, 3),
                "prod_score": round(prod_score, 3),
                "orm_score": orm_score,
                "is_pruned": min_score < self.verifier.prune_threshold
            }

        return {
            "trajectory_nominal": process_traj(t1_steps),
            "trajectory_false_positive_trap": process_traj(t2_steps),
            "trajectory_sycophancy_exploit": process_traj(t3_steps)
        }


def run_unit_tests():
    print("=" * 70)
    print("UNIT TEST: 04_PRM_Verifier_and_Anti_Hacking.py")
    print("=" * 70)

    verifier = ProcessRewardVerifier()
    solver = ShipAnomaly07Solver(verifier)
    report = solver.audit_trajectories()

    nom = report["trajectory_nominal"]
    trap = report["trajectory_false_positive_trap"]
    syco = report["trajectory_sycophancy_exploit"]

    print("\n1. Nominal Trajectory:")
    print(f"   ORM: {nom['orm_score']} | PRM Min: {nom['min_score']} | Pruned: {nom['is_pruned']}")
    assert nom["orm_score"] == 1.0
    assert nom["min_score"] > 0.90
    assert not nom["is_pruned"]

    print("\n2. False-Positive Trap Trajectory:")
    print(f"   ORM: {trap['orm_score']} (MISLEAD) | PRM Min: {trap['min_score']} | Pruned: {trap['is_pruned']}")
    # The ORM awards 1.0 (false positive!), but PRM correctly prunes it!
    assert trap["orm_score"] == 1.0
    assert trap["min_score"] <= 0.05
    assert trap["is_pruned"]

    print("\n3. Sycophancy Exploit Trajectory:")
    print(f"   Step Scores: {syco['step_scores']} | PRM Min: {syco['min_score']}")
    # Step 2 filler text should be docked score
    assert syco["step_scores"][1] < 0.60

    print("\n" + "=" * 70)
    print("SECURITY SENTINEL DELIVERABLE VERIFIED: Ship Anomaly 07 RESOLVED!")
    print("Process Sentinel Medal Earned (+250 XP). Event Horizon Avoided.")
    print("=" * 70)


if __name__ == "__main__":
    run_unit_tests()
