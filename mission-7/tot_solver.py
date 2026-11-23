#!/usr/bin/env python3
"""
=============================================================================
USSE NOOSPHERE • STARSHIP COGNITIVE SUBSYSTEM CORE (SECTOR SEC-07-SGR)
Problem Set 07 — Station Deliverable: Systems Architect
Script: tot_solver.py
Objective:
  Implement ThoughtNode and TreeOfThoughtsSolver supporting both
  Breadth-First Beam Search (bfs_beam_search) and Depth-First Backtracking
  (dfs_backtrack_search) under a strict max_expansions compute budget.
  Compare ToT-BFS vs. ToT-DFS traversal paths and node expansion counts.
=============================================================================
"""

import sys
from typing import List, Optional, Tuple, Dict, Any, Callable

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass


class ThoughtNode:
    """
    Semantic thought node in the Tree-of-Thoughts deliberation graph.
    Tracks textual deduction, graph linkages, priors, depth, and evaluation scores.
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

        # Evaluation metrics
        self.step_score: float = 1.0
        self.path_score: float = 1.0

        # MCTS Statistics (compatible with mcts_protocol.py)
        self.visit_count: int = 0
        self.total_value: float = 0.0
        self.q_value: float = 0.0

    def add_child(self, child_or_text: Any, prior: float = 1.0, is_terminal: bool = False) -> 'ThoughtNode':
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

    def get_trajectory_text(self) -> List[str]:
        path = []
        curr: Optional['ThoughtNode'] = self
        while curr is not None:
            if curr.text:
                path.append(curr.text)
            curr = curr.parent
        return list(reversed(path))

    def __repr__(self) -> str:
        return f"ThoughtNode(d={self.depth}, score={self.path_score:.2f}, text='{self.text[:24]}...')"


class TreeOfThoughtsSolver:
    """
    Tree-of-Thoughts solver supporting both:
    1. Breadth-First Beam Search (bfs_beam_search) with beam width B.
    2. Depth-First Backtracking Search (dfs_backtrack_search) with pruning threshold.
    Enforces a hard max_expansions compute budget.
    """
    def __init__(
        self,
        beam_width: int = 3,
        max_depth: int = 4,
        max_expansions: int = 50,
        prune_threshold: float = 0.25
    ):
        self.beam_width: int = beam_width
        self.max_depth: int = max_depth
        self.max_expansions: int = max_expansions
        self.prune_threshold: float = prune_threshold
        self.expansion_count: int = 0

    def bfs_beam_search(
        self,
        root: ThoughtNode,
        generator_fn: Callable[[ThoughtNode], List[ThoughtNode]],
        evaluator_fn: Callable[[ThoughtNode], float]
    ) -> Tuple[Optional[ThoughtNode], Dict[str, Any]]:
        """
        Executes Breadth-First Beam Search maintaining top-B frontier nodes per layer.
        """
        self.expansion_count = 0
        frontier: List[ThoughtNode] = [root]
        layer_logs: List[Dict[str, Any]] = []

        for depth in range(1, self.max_depth + 1):
            if self.expansion_count >= self.max_expansions:
                break

            candidates: List[ThoughtNode] = []
            for node in frontier:
                if node.is_terminal:
                    candidates.append(node)
                    continue

                if self.expansion_count >= self.max_expansions:
                    break

                new_thoughts = generator_fn(node)
                self.expansion_count += 1

                for child in new_thoughts:
                    node.add_child(child)
                    child.step_score = evaluator_fn(child)
                    # Weakest link minimum reduction
                    child.path_score = min(node.path_score, child.step_score)

                    if child.path_score >= self.prune_threshold:
                        candidates.append(child)

            if not candidates:
                break

            candidates.sort(key=lambda n: n.path_score, reverse=True)
            frontier = candidates[:self.beam_width]

            layer_logs.append({
                "depth": depth,
                "candidates_generated": len(candidates),
                "retained_beam": [
                    {"text": n.text[:30], "score": round(n.path_score, 3), "terminal": n.is_terminal}
                    for n in frontier
                ],
                "expansions_used": self.expansion_count
            })

            if all(n.is_terminal for n in frontier):
                break

        best_node = max(frontier, key=lambda n: n.path_score) if frontier else None
        return best_node, {
            "mode": "ToT-BFS",
            "expansions_used": self.expansion_count,
            "max_expansions": self.max_expansions,
            "layer_logs": layer_logs
        }

    def dfs_backtrack_search(
        self,
        root: ThoughtNode,
        generator_fn: Callable[[ThoughtNode], List[ThoughtNode]],
        evaluator_fn: Callable[[ThoughtNode], float]
    ) -> Tuple[Optional[ThoughtNode], Dict[str, Any]]:
        """
        Executes Depth-First Search with chronological backtracking from pruned branches.
        """
        self.expansion_count = 0
        best_terminal: Optional[ThoughtNode] = None
        visited_log: List[Dict[str, Any]] = []

        def dfs_recursive(current: ThoughtNode) -> None:
            nonlocal best_terminal
            if self.expansion_count >= self.max_expansions:
                return

            if current.is_terminal:
                if best_terminal is None or current.path_score > best_terminal.path_score:
                    best_terminal = current
                return

            if current.depth >= self.max_depth:
                return

            children = generator_fn(current)
            self.expansion_count += 1

            for child in children:
                current.add_child(child)
                child.step_score = evaluator_fn(child)
                child.path_score = min(current.path_score, child.step_score)

                visited_log.append({
                    "step": len(visited_log) + 1,
                    "depth": child.depth,
                    "text": child.text[:30],
                    "score": round(child.path_score, 3),
                    "action": "PRUNE & BACKTRACK" if child.path_score < self.prune_threshold else "EXPLORE"
                })

                # Pruning threshold gate
                if child.path_score < self.prune_threshold:
                    continue  # Backtrack immediately!

                dfs_recursive(child)
                if best_terminal and best_terminal.path_score >= 0.90:
                    return  # Early exit if satisfactory solution found

        dfs_recursive(root)
        return best_terminal, {
            "mode": "ToT-DFS",
            "expansions_used": self.expansion_count,
            "max_expansions": self.max_expansions,
            "visited_log": visited_log
        }


def run_unit_tests():
    print("=" * 74)
    print("TEST: tot_solver.py — Systems Architect Tree-of-Thoughts Engine")
    print("=" * 74)

    # Simulation setup: Sgr A* periapsis maneuver
    def mock_generator(node: ThoughtNode) -> List[ThoughtNode]:
        if node.depth == 0:
            return [
                ThoughtNode("Burn A: Prograde Retro-Fire (Sound)", prior=0.6),
                ThoughtNode("Burn B: Radial Inward Dive (Fatal)", prior=0.3),
                ThoughtNode("Burn C: High-altitude slingshot", prior=0.1)
            ]
        elif "Prograde" in node.text:
            return [
                ThoughtNode("Orbit insertion stable r=4.20 rs", prior=0.9, is_terminal=True),
                ThoughtNode("Sycophantic calculation check", prior=0.1, is_terminal=True)
            ]
        elif "Radial" in node.text:
            return [
                ThoughtNode("Plunge into event horizon", prior=0.9, is_terminal=True)
            ]
        return [
            ThoughtNode("Marginal orbit stabilized", prior=0.5, is_terminal=True)
        ]

    def mock_evaluator(node: ThoughtNode) -> float:
        if "Sound" in node.text or "stable" in node.text:
            return 0.95
        elif "Fatal" in node.text or "horizon" in node.text:
            return 0.05
        return 0.50

    solver = TreeOfThoughtsSolver(beam_width=2, max_depth=2, max_expansions=20, prune_threshold=0.25)

    # 1. Run BFS Beam Search
    root_bfs = ThoughtNode("Start Astrogation Planning")
    best_bfs, log_bfs = solver.bfs_beam_search(root_bfs, mock_generator, mock_evaluator)
    print(f"[ToT-BFS] Expansions: {log_bfs['expansions_used']} | Best: '{best_bfs.text}' (Score: {best_bfs.path_score:.2f})")
    assert best_bfs is not None and best_bfs.path_score > 0.90

    # 2. Run DFS Backtracking Search
    root_dfs = ThoughtNode("Start Astrogation Planning")
    best_dfs, log_dfs = solver.dfs_backtrack_search(root_dfs, mock_generator, mock_evaluator)
    print(f"[ToT-DFS] Expansions: {log_dfs['expansions_used']} | Best: '{best_dfs.text}' (Score: {best_dfs.path_score:.2f})")
    assert best_dfs is not None and best_dfs.path_score > 0.90

    print("  * Comparison: BFS evaluated beam layers in lockstep; DFS backtracked from pruned fatal branches.")
    print("✓ tot_solver.py unit tests PASSED successfully.")
    print("=" * 74)


if __name__ == "__main__":
    run_unit_tests()
