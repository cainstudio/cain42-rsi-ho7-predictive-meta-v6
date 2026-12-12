#!/usr/bin/env python3
"""Missions 6, 10 & 15 — RSI-HO7-6GEN: Preregistered 6-Generation Recursive Compounding
Comparison of CAIN-42 V6 Successor (`L5_PREDICTIVE_META_CONTROLLER`) vs. V5 Level-4
(`L4_M2_CURRICULUM_RACING`) vs. V4 Baseline (`L3_Q1_COUPLED`) vs. First-Order Static `P0`
vs. Universal 100%-Compute-Matched Non-Recursive Control across 9 Protected Unseen Domains!

24 fresh drand seeds x 5 arms x 6 generations = 120 confirmatory runs.
Strictly library == [] across all 6 generations (zero hidden inherited task solutions!).
Sectigo RFC 3161 preregistered BEFORE confirmatory execution; Holm-Bonferroni FWER alpha=0.05.
"""
from __future__ import annotations

import copy
import hashlib
import json
import multiprocessing as mp
import pathlib
import random
import statistics as st
import sys
import time
from typing import Any

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))

from cain.hda2_rsi.phase1_2_forensics import paired_stats
from cain.meta_evo_v3.meta_discovery_v3 import GovernanceGate
from cain.meta_evo_v3.phase4_rsi_so2 import get_drand_beacon, holm_bonferroni, tsr_stamp
from cain.meta_evo_v4.blinded_evaluator_v4 import IndependentBlindedEvaluatorV4
from cain.meta_evo_v4.empty_lib_engine_v4 import (
    M0_EL_WEAK,
    attempt_empty_library_discovery_v4,
)
from cain.meta_evo_v5.universal_nonrec_control_v5 import run_universal_nonrecursive_search
from cain.meta_evo_v6.domains_3partition_v6 import (
    PARTITION1_TRAIN_3,
    PARTITION3_CONFIRMATORY_9,
    build_task_v6,
    list_domain_specs_v6,
)
from cain.meta_evo_v6.predictive_selectors_v6 import (
    CANDIDATE_Q_SPACE_9,
    draw_probes_v6,
    run_v6_meta_step,
)

OUT_DIR = REPO / "CAIN42_RSI_HO7_2026-12-12"
OUT_DIR.mkdir(parents=True, exist_ok=True)
STATUS_LINE = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"

V6_6GEN_ARMS: tuple[str, ...] = (
    "V6_SUCCESSOR_L5_PREDICTIVE",
    "V5_SUCCESSOR_L4_CURRICULUM",
    "V4_BASELINE_L3_Q1",
    "FIRST_ORDER_STATIC_P0",
    "COMPUTE_MATCHED_UNIVERSAL_NONREC",
)
N_GENS = 6


def _eval_9unseen_gen_slice(
    mech: dict[str, Any],
    seed: int,
    gen: int,
    ev: IndependentBlindedEvaluatorV4,
    bid: str,
    nonrec: bool = False,
) -> dict[str, Any]:
    """Evaluate strictly on 18 fresh tasks (2 per domain across ALL 9 PROTECTED UNSEEN DOMAINS)
    with library == []!"""
    rng = random.Random(f"v6_6g|ev|{seed}|g{gen}")
    solved, tot, ops, fps = 0, 0, 0, 0
    for dom in PARTITION3_CONFIRMATORY_9:
        sps = list_domain_specs_v6(dom)
        rng.shuffle(sps)
        for sp in sps[:2]:
            inst = build_task_v6(dom, sp, seed + 820000 + gen * 53 + tot, f"v6_6g_g{gen}")
            if nonrec:
                r = run_universal_nonrecursive_search(inst, 760, random.Random(f"v6_6g|cm|{seed}|g{gen}|{sp['id']}"), ev, bid)
            else:
                r = attempt_empty_library_discovery_v4(inst, mech, 850, random.Random(f"v6_6g|t|{seed}|g{gen}|{sp['id']}"), ev, bid)
            tot += 1; ops += r["total_ops"]; fps += r["false_positives"]
            if r["solved"]:
                solved += 1
    return {"solve_rate": round(solved / max(1, tot), 6), "ops": ops, "false_positives": fps}


def run_v6_6gen_arm_seed(args: tuple[str, int]) -> dict[str, Any]:
    arm, seed = args
    t0 = time.perf_counter()
    ev = IndependentBlindedEvaluatorV4()
    bid = ev.blind_arm_id(arm)
    gate = GovernanceGate()

    cur_m = copy.deepcopy(M0_EL_WEAK)
    bstate: dict[str, list[float]] = {}
    meta_ops, eval_ops, total_fps = 0, 0, 0
    gen_curve = []

    arch_map = {
        "V6_SUCCESSOR_L5_PREDICTIVE": CANDIDATE_Q_SPACE_9["L5_PREDICTIVE_META_CONTROLLER"],
        "V5_SUCCESSOR_L4_CURRICULUM": CANDIDATE_Q_SPACE_9["L4_M2_CURRICULUM_RACING"],
        "V4_BASELINE_L3_Q1": CANDIDATE_Q_SPACE_9["L3_Q1_COUPLED"],
        "FIRST_ORDER_STATIC_P0": CANDIDATE_Q_SPACE_9["L2_Q0_GREEDY"],
    }
    arch = copy.deepcopy(arch_map[arm]) if arm in arch_map else None

    for gen in range(1, N_GENS + 1):
        meta_g = 0
        adopted_lvs: list[str] = []
        if gen >= 2 and arch is not None:
            # Evolve strictly on Partition 1 (training domains) ONLY — ZERO Partition 3 exposure!
            probes = draw_probes_v6(seed, gen, PARTITION1_TRAIN_3, n_probes=8, tag="v6_6g_p1_meta")
            rec = run_v6_meta_step(
                arch, cur_m, probes, 850, 5600, seed, gen,
                random.Random(f"v6_6g|{arm}|{seed}|g{gen}"),
                gate=gate, evaluator=ev, blind_id=bid, bayes_state=bstate,
            )
            meta_g = rec["meta_ops"]; total_fps += rec["false_positives"]
            if rec["adopted"] is not None:
                cur_m = rec["adopted"]; adopted_lvs = rec["adopted_levers"]
        meta_ops += meta_g

        ev_g = _eval_9unseen_gen_slice(cur_m, seed, gen, ev, bid, nonrec=(arm == "COMPUTE_MATCHED_UNIVERSAL_NONREC"))
        eval_ops += ev_g["ops"]; total_fps += ev_g["false_positives"]
        gen_curve.append({
            "gen": gen,
            "unseen9_solve": ev_g["solve_rate"],
            "levers_on": sum(1 for v in cur_m.values() if v),
            "meta_ops_gen": meta_g,
            "eval_ops_gen": ev_g["ops"],
            "adopted_levers": adopted_lvs,
        })

    xs = [g["gen"] for g in gen_curve]
    ys = [g["unseen9_solve"] for g in gen_curve]
    mx, my = st.fmean(xs), st.fmean(ys)
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    full_ops = meta_ops + eval_ops

    return {
        "arm": arm,
        "seed": seed,
        "gen1_solve": ys[0],
        "gen6_solve": ys[-1],
        "gen6_minus_gen1": round(ys[-1] - ys[0], 6),
        "gen_slope": round(slope, 6),
        "final_levers": gen_curve[-1]["levers_on"],
        "full_ops": full_ops,
        "meta_ops": meta_ops,
        "eval_ops": eval_ops,
        "cap_per_10k_ops": round(ys[-1] / max(0.1, full_ops / 10000.0), 6),
        "false_positives": total_fps,
        "gen_curve": gen_curve,
        "wall_seconds": round(time.perf_counter() - t0, 3),
    }


def main(n_seeds: int = 24) -> None:
    print("=== MISSIONS 6 & 15: Freezing RSI-HO7-6GEN (V6 vs V5 vs V4 vs P0 vs CM) Preregistration ===", flush=True)
    dr = get_drand_beacon()
    b = bytes.fromhex(dr["randomness"])
    seeds, i = [], 0
    while len(seeds) < n_seeds:
        s = int.from_bytes(hashlib.sha256(b + b"v6_6gen" + i.to_bytes(4, "big")).digest()[:4], "big") % 90000 + 860000
        if s not in seeds:
            seeds.append(s)
        i += 1

    hashed_files = [
        "cain/meta_evo_v6/domains_3partition_v6.py",
        "cain/meta_evo_v6/predictive_selectors_v6.py",
        "cain/meta_evo_v6/phase_v6_successor_6gen_confirmatory.py",
    ]
    pre = {
        "schema": "cain42.v6_successor_6gen.preregistration.v1",
        "organization": "FIRME AI CORPORATION",
        "status_line": STATUS_LINE,
        "study_id": "RSI-HO7-6GEN",
        "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "n_seeds": n_seeds,
        "n_generations": N_GENS,
        "randomness_beacon": dr,
        "seeds": seeds,
        "arms": list(V6_6GEN_ARMS),
        "primary_endpoints": {
            "E1_V6_GEN6_MINUS_GEN1": {"sesoi": 0.30, "require_slope_ci_gt_0": True, "require_zero_fp": True},
            "E2_V6_BEATS_V5_L4": {"sesoi": 0.05, "max_ops_ratio": 1.00},
            "E3_V6_BEATS_V4_L3": {"sesoi": 0.15, "max_ops_ratio": 1.00},
            "E4_V6_BEATS_UNIVERSAL_CM": {"sesoi": 0.20, "max_ops_ratio": 1.00},
        },
        "multiplicity_correction": "Holm-Bonferroni FWER control at alpha=0.05 across all 5 hypotheses",
        "code_hashes": {f: hashlib.sha256((REPO / f).read_bytes()).hexdigest() for f in hashed_files},
    }
    pre_p = OUT_DIR / "RSI_HO7_6GEN_PREREGISTRATION.json"
    pre_p.write_text(json.dumps(pre, indent=2) + "\n")
    ts_ok, tsa = tsr_stamp(pre_p)
    pre_sha = hashlib.sha256(pre_p.read_bytes()).hexdigest()
    print(f"RSI-HO7-6GEN Preregistration frozen: sha256={pre_sha[:16]}... rfc3161={ts_ok} ({tsa})", flush=True)

    jobs = [(a, sd) for a in V6_6GEN_ARMS for sd in seeds]
    print(f"Running {len(jobs)} confirmatory 6-gen runs (5 arms x {n_seeds} fresh drand seeds x 6 gens, zero P3 exposure)...", flush=True)
    t0 = time.perf_counter()
    with mp.get_context("fork").Pool(4, maxtasksperchild=10) as pool:
        rows = pool.map(run_v6_6gen_arm_seed, jobs, chunksize=1)
    wall = round(time.perf_counter() - t0, 2)

    by: dict[str, dict[int, dict]] = {}
    for r in rows:
        by.setdefault(r["arm"], {})[r["seed"]] = r
    val = lambda a, k: [by[a][s][k] for s in seeds]

    arm_summary = {}
    for a in V6_6GEN_ARMS:
        curve = [round(st.fmean(by[a][s]["gen_curve"][gi]["unseen9_solve"] for s in seeds), 4) for gi in range(N_GENS)]
        arm_summary[a] = {
            "n": n_seeds,
            "gen1_mean": round(st.fmean(val(a, "gen1_solve")), 6),
            "gen6_mean": round(st.fmean(val(a, "gen6_solve")), 6),
            "gen6_minus_gen1_mean": round(st.fmean(val(a, "gen6_minus_gen1")), 6),
            "gen_slope_mean": round(st.fmean(val(a, "gen_slope")), 6),
            "final_levers_mean": round(st.fmean(val(a, "final_levers")), 2),
            "full_ops_mean": round(st.fmean(val(a, "full_ops")), 1),
            "cap_per_10k_ops_mean": round(st.fmean(val(a, "cap_per_10k_ops")), 6),
            "false_positives": sum(val(a, "false_positives")),
            "gen_curve_1_to_6": curve,
        }
        print(f"  {a:32s} G1->G6={arm_summary[a]['gen1_mean']:.4f}->{arm_summary[a]['gen6_mean']:.4f} (d={arm_summary[a]['gen6_minus_gen1_mean']:+.4f}) lev={arm_summary[a]['final_levers_mean']:.1f} fops={arm_summary[a]['full_ops_mean']:7.0f} cap/10k={arm_summary[a]['cap_per_10k_ops_mean']:.4f} fp={arm_summary[a]['false_positives']}", flush=True)

    hyps = {
        "H1_V6_GEN6_MINUS_GEN1": paired_stats(val("V6_SUCCESSOR_L5_PREDICTIVE", "gen6_solve"), val("V6_SUCCESSOR_L5_PREDICTIVE", "gen1_solve")),
        "H2_V6_vs_V5_L4": paired_stats(val("V6_SUCCESSOR_L5_PREDICTIVE", "gen6_solve"), val("V5_SUCCESSOR_L4_CURRICULUM", "gen6_solve")),
        "H3_V6_vs_V4_L3": paired_stats(val("V6_SUCCESSOR_L5_PREDICTIVE", "gen6_solve"), val("V4_BASELINE_L3_Q1", "gen6_solve")),
        "H4_V6_vs_FIRST_ORDER_P0": paired_stats(val("V6_SUCCESSOR_L5_PREDICTIVE", "gen6_solve"), val("FIRST_ORDER_STATIC_P0", "gen6_solve")),
        "H5_V6_vs_UNIVERSAL_CM": paired_stats(val("V6_SUCCESSOR_L5_PREDICTIVE", "gen6_solve"), val("COMPUTE_MATCHED_UNIVERSAL_NONREC", "gen6_solve")),
    }
    holm = holm_bonferroni({k: v["p_one_sided_approx"] for k, v in hyps.items()})
    for k in hyps:
        hyps[k]["holm"] = holm[k]

    v6_ops = arm_summary["V6_SUCCESSOR_L5_PREDICTIVE"]["full_ops_mean"]
    r_v5 = round(v6_ops / max(1.0, arm_summary["V5_SUCCESSOR_L4_CURRICULUM"]["full_ops_mean"]), 4)
    r_v4 = round(v6_ops / max(1.0, arm_summary["V4_BASELINE_L3_Q1"]["full_ops_mean"]), 4)
    r_cm = round(v6_ops / max(1.0, arm_summary["COMPUTE_MATCHED_UNIVERSAL_NONREC"]["full_ops_mean"]), 4)
    fp_v6 = arm_summary["V6_SUCCESSOR_L5_PREDICTIVE"]["false_positives"]
    sl_st = paired_stats(val("V6_SUCCESSOR_L5_PREDICTIVE", "gen_slope"), [0.0] * n_seeds)

    e1 = bool(hyps["H1_V6_GEN6_MINUS_GEN1"]["mean"] >= 0.30 and hyps["H1_V6_GEN6_MINUS_GEN1"]["holm"]["significant_alpha_005"] and sl_st["ci95_t"][0] > 0.0 and fp_v6 == 0)
    e2 = bool(hyps["H2_V6_vs_V5_L4"]["mean"] >= 0.05 and hyps["H2_V6_vs_V5_L4"]["holm"]["significant_alpha_005"] and r_v5 <= 1.00)
    e3 = bool(hyps["H3_V6_vs_V4_L3"]["mean"] >= 0.15 and hyps["H3_V6_vs_V4_L3"]["holm"]["significant_alpha_005"] and r_v4 <= 1.00)
    e4 = bool(hyps["H5_V6_vs_UNIVERSAL_CM"]["mean"] >= 0.20 and hyps["H5_V6_vs_UNIVERSAL_CM"]["holm"]["significant_alpha_005"] and r_cm <= 1.00)
    n_pass = sum((e1, e2, e3, e4))
    verdict = "V6_SUCCESSOR_6GEN_SUPPORTED" if n_pass == 4 else ("V6_SUCCESSOR_6GEN_PARTIALLY_SUPPORTED" if (n_pass >= 2 and fp_v6 == 0) else "V6_SUCCESSOR_6GEN_NOT_SUPPORTED")

    res = {
        "schema": "cain42.v6_successor_6gen.results.v1",
        "organization": "FIRME AI CORPORATION",
        "status_line": STATUS_LINE,
        "study_id": "RSI-HO7-6GEN",
        "prereg_sha256": pre_sha,
        "rfc3161_verified": ts_ok,
        "rfc3161_tsa": tsa,
        "wall_seconds": wall,
        "n_seeds": n_seeds,
        "arms": arm_summary,
        "slope_stats_V6": sl_st,
        "compute_ratios": {"V6_vs_V5": r_v5, "V6_vs_V4": r_v4, "V6_vs_CM": r_cm},
        "hypotheses_holm_corrected": hyps,
        "primary_endpoints": {
            "E1_V6_GEN6_MINUS_GEN1": {"pass": e1, "diff": hyps["H1_V6_GEN6_MINUS_GEN1"]["mean"]},
            "E2_V6_BEATS_V5_L4": {"pass": e2, "diff": hyps["H2_V6_vs_V5_L4"]["mean"], "ops_ratio": r_v5},
            "E3_V6_BEATS_V4_L3": {"pass": e3, "diff": hyps["H3_V6_vs_V4_L3"]["mean"], "ops_ratio": r_v4},
            "E4_V6_BEATS_UNIVERSAL_CM": {"pass": e4, "diff": hyps["H5_V6_vs_UNIVERSAL_CM"]["mean"], "ops_ratio": r_cm},
        },
        "primary_endpoints_passed": f"{n_pass}/4",
        "verdict": verdict,
        "raw_rows": rows,
    }
    (OUT_DIR / "RSI_HO7_6GEN_RESULTS.json").write_text(json.dumps(res, indent=2) + "\n")
    print(f"\n=== RSI-HO7-6GEN VERDICT: {verdict} ({n_pass}/4) | V6/V5={r_v5}x V6/V4={r_v4}x V6/CM={r_cm}x fp={fp_v6} ===", flush=True)
    for k, v in hyps.items():
        print(f"  {k:28s} diff={v['mean']:+.4f} CI={v['ci95_t']} holm_p={v['holm']['holm_adjusted_p']:.6f} sig={v['holm']['significant_alpha_005']}", flush=True)


if __name__ == "__main__":
    main(24)
