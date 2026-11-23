#!/usr/bin/env python3
"""
=============================================================================
USSE NOOSPHERE • STARSHIP COGNITIVE SUBSYSTEM CORE (SECTOR SEC-07-SGR)
Problem Set 07 — Bridge Deliverable 01: Thought Node & Tree Core
Station: 🏗️ Systems Architect (Lead Engineer)
Author: Combined Squadron / Systems Architect
Description:
  Implements the fundamental semantic ThoughtNode graph structure and
  Tree-of-Thoughts (ToT) Breadth-First Search (BFS) beam solver with
  state stack tracking, candidate pruning, and trajectory recovery.
=============================================================================
"""

import sys
from typing import List, Optional, Tuple, Dict, Any, Callable

# UTF-8 console output
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass


class ThoughtNode:
    """
    Fundamental unit of semantic deliberation in Tree-of-Thoughts and MCTS.
    Encapsulates thought text, graph parent-child pointers, prior probabilities,
    visit counts, and process evaluation metrics.
    """
    def __init__(
        self,
        text: str,
        parent: Optional['ThoughtNode'] = None,
        prior: float = 1.0,
        is_terminal: bool = False,
        depth: int = 0
    ):
        self.text: str = text
        self.parent: Optional['ThoughtNode'] = parent
        self.prior: float = float(prior)
        self.is_terminal: bool = is_terminal
        self.depth: int = depth
        self.children: List['ThoughtNode'] = []

        # Tree Search & MCTS Traversal Statistics
        self.visit_count: int = 0
        self.total_value: float = 0.0
        self.q_value: float = 0.0

        # Step & Trajectory Evaluation
        self.step_score: float = 1.0
        self.path_score: float = 1.0

    def add_child(self, child_or_text: Any, prior: float = 1.0, is_terminal: bool = False) -> 'ThoughtNode':
        """Appends a new child thought node to this state."""
        if isinstance(child_or_text, ThoughtNode):
            child = child_or_text
            child.parent = self
            child.depth = self.depth + 1
        else:
            child = ThoughtNode(
                text=str(child_or_text),
                parent=self,
                prior=prior,
                is_terminal=is_terminal,
                depth=self.depth + 1
            )
        self.children.append(child)
        return child

    def get_trajectory(self) -> List['ThoughtNode']:
        """Returns the full sequence of ThoughtNodes from the root to this node."""
        path = []
        curr: Optional['ThoughtNode'] = self
        while curr is not None:
            path.append(curr)
            curr = curr.parent
        return list(reversed(path))

    def get_trajectory_text(self) -> List[str]:
        """Returns the string text list from root to this node."""
        return [n.text for n in self.get_trajectory() if n.text]

    def clone_context_stack(self) -> List[str]:
        """Creates an isolated copy of the context stack for forking or backtracking."""
        return list(self.get_trajectory_text())

    def __repr__(self) -> str:
        return (
            f"ThoughtNode(depth={self.depth}, visits={self.visit_count}, "
            f"Q={self.q_value:.3f}, score={self.step_score:.3f}, text='{self.text[:25]}...')"
        )


class TreeOfThoughtsBeamSolver:
    """
    Breadth-First Search (BFS) beam solver navigating discrete semantic thoughts.
    Maintains a frontier beam of width B at each depth layer.
    """
    def __init__(self, beam_width: int = 3, max_depth: int = 4, prune_threshold: float = 0.20):
        self.beam_width: int = beam_width
        self.max_depth: int = max_depth
        self.prune_threshold: float = prune_threshold

    def solve(
        self,
        root: ThoughtNode,
        generator_fn: Callable[[ThoughtNode], List[ThoughtNode]],
        evaluator_fn: Callable[[ThoughtNode], float]
    ) -> Tuple[Optional[ThoughtNode], List[Dict[str, Any]]]:
        """
        Executes beam search across the semantic thought tree.
        """
        frontier: List[ThoughtNode] = [root]
        search_log: List[Dict[str, Any]] = []

        for depth in range(1, self.max_depth + 1):
            candidates: List[ThoughtNode] = []
            for node in frontier:
                if node.is_terminal:
                    candidates.append(node)
                    continue

                # Generate k candidate thoughts from node
                new_thoughts = generator_fn(node)
                for thought in new_thoughts:
                    node.add_child(thought)
                    thought.step_score = evaluator_fn(thought)
                    # Path score under minimum reduction rule
                    thought.path_score = min(node.path_score, thought.step_score)

                    # Prune thoughts falling strictly below pruning threshold
                    if thought.path_score >= self.prune_threshold:
                        candidates.append(thought)

            if not candidates:
                break

            # Rank candidates by path score and truncate to beam width B
            candidates.sort(key=lambda n: n.path_score, reverse=True)
            frontier = candidates[:self.beam_width]

            search_log.append({
                "depth": depth,
                "total_candidates": len(candidates),
                "retained_beam": [
                    {"text": n.text, "path_score": round(n.path_score, 3), "is_terminal": n.is_terminal}
                    for n in frontier
                ]
            })

            # Early termination if all retained states in beam are terminal
            if all(n.is_terminal for n in frontier):
                break

        best_terminal = max(frontier, key=lambda n: n.path_score) if frontier else None
        return best_terminal, search_log


def run_unit_tests():
    print("=" * 70)
    print("UNIT TEST: 01_Thought_Node_and_Tree_Core.py")
    print("=" * 70)

    root = ThoughtNode("Sgr A* Trajectory Planning Root")
    assert root.depth == 0
    assert len(root.children) == 0

    c1 = root.add_child("Compute periapsis velocity", prior=0.7)
    c2 = root.add_child("Apply retro-fire maneuver", prior=0.3)
    assert c1.depth == 1
    assert c2.depth == 1
    assert len(root.children) == 2

    traj = c1.get_trajectory_text()
    assert len(traj) == 2
    assert traj[0] == "Sgr A* Trajectory Planning Root"
    assert traj[1] == "Compute periapsis velocity"

    # Test ToT Beam Search
    def dummy_gen(node: ThoughtNode) -> List[ThoughtNode]:
        if node.depth >= 2:
            return []
        return [
            ThoughtNode(f"Step {node.depth+1}.A from {node.text[:8]}", prior=0.6, is_terminal=(node.depth == 1)),
            ThoughtNode(f"Step {node.depth+1}.B from {node.text[:8]}", prior=0.4, is_terminal=(node.depth == 1))
        ]

    def dummy_eval(node: ThoughtNode) -> float:
        return 0.85 if "A" in node.text else 0.40

    solver = TreeOfThoughtsBeamSolver(beam_width=2, max_depth=2)
    best, log = solver.solve(root, dummy_gen, dummy_eval)

    assert best is not None
    assert len(log) == 2
    print(f"  * Systems Architect Deliverable Verified: Beam Search returned best node '{best.text}' with score {best.path_score:.2f}")
    print("=" * 70)


if __name__ == "__main__":
    run_unit_tests()
