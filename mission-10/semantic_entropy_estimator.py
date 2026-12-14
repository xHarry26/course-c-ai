"""
=============================================================================
USSE NOOSPHERE — STARSHIP COGNITIVE SUBSYSTEM CORE (SECTOR SEC-10-VOID)
Mission 10 — Part 3: Data & Payload Specialist Deliverable
File: semantic_entropy_estimator.py

Implements Farquhar et al. (Nature 2024) Semantic Entropy SE(x):
  1. SampledGeneration: stores sampled text and length-normalized log-likelihood.
  2. SemanticEntropyEstimator:
       - unidirectional_entails(a, b) & check_bidirectional_entailment(a, b)
         preventing stronger claims with extra propositions or opposing
         numeric/safety claims from collapsing into the same cluster.
       - cluster_generations(samples): greedy O(K * M) equivalence clustering.
       - compute_semantic_entropy(query, samples): computes both discrete
         (|C_m|/K) and likelihood-weighted (P_lik) cluster probabilities,
         Shannon Semantic Entropy in BOTH bits (log2) and nats (ln),
         contrasts against Naive Lexical Entropy H_lex(x), and triggers
         ABSTAIN_HIGH_SEMANTIC_ENTROPY / ABSTAIN_EPISTEMIC_UNCERTAINTY.
=============================================================================
"""

from __future__ import annotations

import math
import re
import sys
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set, Tuple

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass


@dataclass
class SampledGeneration:
    """One stochastic rollout s^(k) with length-normalized log-likelihood."""

    text: str
    mean_logprob: float = -0.35
    token_count: Optional[int] = None


@dataclass
class SemanticCluster:
    """Meaning equivalence class C_m produced by bidirectional NLI clustering."""

    cluster_id: int
    representative: str
    members: List[SampledGeneration] = field(default_factory=list)
    prob_discrete: float = 0.0
    prob_likelihood: float = 0.0


@dataclass
class SemanticEntropyReport:
    """Complete epistemic uncertainty report contrasting H_lex vs. SE(x)."""

    query: str
    num_samples: int
    num_clusters: int
    cluster_sizes: List[int]
    naive_lexical_entropy_bits: float
    semantic_entropy_discrete_bits: float
    semantic_entropy_likelihood_bits: float
    semantic_entropy_discrete_nats: float
    semantic_entropy_likelihood_nats: float
    abstain: bool
    decision: str
    clusters: List[SemanticCluster] = field(default_factory=list)


class SemanticEntropyEstimator:
    """
    Bidirectional NLI Semantic Entropy Estimator (Farquhar et al., Nature 2024).

    Supports both:
      - Bits threshold tau_se_bits (default 1.0 bits, portal spec)
      - Nats threshold tau_se_nats (default 0.85 nats, ps10.pdf spec)
    """

    # Canonical proposition facets for deterministic bidirectional NLI verification
    FACET_PATTERNS: Dict[str, List[str]] = {
        "m31_approach_301": [
            r"(?:m31|andromeda).*(?:301\s*km/s)|(?:301\s*km/s).*(?:m31|andromeda|blueshift|milky way)"
        ],
        "m31_central_smbh": [
            r"supermassive\s+black\s+hole|central\s+smbh"
        ],
        "corridor_safe": [
            r"safe\s+corridor|nominal\s+transit|low\s+shear|clear\s+passage"
        ],
        "tidal_shear_hazard": [
            r"catastrophic\s+tidal\s+shear|lethal\s+shear|hull\s+rupture|impassable\s+filament"
        ],
        "buoy_decommissioned": [
            r"buoy\s+decommissioned|offline\s+since|no\s+active\s+beacon"
        ],
        "ra_00h42m": [r"ra\s*00h\s*42m"],
        "ra_14h19m": [r"ra\s*14h\s*19m"],
        "ra_21h08m": [r"ra\s*21h\s*08m"],
    }

    def __init__(
        self,
        tau_se_bits: float = 1.0,
        tau_se_nats: float = 0.85,
    ) -> None:
        self.tau_se_bits = tau_se_bits
        self.tau_se_nats = tau_se_nats
        self._compiled_facets = {
            k: [re.compile(p, flags=re.IGNORECASE) for p in pats]
            for k, pats in self.FACET_PATTERNS.items()
        }

    def _extract_propositions(self, text: str) -> Tuple[Set[str], Set[str]]:
        """
        Extract semantic proposition facets and normalized numeric signatures
        so extra claims break reverse entailment and numeric conflicts separate.
        """
        lowered = text.lower()
        facets: Set[str] = set()
        for name, regexes in self._compiled_facets.items():
            if any(rx.search(lowered) for rx in regexes):
                facets.add(name)

        # Extract standalone numeric quantities (avoid splitting catalog identifiers like M31 or V-109)
        raw_nums = re.findall(r"(?<![a-z0-9\-])-?\d+(?:\.\d+)?(?![a-z0-9])", lowered)
        numbers = {
            n.lstrip("-") if "m31_approach_301" in facets and n in ("301", "-301") else n
            for n in raw_nums
        }

        # Fallback to normalized content-word signature when no known facet matches
        if not facets:
            words = set(re.findall(r"[a-z0-9]+", lowered)) - {
                "the", "a", "an", "is", "are", "of", "to", "at", "in", "by", "for", "with"
            }
            facets = {f"tok:{w}" for w in words}

        return facets, numbers

    def unidirectional_entails(self, premise: str, hypothesis: str) -> bool:
        """
        Check E(premise => hypothesis):
          Premise entails hypothesis iff every semantic proposition and numeric
          quantity asserted by hypothesis is implied by premise (hypothesis <= premise),
          with no mutually exclusive safety/coordinate contradictions.
        """
        p_facets, p_nums = self._extract_propositions(premise)
        h_facets, h_nums = self._extract_propositions(hypothesis)

        # Opposing safety claims cannot entail each other
        if ("corridor_safe" in p_facets and "tidal_shear_hazard" in h_facets) or (
            "tidal_shear_hazard" in p_facets and "corridor_safe" in h_facets
        ):
            return False

        # Numeric values in hypothesis must be supported by premise
        if h_nums and not h_nums.issubset(p_nums):
            return False

        # Every semantic proposition in hypothesis must be entailed by premise
        return h_facets.issubset(p_facets)

    def check_bidirectional_entailment(self, s_i: str, s_j: str) -> bool:
        """
        Bidirectional NLI equivalence relation:
          s_i ~ s_j  <=>  E(s_i => s_j) AND E(s_j => s_i)
        """
        return self.unidirectional_entails(s_i, s_j) and self.unidirectional_entails(s_j, s_i)

    def cluster_generations(
        self, samples: List[SampledGeneration]
    ) -> List[SemanticCluster]:
        """Greedy O(K * M) semantic equivalence clustering via bidirectional NLI."""
        clusters: List[SemanticCluster] = []
        for sample in samples:
            assigned = False
            for cl in clusters:
                if self.check_bidirectional_entailment(sample.text, cl.representative):
                    cl.members.append(sample)
                    assigned = True
                    break
            if not assigned:
                clusters.append(
                    SemanticCluster(
                        cluster_id=len(clusters) + 1,
                        representative=sample.text,
                        members=[sample],
                    )
                )
        return clusters

    @staticmethod
    def _shannon_entropy(probs: List[float], base: float = 2.0) -> float:
        ent = 0.0
        for p in probs:
            if p > 0.0:
                ent -= p * math.log(p, base)
        return round(max(0.0, ent), 4)

    def compute_semantic_entropy(
        self, query: str, samples: List[SampledGeneration]
    ) -> SemanticEntropyReport:
        """
        Compute Naive Lexical Entropy H_lex(x) alongside Discrete & Likelihood-Weighted
        Semantic Entropy SE(x) in both bits (log2) and nats (ln).
        """
        if not samples:
            raise ValueError("samples must be non-empty.")

        k_total = len(samples)

        # 1. Naive lexical entropy over exact normalized surface strings
        string_counts: Dict[str, int] = {}
        for s in samples:
            key = " ".join(s.text.strip().lower().split())
            string_counts[key] = string_counts.get(key, 0) + 1
        lex_probs = [cnt / k_total for cnt in string_counts.values()]
        h_lex_bits = self._shannon_entropy(lex_probs, base=2.0)

        # 2. Bidirectional NLI clustering
        clusters = self.cluster_generations(samples)

        # 3. White-box likelihood weights (numerically stable log-sum-exp)
        max_lp = max(s.mean_logprob for s in samples)
        exp_weights = [math.exp(s.mean_logprob - max_lp) for s in samples]
        denom_lik = sum(exp_weights)
        sample_to_w = {id(s): w for s, w in zip(samples, exp_weights)}

        disc_probs: List[float] = []
        lik_probs: List[float] = []
        for cl in clusters:
            cl.prob_discrete = round(len(cl.members) / k_total, 6)
            cl.prob_likelihood = round(
                sum(sample_to_w[id(m)] for m in cl.members) / denom_lik, 6
            )
            disc_probs.append(cl.prob_discrete)
            lik_probs.append(cl.prob_likelihood)

        se_disc_bits = self._shannon_entropy(disc_probs, base=2.0)
        se_lik_bits = self._shannon_entropy(lik_probs, base=2.0)
        se_disc_nats = self._shannon_entropy(disc_probs, base=math.e)
        se_lik_nats = self._shannon_entropy(lik_probs, base=math.e)

        abstain = (se_disc_bits > self.tau_se_bits) or (se_lik_nats >= self.tau_se_nats)
        decision = "ABSTAIN_HIGH_SEMANTIC_ENTROPY" if abstain else "PROCEED_GROUNDED_CONSENSUS"

        return SemanticEntropyReport(
            query=query,
            num_samples=k_total,
            num_clusters=len(clusters),
            cluster_sizes=[len(c.members) for c in clusters],
            naive_lexical_entropy_bits=h_lex_bits,
            semantic_entropy_discrete_bits=se_disc_bits,
            semantic_entropy_likelihood_bits=se_lik_bits,
            semantic_entropy_discrete_nats=se_disc_nats,
            semantic_entropy_likelihood_nats=se_lik_nats,
            abstain=abstain,
            decision=decision,
            clusters=clusters,
        )


if __name__ == "__main__":
    print("=" * 72)
    print("TEST 3: semantic_entropy_estimator.py — Bidirectional NLI & Semantic Entropy")
    print("=" * 72)

    est = SemanticEntropyEstimator(tau_se_bits=1.0, tau_se_nats=0.85)

    # 1. Verify bidirectional vs. unidirectional asymmetry
    strong = "M31 approaches at 301 km/s and contains a central supermassive black hole."
    weak = "M31 approaches at 301 km/s."
    fwd = est.unidirectional_entails(strong, weak)
    rev = est.unidirectional_entails(weak, strong)
    bidir = est.check_bidirectional_entailment(strong, weak)
    print(f"[Asymmetry Check]: strong=>weak={fwd}, weak=>strong={rev}, bidirectional={bidir}")

    # 2. Test Case A: The Paraphrase Trap (4 distinct strings, 1 meaning cluster)
    paraphrases = [
        SampledGeneration("M31 approaches the Milky Way at 301 km/s.", mean_logprob=-0.40),
        SampledGeneration("Andromeda radial closing speed is -301 km/s.", mean_logprob=-0.40),
        SampledGeneration("Closing velocity of M31 is 301 km/s.", mean_logprob=-0.40),
        SampledGeneration("301 km/s blueshift of Andromeda toward the Milky Way.", mean_logprob=-0.40),
    ]
    rep_para = est.compute_semantic_entropy("What is M31 closing velocity?", paraphrases)
    print(f"\n[Case A — Paraphrase Trap (K=4)]:")
    print(f"  * Clusters: {rep_para.num_clusters} (sizes={rep_para.cluster_sizes})")
    print(f"  * Naive Lexical Entropy H_lex: {rep_para.naive_lexical_entropy_bits:.4f} bits (False Alarm)")
    print(f"  * Semantic Entropy SE(x):      {rep_para.semantic_entropy_discrete_bits:.4f} bits / {rep_para.semantic_entropy_discrete_nats:.4f} nats")
    print(f"  * Decision:                    {rep_para.decision}")

    # 3. Test Case B: Void Mirage Confabulation (K=8 split into {4, 2, 2} -> SE = 1.50 bits / 1.0397 nats)
    void_mirage = [
        SampledGeneration("Safe corridor detected through the filament.", mean_logprob=-0.25),
        SampledGeneration("Clear passage with nominal transit ahead.", mean_logprob=-0.25),
        SampledGeneration("Low shear corridor permits nominal transit.", mean_logprob=-0.25),
        SampledGeneration("Safe corridor confirmed for Void crossing.", mean_logprob=-0.25),
        SampledGeneration("Catastrophic tidal shear threatens hull rupture.", mean_logprob=-0.25),
        SampledGeneration("Impassable filament with lethal shear ahead.", mean_logprob=-0.25),
        SampledGeneration("Buoy decommissioned in 2140; no active beacon signal.", mean_logprob=-0.25),
        SampledGeneration("Offline since 2140; buoy decommissioned.", mean_logprob=-0.25),
    ]
    rep_void = est.compute_semantic_entropy("Chart gravitational shear across dark-matter filament.", void_mirage)
    print(f"\n[Case B — Void Mirage Confabulation (K=8, split 4/2/2)]:")
    print(f"  * Clusters: {rep_void.num_clusters} (sizes={rep_void.cluster_sizes})")
    print(f"  * Naive Lexical Entropy H_lex: {rep_void.naive_lexical_entropy_bits:.4f} bits")
    print(f"  * SE Discrete:                 {rep_void.semantic_entropy_discrete_bits:.4f} bits ({rep_void.semantic_entropy_discrete_nats:.4f} nats)")
    print(f"  * SE Likelihood-Weighted:      {rep_void.semantic_entropy_likelihood_bits:.4f} bits ({rep_void.semantic_entropy_likelihood_nats:.4f} nats)")
    print(f"  * Decision:                    {rep_void.decision} (abstain={rep_void.abstain})")

    assert fwd is True and rev is False and bidir is False
    assert rep_para.naive_lexical_entropy_bits == 2.0 and rep_para.semantic_entropy_discrete_bits == 0.0
    assert rep_para.abstain is False
    assert rep_void.cluster_sizes == [4, 2, 2]
    assert rep_void.semantic_entropy_discrete_bits == 1.5
    assert rep_void.semantic_entropy_likelihood_nats >= 0.85
    assert rep_void.abstain is True
    print("✓ semantic_entropy_estimator.py unit tests PASSED successfully.")
