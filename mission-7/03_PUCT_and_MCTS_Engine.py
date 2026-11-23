#!/usr/bin/env python3
"""
=============================================================================
USSE NOOSPHERE • STARSHIP COGNITIVE SUBSYSTEM CORE (SECTOR SEC-07-SGR)
Problem Set 07 — Bridge Deliverable 03: PUCT & MCTS Engine
Station: 📡 Communications & Protocol Officer
Author: Mazhar Uddin Abbasi / Protocol Officer
Description:
  Implements the Monte Carlo Tree Search (MCTS) reasoning solver using
  the Predictor Upper Confidence Bound for Trees (PUCT) formula from AlphaZero:
  - Traversal selection balancing Q(s, a) and exploration bonus
  - Expansion with policy prior P(a|s)
  - Simulation/PRM evaluation
  - Ancestor trajectory value backpropagation
=============================================================================
"""

import math
import sys
from typing import List, Optional, Tuple, Dict, Any, Callable

# UTF-8 console output
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass


class MCTSNode:
    """MCTS graph node encapsulating semantic state and traversal statistics."""
    def __init__(self, text: str, parent: Optional['MCTSNode'] = None, prior: float = 1.0, is_terminal: bool = False):
        self.text: str = text
        self.parent: Optional['MCTSNode'] = parent
        self.prior: float = float(prior)
        self.is_terminal: bool = is_terminal
        self.children: List['MCTSNode'] = []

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
        return f"MCTSNode('{self.text[:20]}...', visits={self.visit_count}, Q={self.q_value:.3f}, prior={self.prior:.2f})"


class MCTSPUCTSolver:
    """
    AlphaZero-style PUCT reasoning search engine.
    Computes:
      PUCT(s, a) = Q(s, a) + c_puct * P(a|s) * [sqrt(sum_b N(s, b)) / (1 + N(s, a))]
    """
    def __init__(self, c_puct: float = 1.414, n_simulations: int = 100):
        self.c_puct = c_puct
        self.n_simulations = n_simulations

    def compute_puct(self, parent: MCTSNode, child: MCTSNode) -> float:
        """Calculates the PUCT exploration-exploitation score for a child node."""
        parent_visits = max(1, parent.visit_count)
        # Exploration bonus decays with child visit count
        exploration = self.c_puct * child.prior * (math.sqrt(parent_visits) / (1.0 + child.visit_count))
        return child.q_value + exploration

    def select(self, root: MCTSNode) -> MCTSNode:
        """
        Phase 1: Traverses the tree from root to leaf by maximizing PUCT score at each branching state.
        """
        curr = root
        while curr.children and not curr.is_terminal:
            curr = max(curr.children, key=lambda child: self.compute_puct(curr, child))
        return curr

    def backpropagate(self, path: List[MCTSNode], reward: float) -> None:
        """
        Phase 4: Updates visit counts and empirical action-values Q(s, a) up the ancestor path.
        """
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
        """
        Executes N Monte Carlo Tree Search iterations.
        Returns the optimal root action selected by maximum visit count.
        """
        search_trace: List[Dict[str, Any]] = []

        for sim_idx in range(self.n_simulations):
            # 1. Selection
            leaf = self.select(root)

            # Build ancestor traversal path
            path: List[MCTSNode] = []
            curr: Optional[MCTSNode] = leaf
            while curr is not None:
                path.append(curr)
                curr = curr.parent

            # 2. Expansion (expand leaf if previously visited and non-terminal)
            if not leaf.is_terminal and (leaf.visit_count > 0 or leaf == root):
                candidates = expand_fn(leaf)
                for cand_text, prior, is_term in candidates:
                    leaf.add_child(cand_text, prior=prior, is_terminal=is_term)

                if leaf.children:
                    leaf = leaf.children[0]
                    path.insert(0, leaf)

            # 3. Simulation / PRM Evaluation
            reward = eval_fn(leaf)

            # 4. Backpropagation
            self.backpropagate(path, reward)

            if (sim_idx + 1) % 25 == 0 or sim_idx == self.n_simulations - 1:
                search_trace.append({
                    "simulation": sim_idx + 1,
                    "root_visits": root.visit_count,
                    "children_stats": [
                        {
                            "text": c.text[:28],
                            "visits": c.visit_count,
                            "q_val": round(c.q_value, 3),
                            "puct": round(self.compute_puct(root, c), 3)
                        }
                        for c in root.children
                    ]
                })

        # Final action decision: node with highest visit count N (AlphaZero rule)
        if root.children:
            best_action = max(root.children, key=lambda c: c.visit_count)
        else:
            best_action = root

        return best_action, search_trace


def run_unit_tests():
    print("=" * 70)
    print("UNIT TEST: 03_PUCT_and_MCTS_Engine.py")
    print("=" * 70)

    root = MCTSNode("Root Celestial Prompt", prior=1.0)
    solver = MCTSPUCTSolver(c_puct=1.414, n_simulations=100)

    def dummy_expand(node: MCTSNode) -> List[Tuple[str, float, bool]]:
        if node == root:
            return [
                ("Burn 1: Retro-grade (Sound)", 0.60, False),
                ("Burn 2: Radial inward (Doomed)", 0.30, False),
                ("Burn 3: Tangential boost", 0.10, False)
            ]
        elif "Retro-grade" in node.text:
            return [("Orbit Stable", 0.90, True)]
        elif "Radial" in node.text:
            return [("Event Horizon Crash", 0.90, True)]
        return [("Auxiliary burn", 0.50, True)]

    def dummy_eval(node: MCTSNode) -> float:
        if "Sound" in node.text or "Stable" in node.text:
            return 0.95
        elif "Doomed" in node.text or "Crash" in node.text:
            return 0.05
        return 0.35

    best_action, trace = solver.search(root, dummy_expand, dummy_eval)

    assert root.visit_count == 100
    assert best_action.text.startswith("Burn 1: Retro-grade")
    assert best_action.visit_count > 60
    assert best_action.q_value > 0.80

    print(f"  * Protocol Officer Deliverable Verified: Root visits = {root.visit_count}")
    print(f"  * Best action selected: '{best_action.text}' (Visits={best_action.visit_count}, Q={best_action.q_value:.3f})")
    print("=" * 70)


if __name__ == "__main__":
    run_unit_tests()
