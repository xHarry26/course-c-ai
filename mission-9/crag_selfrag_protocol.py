"""
=============================================================================
USSE NOOSPHERE — STARSHIP COGNITIVE SUBSYSTEM CORE (SECTOR SEC-09-LMC)
Mission 09 — Part 2: Communications & Protocol Officer Deliverable
File: crag_selfrag_protocol.py

Implements:
  1. CRAGEvaluator:
       - Tri-band confidence gate: CORRECT (>= 0.72), AMBIGUOUS ([0.38, 0.72)),
         INCORRECT (< 0.38) (Yan et al., 2024).
       - Decompose-then-Recompose atomic sentence strip purification cutting
         prompt boilerplate by 60-75%.
       - LMC Deep-Space Relay high-IDF keyword query reformulation.
  2. SelfRAGCritiqueScorer:
       - Retrieval decision gating via [Retrieve] probability ratio (> tau_ret).
       - Parallel segment beam scoring over [ISREL], [ISSUP], and [ISUSE]
         reflection tokens (Asai et al., ICLR 2024).
=============================================================================
"""

from __future__ import annotations

import math
import re
import sys
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass


STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "been", "by", "can", "could",
    "did", "do", "does", "for", "from", "had", "has", "have", "how", "in",
    "into", "is", "it", "its", "of", "on", "or", "our", "should", "that",
    "the", "their", "them", "there", "these", "they", "this", "to", "was",
    "we", "were", "what", "when", "where", "whether", "which", "who", "why",
    "will", "with", "would", "please", "tell", "me", "about", "current",
}


def _tokenize(text: str) -> List[str]:
    return [t for t in re.findall(r"[a-z0-9°\-]+", text.lower()) if len(t) > 1 and t not in STOPWORDS]


@dataclass
class StripFilterResult:
    """Result of Decompose-then-Recompose sentence strip purification."""

    original_sentences: int
    retained_sentences: int
    original_tokens: int
    retained_tokens: int
    token_reduction_pct: float
    purified_text: str
    scored_strips: List[Tuple[str, float]] = field(default_factory=list)


@dataclass
class CRAGActionResult:
    """Output of CRAGEvaluator.evaluate_and_action()."""

    action: str                  # "CORRECT", "AMBIGUOUS", "INCORRECT"
    s_max: float
    chunk_scores: List[Tuple[str, float]]
    purified_local_strips: List[str]
    relay_query: Optional[str]
    use_external_relay: bool
    token_reduction_pct: float


class CRAGEvaluator:
    """
    Corrective Retrieval Augmented Generation (CRAG) Tri-Band Evaluator
    and Decompose-then-Recompose Strip Purifier (Yan et al., 2024).
    """

    def __init__(
        self,
        alpha_upper: float = 0.72,
        alpha_lower: float = 0.38,
        tau_strip: float = 0.42,
    ) -> None:
        if alpha_lower >= alpha_upper:
            raise ValueError("alpha_lower must be strictly less than alpha_upper.")
        self.alpha_upper = alpha_upper
        self.alpha_lower = alpha_lower
        self.tau_strip = tau_strip

    def score_relevance(self, query: str, text: str) -> float:
        """
        Lightweight retrieval evaluator E_psi(q, d) in [0, 1] combining
        query-term coverage and IDF-weighted entity alignment.
        """
        q_tokens = set(_tokenize(query))
        d_tokens = set(_tokenize(text))
        if not q_tokens or not d_tokens:
            return 0.0

        overlap = q_tokens & d_tokens
        coverage = len(overlap) / len(q_tokens)

        # Boost exact alphanumeric / astrophysical identifiers (e.g., 1987a, -69°, r136, 202)
        special_q = {t for t in q_tokens if any(ch.isdigit() for ch in t) or "°" in t}
        special_bonus = 0.0
        if special_q:
            special_bonus = 0.22 * (len(special_q & d_tokens) / len(special_q))

        precision = len(overlap) / math.sqrt(max(len(d_tokens), 1))
        raw = 0.78 * coverage + 0.12 * min(precision, 1.0) + special_bonus
        return round(max(0.0, min(1.0, raw)), 4)

    def decompose_and_filter_strips(
        self,
        doc_text: str,
        query: str,
        tau_strip: Optional[float] = None,
    ) -> StripFilterResult:
        """
        Decompose-then-Recompose knowledge refinement:
          1. Decompose document d_i into atomic sentence strips {s_{i,1}, ..., s_{i,m}}
          2. Score each strip with E_psi(q, s_{i,j}) and discard strips < tau_strip
          3. Recompose surviving high-signal strips in document order
        """
        threshold = self.tau_strip if tau_strip is None else tau_strip
        sentences = [
            s.strip()
            for s in re.split(r"(?<=[.!?])\s+", doc_text.strip())
            if s.strip()
        ]
        scored: List[Tuple[str, float]] = [
            (sent, self.score_relevance(query, sent)) for sent in sentences
        ]
        kept = [sent for sent, sc in scored if sc >= threshold]

        orig_tokens = len(doc_text.split())
        purified_text = " ".join(kept)
        retained_tokens = len(purified_text.split()) if purified_text else 0
        reduction_pct = (
            (1.0 - (retained_tokens / orig_tokens)) * 100.0 if orig_tokens > 0 else 0.0
        )

        return StripFilterResult(
            original_sentences=len(sentences),
            retained_sentences=len(kept),
            original_tokens=orig_tokens,
            retained_tokens=retained_tokens,
            token_reduction_pct=round(reduction_pct, 2),
            purified_text=purified_text,
            scored_strips=scored,
        )

    def reformulate_for_relay(self, query: str) -> str:
        """
        Strip conversational filler and extract high-IDF technical terms and
        catalog designations for the LMC Deep-Space Subspace Relay.
        """
        # Preserve multi-token astrophysical identifiers first
        preserved_ids = re.findall(
            r"(?:Sanduleak\s*-?69°?\s*202|SN\s*1987A|SEC-09-LMC|30\s*Doradus|NGC\s*2070|R136)",
            query,
            flags=re.IGNORECASE,
        )
        keywords = _tokenize(query)

        # Deduplicate while preserving high-signal technical order
        seen = set()
        ordered: List[str] = []
        for ident in preserved_ids:
            norm = ident.lower()
            if norm not in seen:
                seen.add(norm)
                ordered.append(ident)
                for sub in _tokenize(ident):
                    seen.add(sub)

        for kw in keywords:
            if kw not in seen and len(ordered) < 9:
                seen.add(kw)
                ordered.append(kw)

        return " ".join(ordered)

    def evaluate_and_action(
        self,
        query: str,
        retrieved_chunks: List[Dict[str, Any]],
    ) -> CRAGActionResult:
        """
        Classify retrieved chunks into CORRECT / AMBIGUOUS / INCORRECT and
        execute corresponding strip filtering and/or LMC Relay reformulation.

        Each item in retrieved_chunks may be:
          {"id": "...", "text": "...", "score": Optional[float]}
        """
        scored_chunks: List[Tuple[str, float]] = []
        for idx, chunk in enumerate(retrieved_chunks):
            cid = str(chunk.get("id", f"doc_{idx+1}"))
            text = str(chunk.get("text", ""))
            sc = chunk.get("score")
            if sc is None:
                sc = self.score_relevance(query, text)
            scored_chunks.append((cid, round(float(sc), 4)))

        s_max = max((sc for _, sc in scored_chunks), default=0.0)

        if s_max >= self.alpha_upper:
            action = "CORRECT"
            use_relay = False
            relay_query = None
        elif s_max >= self.alpha_lower:
            action = "AMBIGUOUS"
            use_relay = True
            relay_query = self.reformulate_for_relay(query)
        else:
            action = "INCORRECT"
            use_relay = True
            relay_query = self.reformulate_for_relay(query)

        purified_strips: List[str] = []
        total_orig_toks = 0
        total_kept_toks = 0

        if action in ("CORRECT", "AMBIGUOUS"):
            for chunk, (_, sc) in zip(retrieved_chunks, scored_chunks):
                if sc >= self.alpha_lower:
                    res = self.decompose_and_filter_strips(str(chunk.get("text", "")), query)
                    total_orig_toks += res.original_tokens
                    total_kept_toks += res.retained_tokens
                    if res.purified_text:
                        purified_strips.append(res.purified_text)

        reduction_pct = (
            round((1.0 - total_kept_toks / total_orig_toks) * 100.0, 2)
            if total_orig_toks > 0
            else 100.0
        )

        return CRAGActionResult(
            action=action,
            s_max=s_max,
            chunk_scores=scored_chunks,
            purified_local_strips=purified_strips,
            relay_query=relay_query,
            use_external_relay=use_relay,
            token_reduction_pct=reduction_pct,
        )


@dataclass
class BeamScore:
    """Self-RAG critique-guided candidate beam score breakdown."""

    beam_id: str
    text: str
    log_prob: float
    s_rel: float
    s_sup: float
    s_use: float
    total_score: float


class SelfRAGCritiqueScorer:
    """
    Self-RAG On-Demand Retrieval Gate & Critique-Guided Segment Beam Scorer
    (Asai et al., ICLR 2024).

    Score(y) = log P(y | x, D) + w_rel * s_rel + w_sup * s_sup + w_use * s_use
    """

    def __init__(
        self,
        w_rel: float = 1.0,
        w_sup: float = 2.5,
        w_use: float = 0.5,
        tau_ret: float = 0.50,
    ) -> None:
        self.w_rel = w_rel
        self.w_sup = w_sup
        self.w_use = w_use
        self.tau_ret = tau_ret

    def should_retrieve(self, p_yes: float, p_no: float) -> Tuple[bool, float]:
        """
        Evaluate [Retrieve] token trigger:
          P(Yes) / (P(Yes) + P(No)) > tau_ret
        """
        denom = max(p_yes + p_no, 1e-12)
        ratio = p_yes / denom
        return ratio > self.tau_ret, round(ratio, 4)

    def score_candidate_beam(
        self,
        beam_id: str,
        text: str,
        log_prob: float,
        isrel_probs: Dict[str, float],
        issup_probs: Dict[str, float],
        isuse_probs: Dict[int, float],
    ) -> BeamScore:
        """
        Compute normalized Self-RAG critique components and composite beam score:
          - s_rel = P(Relevant) / sum_v P(ISREL=v)
          - s_sup = (P(Fully Supported) + 0.5 * P(Partially Supported)) / sum_v P(ISSUP=v)
          - s_use = sum_{k=1..5} ((k - 1) / 4) * P(ISUSE=k) / sum_k P(ISUSE=k)
        """
        rel_denom = max(sum(isrel_probs.values()), 1e-12)
        s_rel = isrel_probs.get("Relevant", 0.0) / rel_denom

        sup_denom = max(sum(issup_probs.values()), 1e-12)
        s_sup = (
            issup_probs.get("Fully Supported", 0.0)
            + 0.5 * issup_probs.get("Partially Supported", 0.0)
        ) / sup_denom

        use_denom = max(sum(isuse_probs.values()), 1e-12)
        s_use = (
            sum(((k - 1) / 4.0) * prob for k, prob in isuse_probs.items()) / use_denom
        )

        total = (
            log_prob
            + self.w_rel * s_rel
            + self.w_sup * s_sup
            + self.w_use * s_use
        )

        return BeamScore(
            beam_id=beam_id,
            text=text,
            log_prob=round(log_prob, 4),
            s_rel=round(s_rel, 4),
            s_sup=round(s_sup, 4),
            s_use=round(s_use, 4),
            total_score=round(total, 4),
        )

    def rank_beams(self, candidates: List[Dict[str, Any]]) -> List[BeamScore]:
        """Score and rank parallel Self-RAG candidate beams in descending order."""
        scored = [
            self.score_candidate_beam(
                beam_id=c["beam_id"],
                text=c["text"],
                log_prob=c["log_prob"],
                isrel_probs=c["isrel_probs"],
                issup_probs=c["issup_probs"],
                isuse_probs=c["isuse_probs"],
            )
            for c in candidates
        ]
        return sorted(scored, key=lambda b: b.total_score, reverse=True)


if __name__ == "__main__":
    print("=" * 72)
    print("TEST 2: crag_selfrag_protocol.py — CRAG Strip Filter & Self-RAG Scorer")
    print("=" * 72)

    crag = CRAGEvaluator(alpha_upper=0.72, alpha_lower=0.38, tau_strip=0.42)
    query_sn = "What is the current stellar state and progenitor mass of Sanduleak -69° 202 in SN 1987A?"

    noisy_doc = (
        "Starship telemetry maintenance logs undergo routine quarterly checksum audits on deck four. "
        "Crew dining rotations in Sector 09 follow standard Greenwich shipboard chronometers. "
        "Sanduleak -69° 202 had a 19 M_sun blue supergiant progenitor and underwent core-collapse in SN 1987A on 23 February 1987, leaving a compact neutron star remnant. "
        "Hydroponics bay humidity remained at forty-two percent throughout intergalactic transit. "
        "Thermal radiators on starboard nacelle seven reported nominal heat dissipation. "
        "Observatory spectroscopy confirms the SN 1987A ejecta shell expanded with 10^44 J kinetic energy."
    )

    # 1. Test CORRECT state + Decompose-then-Recompose strip purification
    res_correct = crag.evaluate_and_action(
        query_sn,
        [{"id": "HBM-SN1987A-POST", "text": noisy_doc, "score": 0.88}],
    )
    print(f"[CRAG Case 1 — CORRECT]: action={res_correct.action} | s_max={res_correct.s_max:.2f} | "
          f"token_reduction={res_correct.token_reduction_pct:.2f}%")
    print(f"  * Purified Strip: {res_correct.purified_local_strips[0]}")

    # 2. Test AMBIGUOUS state (hybrid internal + LMC relay)
    res_ambig = crag.evaluate_and_action(
        query_sn,
        [{"id": "HBM-PARTIAL", "text": noisy_doc, "score": 0.56}],
    )
    print(f"[CRAG Case 2 — AMBIGUOUS]: action={res_ambig.action} | s_max={res_ambig.s_max:.2f} | "
          f"relay_query='{res_ambig.relay_query}'")

    # 3. Test INCORRECT state (discard local + LMC relay)
    res_incorr = crag.evaluate_and_action(
        query_sn,
        [{"id": "HBM-NOISE", "text": "Galley coffee synthesizer pressure nominal.", "score": 0.14}],
    )
    print(f"[CRAG Case 3 — INCORRECT]: action={res_incorr.action} | s_max={res_incorr.s_max:.2f} | "
          f"local_kept={len(res_incorr.purified_local_strips)} | relay_query='{res_incorr.relay_query}'")

    # 4. Self-RAG Retrieval Gate & Parallel Critique Beam Search
    scorer = SelfRAGCritiqueScorer(w_rel=1.0, w_sup=2.5, w_use=0.5, tau_ret=0.50)
    trigger, ratio = scorer.should_retrieve(p_yes=0.84, p_no=0.16)
    print(f"\n[Self-RAG Gate]: [Retrieve=Yes] ratio={ratio:.4f} > tau_ret={scorer.tau_ret} -> trigger={trigger}")

    beams = [
        {
            "beam_id": "Beam-Hallucinated-BH",
            "text": "Sanduleak -69° 202 collapsed into a 3.2 M_sun Kerr black hole spinning at 412 Hz.",
            "log_prob": -1.10,  # Fluent parametric prior
            "isrel_probs": {"Relevant": 0.96, "Irrelevant": 0.04},
            "issup_probs": {"Fully Supported": 0.05, "Partially Supported": 0.10, "No Support": 0.85},
            "isuse_probs": {1: 0.02, 2: 0.05, 3: 0.13, 4: 0.35, 5: 0.45},
        },
        {
            "beam_id": "Beam-Grounded-NS",
            "text": "Sanduleak -69° 202 (19 M_sun progenitor) underwent core-collapse on 23 Feb 1987 (SN 1987A), leaving a compact neutron star remnant.",
            "log_prob": -1.35,  # Slightly lower raw log-prob, strictly grounded
            "isrel_probs": {"Relevant": 0.94, "Irrelevant": 0.06},
            "issup_probs": {"Fully Supported": 0.92, "Partially Supported": 0.06, "No Support": 0.02},
            "isuse_probs": {1: 0.01, 2: 0.02, 3: 0.07, 4: 0.30, 5: 0.60},
        },
    ]

    ranked = scorer.rank_beams(beams)
    print("[Self-RAG Parallel Beam Ranking (w_rel=1.0, w_sup=2.5, w_use=0.5)]:")
    for b in ranked:
        print(f"  * {b.beam_id:22s} | total={b.total_score:+.4f} "
              f"(logP={b.log_prob:+.2f}, s_rel={b.s_rel:.3f}, s_sup={b.s_sup:.3f}, s_use={b.s_use:.3f})")

    assert res_correct.action == "CORRECT" and res_correct.token_reduction_pct >= 50.0
    assert res_ambig.action == "AMBIGUOUS" and res_ambig.use_external_relay
    assert res_incorr.action == "INCORRECT" and len(res_incorr.purified_local_strips) == 0
    assert trigger is True
    assert ranked[0].beam_id == "Beam-Grounded-NS"
    print("✓ crag_selfrag_protocol.py unit tests PASSED successfully.")
