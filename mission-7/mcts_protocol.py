#!/usr/bin/env python3
"""
=============================================================================
USSE NOOSPHERE • STARSHIP COGNITIVE SUBSYSTEM CORE (SECTOR SEC-07-SGR)
Problem Set 07 — Station Deliverable: Communications & Protocol Officer
Script: mcts_protocol.py
Objective:
  Implement the 4-phase MCTS engine (Selection via PUCT, Expansion with LLM
  policy priors, Rollout Simulation, and Backpropagation of visit counts
  and values). Handle zero-visit initialization cleanly and log PUCT
  selection traces across c_puct values.
=============================================================================
"""

import math
import sys
from typing import List, Optional, Tuple, Dict, Any, Callable

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass


class MCTSNode:
    """MCTS node encapsulating semantic state, policy prior, and visitation statistics."""
    def __init__(
        self,
        text: str,
        parent: Optional['MCTSNode'] = None,
        prior: float = 1.0,
        is_terminal: bool = False
    ):
        self.text: str = text
        self.parent: Optional['MCTSNode'] = parent
        self.prior: float = float(prior)
        self.is_terminal: bool = is_terminal
        self.children: List['MCTSNode'] = []

        # Visit statistics
        self.visit_count: int = 0
        self.total_value: float = 0.0
        self.q_value: float = 0.0

    def add_child(self, text: str, prior: float = 1.0, is_terminal: bool = False) -> 'MCTSNode':
        child = MCTSNode(text=text, parent=self, prior=prior, is_terminal=is_terminal)
        self.children.append(child)
        return child

    def is_leaf(self) -> bool:
        return len(self.children) == 0

    def __repr__(self) -> str:
        return f"MCTSNode('{self.text[:22]}...', N={self.visit_count}, Q={self.q_value:.3f}, P={self.prior:.2f})"


class MCTSEngine:
    """
    AlphaZero-style 4-Phase Monte Carlo Tree Search Engine:
      Phase 1: Selection (via exact PUCT score)
      Phase 2: Expansion (with LLM policy priors)
      Phase 3: Rollout Simulation / PRM evaluation
      Phase 4: Backpropagation of visits and scalar values
    """
    def __init__(self, c_puct: float = 1.414, n_simulations: int = 80):
        self.c_puct: float = c_puct
        self.n_simulations: int = n_simulations

    def puct_score(self, parent: MCTSNode, child: MCTSNode, c_puct: Optional[float] = None) -> float:
        """
        Computes exact PUCT score:
        PUCT(s, a) = Q(s, a) + c_puct * P(a|s) * [sqrt(N(s)) / (1 + N(s, a))]
        Handles zero-visit initialization cleanly.
        """
        c = self.c_puct if c_puct is None else c_puct
        parent_visits = max(1, parent.visit_count)
        # Prior-weighted exploration bonus decaying with child visitation
        exploration = c * child.prior * (math.sqrt(parent_visits) / (1.0 + child.visit_count))
        return child.q_value + exploration

    def select_best_child(self, node: MCTSNode, c_puct: Optional[float] = None) -> MCTSNode:
        """Selects child with maximum PUCT score."""
        if not node.children:
            return node
        return max(node.children, key=lambda child: self.puct_score(node, child, c_puct))

    def select(self, root: MCTSNode) -> MCTSNode:
        """Phase 1: Traverses tree from root to leaf using PUCT selection."""
        curr = root
        while curr.children and not curr.is_terminal:
            curr = self.select_best_child(curr)
        return curr

    def backpropagate(self, path: List[MCTSNode], reward: float) -> None:
        """Phase 4: Backpropagates reward score and increments visit counts up ancestor path."""
        for node in path:
            node.visit_count += 1
            node.total_value += reward
            node.q_value = node.total_value / node.visit_count

    def search(
        self,
        root: MCTSNode,
        expand_fn: Callable[[MCTSNode], List[Tuple[str, float, bool]]],
        eval_fn: Callable[[MCTSNode], float]
    ) -> Tuple[MCTSNode, List[Dict[str, Any]]]:
        """Executes n_simulations search iterations from root node."""
        trace: List[Dict[str, Any]] = []

        for sim in range(1, self.n_simulations + 1):
            # 1. Selection
            leaf = self.select(root)

            # Build ancestor path
            path: List[MCTSNode] = []
            curr: Optional[MCTSNode] = leaf
            while curr is not None:
                path.append(curr)
                curr = curr.parent

            # 2. Expansion
            if not leaf.is_terminal and (leaf.visit_count > 0 or leaf == root):
                candidates = expand_fn(leaf)
                for cand_text, prior, is_term in candidates:
                    leaf.add_child(cand_text, prior=prior, is_terminal=is_term)

                if leaf.children:
                    leaf = leaf.children[0]
                    path.insert(0, leaf)

            # 3. Rollout / Evaluation
            reward = eval_fn(leaf)

            # 4. Backpropagation
            self.backpropagate(path, reward)

            if sim in (1, 25, 50, self.n_simulations):
                trace.append({
                    "simulation": sim,
                    "root_visits": root.visit_count,
                    "children": [
                        {
                            "action": c.text[:24],
                            "visits": c.visit_count,
                            "q_val": round(c.q_value, 3),
                            "puct": round(self.puct_score(root, c), 3)
                        }
                        for c in root.children
                    ]
                })

        # Decision: highest visit count N (AlphaZero rule)
        best_child = max(root.children, key=lambda c: c.visit_count) if root.children else root
        return best_child, trace


def benchmark_puct_sensitivity(root_state_text: str, c_puct_values: List[float] = [0.5, 1.414, 3.0]) -> Dict[float, Dict[str, Any]]:
    """Logs PUCT selection behavior across varying exploration coefficients."""
    sensitivity_results = {}

    def mock_expand(node: MCTSNode) -> List[Tuple[str, float, bool]]:
        return [
            ("Maneuver A: Sound Burn", 0.50, True),
            ("Maneuver B: Risky Slingshot", 0.35, True),
            ("Maneuver C: Conservative Drift", 0.15, True)
        ]

    def mock_eval(node: MCTSNode) -> float:
        if "Sound" in node.text:
            return 0.95
        elif "Risky" in node.text:
            return 0.20
        return 0.60

    for c in c_puct_values:
        test_root = MCTSNode(root_state_text)
        engine = MCTSEngine(c_puct=c, n_simulations=60)
        best, trace = engine.search(test_root, mock_expand, mock_eval)
        sensitivity_results[c] = {
            "best_action": best.text,
            "best_visits": best.visit_count,
            "q_val": round(best.q_value, 3),
            "distribution": {child.text[:20]: child.visit_count for child in test_root.children}
        }

    return sensitivity_results


def run_unit_tests():
    print("=" * 74)
    print("TEST: mcts_protocol.py — Protocol Officer 4-Phase MCTS Engine")
    print("=" * 74)

    root = MCTSNode("Sgr A* Approach Point")
    engine = MCTSEngine(c_puct=1.414, n_simulations=80)

    def mock_expand(node: MCTSNode) -> List[Tuple[str, float, bool]]:
        if node == root:
            return [
                ("Prograde Burn (Sound)", 0.6, False),
                ("Radial Inward (Fatal)", 0.3, False),
                ("Slingshot Assist", 0.1, False)
            ]
        elif "Prograde" in node.text:
            return [("Orbit insertion stable", 0.9, True)]
        elif "Radial" in node.text:
            return [("Event horizon plunge", 0.9, True)]
        return [("Auxiliary correction", 0.5, True)]

    def mock_eval(node: MCTSNode) -> float:
        if "Sound" in node.text or "stable" in node.text:
            return 0.95
        elif "Fatal" in node.text or "horizon" in node.text:
            return 0.05
        return 0.40

    best_action, trace = engine.search(root, mock_expand, mock_eval)

    assert root.visit_count == 80
    assert best_action.text.startswith("Prograde Burn")
    assert best_action.visit_count > 50

    print(f"  * Root visits: {root.visit_count} | Selected best action: '{best_action.text}'")
    print(f"  * Action stats: Visits={best_action.visit_count}, Q={best_action.q_value:.3f}")

    # Test c_puct sensitivity
    print("\n  [Testing c_puct Sensitivity Range]")
    sens = benchmark_puct_sensitivity("Root Decision State", [0.5, 1.414, 3.0])
    for c_val, res in sens.items():
        print(f"    c_puct={c_val:<5} -> Best: '{res['best_action']}' | Visits: {res['distribution']}")

    print("\n✓ mcts_protocol.py unit tests PASSED successfully.")
    print("=" * 74)


if __name__ == "__main__":
    run_unit_tests()
