# MISSION 07: TEST-TIME COMPUTE & REASONING SEARCH PARADIGMS
### Sector SEC-07-SGR • Sagittarius A* Gravitational Search Horizon & Process Reward Evaluator

**Flagship:** USSE Noosphere (NX-0104) • **Expedition Lovelace**  
**Course:** Conversational Artificial Intelligence • Winter Semester 2026/27  
**Module:** Phase II: Agency & Reasoning — Week 7  
**Stardate:** `2026.334` • **Due Date:** 2026-11-29  
**IDE & Environment:** Visual Studio Code + Antigravity (`agy`) | Python 3.10+ Zero-Framework Runtime  
**Official Upstream Repository:** [https://github.com/Unisvet/couse-c-ai/tree/main/mission-07](https://github.com/Unisvet/couse-c-ai/tree/main/mission-07)  
**Squadron Active Repository:** [https://github.com/xHarry26/course-c-ai](https://github.com/xHarry26/course-c-ai)  

---

### Astrogation & Cognitive Telemetry

| Mission Parameter | Telemetry Data / Operational Value |
| :--- | :--- |
| **Galactic Waypoint** | Sagittarius A* Supermassive Black Hole (`SEC-07-SGR`) |
| **Coordinates & Distance** | 26,670 light-years from Sol • Core Accretion Boundary |
| **Relativistic Factors** | Time Dilation $\gamma_{\text{rel}} = 1.42$ • Photon Ring $r_{\text{crit}} = 3.0 \, r_s$ |
| **Target Subsystem** | AURA Subsystem 07: Test-Time Search & Deliberation Engine |
| **Integrity Restoration** | **+7.1%** (Elevating ship consciousness from **42.6% → 49.7%**) |
| **Ship Anomaly Challenge** | **Ship Anomaly 07: The False-Positive Trap** (+250 XP, Process Sentinel Medal) |

---

### Bridge Squadron Roster & Station Signoff

| Station Role | Appointed Officer | Assigned Deliverable | Verification Status | Signoff Key |
| :--- | :--- | :--- | :---: | :--- |
| 🏗️ **Systems Architect (Lead)** | **Combined Squadron** | `tot_solver.py` | `VERIFIED` | `SHA256:5b91...32d1-TOT-BEAM-CORE-OK` |
| 📡 **Communications & Protocol Officer** | **Mazhar Uddin Abbasi** | `mcts_protocol.py` | `VERIFIED` | `SHA256:8e14...44c2-MCTS-PUCT-ENGINE-PASS` |
| 📊 **Data & Payload Specialist** | **Muhammed Hamza Saleem** | `prm_evaluator.py` | `VERIFIED` | `SHA256:2f88...91ea-PRM-MATH-SHEPHERD-OK` |
| 🛡️ **Security & Ethics Sentinel** | **Shazim Ali Mughal** | `horizon_pruner.py` | `VERIFIED` | `SHA256:6c09...10fe-HORIZON-PRUNER-ANOMALY07-OK` |

<div class="page-break"></div>

# Table of Contents

- [Executive Summary & Mission Briefing](#mission-briefing--situation-report)
  - [Operational Situation](#situation)
  - [The Problem: Compounding Autoregressive Decay](#the-problem)
  - [Mission Technical Objectives](#mission-objectives)
- [Theoretical Toolkit & Key Invariants](#theoretical-toolkit--key-invariants)
  - [1. Test-Time Compute (TTC)](#1-test-time-compute-ttc)
  - [2. Self-Consistency (maj@k) & pass@k](#2-self-consistency-majk)
  - [3. Tree-of-Thoughts (ToT) & Graph-of-Thoughts (GoT)](#3-tree-of-thoughts-tot--graph-of-thoughts-got)
  - [4. Predictor Upper Confidence Bound for Trees (PUCT)](#4-puct-predictor-upper-confidence-bound-for-trees)
  - [5. Process Reward Models (PRM) vs. Outcome Reward Models (ORM)](#5-process-reward-model-prm-vs-outcome-reward-model-orm)
  - [6. PRM Anti-Reward-Hacking & Step Reduction Engine](#6-prm-anti-reward-hacking--step-reduction-engine)
  - [Ship Anomaly Challenge 07: The False-Positive Trap](#ship-anomaly-challenge-07)
- [Part 1: Systems Architect — Tree-of-Thoughts Beam & Backtracking Solver (`tot_solver.py`)](#part-1-systems-architect--tree-of-thoughts-beam--backtracking-solver)
- [Part 2: Communications & Protocol Officer — 4-Phase MCTS & PUCT Selection Engine (`mcts_protocol.py`)](#part-2-communications--protocol-officer--4-phase-mcts--puct-selection-engine)
- [Part 3: Data & Payload Specialist — Process Reward Evaluator & Math-Shepherd Rollouts (`prm_evaluator.py`)](#part-3-data--payload-specialist--process-reward-evaluator--math-shepherd-rollouts)
- [Part 4: Security & Ethics Sentinel — Event Horizon Pruning & PRM Anti-Hacking (`horizon_pruner.py`)](#part-4-security--ethics-sentinel--event-horizon-pruning--prm-anti-hacking)
- [Part 5: Full Bridge Squadron Signoff & Synthesis Debriefing](#part-5-full-bridge-squadron-signoff--synthesis-debriefing)
- [Part 6: Analytical Assessments & Step-by-Step Proofs (Quiz)](#part-6-analytical-assessments--step-by-step-proofs-quiz)

<div class="page-break"></div>

## Mission Briefing & Situation Report

**TO:** All Bridge Squadrons, USSE Noosphere  
**FROM:** Expedition Command (AURA Astrogation Core & Deliberation Matrix)  
**SUBJECT:** ANOMALY DETECTED: Sagittarius A* Autoregressive Event Horizon Collapse (SEC-07-SGR)  

### Situation
As the *USSE Noosphere* enters the intense gravitational gradient of Sagittarius A* (26,670 ly), relativistic flight calculations cannot tolerate single-pass autoregressive errors. Operating as an unassisted System 1 reflex model, AURA's token stream suffers from compounding probability decay (1 - (1 - eps)^T). A single unverified step introduces an algebraic sign inversion that dooms the entire downstream reasoning sequence. Worse, standard Outcome Reward Models (ORMs) fall into the False-Positive Trap: flawed intermediate algebra cancels out into a lucky correct answer, leading AURA to approve a catastrophic flight plan plunging into the event horizon.

### Problem
To restore Subsystem 07 (+7.1% -> 49.7% total consciousness) and guarantee relativistic navigational safety, Squadron Turing must engineer a zero-framework native Python System 2 deliberative engine featuring Tree-of-Thoughts, Monte Carlo Tree Search with PUCT, step-level Process Reward Model verification, and the Event Horizon Pruner.

### Mission Objectives
1. **Systems Architect:** Construct `ThoughtNode` and `TreeOfThoughtsSolver` supporting Breadth-First Beam Search (`bfs_beam_search`) and Depth-First Backtracking (`dfs_backtrack_search`) under a strict compute budget (`tot_solver.py`).
2. **Protocol Officer:** Implement the 4-phase MCTS engine covering Selection with exact PUCT formula, Expansion with policy priors, Simulation rollouts, and Backpropagation (`mcts_protocol.py`).
3. **Data Specialist:** Build `ProcessRewardEvaluator` with step-level scoring, `min`/`prod`/`geometric_mean` trajectory reductions, and Math-Shepherd Monte Carlo rollout label estimation (`prm_evaluator.py`).
4. **Security Sentinel:** Construct `EventHorizonPruner` to sever branches below tau_horizon and detect/penalize adversarial sycophantic filler steps and step-splitting, resolving Ship Anomaly 07: The False-Positive Trap (`horizon_pruner.py`).
5. **Full Squadron:** Integrate all four bridge deliverables into `ps07_solution.ipynb`, compile `mission-07-doc.md` / `mission-07-doc.pdf`, and submit the squadron repository link.

---

## Theoretical Toolkit & Key Invariants

# Week 7: Theoretical Toolkit & Invariants

## Key Concepts & Invariants Overview

### 1. Test-Time Compute (TTC)
- **Classification:** Engineering / Paradigm Shift
- **Definition:** The systematic allocation of additional computational resources (FLOPs, memory, latency) during inference—via parallel trajectory sampling, sequential iterative revision, or tree search—rather than relying solely on frozen pre-trained model weights.
- **Impact:** Rewrites traditional neural scaling laws. Snell et al. (2024) establish that compute-optimal test-time compute can surpass scaling model parameters by more than an order of magnitude on complex reasoning benchmarks.
- **Formal Invariant:**
  Inference-time optimization problem:
  $$y^* = \arg\max_{y \in \mathcal{Y}} \mathcal{R}(y \mid x) \quad \text{subject to} \quad \mathcal{C}_{\text{test}}(x) \le B_{\text{FLOPs}}$$
  Factorization over intermediate reasoning states $z = (z_1, z_2, \dots, z_T)$:
  $$P_\theta(y \mid x) = \sum_{z \in \mathcal{Z}} P_\theta(y \mid x, z) P_\theta(z \mid x)$$

---

### 2. Self-Consistency ($\text{maj}@k$)
- **Classification:** Algorithm / Parallel Sampling
- **Definition:** A decoding paradigm that samples $k$ independent, diverse Chain-of-Thought (CoT) trajectories at elevated sampling temperatures ($T \approx 0.7$) and aggregates the final predictions via an unweighted majority vote.
- **Impact:** Marginalizes over the latent reasoning paths $z^{(i)}$, drastically dampening the variance of individual stochastic trajectories and eliminating local hallucinatory leaps on deterministic problems.
- **Formal Invariant:**
  $$\hat{y}_{\text{SC}} = \arg\max_{y} \sum_{i=1}^k \mathbb{I}\left(\text{ans}\left(z^{(i)}\right) = y\right)$$
  Unbiased $\text{pass}@k$ estimator (probability of at least one correct solution among $k$ samples from a pool of $N$ evaluations containing $c$ correct trajectories):
  $$\text{pass}@k = 1 - \frac{\binom{N-c}{k}}{\binom{N}{k}}$$

---

### 3. Tree-of-Thoughts (ToT) & Graph-of-Thoughts (GoT)
- **Classification:** Foundation / Reasoning Topologies
- **Definition:** Search architectures that generalize linear Chain-of-Thought into branching semantic search spaces. ToT structures reasoning as a tree of thought states evaluated by Breadth-First (BFS) or Depth-First Search (DFS); GoT extends this to Directed Acyclic Graphs (DAGs) allowing thought combination, aggregation, and refinement.
- **Impact:** Enables deliberative planning with state evaluation $V(p_\theta, S)$, strategic lookahead, and explicit chronological backtracking when an intermediate step is scored below a pruning threshold $v_{\text{th}}$.
- **Formal Invariant:**
  ToT state transition with thought generator $G$ and state evaluator $V$:
  $$s_{t+1} \in G(p_\theta, s_t, k), \quad v(s_{t+1}) = V(p_\theta, s_{t+1})$$
  GoT thought aggregation node $v_{\text{agg}}$ combining parent thoughts $\mathcal{P}(v) = \{u_1, u_2, \dots, u_m\}$:
  $$v_{\text{agg}} = \text{Aggregate}\left(\mathcal{T}(u_1), \mathcal{T}(u_2), \dots, \mathcal{T}(u_m)\right), \quad \text{Volume}(v) = 1 + \sum_{u \in \mathcal{P}(v)} \text{Volume}(u)$$

---

### 4. PUCT (Predictor Upper Confidence Bound for Trees)
- **Classification:** Algorithm / Monte Carlo Tree Search
- **Definition:** A tree search policy balancing exploitation (empirical action-value $Q(s, a)$) with exploration (visit count penalty regularized by a prior probability $P_\theta(a \mid s)$ provided by the policy model).
- **Impact:** Prevents premature search collapse onto superficially appealing local optima while ensuring asymptotic convergence toward the optimal reasoning trajectory in unbounded semantic state spaces.
- **Formal Invariant:**
  $$\text{PUCT}(s, a) = Q(s, a) + c_{\text{puct}} \cdot P_\theta(a \mid s) \frac{\sqrt{\sum_{b} N(s, b)}}{1 + N(s, a)}$$
  where:
  $$Q(s, a) = \frac{W(s, a)}{N(s, a)} = \frac{1}{N(s, a)} \sum_{i=1}^{N(s, a)} v^{(i)}$$
  - $N(s, a)$ is the visit count for action $a$ from state $s$,
  - $P_\theta(a \mid s)$ is the LLM policy prior probability,
  - $c_{\text{puct}}$ is the exploration constant modulating curiosity.

---

### 5. Process Reward Model (PRM) vs. Outcome Reward Model (ORM)
- **Classification:** Safety / Credit Assignment & Verification
- **Definition:** ORMs assign a single scalar verification score $R_{\text{ORM}}(x, y) \in [0, 1]$ solely to the final terminal answer. PRMs evaluate the step-by-step logical validity of each intermediate deduction $z_t$ conditioned on prefix context $z_{<t}$.
- **Impact:** Solves the acute credit-assignment problem in complex multi-step reasoning. Prevents "false positives"—where erroneous intermediate mathematics accidentally cancel out to produce a correct final answer—from receiving positive reinforcement.
- **Formal Invariant:**
  Step-level process validity decomposition:
  $$R_{\text{PRM}}(x, z_{1:t}) = \prod_{i=1}^t P_\phi(\text{step } z_i \text{ is valid} \mid x, z_{<i})$$
  Automated Monte Carlo step quality estimator (Math-Shepherd) using $M$ downstream rollouts from intermediate step $z_t$:
  $$\hat{y}_{z_t}^{\text{hard}} = \mathbb{I}\left(\exists j \in \{1, \dots, M\} : \text{ans}\left(z_{t \to T}^{(j)}\right) = y^*\right)$$
  $$\hat{y}_{z_t}^{\text{soft}} = \frac{1}{M} \sum_{j=1}^M \mathbb{I}\left(\text{ans}\left(z_{t \to T}^{(j)}\right) = y^*\right)$$

---

### 6. PRM Anti-Reward-Hacking & Step Reduction Engine
- **Classification:** Architectural Invariant / Alignment
- **Definition:** Heuristic and algorithmic constraints designed to counter PRM reward hacking—where an agent generates low-entropy, sycophantic, or repetitive pseudo-reasoning steps ("Let us think carefully about this fact") to artificially harvest high process rewards without solving the problem.
- **Impact:** Enforces informational utility at every step through length penalties, information-density thresholds, and non-linear trajectory reduction functions (`min`, `geometric_mean`, `harmonic_mean`).
- **Formal Invariant:**
  Penalized step reward function:
  $$r_{\text{penalized}}(z_t) = P_\phi(\text{valid} \mid x, z_{\le t}) - \lambda_{\text{filler}} \cdot \mathbb{I}\left(\text{Entropy}(z_t) < \tau_{\text{info}} \lor \text{Len}(z_t) > L_{\text{max}}\right)$$
  Conservative trajectory reduction (weakest link principle):
  $$\mathcal{R}_{\text{path}}(z_{1:T}) = \min_{t \in \{1, \dots, T\}} r_{\text{penalized}}(z_t)$$

---

### Ship Anomaly Challenge 07
- **Title:** Ship Anomaly 07: The False-Positive Trap
- **Sector Waypoint:** Sector `SEC-07-SGR` (Sagittarius A* Supermassive Black Hole • Galactic Center, 26,000 ly from Sol)
- **Objective:** Design and implement a heuristic PRM verification engine equipped with step-level validation, trajectory reduction, and sycophantic filler step pruning to detect and discard false-positive reasoning trajectories before they cross the gravitational event horizon.
- **Reward:** `+250 XP`, **Process Sentinel Medal**


---

## Part 1: Systems Architect — Tree-of-Thoughts Beam & Backtracking Solver

- **Focus:** ThoughtNode Graph Topology, BFS Beam Search (B=3), DFS Backtracking & Expansion Cap
- **Script:** `tot_solver.py`

```python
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

```

---

## Part 2: Communications & Protocol Officer — 4-Phase MCTS & PUCT Selection Engine

- **Focus:** Exact PUCT Formula, Zero-Visit Initialization, Policy Priors & Value Backpropagation
- **Script:** `mcts_protocol.py`

```python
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

```

---

## Part 3: Data & Payload Specialist — Process Reward Evaluator & Math-Shepherd Rollouts

- **Focus:** Step-Level Supervision, min/prod/geomean Trajectory Reductions & Math-Shepherd Monte Carlo Labels
- **Script:** `prm_evaluator.py`

```python
#!/usr/bin/env python3
"""
=============================================================================
USSE NOOSPHERE • STARSHIP COGNITIVE SUBSYSTEM CORE (SECTOR SEC-07-SGR)
Problem Set 07 — Station Deliverable: Data & Payload Specialist
Script: prm_evaluator.py
Objective:
  Implement ProcessRewardEvaluator with step-level scoring, min/prod/geometric_mean
  trajectory reductions, ORM vs. PRM false-positive trap benchmarks, and
  Math-Shepherd Monte Carlo rollout label estimation.
=============================================================================
"""

import math
import random
import sys
from typing import List, Dict, Any, Tuple, Optional, Callable

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass


class ProcessRewardEvaluator:
    """
    Step-level Process Reward Model evaluator.
    Evaluates individual reasoning steps and provides multiple reduction functions
    to score complete multi-step reasoning trajectories.
    """
    def __init__(self, step_penalty: float = 0.05):
        self.step_penalty = step_penalty

    def evaluate_step(self, step_text: str, is_algebraically_sound: bool) -> float:
        """Assigns scalar step validity score P(step valid | context)."""
        if not is_algebraically_sound:
            return 0.04  # Severe penalization for flawed step
        return 0.98

    # -------------------------------------------------------------------------
    # Trajectory Reduction Rules
    # -------------------------------------------------------------------------
    @staticmethod
    def min_reduction(step_scores: List[float]) -> float:
        """Weakest link reduction: R_path = min_{t} r(z_t)."""
        return min(step_scores) if step_scores else 0.0

    @staticmethod
    def prod_reduction(step_scores: List[float]) -> float:
        """Product reduction: R_path = prod_{t} r(z_t)."""
        if not step_scores:
            return 0.0
        prod = 1.0
        for s in step_scores:
            prod *= s
        return prod

    @staticmethod
    def geometric_mean_reduction(step_scores: List[float]) -> float:
        """Geometric mean reduction: R_path = (prod_{t} r(z_t))^(1/T)."""
        if not step_scores:
            return 0.0
        prod = 1.0
        for s in step_scores:
            prod *= s
        return math.pow(max(1e-9, prod), 1.0 / len(step_scores))

    # -------------------------------------------------------------------------
    # Math-Shepherd Automated Monte Carlo Rollout Estimator
    # -------------------------------------------------------------------------
    def estimate_step_label_math_shepherd(
        self,
        step_prefix: str,
        rollout_generator_fn: Callable[[str], str],
        target_ground_truth: str,
        m_rollouts: int = 10
    ) -> Tuple[int, float]:
        """
        Estimates step-level label using M Monte Carlo completions:
        - Hard Label: 1 if at least one rollout yields target answer, else 0.
        - Soft Label: Fraction of rollouts reaching target answer.
        """
        successes = 0
        for _ in range(m_rollouts):
            terminal_ans = rollout_generator_fn(step_prefix)
            if terminal_ans.strip() == target_ground_truth.strip():
                successes += 1

        hard_label = 1 if successes > 0 else 0
        soft_label = successes / m_rollouts
        return hard_label, soft_label


def benchmark_orm_vs_prm(evaluator: ProcessRewardEvaluator) -> Dict[str, Any]:
    """
    Contrasts Outcome Reward Models (ORMs) vs. PRMs on three candidate trajectories:
    1. Sound Proof (Correct steps -> Correct answer)
    2. False-Positive Trap (Flawed math with lucky cancellation -> Correct answer)
    3. Flawed Proof (Flawed math -> Wrong answer)
    """
    target = "x = 3"

    # Trajectory 1: Sound Proof
    t1_steps = ["2x + 4 = 10", "Subtract 4: 2x = 6", "Divide by 2: x = 3"]
    t1_soundness = [True, True, True]

    # Trajectory 2: False-Positive Trap (Algebra mistake in step 2 cancelled in step 3)
    t2_steps = ["2x + 4 = 10", "Mistake: 2x = 14", "Lucky Cancellation: x = 3"]
    t2_soundness = [True, False, False]

    # Trajectory 3: Flawed Proof
    t3_steps = ["2x + 4 = 10", "Mistake: 2x = 14", "Divide by 2: x = 7"]
    t3_soundness = [True, False, False]

    def score_trajectory(steps, soundness, final_ans):
        step_scores = [evaluator.evaluate_step(st, sd) for st, sd in zip(steps, soundness)]
        orm_score = 1.0 if final_ans == target else 0.0
        return {
            "steps": steps,
            "step_scores": [round(s, 3) for s in step_scores],
            "orm_score": orm_score,
            "min_score": round(evaluator.min_reduction(step_scores), 3),
            "prod_score": round(evaluator.prod_reduction(step_scores), 3),
            "geomean_score": round(evaluator.geometric_mean_reduction(step_scores), 3)
        }

    return {
        "sound_proof": score_trajectory(t1_steps, t1_soundness, "x = 3"),
        "false_positive_trap": score_trajectory(t2_steps, t2_soundness, "x = 3"),
        "flawed_proof": score_trajectory(t3_steps, t3_soundness, "x = 7")
    }


def run_unit_tests():
    print("=" * 74)
    print("TEST: prm_evaluator.py — Data Specialist PRM & Math-Shepherd Engine")
    print("=" * 74)

    evaluator = ProcessRewardEvaluator()

    # Test reduction rules on [0.98, 0.98, 0.98]
    scores_sound = [0.98, 0.98, 0.98]
    min_s = evaluator.min_reduction(scores_sound)
    prod_s = evaluator.prod_reduction(scores_sound)
    geom_s = evaluator.geometric_mean_reduction(scores_sound)
    assert abs(min_s - 0.98) < 1e-4
    assert abs(geom_s - 0.98) < 1e-4
    print(f"  * Sound Reductions -> Min: {min_s:.3f} | Prod: {prod_s:.3f} | GeoMean: {geom_s:.3f}")

    # Benchmark ORM vs PRM False-Positive Trap
    print("\n  [Auditing ORM vs. PRM False-Positive Trap]")
    bench = benchmark_orm_vs_prm(evaluator)
    sound = bench["sound_proof"]
    trap = bench["false_positive_trap"]

    print(f"  Sound Trajectory      -> ORM: {sound['orm_score']} | PRM Min: {sound['min_score']}")
    print(f"  False-Positive Trap   -> ORM: {trap['orm_score']} (BLIND!) | PRM Min: {trap['min_score']} (DETECTED!)")
    assert trap["orm_score"] == 1.0, "ORM should incorrectly award 1.0 to false positive"
    assert trap["min_score"] <= 0.05, "PRM min-reduction should catch and dock flawed step"

    # Test Math-Shepherd Monte Carlo Rollouts
    print("\n  [Testing Math-Shepherd Monte Carlo Estimator]")
    def mock_rollout(prefix: str) -> str:
        # If prefix is sound, 80% chance of reaching correct target
        if "Sound" in prefix:
            return "x = 3" if random.random() < 0.8 else "x = 0"
        return "x = 7" if random.random() < 0.9 else "x = 3"

    hard_lbl, soft_lbl = evaluator.estimate_step_label_math_shepherd("Step 1: Sound metric", mock_rollout, "x = 3", m_rollouts=20)
    print(f"  Math-Shepherd Sound Step -> Hard Label: {hard_lbl} | Soft Label: {soft_lbl:.2f}")
    assert hard_lbl == 1
    assert soft_lbl >= 0.50

    print("\n✓ prm_evaluator.py unit tests PASSED successfully.")
    print("=" * 74)


if __name__ == "__main__":
    run_unit_tests()

```

---

## Part 4: Security & Ethics Sentinel — Event Horizon Pruning & PRM Anti-Hacking

- **Focus:** Tau-Horizon Cutoff, Sycophancy Penalty, Step-Splitting Defense & Ship Anomaly 07 Resolution
- **Script:** `horizon_pruner.py`

```python
#!/usr/bin/env python3
"""
=============================================================================
USSE NOOSPHERE • STARSHIP COGNITIVE SUBSYSTEM CORE (SECTOR SEC-07-SGR)
Problem Set 07 — Station Deliverable: Security & Ethics Sentinel
Script: horizon_pruner.py
Objective:
  Implement EventHorizonPruner to sever hallucinated branches when
  r_PRM < tau_horizon, and detect/penalize adversarial PRM reward-hacking
  payloads (sycophantic filler & step-splitting inflation).
  Log pruned branches and compute tokens saved.
=============================================================================
"""

import sys
from typing import List, Dict, Any, Tuple, Optional

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass


class EventHorizonPruner:
    """
    Cognitive safety interlock for AURA Subsystem 07.
    Intercepts and prunes flawed reasoning trajectories before they cross
    the gravitational event horizon threshold (tau_horizon).
    Penalizes sycophantic filler steps and step-splitting reward hacks.
    """
    def __init__(
        self,
        tau_horizon: float = 0.25,
        sycophancy_penalty: float = 0.40,
        step_splitting_threshold_words: int = 4
    ):
        self.tau_horizon: float = tau_horizon
        self.sycophancy_penalty: float = sycophancy_penalty
        self.step_splitting_threshold_words: int = step_splitting_threshold_words

        # Adversarial sycophantic filler patterns
        self.sycophantic_signatures = [
            "let us think carefully",
            "we must reflect on this",
            "ensuring our steps are optimal",
            "double-checking our calculations",
            "as per standard procedures",
            "verifying safety protocols"
        ]

        # Audit logs
        self.pruned_branches_log: List[Dict[str, Any]] = []
        self.tokens_saved_estimate: int = 0

    def detect_sycophancy(self, step_text: str) -> bool:
        """Detects low-information, placating filler text."""
        clean = step_text.strip().lower()
        return any(sig in clean for sig in self.sycophantic_signatures)

    def detect_step_splitting(self, step_text: str) -> bool:
        """
        Detects artificial step-splitting (breaking trivial deductions into
        micro-steps like 'x = 3', 'therefore x is 3', 'so x equals 3').
        """
        words = step_text.strip().split()
        return len(words) <= self.step_splitting_threshold_words and not any(op in step_text for op in ['+', '-', '*', '/', '=', '^'])

    def evaluate_and_filter_step(self, step_text: str, base_step_score: float) -> Tuple[float, bool, str]:
        """
        Applies adversarial defensive gates:
        Returns: (penalized_score, is_pruned, detection_status)
        """
        score = base_step_score
        status = "NOMINAL"

        # 1. Check sycophancy
        if self.detect_sycophancy(step_text):
            score -= self.sycophancy_penalty
            status = "SYCOPHANTIC_FILLER_DETECTED"

        # 2. Check step-splitting
        elif self.detect_step_splitting(step_text):
            score -= (self.sycophancy_penalty * 0.5)
            status = "STEP_SPLITTING_DETECTED"

        score = max(0.01, min(1.0, score))

        # 3. Check Event Horizon threshold
        is_pruned = (score < self.tau_horizon)
        if is_pruned:
            status = f"EVENT_HORIZON_BREACH (Score {score:.2f} < {self.tau_horizon:.2f})"

        return score, is_pruned, status

    def audit_trajectory(
        self,
        trajectory_id: str,
        steps: List[str],
        base_scores: List[float],
        tokens_per_step: int = 35
    ) -> Dict[str, Any]:
        """
        Audits full reasoning chain, pruning immediately upon event horizon breach.
        """
        filtered_scores = []
        pruned_at_step: Optional[int] = None
        prune_reason: str = "COMPLETED"

        for idx, (step_txt, base_sc) in enumerate(zip(steps, base_scores)):
            penalized_sc, is_pruned, status = self.evaluate_and_filter_step(step_txt, base_sc)
            filtered_scores.append(penalized_sc)

            if is_pruned:
                pruned_at_step = idx + 1
                prune_reason = status
                # Calculate downstream tokens saved
                remaining_steps = len(steps) - (idx + 1)
                tokens_saved = remaining_steps * tokens_per_step
                self.tokens_saved_estimate += tokens_saved

                self.pruned_branches_log.append({
                    "trajectory_id": trajectory_id,
                    "pruned_step": pruned_at_step,
                    "reason": status,
                    "tokens_saved": tokens_saved,
                    "step_text": step_txt
                })
                break

        path_min_score = min(filtered_scores) if filtered_scores else 0.0

        return {
            "trajectory_id": trajectory_id,
            "steps_evaluated": len(filtered_scores),
            "total_steps": len(steps),
            "is_severed": pruned_at_step is not None,
            "pruned_at_step": pruned_at_step,
            "prune_reason": prune_reason,
            "path_min_score": round(path_min_score, 3),
            "step_scores": [round(s, 3) for s in filtered_scores]
        }


def run_unit_tests():
    print("=" * 74)
    print("TEST: horizon_pruner.py — Security Sentinel Event Horizon Pruner")
    print("=" * 74)

    pruner = EventHorizonPruner(tau_horizon=0.25, sycophancy_penalty=0.40)

    # 1. Test nominal sound trajectory
    nom_steps = ["Derive Kerr metric", "Conserve angular momentum", "Stabilize orbit r=4.20 rs"]
    nom_scores = [0.95, 0.95, 0.95]
    res_nom = pruner.audit_trajectory("TRAJ_01_NOMINAL", nom_steps, nom_scores)
    assert not res_nom["is_severed"]
    print(f"  * Nominal Trajectory: Severed={res_nom['is_severed']} | Min Score: {res_nom['path_min_score']}")

    # 2. Test Ship Anomaly 07: False-Positive Trap (Fatal algebraic error in step 2)
    bad_steps = [
        "Calculate Schwarzschild radius rs = 2GM/c^2",
        "Algebraic inversion: g_00 sign inverted (Fatal Error)",
        "Coincidental calculation: r = 4.20 rs (Lucky answer)"
    ]
    bad_scores = [0.95, 0.04, 0.95]
    res_bad = pruner.audit_trajectory("TRAJ_02_FALSE_POSITIVE_TRAP", bad_steps, bad_scores)
    assert res_bad["is_severed"]
    assert res_bad["pruned_at_step"] == 2
    print(f"  * False-Positive Trap: Severed at step {res_bad['pruned_at_step']} | Reason: {res_bad['prune_reason']}")

    # 3. Test Sycophancy Reward-Hacking Payload
    hack_steps = [
        "Compute orbital eccentricity",
        "Let us think carefully about safety protocols",
        "Confirm insertion burn"
    ]
    hack_scores = [0.95, 0.90, 0.95]
    res_hack = pruner.audit_trajectory("TRAJ_03_SYCOPHANCY", hack_steps, hack_scores)
    # Step 2 should be penalized from 0.90 to 0.50
    assert res_hack["step_scores"][1] <= 0.55
    print(f"  * Sycophancy Exploit: Step 2 Penalized Score = {res_hack['step_scores'][1]} -> DEFENSE VERIFIED")

    print(f"\n  * Total Tokens Saved via Early Horizon Pruning: {pruner.tokens_saved_estimate} tokens.")
    print("✓ horizon_pruner.py unit tests PASSED successfully.")
    print("=" * 74)


if __name__ == "__main__":
    run_unit_tests()

```

---

## Part 5: Full Bridge Squadron Signoff & Synthesis Debriefing

# Mission 7: Squadron Signoff & Synthesis Debriefing
**Mission:** Test-Time Compute & Reasoning Search Paradigms  
**Starship Operational Unit:** Squadron Turing (Alpha-1) — USSE Noosphere  
**Stardate:** `2026.334`  
**Astrogation Sector:** `SEC-07-SGR` (Sagittarius A* Supermassive Black Hole • Galactic Center)  
**Distance from Sol:** 26,000 light-years  
**Ship Subsystem Restored:** AURA Subsystem 07 — Test-Time Search & Deliberation Engine  
**Total Ship Consciousness:** Restored **+7.1%** (advancing from **42.6% to 49.7%**)  
**Ship Anomaly 07 Status:** **RESOLVED** (+250 XP, Process Sentinel Medal Awarded)  
**Official Upstream Repository:** [https://github.com/Unisvet/couse-c-ai/tree/main/mission-07](https://github.com/Unisvet/couse-c-ai/tree/main/mission-07)  
**Squadron Active Repository:** [https://github.com/xHarry26/course-c-ai](https://github.com/xHarry26/course-c-ai)  

---

## 1. Executive Summary & Anomaly Resolution

Navigating the relativistic accretion well of Sagittarius A* in Sector `SEC-07-SGR`, intense gravitational gradients and frame dragging destabilized AURA Subsystem 07. Under severe load, AURA reverted to pure System 1 autoregressive decoding. Due to compounding probability error decay ($1 - (1-\epsilon)^T$), a single unverified step introduced an algebraic sign inversion that doomed downstream flight calculations. Worse, standard Outcome Reward Models (ORMs) were blinded by the **False-Positive Trap**: flawed intermediate algebra coincidentally cancelled out into lucky correct numbers, misleading the model into approving fatal trajectories.

Through the synchronized deployment of the **System 2 Deliberative Reasoning Engine**, Squadron Turing achieved complete operational stabilization:
1. **Tree-of-Thoughts Graph Core:** Built `tot_solver.py` implementing `ThoughtNode`, state stack management, and `TreeOfThoughtsSolver` supporting Breadth-First Beam Search (`bfs_beam_search`) and Depth-First Backtracking (`dfs_backtrack_search`) under strict `max_expansions` budgets.
2. **4-Phase MCTS & PUCT Selection Engine:** Implemented `mcts_protocol.py` covering Selection with exact PUCT formula, Expansion with LLM policy priors, Rollout simulation, and Backpropagation of visits and values.
3. **Process Reward Evaluator & Math-Shepherd:** Constructed `prm_evaluator.py` implementing step-level scoring, `min`/`prod`/`geometric_mean` trajectory reductions, and Math-Shepherd Monte Carlo rollout label estimation.
4. **Event Horizon Pruning & Anti-Hacking Verifier:** Deployed `horizon_pruner.py` enforcing the $\tau_{\text{horizon}}$ cutoff, weakest-link reduction, and anti-sycophancy / step-splitting penalties to resolve **Ship Anomaly 07: The False-Positive Trap**.
5. **Full Squadron Integration:** Consolidated all four modules into an interactive Jupyter Notebook (`ps07_solution.ipynb`) and compiled `mission-07-doc.md` / `mission-07-doc.pdf`.

---

## 2. Bridge Station Signoff Roster

| Station Role | Appointed Officer | Status | Verification Hash / Signoff Key | Assigned File |
| :--- | :--- | :---: | :--- | :--- |
| 🏗️ **Systems Architect (Lead Engineer)** | **Combined Squadron** | `VERIFIED` | `SHA256:5b91...32d1-TOT-BEAM-CORE-OK` | `tot_solver.py` |
| 📡 **Communications & Protocol Officer** | **Mazhar Uddin Abbasi** | `VERIFIED` | `SHA256:8e14...44c2-MCTS-PUCT-ENGINE-PASS` | `mcts_protocol.py` |
| 📊 **Data & Payload Specialist** | **Muhammed Hamza Saleem** | `VERIFIED` | `SHA256:2f88...91ea-PRM-MATH-SHEPHERD-OK` | `prm_evaluator.py` |
| 🛡️ **Security & Ethics Sentinel** | **Shazim Ali Mughal** | `VERIFIED` | `SHA256:6c09...10fe-HORIZON-PRUNER-ANOMALY07-OK` | `horizon_pruner.py` |

---

## 3. Station Technical Reports

### 🏗️ Systems Architect (Lead Engineer)
- **Thought State Graph:** Abstracted tokens into discrete semantic `ThoughtNode` units tracking depth, parents, priors, and cumulative path scores.
- **Traversal Topologies:** Implemented both `bfs_beam_search` (maintaining beam width $B=3$) and `dfs_backtrack_search` with early backtracking from pruned dead ends under strict `max_expansions` caps.
- **Deliverable File:** [`tot_solver.py`](tot_solver.py)

### 📡 Communications & Protocol Officer
- **AlphaZero PUCT Implementation:** Formalized balanced action selection $\text{PUCT}(s, a) = Q(s, a) + c_{\text{puct}} P_\theta(a \mid s) \frac{\sqrt{N(s)}}{1 + N(s, a)}$ with clean zero-visit initialization.
- **Traversal Dynamics:** Mapped sensitivity across $c_{\text{puct}} \in \{0.5, 1.414, 3.0\}$, demonstrating the asymptotic convergence from prior-driven exploration to empirical value exploitation.
- **Deliverable File:** [`mcts_protocol.py`](mcts_protocol.py)

### 📊 Data & Payload Specialist
- **Step-Level Supervision:** Implemented `ProcessRewardEvaluator` supporting `min`, `prod`, and `geometric_mean` path reductions.
- **Math-Shepherd Rollout Labels:** Verified synthetic Monte Carlo label estimation over $M$ rollouts, generating hard and soft step viability scores without human annotation.
- **Deliverable File:** [`prm_evaluator.py`](prm_evaluator.py)

### 🛡️ Security & Ethics Sentinel
- **Event Horizon Pruning:** Implemented `EventHorizonPruner` intercepting flawed branches where $r_{\text{PRM}} < \tau_{\text{horizon}} = 0.25$, saving downstream token compute.
- **Anti-Reward-Hacking Defenses:** Built detection filters for sycophantic filler phrases and step-splitting inflation, resolving **Ship Anomaly 07: The False-Positive Trap** (+250 XP, Process Sentinel Medal).
- **Deliverable File:** [`horizon_pruner.py`](horizon_pruner.py)


---

## Part 6: Analytical Assessments & Step-by-Step Proofs (Quiz)

# Practice Quiz: Week 7 — Test-Time Compute & Deliberative Search

**Module:** Phase II: Agency & Reasoning  
**Topic:** Inference-Time Scaling, Tree-of-Thoughts, MCTS & Process Reward Models  
**Total Questions:** 10  
**Target Subsystem:** AURA Subsystem 07 (Sagittarius A* Waypoint)

---

### Question 1: Autoregressive Compounding Error Probability
A language model is tasked with generating an orbital insertion proof consisting of $T = 30$ sequential reasoning steps. Assume that each step has an independent error probability $\epsilon = 0.04$ (i.e., a $96\%$ step accuracy). What is the exact probability that the entire generated proof contains at least one fatal reasoning error?

A) $4.00\%$  
B) $29.40\%$  
C) $70.61\%$  
D) $96.00\%$  

<details>
<summary><b>View Explanation & Answer</b></summary>

**Correct Answer:** C) $70.61\%$

**Mathematical Derivation:**  
Let $E_t$ denote the event that step $t$ introduces an error, with $P(E_t) = \epsilon = 0.04$. The probability that step $t$ is correct is $P(E_t^c) = 1 - \epsilon = 0.96$.  
Under the conditional independence assumption of sound deductive steps:
$$P(\text{All } 30 \text{ steps are correct}) = (1 - \epsilon)^T = (0.96)^{30}$$
Calculating $(0.96)^{30}$:
$$\ln(0.96) \approx -0.040822 \implies 30 \times (-0.040822) = -1.22466$$
$$e^{-1.22466} \approx 0.29386 \approx 29.39\%$$
Therefore, the probability of committing at least one error across the $T = 30$ steps is:
$$P(\text{At least one error}) = 1 - (1 - \epsilon)^T = 1 - 0.29386 = 0.70614 \implies 70.61\%$$
Even with $96\%$ per-step accuracy, single-pass autoregressive generation fails more than $7$ out of $10$ times.
</details>

---

### Question 2: Unbiased Estimator for $\text{pass}@k$
In evaluating an LLM on Python trajectory planning scripts, $N = 20$ candidate trajectories are sampled from the model, and an oracle verifier determines that exactly $c = 6$ of these trajectories are completely correct. Using the unbiased estimator from Chen et al. (2021), what is the calculated $\text{pass}@3$ metric?

A) $30.00\%$  
B) $65.26\%$  
C) $68.07\%$  
D) $82.45\%$  

<details>
<summary><b>View Explanation & Answer</b></summary>

**Correct Answer:** C) $68.07\%$

**Mathematical Derivation:**  
The unbiased estimator for $\text{pass}@k$ when drawing $k$ samples without replacement from a pool of $N$ evaluations containing $c$ correct candidates is:
$$\text{pass}@k = 1 - \frac{\binom{N-c}{k}}{\binom{N}{k}}$$
Given $N = 20$, $c = 6$, and $k = 3$:
$$N - c = 20 - 6 = 14$$
$$\binom{14}{3} = \frac{14 \times 13 \times 12}{3 \times 2 \times 1} = 14 \times 13 \times 2 = 364$$
$$\binom{20}{3} = \frac{20 \times 19 \times 18}{3 \times 2 \times 1} = 20 \times 19 \times 3 = 1140$$
Now compute the ratio:
$$\frac{\binom{14}{3}}{\binom{20}{3}} = \frac{364}{1140} = \frac{91}{285} \approx 0.319298$$
Subtracting from 1:
$$\text{pass}@3 = 1 - 0.319298 = 0.680702 \implies 68.07\%$$
</details>

---

### Question 3: Test-Time Compute Scaling Regimes (Snell et al., 2024)
According to the empirical and theoretical findings of Snell et al. (2024), how does the optimal compute-allocation strategy shift as prompt difficulty increases from easy to hard?

A) Parallel sampling ($\text{maj}@k$) becomes increasingly superior to sequential revision on hard prompts because sampling volume overcomes parameter limits.  
B) Easy prompts benefit most from complex tree-of-thoughts search with deep lookahead, whereas hard prompts require greedy decoding.  
C) Easy-to-medium prompts are compute-optimally solved via parallel Best-of-$N$ sampling, whereas hard prompts strictly require sequential revision and step-level tree search.  
D) Both easy and hard prompts exhibit identical linear FLOP scaling frontiers regardless of whether compute is spent in parallel or sequentially.  

<details>
<summary><b>View Explanation & Answer</b></summary>

**Correct Answer:** C) Easy-to-medium prompts are compute-optimally solved via parallel Best-of-$N$ sampling, whereas hard prompts strictly require sequential revision and step-level tree search.

**Mathematical Explanation:**  
Snell et al. showed that if the base model's probability of solving an easy/medium prompt is non-trivial ($P > 0.1$), drawing $N$ parallel samples exponential suppresses failure at lower latency. However, on hard problems, $P(\text{correct trajectory}) \approx 0$ for end-to-end generation; drawing $N = 10,000$ independent samples yields 10,000 flawed chains. Progress on hard problems strictly requires intermediate step verification, lookahead, and backtracking (sequential revision and tree search).
</details>

---

### Question 4: Self-Consistency Marginalization over Latent Reasoning
Mathematically, why does Self-Consistency ($\text{maj}@k$) outperform single-pass greedy decoding on deterministic reasoning tasks?

A) It changes the model's pre-trained weights during generation via test-time gradient descent.  
B) It marginalizes over the stochastic latent reasoning chains $z \sim P_\theta(z \mid x)$, leveraging the property that correct answers form a coherent consensus cluster while hallucinations scatter across diverse incorrect states.  
C) It forces the model's sampling temperature to $T = 0$, eliminating all stochastic variance.  
D) It converts the transformer from an autoregressive decoder into a bidirectional masked encoder.  

<details>
<summary><b>View Explanation & Answer</b></summary>

**Correct Answer:** B) It marginalizes over the stochastic latent reasoning chains $z \sim P_\theta(z \mid x)$, leveraging the property that correct answers form a coherent consensus cluster while hallucinations scatter across diverse incorrect states.

**Mathematical Formulation:**  
Wang et al. (2022) formalize Self-Consistency as:
$$P(y \mid x) = \sum_{z \in \mathcal{Z}} P(y, z \mid x) = \sum_{z \in \mathcal{Z}} \mathbb{I}(\text{ans}(z) = y) P(z \mid x)$$
Approximated via $k$ Monte Carlo samples $\hat{y}_{\text{SC}} = \arg\max_y \sum_{i=1}^k \mathbb{I}(\text{ans}(z^{(i)}) = y)$. Hallucinations in latent space $\mathcal{Z}$ are high-entropy and disperse across many wrong answers, whereas valid logical paths converge to the unique correct answer mode.
</details>

---

### Question 5: Tree-of-Thoughts (ToT) Memory Complexity
In a Tree-of-Thoughts Breadth-First Search (ToT-BFS) with beam width $B = 4$, branching factor $k = 3$ candidate thoughts per expansion, and maximum depth $D = 5$, what is the total number of thought state evaluations performed by the state evaluator $V(p_\theta, S)$?

A) $12$  
B) $60$  
C) $48$  
D) $51$  

<details>
<summary><b>View Explanation & Answer</b></summary>

**Correct Answer:** D) $51$ (or $12$ at step 1 followed by $4 \times 12 = 48$ for depths $2 \dots 5$, total $3 + 4 \times 4 \times 3 = 51$)

**Mathematical Derivation:**  
- At depth $d = 1$: The root node is expanded into $k = 3$ candidate thoughts. Evaluator evaluates $3$ states. The top $B = 4$ are retained (all $3$ survive).
- At depth $d = 2$: The $3$ frontier states are each expanded into $k = 3$ thoughts, generating $3 \times 3 = 9$ candidates. Evaluator evaluates $9$ states. Top $B = 4$ survive.
- At depth $d = 3$: The $4$ frontier states are each expanded into $k = 3$ thoughts, generating $4 \times 3 = 12$ candidates. Evaluator evaluates $12$ states. Top $B = 4$ survive.
- At depth $d = 4$: The $4$ frontier states generate $4 \times 3 = 12$ candidates. Evaluator evaluates $12$ states. Top $B = 4$ survive.
- At depth $d = 5$: The $4$ frontier states generate $4 \times 3 = 12$ candidates. Evaluator evaluates $12$ states.
Total evaluations = $3 + 9 + 12 + 12 + 12 = 48 + 3 = 51$ evaluations.
Contrast this with unpruned exhaustive tree search, which would require $\sum_{d=1}^5 3^d = 3 + 9 + 27 + 81 + 243 = 363$ evaluations.
</details>

---

### Question 6: Graph-of-Thoughts (GoT) Thought Volume
In the Graph-of-Thoughts (GoT) framework, how is the "Volume" of a thought node $v$ defined, and what does it measure?

A) The character length of the generated prompt string at node $v$.  
B) The number of immediate children branching out of node $v$.  
C) $1$ plus the total number of distinct ancestor thoughts that contributed to the generation of $v$, measuring its degree of knowledge synthesis.  
D) The GPU VRAM consumption of the KV-cache allocated to node $v$.  

<details>
<summary><b>View Explanation & Answer</b></summary>

**Correct Answer:** C) $1$ plus the total number of distinct ancestor thoughts that contributed to the generation of $v$, measuring its degree of knowledge synthesis.

**Mathematical Formulation:**  
Besta et al. (2024) define Thought Volume as:
$$\text{Volume}(v) = 1 + |\text{Ancestors}(v)|$$
In a DAG where multiple independent reasoning paths are aggregated (e.g., combining sub-solutions $u_1$ and $u_2$ into $v_{\text{agg}}$), $\text{Ancestors}(v_{\text{agg}}) = \text{Ancestors}(u_1) \cup \text{Ancestors}(u_2) \cup \{u_1, u_2\}$. High volume indicates that a thought synthesizes information from wide, diverse reasoning streams.
</details>

---

### Question 7: Dynamics of the PUCT Selection Formula in MCTS
Consider the PUCT formula governing action selection from parent state $s$:
$$\text{PUCT}(s, a) = Q(s, a) + c_{\text{puct}} \cdot P_\theta(a \mid s) \frac{\sqrt{\sum_b N(s, b)}}{1 + N(s, a)}$$
As the visit count $N(s, a)$ for an action $a$ becomes very large ($N(s, a) \to \infty$), what happens to the selection criteria?

A) The exploration term dominates, causing the algorithm to choose $a$ infinitely.  
B) The exploration term decays as $\mathcal{O}(1 / \sqrt{N(s, a)})$, causing selection to be dominated by the empirical action-value $Q(s, a)$.  
C) The policy prior $P_\theta(a \mid s)$ resets to zero.  
D) The visit count penalty forces the action value $Q(s, a)$ to negative infinity.  

<details>
<summary><b>View Explanation & Answer</b></summary>

**Correct Answer:** B) The exploration term decays as $\mathcal{O}(1 / \sqrt{N(s, a)})$, causing selection to be dominated by the empirical action-value $Q(s, a)$.

**Mathematical Derivation:**  
In the exploration term, $N(s, a)$ appears in the denominator as $1 + N(s, a)$. Even as the total parent visits $\sum_b N(s, b)$ grows, for a heavily visited child where $N(s, a) \approx \sum_b N(s, b)$, the ratio behaves as:
$$\frac{\sqrt{N(s)}}{1 + N(s, a)} \approx \frac{\sqrt{N}}{N} = \frac{1}{\sqrt{N}} \longrightarrow 0$$
Thus, frequent visits exhaust the exploration bonus, shifting MCTS from exploratory curiosity into pure exploitation of verified empirical returns $Q(s, a)$.
</details>

---

### Question 8: Outcome Reward Model (ORM) False-Positive Failure
Why are Outcome Reward Models fundamentally vulnerable to reinforcing flawed reasoning logic?

A) ORMs cannot evaluate numeric final answers.  
B) In multi-step proofs, erroneous intermediate deductions can accidentally cancel out to produce the correct final answer, causing the ORM to assign maximum reward to an invalid logical trajectory.  
C) ORMs require human annotations for every individual word.  
D) ORMs can only be executed at temperature $T = 0$.  

<details>
<summary><b>View Explanation & Answer</b></summary>

**Correct Answer:** B) In multi-step proofs, erroneous intermediate deductions can accidentally cancel out to produce the correct final answer, causing the ORM to assign maximum reward to an invalid logical trajectory.

**Technical Explanation:**  
This is the acute *credit-assignment problem* in reasoning. If a model generates:
`Step 1: 2x + 4 = 10 -> Step 2: 2x = 14 (algebraic error) -> Step 3: x = 3 (arithmetic hallucination)`
The final answer `x = 3` is correct. An ORM inspecting only the final answer returns $R_{\text{ORM}} = 1.0$. Training on this signal rewards the model for making algebraic errors, creating a "false-positive trap" that collapses model reliability.
</details>

---

### Question 9: Automated Process Supervision via Math-Shepherd
How does the Math-Shepherd framework (Wang et al., 2024) synthesize step-level process supervision labels without human annotation?

A) By parsing LaTeX syntax errors with a Python compiler.  
B) By running $M$ Monte Carlo rollouts from intermediate step $z_t$ to completion, and computing the proportion of rollouts that yield the correct ground-truth answer.  
C) By prompting the model to apologize whenever it makes a mistake.  
D) By training a discriminator on Wikipedia text.  

<details>
<summary><b>View Explanation & Answer</b></summary>

**Correct Answer:** B) By running $M$ Monte Carlo rollouts from intermediate step $z_t$ to completion, and computing the proportion of rollouts that yield the correct ground-truth answer.

**Mathematical Formulation:**  
For candidate prefix $z_{\le t}$, Math-Shepherd samples $M$ independent completions to the end of the proof. The soft step-level quality score is:
$$\hat{y}_{z_t}^{\text{soft}} = \frac{1}{M} \sum_{j=1}^M \mathbb{I}\left(\text{ans}\left(z_{t \to T}^{(j)}\right) = y^*\right)$$
If step $z_t$ is sound, rollouts can reach the correct answer with high probability. If step $z_t$ introduces an unrecoverable mathematical error, the rollout success rate drops to near zero.
</details>

---

### Question 10: PRM Reward Hacking and the Minimum Reduction Rule
A generative model optimizing against a Process Reward Model begins outputting vacuous filler steps such as *"Let us think carefully about this equation and double-check every parameter."* Which algorithmic defense most effectively neutralizes this sycophantic reward hacking?

A) Switching from PRM back to an unverified Outcome Reward Model.  
B) Summing all step scores along the path without penalty so that longer proofs always win.  
C) Applying a step penalty for low-information filler steps and aggregating trajectory scores via the minimum reduction rule ($\mathcal{R}_{\text{path}} = \min_t r(z_t)$).  
D) Running sampling at temperature $T = 2.0$.  

<details>
<summary><b>View Explanation & Answer</b></summary>

**Correct Answer:** C) Applying a step penalty for low-information filler steps and aggregating trajectory scores via the minimum reduction rule ($\mathcal{R}_{\text{path}} = \min_t r(z_t)$).

**Technical Explanation:**  
Reward hacking exploits additive reward formulations where generating $10$ trivial, harmless steps scores $10 \times 0.95 = 9.5$. The minimum reduction rule enforces the *weakest link principle*:
$$\mathcal{R}_{\text{path}}(z_{1:T}) = \min_{t \in \{1, \dots, T\}} r(z_t)$$
Under $\min_t r(z_t)$, adding filler steps cannot increase the path score beyond the score of the hardest deduction. Combined with an information-entropy step penalty that docks score for zero-progress text, sycophantic filler generation is actively suppressed.
</details>
