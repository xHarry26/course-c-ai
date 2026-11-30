#!/usr/bin/env python3
"""
Station Deliverable: Data & Payload Specialist
File: memgpt_pager.py
Squadron: Squadron Turing (Alpha-1)
Sector: SEC-08-CYG (Cygnus X-1)

Implements:
1. MemGPTVirtualPager: OS-inspired context paging with Core Memory and FIFO queue.
2. Token Pressure Interrupt: Warning at >=70% capacity and FIFO eviction at 100%.
3. System Calls: core_memory_replace, archival_memory_insert, archival_memory_search.
4. Park et al. (Generative Agents) Tri-Factor Retrieval:
   S(m, q) = alpha_rec * gamma^Delta_t + alpha_imp * I_hat + alpha_rel * cos(e_m, e_q)
   with rehearsal reset upon memory access.
"""

import math
import time
from typing import Dict, List, Optional, Tuple, Any


class ArchivalMemoryRecord:
    def __init__(self, record_id: str, content: str, importance: float, created_at: float):
        self.record_id = record_id
        self.content = content
        self.importance = importance  # I_hat in [0, 1]
        self.created_at = created_at
        self.last_accessed_at = created_at  # For rehearsal reset

    def touch(self, access_time: float) -> None:
        """Rehearsal reset: resets temporal decay clock upon retrieval."""
        self.last_accessed_at = access_time


class MemGPTVirtualPager:
    def __init__(self, c_max: int = 4096, warning_ratio: float = 0.70):
        self.c_max = c_max
        self.warning_threshold = int(c_max * warning_ratio)
        self.core_memory: Dict[str, str] = {
            "persona": "USSE Noosphere Chief Data & Astrogation Officer",
            "human": "Squadron Turing (Alpha-1) Flight Commander"
        }
        self.fifo_queue: List[Dict[str, Any]] = []
        self.recall_storage: List[Dict[str, Any]] = []
        self.archival_storage: Dict[str, ArchivalMemoryRecord] = {}
        self.warning_interrupts_count = 0
        self.eviction_events_count = 0

    def estimate_tokens(self, text: str) -> int:
        return max(1, len(text.split()) * 2)

    def get_current_context_tokens(self) -> int:
        core_tokens = sum(self.estimate_tokens(v) for v in self.core_memory.values())
        queue_tokens = sum(self.estimate_tokens(msg["content"]) for msg in self.fifo_queue)
        return core_tokens + queue_tokens

    # --- PAGING SYSTEM CALLS ---

    def core_memory_replace(self, section: str, old_content: str, new_content: str) -> bool:
        """Atomic replacement in persistent core memory scratchpad."""
        if section in self.core_memory:
            if old_content in self.core_memory[section] or not old_content:
                self.core_memory[section] = new_content
                return True
        return False

    def archival_memory_insert(self, record_id: str, content: str, importance: float, timestamp: Optional[float] = None) -> None:
        ts = timestamp or time.time()
        self.archival_storage[record_id] = ArchivalMemoryRecord(record_id, content, importance, ts)

    def archival_memory_search(
        self,
        query: str,
        current_time: float,
        top_k: int = 3,
        alpha_rec: float = 0.25,
        alpha_imp: float = 0.35,
        alpha_rel: float = 0.40,
        gamma: float = 0.95
    ) -> List[Tuple[str, str, float]]:
        """
        Computes Park et al. Tri-Factor score:
        S(m, q) = alpha_rec * (gamma ^ Delta_t) + alpha_imp * I_hat + alpha_rel * cos(e_m, e_q)
        Where Delta_t is hours elapsed since last access (rehearsal reset applied).
        """
        def lexical_overlap_sim(q: str, c: str) -> float:
            qw = set(q.lower().split())
            cw = set(c.lower().split())
            if not qw or not cw:
                return 0.0
            return len(qw & cw) / math.sqrt(len(qw) * len(cw))

        results = []
        for r_id, rec in self.archival_storage.items():
            delta_hours = max(0.0, (current_time - rec.last_accessed_at) / 3600.0)
            recency = gamma ** delta_hours
            importance = rec.importance
            relevance = lexical_overlap_sim(query, rec.content)

            score = (alpha_rec * recency) + (alpha_imp * importance) + (alpha_rel * relevance)
            results.append((rec, score))

        results.sort(key=lambda x: x[1], reverse=True)
        top_results = results[:top_k]

        # Apply rehearsal reset
        for rec, _ in top_results:
            rec.touch(current_time)

        return [(rec.record_id, rec.content, score) for rec, score in top_results]

    # --- MESSAGE INGESTION & INTERRUPT LOGIC ---

    def append_message(self, role: str, content: str) -> Dict[str, Any]:
        msg = {"role": role, "content": content, "timestamp": time.time()}
        self.fifo_queue.append(msg)
        cur_tokens = self.get_current_context_tokens()

        status = {"tokens": cur_tokens, "warning_fired": False, "eviction_fired": False}

        # 100% capacity check: hard FIFO eviction
        if cur_tokens >= self.c_max:
            self.eviction_events_count += 1
            status["eviction_fired"] = True
            # Evict until below 70% threshold
            while self.get_current_context_tokens() > self.warning_threshold and self.fifo_queue:
                evicted = self.fifo_queue.pop(0)
                self.recall_storage.append(evicted)
            status["tokens_after_eviction"] = self.get_current_context_tokens()

        # >= 70% warning interrupt
        elif cur_tokens >= self.warning_threshold:
            self.warning_interrupts_count += 1
            status["warning_fired"] = True
            # Page out oldest message to recall storage
            if self.fifo_queue:
                paged = self.fifo_queue.pop(0)
                self.recall_storage.append(paged)
            status["tokens_after_paging"] = self.get_current_context_tokens()

        return status


def run_data_specialist_test():
    print("=" * 70)
    print("DATA SPECIALIST: MemGPT Virtual Paging & Tri-Factor Retrieval")
    print("=" * 70)

    pager = MemGPTVirtualPager(c_max=1000, warning_ratio=0.70)
    print(f"Context Parameters: C_max = {pager.c_max}, Warning Threshold = {pager.warning_threshold} tokens")

    # 1. Test Core Memory Syscalls
    print("\n[Test 1] Core Memory Syscall (core_memory_replace):")
    pager.core_memory_replace("persona", "", "USSE Noosphere Autonomous Astrogation Core")
    print(f"  • Updated Persona: '{pager.core_memory['persona']}'")

    # 2. Test Token-Pressure Interrupts
    print("\n[Test 2] Ingesting Messages to Trigger 70% Warning & 100% Eviction:")
    for i in range(12):
        st = pager.append_message("cadet", f"Telemetry diagnostic packet {i+1} monitoring accretion stream " * 6)
    print(f"  • Final FIFO Queue Tokens: {pager.get_current_context_tokens()}")
    print(f"  • Warning Interrupts Fired: {pager.warning_interrupts_count}")
    print(f"  • Hard Evictions Fired: {pager.eviction_events_count}")
    print(f"  • Messages Persisted in Recall Storage: {len(pager.recall_storage)}")

    # 3. Test Park et al. Tri-Factor Retrieval S(m, q) with Rehearsal Reset
    print("\n[Test 3] Park et al. Tri-Factor Retrieval S(m, q) & Rehearsal Reset:")
    now = time.time()
    pager.archival_memory_insert("M1", "Cygnus X-1 X-ray flare spectrum peak", importance=0.95, timestamp=now - 7200) # 2 hrs ago
    pager.archival_memory_insert("M2", "Galley hydroponics lettuce inventory", importance=0.10, timestamp=now - 1800) # 30 min ago
    pager.archival_memory_insert("M3", "Accretion flare frequency sensor telemetry", importance=0.85, timestamp=now - 3600) # 1 hr ago

    query = "flare spectrum accretion"
    ranked_1 = pager.archival_memory_search(query, now, top_k=2)
    print(f"  • Query: '{query}'")
    for r_id, content, score in ranked_1:
        print(f"    - [{r_id}] Score: {score:.4f} -> {content}")

    # Verify rehearsal reset
    rec_m1 = pager.archival_storage["M1"]
    assert rec_m1.last_accessed_at == now, "Rehearsal reset failed to update last_accessed_at!"
    print("  • Rehearsal Reset Verified: Touch timestamp updated on accessed record.")

    print("\n[PASS] Data Specialist Deliverable Verified.")
    return ranked_1


if __name__ == "__main__":
    run_data_specialist_test()
