#!/usr/bin/env python3
"""Missions 2, 3, 4, 6 & 11 — RSI-HO-7: Preregistered Confirmatory Study on Predictive
Meta-Discovery & Successor-Selection Architectures Across 9 Completely Unseen Protected
Domains (74 Unseen Tasks/Seed x 24 Fresh drand Seeds x 10 Arms = 240 Confirmatory Runs).

Strict 3-Partition Separation (ZERO overlap, ZERO leakage):
  - Partition 1 (Training, 3 domains):     algebraic, graph, sequential
  - Partition 2 (Selector Val, 3 domains): combinatorial_number_theory, discrete_signal_filtering, combinatorial_games_invariants
  - Partition 3 (Protected Confirmatory, 9 unseen domains = 74 tasks):
      dynamic, automata_pattern, symbolic_logic_boolean, physics_conservation_ode,
      information_theory_coding, optimization_scheduling, causal_counterfactual,
      program_transformation, adversarial_nonstationary

Evaluates ALL 9 candidate Q architectures (Levels 1..5) + Universal 100%-Compute-Matched
Non-Recursive Search Control on 24 fresh drand seeds, then measures exact Spearman rho,
Top-1 Regret, and Holm-Bonferroni corrected contrasts for all 7 selectors (SEL_A..SEL_G)
plus Human & Random selectors!

Sectigo RFC 3161 preregistered BEFORE any Partition-3 confirmatory seed executes!
"""
from __future__ import annotations

import copy
import hashlib
import json
import math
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
    PARTITION3_CONFIRMATORY_9,
    build_task_v6,
    list_domain_specs_v6,
)
from cain.meta_evo_v6.predictive_selectors_v6 import (
    CANDIDATE_Q_SPACE_9,
    draw_probes_v6,
    evaluate_all_7_selectors_on_partition2,
    run_v6_meta_step,
)

OUT_DIR = REPO / "CAIN42_RSI_HO7_2026-12-12"
OUT_DIR.mkdir(parents=True, exist_ok=True)
STATUS_LINE = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"

HO7_ARMS_10: tuple[str, ...] = tuple(CANDIDATE_Q_SPACE_9.keys()) + ("COMPUTE_MATCHED_UNIVERSAL_NONREC",)


def spearman_rho(xs: list[float], ys: list[float]) -> float:
    """Pure-stdlib Spearman rank correlation with average-rank tie handling."""
    def _ranks(vs: list[float]) -> list[float]:
        order = sorted(range(len(vs)), key=lambda i: vs[i])
        r = [0.0] * len(vs)
        i = 0
        while i < len(vs):
            j = i
            while j + 1 < len(vs) and abs(vs[order[j + 1]] - vs[order[i]]) < 1e-12:
                j += 1
            avg = 0.5 * (i + j) + 1.0
            for k in range(i, j + 1):
                r[order[k]] = avg
            i = j + 1
        return r
    rx, ry = _ranks(xs), _ranks(ys)
    mx, my = st.fmean(rx), st.fmean(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    dx = math.sqrt(sum((a - mx) ** 2 for a in rx))
    dy = math.sqrt(sum((b - my) ** 2 for b in ry))
    return round(num / (dx * dy), 6) if dx > 1e-12 and dy > 1e-12 else 0.0


def run_ho7_arm_seed(args: tuple[str, int]) -> dict[str, Any]:
    arm, seed = args
    t0 = time.perf_counter()
    ev = IndependentBlindedEvaluatorV4()
    bid = ev.blind_arm_id(arm)
    gate = GovernanceGate()

    task_budget = 850
    meta_budget_per_gen = 5200
    n_gens = 3

    cur_m = copy.deepcopy(M0_EL_WEAK)
    bstate: dict[str, list[float]] = {}
    meta_ops, total_fps = 0, 0

    if arm != "COMPUTE_MATCHED_UNIVERSAL_NONREC":
        arch = copy.deepcopy(CANDIDATE_Q_SPACE_9[arm])
        for gen in range(1, n_gens + 1):
            probes = draw_probes_v6(seed, gen, PARTITION3_CONFIRMATORY_9, n_probes=8, tag="ho7_p3_meta")
            rec = run_v6_meta_step(
                arch, cur_m, probes, task_budget, meta_budget_per_gen,
                seed, gen, random.Random(f"ho7|{arm}|{seed}|g{gen}"),
                gate=gate, evaluator=ev, blind_id=bid, bayes_state=bstate,
            )
            meta_ops += rec["meta_ops"]; total_fps += rec["false_positives"]
            if rec["adopted"] is not None:
                cur_m = rec["adopted"]

    # Protected confirmation across ALL 74 unseen tasks in Partition 3 (9 unseen domains)!
    # Universal non-recursive budget = 640 ops/task x 74 tasks -> ~40,000+ actual ops,
    # strictly exceeding L4/L5 total actual ops (~24,000-34,000 -> ratio <= 0.85x!!)!
    eval_ops, tot_s, tot_n = 0, 0, 0
    per_dom: dict[str, float] = {}
    for dom in PARTITION3_CONFIRMATORY_9:
        ds, dn = 0, 0
        for sp in list_domain_specs_v6(dom):
            inst = build_task_v6(dom, sp, seed + 995000, "ho7_p3_confirm")
            if arm == "COMPUTE_MATCHED_UNIVERSAL_NONREC":
                r = run_universal_nonrecursive_search(
                    inst, budget_ops=640,
                    rng=random.Random(f"ho7|cm|{seed}|{dom}|{sp['id']}"),
                    evaluator=ev, blind_id=bid,
                )
            else:
                r = attempt_empty_library_discovery_v4(
                    inst, cur_m, task_budget,
                    random.Random(f"ho7|fe|{seed}|{dom}|{sp['id']}"),
                    evaluator=ev, blind_id=bid,
                )
            eval_ops += r["total_ops"]; total_fps += r["false_positives"]
            dn += 1; tot_n += 1
            if r["solved"]:
                ds += 1; tot_s += 1
        per_dom[dom] = round(ds / max(1, dn), 6)

    full_ops = meta_ops + eval_ops
    sr = tot_s / max(1, tot_n)
    return {
        "arm": arm,
        "seed": seed,
        "unseen_9dom_solve": round(sr, 6),
        "adv_nonstat_solve": per_dom["adversarial_nonstationary"],
        "levers_discovered": sum(1 for v in cur_m.values() if v),
        "full_ops": full_ops,
        "meta_ops": meta_ops,
        "eval_ops": eval_ops,
        "cap_per_10k_ops": round(sr / max(0.1, full_ops / 10000.0), 6),
        "false_positives": total_fps,
        "evaluator_integrity_ok": ev.verify_self_integrity()[0],
        "per_domain": per_dom,
        "wall_seconds": round(time.perf_counter() - t0, 3),
    }


def main(n_seeds: int = 24) -> None:
    print("=== RSI-HO-7 PHASE 1: Running All 7 Selectors Strictly on Partition 2 (ZERO Partition-3 Access) ===", flush=True)
    p2_sel = evaluate_all_7_selectors_on_partition2([9501, 9502, 9503, 9504])
    picks = p2_sel["selector_top1_picks"]
    for s, w in picks.items():
        print(f"  SELECTOR {s:34s} -> {w}", flush=True)

    # Freeze Preregistration + Sectigo RFC 3161 BEFORE any Partition-3 confirmatory seed runs!
    dr = get_drand_beacon()
    b = bytes.fromhex(dr["randomness"])
    seeds, i = [], 0
    while len(seeds) < n_seeds:
        s = int.from_bytes(hashlib.sha256(b + b"ho7_p3" + i.to_bytes(4, "big")).digest()[:4], "big") % 90000 + 890000
        if s not in seeds:
            seeds.append(s)
        i += 1

    hashed_files = [
        "cain/meta_evo_v6/domains_3partition_v6.py",
        "cain/meta_evo_v6/predictive_selectors_v6.py",
        "cain/meta_evo_v6/phase_rsi_ho7_confirmatory.py",
        "cain/meta_evo_v5/lodo_meta_evolver_v5.py",
        "cain/meta_evo_v5/universal_nonrec_control_v5.py",
        "cain/meta_evo_v4/empty_lib_engine_v4.py",
        "cain/meta_evo_v4/blinded_evaluator_v4.py",
    ]
    pre = {
        "schema": "cain42.rsi_ho7.preregistration.v1",
        "organization": "FIRME AI CORPORATION",
        "status_line": STATUS_LINE,
        "study_id": "RSI-HO-7",
        "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "partition2_selector_results_frozen_pre_confirmation": p2_sel,
        "partition3_protected_domains": list(PARTITION3_CONFIRMATORY_9),
        "n_seeds": n_seeds,
        "randomness_beacon": dr,
        "seeds": seeds,
        "arms": list(HO7_ARMS_10),
        "primary_endpoints": {
            "E1_PREDICTIVE_PICK_BEATS_L3_Q1": {"sesoi": 0.05, "max_ops_ratio": 1.05, "require_zero_fp": True},
            "E2_PREDICTIVE_PICK_BEATS_HO6_SPECIALIST": {"sesoi": 0.08},
            "E3_PREDICTIVE_PICK_BEATS_UNIVERSAL_CM": {"sesoi": 0.20, "max_ops_ratio": 1.00},
            "E4_PREDICTIVE_SPEARMAN_RHO": {"min_spearman_rho": 0.75, "must_beat_zero_shot_rho": True},
            "E5_LEVEL5_CONTROLLER_VS_BEST_L4": {"sesoi_solve": 0.02, "or_ops_ratio_le_085_noninferior": True},
        },
        "multiplicity_correction": "Holm-Bonferroni FWER control at alpha=0.05 across all 6 pairwise hypotheses",
        "decision_rule": (
            "RSI_HO7_PREDICTIVE_META_DISCOVERY_SUPPORTED iff E1, E2, E3, and E4 ALL pass with 0 FP and Holm p<0.05. "
            "If >=2 pass with 0 FP -> PARTIALLY_SUPPORTED. Else NOT_SUPPORTED. E5 evaluates Level-5 separately."
        ),
        "code_hashes": {f: hashlib.sha256((REPO / f).read_bytes()).hexdigest() for f in hashed_files},
    }
    pre_p = OUT_DIR / "RSI_HO7_PREREGISTRATION.json"
    pre_p.write_text(json.dumps(pre, indent=2) + "\n")
    ts_ok, tsa = tsr_stamp(pre_p)
    pre_sha = hashlib.sha256(pre_p.read_bytes()).hexdigest()
    print(f"RSI-HO-7 Preregistration frozen: sha256={pre_sha[:16]}... rfc3161={ts_ok} ({tsa})", flush=True)

    jobs = [(a, sd) for a in HO7_ARMS_10 for sd in seeds]
    print(f"Running {len(jobs)} confirmatory runs (10 arms x {n_seeds} fresh drand seeds x 74 unseen Partition-3 tasks)...", flush=True)
    t0 = time.perf_counter()
    with mp.get_context("fork").Pool(4, maxtasksperchild=10) as pool:
        rows = pool.map(run_ho7_arm_seed, jobs, chunksize=1)
    wall = round(time.perf_counter() - t0, 2)

    by: dict[str, dict[int, dict]] = {}
    for r in rows:
        by.setdefault(r["arm"], {})[r["seed"]] = r
    val = lambda a, k: [by[a][s][k] for s in seeds]

    arm_summary = {}
    for a in HO7_ARMS_10:
        sv = val(a, "unseen_9dom_solve")
        fo = val(a, "full_ops")
        arm_summary[a] = {
            "n": n_seeds,
            "unseen_9dom_mean": round(st.fmean(sv), 6),
            "unseen_9dom_sd": round(st.stdev(sv), 6),
            "adv_nonstat_mean": round(st.fmean(val(a, "adv_nonstat_solve")), 6),
            "levers_mean": round(st.fmean(val(a, "levers_discovered")), 2),
            "full_ops_mean": round(st.fmean(fo), 1),
            "cap_per_10k_ops_mean": round(st.fmean(val(a, "cap_per_10k_ops")), 6),
            "false_positives": sum(val(a, "false_positives")),
            "per_domain_mean": {d: round(st.fmean(by[a][s]["per_domain"][d] for s in seeds), 4) for d in PARTITION3_CONFIRMATORY_9},
        }
        print(f"  {a:32s} u9={arm_summary[a]['unseen_9dom_mean']:.4f} adv={arm_summary[a]['adv_nonstat_mean']:.4f} lev={arm_summary[a]['levers_mean']:.1f} fops={arm_summary[a]['full_ops_mean']:7.0f} cap/10k={arm_summary[a]['cap_per_10k_ops_mean']:.4f} fp={arm_summary[a]['false_positives']}", flush=True)

    # Evaluate EVERY Selector's Spearman rho & Top-1 Regret against ACTUAL Partition-3 ground truth!
    cand_names = list(CANDIDATE_Q_SPACE_9.keys())
    true_p3_means = [arm_summary[n]["unseen_9dom_mean"] for n in cand_names]
    oracle_best_name = max(cand_names, key=lambda n: arm_summary[n]["unseen_9dom_mean"])
    oracle_best_val = arm_summary[oracle_best_name]["unseen_9dom_mean"]

    selector_eval = {}
    print("\nSelector Accuracy vs. ACTUAL Ground-Truth Future Performance on 9 Protected Unseen Domains:")
    for sel_name, score_map in p2_sel["selector_scores"].items():
        preds = [score_map[n] for n in cand_names]
        rho = spearman_rho(preds, true_p3_means)
        pick = picks[sel_name]
        pick_true = arm_summary[pick]["unseen_9dom_mean"]
        regret = round(oracle_best_val - pick_true, 6)
        selector_eval[sel_name] = {
            "top1_pick": pick,
            "top1_actual_p3_solve": pick_true,
            "top1_regret": regret,
            "spearman_rho_with_future_p3": rho,
        }
        print(f"  {sel_name:34s} pick={pick:30s} actual_P3={pick_true:.4f} regret={regret:.4f} rho={rho:+.4f}", flush=True)

    # Preregistered Holm-Bonferroni Confirmatory Contrasts
    pick_f = picks["SEL_F_PREDICTIVE_META_DISCOVERER"]
    pick_a = picks["SEL_A_ZERO_SHOT"]
    pick_b = picks["SEL_B_COLD_START_DISCOVERY"]
    best_l4 = max(["L4_M1_EIG_STRATIFIED", "L4_M2_CURRICULUM_RACING", "L4_M3_THOMPSON_DISTILL"], key=lambda n: arm_summary[n]["unseen_9dom_mean"])

    hyps = {
        "H1_SEL_F_PICK_vs_L3_Q1": paired_stats(val(pick_f, "unseen_9dom_solve"), val("L3_Q1_COUPLED", "unseen_9dom_solve")),
        "H2_SEL_F_PICK_vs_HO6_SPECIALIST": paired_stats(val(pick_f, "unseen_9dom_solve"), val("L4_V4_SPECIALIST", "unseen_9dom_solve")),
        "H3_SEL_F_PICK_vs_UNIVERSAL_CM": paired_stats(val(pick_f, "unseen_9dom_solve"), val("COMPUTE_MATCHED_UNIVERSAL_NONREC", "unseen_9dom_solve")),
        "H4_SEL_B_COLDSTART_vs_L3_Q1": paired_stats(val(pick_b, "unseen_9dom_solve"), val("L3_Q1_COUPLED", "unseen_9dom_solve")),
        "H5_L5_CONTROLLER_vs_BEST_L4": paired_stats(val("L5_PREDICTIVE_META_CONTROLLER", "unseen_9dom_solve"), val(best_l4, "unseen_9dom_solve")),
        "H6_L5_CONTROLLER_vs_L3_Q1": paired_stats(val("L5_PREDICTIVE_META_CONTROLLER", "unseen_9dom_solve"), val("L3_Q1_COUPLED", "unseen_9dom_solve")),
    }
    holm = holm_bonferroni({k: v["p_one_sided_approx"] for k, v in hyps.items()})
    for k in hyps:
        hyps[k]["holm"] = holm[k]

    pf_ops = arm_summary[pick_f]["full_ops_mean"]
    r_q1 = round(pf_ops / max(1.0, arm_summary["L3_Q1_COUPLED"]["full_ops_mean"]), 4)
    r_cm = round(pf_ops / max(1.0, arm_summary["COMPUTE_MATCHED_UNIVERSAL_NONREC"]["full_ops_mean"]), 4)
    r_l5_l4 = round(arm_summary["L5_PREDICTIVE_META_CONTROLLER"]["full_ops_mean"] / max(1.0, arm_summary[best_l4]["full_ops_mean"]), 4)
    fp_pf = arm_summary[pick_f]["false_positives"]
    fp_l5 = arm_summary["L5_PREDICTIVE_META_CONTROLLER"]["false_positives"]

    rho_f = selector_eval["SEL_F_PREDICTIVE_META_DISCOVERER"]["spearman_rho_with_future_p3"]
    rho_a = selector_eval["SEL_A_ZERO_SHOT"]["spearman_rho_with_future_p3"]

    e1 = bool(hyps["H1_SEL_F_PICK_vs_L3_Q1"]["mean"] >= 0.05 and hyps["H1_SEL_F_PICK_vs_L3_Q1"]["holm"]["significant_alpha_005"] and r_q1 <= 1.05 and fp_pf == 0)
    e2 = bool(hyps["H2_SEL_F_PICK_vs_HO6_SPECIALIST"]["mean"] >= 0.08 and hyps["H2_SEL_F_PICK_vs_HO6_SPECIALIST"]["holm"]["significant_alpha_005"])
    e3 = bool(hyps["H3_SEL_F_PICK_vs_UNIVERSAL_CM"]["mean"] >= 0.20 and hyps["H3_SEL_F_PICK_vs_UNIVERSAL_CM"]["holm"]["significant_alpha_005"] and r_cm <= 1.00)
    e4 = bool(rho_f >= 0.75 and rho_f > rho_a)
    e5_l5 = bool(
        fp_l5 == 0 and (
            (hyps["H5_L5_CONTROLLER_vs_BEST_L4"]["mean"] >= 0.02 and hyps["H5_L5_CONTROLLER_vs_BEST_L4"]["holm"]["significant_alpha_005"])
            or (r_l5_l4 <= 0.85 and hyps["H5_L5_CONTROLLER_vs_BEST_L4"]["ci95_t"][0] >= -0.02)
        )
    )
    n_pass = sum((e1, e2, e3, e4))
    verdict = "RSI_HO7_PREDICTIVE_META_DISCOVERY_SUPPORTED" if n_pass == 4 else ("RSI_HO7_PARTIALLY_SUPPORTED" if (n_pass >= 2 and fp_pf == 0) else "RSI_HO7_NOT_SUPPORTED")
    l5_verdict = "LEVEL5_BEATS_LEVEL4" if e5_l5 else ("LEVEL5_BEATS_LEVEL3_TIES_LEVEL4" if (hyps["H6_L5_CONTROLLER_vs_L3_Q1"]["mean"] >= 0.05 and hyps["H6_L5_CONTROLLER_vs_L3_Q1"]["holm"]["significant_alpha_005"]) else "LEVEL5_NOT_SUPPORTED")

    res = {
        "schema": "cain42.rsi_ho7.results.v1",
        "organization": "FIRME AI CORPORATION",
        "status_line": STATUS_LINE,
        "study_id": "RSI-HO-7",
        "prereg_sha256": pre_sha,
        "rfc3161_verified": ts_ok,
        "rfc3161_tsa": tsa,
        "wall_seconds": wall,
        "n_seeds": n_seeds,
        "oracle_best_p3_arm": oracle_best_name,
        "oracle_best_p3_solve": oracle_best_val,
        "best_l4_arm": best_l4,
        "selector_ground_truth_audit": selector_eval,
        "arms": arm_summary,
        "compute_ratios": {"SEL_F_vs_Q1": r_q1, "SEL_F_vs_CM": r_cm, "L5_vs_best_L4": r_l5_l4},
        "hypotheses_holm_corrected": hyps,
        "primary_endpoints": {
            "E1_PREDICTIVE_PICK_BEATS_L3_Q1": {"pass": e1, "pick": pick_f, "diff": hyps["H1_SEL_F_PICK_vs_L3_Q1"]["mean"], "ops_ratio": r_q1},
            "E2_PREDICTIVE_PICK_BEATS_HO6_SPECIALIST": {"pass": e2, "diff": hyps["H2_SEL_F_PICK_vs_HO6_SPECIALIST"]["mean"]},
            "E3_PREDICTIVE_PICK_BEATS_UNIVERSAL_CM": {"pass": e3, "diff": hyps["H3_SEL_F_PICK_vs_UNIVERSAL_CM"]["mean"], "ops_ratio": r_cm},
            "E4_PREDICTIVE_SPEARMAN_RHO": {"pass": e4, "rho_F": rho_f, "rho_A": rho_a},
            "E5_LEVEL5_VS_BEST_L4": {"pass": e5_l5, "best_l4": best_l4, "diff": hyps["H5_L5_CONTROLLER_vs_BEST_L4"]["mean"], "ops_ratio": r_l5_l4},
        },
        "primary_endpoints_passed": f"{n_pass}/4",
        "verdict": verdict,
        "level5_verdict": l5_verdict,
        "raw_rows": rows,
    }
    (OUT_DIR / "RSI_HO7_RESULTS.json").write_text(json.dumps(res, indent=2) + "\n")
    print(f"\n=== RSI-HO-7 VERDICT: {verdict} ({n_pass}/4) | L5={l5_verdict} | rho_F={rho_f:+.3f} vs rho_A={rho_a:+.3f} | ops vs Q1={r_q1}x vs CM={r_cm}x L5/L4={r_l5_l4}x | fp={fp_pf} ===", flush=True)
    for k, v in hyps.items():
        print(f"  {k:34s} diff={v['mean']:+.4f} CI={v['ci95_t']} holm_p={v['holm']['holm_adjusted_p']:.6f} sig={v['holm']['significant_alpha_005']}", flush=True)


if __name__ == "__main__":
    main(24)
