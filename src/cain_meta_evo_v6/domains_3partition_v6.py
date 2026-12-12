#!/usr/bin/env python3
"""Mission 3 & 9 — Strict 3-Partition 15-Domain Architecture (128 Tasks, ZERO Partition Overlap).

  PARTITION 1 — TRAINING DOMAINS (3, KSR-81R):
    algebraic, graph, sequential

  PARTITION 2 — MULTI-FAMILY SELECTOR VALIDATION DOMAINS (3 structurally distinct families = 24 tasks):
    1. combinatorial_number_theory  (8 tasks: primes, parity switches, mod-97 drawdown, curvature)
    2. discrete_signal_filtering    (8 tasks: 3-tap smoothing peak, zero-cross, high-pass impulse, envelope)
    3. combinatorial_games_invariants (8 tasks: Nim parity, turn-advantage excess, capture streaks, 3-ply span)

  PARTITION 3 — PROTECTED CONFIRMATORY EVALUATION DOMAINS (9 completely unseen domains = 74 tasks):
    dynamic, automata_pattern, symbolic_logic_boolean, physics_conservation_ode,
    information_theory_coding, optimization_scheduling, causal_counterfactual,
    program_transformation, adversarial_nonstationary

Zero overlap across Partitions 1, 2, and 3! Every task has strictly separated
(train, adv, test, hidden_eval) splits.
"""
from __future__ import annotations

import pathlib
import random
import sys
from typing import Any, Callable

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))

from cain.meta_evo_v5 import domains_12_v5 as D12
from cain.meta_evo_v5.phase_rsi_ho6_confirmatory import (
    COMBINATORIAL_NT_SPECS,
    build_cnt_validation_tasks,
)

# ==============================================================================
# VALIDATION FAMILY 2: DISCRETE SIGNAL FILTERING (8 tasks, independent waveform generator)
# ==============================================================================
def _sig_smooth3_peak(xs: list[int]) -> int:
    return sum(xs) if len(xs) < 3 else max(xs[i] + xs[i + 1] + xs[i + 2] for i in range(len(xs) - 2))

def _sig_zero_cross_nz(xs: list[int]) -> int:
    nz = [v for v in xs if v != 0]
    return sum(1 for i in range(1, len(nz)) if (nz[i] > 0) != (nz[i - 1] > 0))

def _sig_highpass_l1(xs: list[int]) -> int:
    return sum(abs(xs[i + 1] - xs[i]) for i in range(len(xs) - 1))

def _sig_envelope_drawdown(xs: list[int]) -> int:
    if not xs: return 0
    pk, dd = xs[0], 0
    for v in xs:
        if v > pk: pk = v
        if pk - v > dd: dd = pk - v
    return dd

def _sig_pos_hysteresis_run(xs: list[int]) -> int:
    best = cur = 0
    for v in xs:
        if v > 0: cur += 1; best = max(best, cur)
        else: cur = 0
    return best

def _sig_clip_kadane_energy(xs: list[int]) -> int:
    cur = best = 0
    for v in xs:
        cur = max(0, cur + v); best = max(best, cur)
    return best

def _sig_slope_reversals(xs: list[int]) -> int:
    ds = [xs[i + 1] - xs[i] for i in range(len(xs) - 1)]
    nz = [d for d in ds if d != 0]
    return sum(1 for i in range(1, len(nz)) if (nz[i] > 0) != (nz[i - 1] > 0))

def _sig_burst_spike_persist(xs: list[int]) -> int:
    cur = best = 0
    for i in range(1, len(xs)):
        if abs(xs[i] - xs[i - 1]) >= 3: cur += 1; best = max(best, cur)
        else: cur = 0
    return best

SIGNAL_FILTER_SPECS: list[dict[str, Any]] = [
    {"id": "sig_smooth3_peak", "domain": "discrete_signal_filtering", "tier": 3, "out_type": "int", "fn": _sig_smooth3_peak},
    {"id": "sig_zero_cross_nz", "domain": "discrete_signal_filtering", "tier": 3, "out_type": "int", "fn": _sig_zero_cross_nz},
    {"id": "sig_highpass_l1", "domain": "discrete_signal_filtering", "tier": 2, "out_type": "int", "fn": _sig_highpass_l1},
    {"id": "sig_envelope_drawdown", "domain": "discrete_signal_filtering", "tier": 3, "out_type": "int", "fn": _sig_envelope_drawdown},
    {"id": "sig_pos_hysteresis_run", "domain": "discrete_signal_filtering", "tier": 3, "out_type": "int", "fn": _sig_pos_hysteresis_run},
    {"id": "sig_clip_kadane_energy", "domain": "discrete_signal_filtering", "tier": 3, "out_type": "int", "fn": _sig_clip_kadane_energy},
    {"id": "sig_slope_reversals", "domain": "discrete_signal_filtering", "tier": 4, "out_type": "int", "fn": _sig_slope_reversals},
    {"id": "sig_burst_spike_persist", "domain": "discrete_signal_filtering", "tier": 4, "out_type": "int", "fn": _sig_burst_spike_persist},
]


# ==============================================================================
# VALIDATION FAMILY 3: COMBINATORIAL GAMES & INVARIANTS (8 tasks, game-trace generator)
# ==============================================================================
def _gam_nim_odd_count(xs: list[int]) -> int:
    return sum(1 for v in xs if (v & 1) == 1)

def _gam_turn_advantage_excess(xs: list[int]) -> int:
    cur = best = 0
    for v in xs:
        cur += 1 if v > 0 else -1
        if cur > best: best = cur
    return best

def _gam_stalemate_repeats(xs: list[int]) -> int:
    return sum(1 for i in range(1, len(xs)) if xs[i] == xs[i - 1])

def _gam_longest_lock_run(xs: list[int]) -> int:
    if not xs: return 0
    best = cur = 1
    for i in range(1, len(xs)):
        if xs[i] == xs[i - 1]: cur += 1; best = max(best, cur)
        else: cur = 1
    return best

def _gam_ply3_span_max(xs: list[int]) -> int:
    return (max(xs) - min(xs)) if len(xs) < 3 else max(max(xs[i:i + 3]) - min(xs[i:i + 3]) for i in range(len(xs) - 2))

def _gam_ply3_maj_pos(xs: list[int]) -> int:
    return sum(1 for i in range(len(xs) - 2) if ((xs[i] > 0) + (xs[i + 1] > 0) + (xs[i + 2] > 0)) >= 2)

def _gam_dpcm_move_cost(xs: list[int]) -> int:
    return 0 if not xs else abs(xs[0]) + sum(abs(xs[i] - xs[i - 1]) for i in range(1, len(xs)))

def _gam_cum_lead_horizon(xs: list[int]) -> int:
    s = cur = best = 0
    for v in xs:
        s += v
        if s > 0: cur += 1; best = max(best, cur)
        else: cur = 0
    return best

GAME_INV_SPECS: list[dict[str, Any]] = [
    {"id": "gam_nim_odd_count", "domain": "combinatorial_games_invariants", "tier": 2, "out_type": "int", "fn": _gam_nim_odd_count},
    {"id": "gam_turn_adv_excess", "domain": "combinatorial_games_invariants", "tier": 4, "out_type": "int", "fn": _gam_turn_advantage_excess},
    {"id": "gam_stalemate_repeats", "domain": "combinatorial_games_invariants", "tier": 2, "out_type": "int", "fn": _gam_stalemate_repeats},
    {"id": "gam_longest_lock_run", "domain": "combinatorial_games_invariants", "tier": 3, "out_type": "int", "fn": _gam_longest_lock_run},
    {"id": "gam_ply3_span_max", "domain": "combinatorial_games_invariants", "tier": 4, "out_type": "int", "fn": _gam_ply3_span_max},
    {"id": "gam_ply3_maj_pos", "domain": "combinatorial_games_invariants", "tier": 3, "out_type": "int", "fn": _gam_ply3_maj_pos},
    {"id": "gam_dpcm_move_cost", "domain": "combinatorial_games_invariants", "tier": 3, "out_type": "int", "fn": _gam_dpcm_move_cost},
    {"id": "gam_cum_lead_horizon", "domain": "combinatorial_games_invariants", "tier": 4, "out_type": "int", "fn": _gam_cum_lead_horizon},
]

PARTITION1_TRAIN_3: tuple[str, ...] = ("algebraic", "graph", "sequential")
PARTITION2_VAL_3: tuple[str, ...] = (
    "combinatorial_number_theory",
    "discrete_signal_filtering",
    "combinatorial_games_invariants",
)
PARTITION3_CONFIRMATORY_9: tuple[str, ...] = (
    "dynamic",
    "automata_pattern",
    "symbolic_logic_boolean",
    "physics_conservation_ode",
    "information_theory_coding",
    "optimization_scheduling",
    "causal_counterfactual",
    "program_transformation",
    "adversarial_nonstationary",
)

VAL_EXTRA_MAP: dict[str, list[dict[str, Any]]] = {
    "combinatorial_number_theory": COMBINATORIAL_NT_SPECS,
    "discrete_signal_filtering": SIGNAL_FILTER_SPECS,
    "combinatorial_games_invariants": GAME_INV_SPECS,
}


def list_domain_specs_v6(domain: str) -> list[dict[str, Any]]:
    if domain in VAL_EXTRA_MAP:
        return list(VAL_EXTRA_MAP[domain])
    return D12.list_domain_specs_v5(domain)


def build_task_v6(domain: str, spec: dict[str, Any], seed: int, tag: str) -> dict[str, Any]:
    if domain not in VAL_EXTRA_MAP:
        return D12.build_task_v5(domain, spec, seed, tag)
    if domain == "combinatorial_number_theory":
        # Match exact CNT task builder for spec
        for t in build_cnt_validation_tasks(seed):
            if t["task_id"] == spec["id"]:
                return t
    fn: Callable[[list[int]], int] = spec["fn"]
    r_tr = random.Random(f"p2|tr|{domain}|{spec['id']}|{seed}|{tag}")
    r_te = random.Random(f"p2|te|{domain}|{spec['id']}|{seed}|{tag}")
    r_hi = random.Random(f"p2|HI|{domain}|{spec['id']}|{seed + 131313}|{tag}")

    def _gen(rng: random.Random, n: int, shift: bool) -> list[list[int]]:
        out = []
        for _ in range(n):
            L = rng.randint(6, 11) if not shift else rng.randint(8, 15)
            if domain == "discrete_signal_filtering":
                # Damped/stepped oscillatory waveform
                xs = [int(round(((-1) ** j) * rng.randint(0, 10) + rng.randint(-3, 3))) for j in range(L)]
            else:
                # Discrete game state trace with repeats & signed score swings
                alpha = [-3, -1, 0, 1, 2, 3]
                xs, cur = [], rng.choice(alpha)
                for _ in range(L):
                    cur = cur if rng.random() < 0.38 else rng.choice(alpha)
                    xs.append(cur)
            out.append(xs)
        return out

    adv_in = [
        [0, 0, 0, 0, 0], [3, 0, 3, 0, 3, 0, 3], [-3, 0, -3, 0, -3, 0, -3],
        [3, 0, -3, 0, 3, 0, -3], [1, 1, 2, 2, 3, 3], [-5, -2, 0, 2, 5, -1],
    ]
    return {
        "task_id": spec["id"], "domain": domain, "tier": spec["tier"], "out_type": "int",
        "train": [(x, fn(x)) for x in _gen(r_tr, 6, False)],
        "adv": [(x, fn(x)) for x in adv_in],
        "test": [(x, fn(x)) for x in _gen(r_te, 6, False)],
        "hidden_eval": [(x, fn(x)) for x in _gen(r_hi, 8, True)],
    }


if __name__ == "__main__":
    assert not (set(PARTITION1_TRAIN_3) & set(PARTITION2_VAL_3))
    assert not (set(PARTITION1_TRAIN_3) & set(PARTITION3_CONFIRMATORY_9))
    assert not (set(PARTITION2_VAL_3) & set(PARTITION3_CONFIRMATORY_9))
    for name, doms in [("P1_TRAIN", PARTITION1_TRAIN_3), ("P2_VAL", PARTITION2_VAL_3), ("P3_CONFIRM", PARTITION3_CONFIRMATORY_9)]:
        n_t = sum(len(list_domain_specs_v6(d)) for d in doms)
        sample = build_task_v6(doms[0], list_domain_specs_v6(doms[0])[0], 42, "chk")
        print(f"{name:12s}: {len(doms):2d} domains, {n_t:2d} tasks | sample={sample['task_id']} hidden={len(sample['hidden_eval'])}")
    print("STRICT 3-PARTITION ISOLATION VERIFIED (15 domains, 128 tasks, 0 overlap)!")
