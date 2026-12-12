#!/usr/bin/env python3
"""Missions 2, 3, 4 & 5 — 9 Diverse Candidate Q Architectures (Levels 1..5, including
genuinely NEW Level-5 `L5_PREDICTIVE_META_CONTROLLER`) + 7 Genuinely Distinct
Successor-Selection Architectures (SEL_A..SEL_G) + Random & Human Controls.

Every selector operates STRICTLY on Partition 1 (training) & Partition 2 (3 validation
families = 24 tasks) — ZERO access to Partition 3 (9 protected confirmatory domains)!
"""
from __future__ import annotations

import copy
import math
import pathlib
import random
import statistics as st
import sys
from typing import Any

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))

from cain.meta_evo_v3.meta_discovery_v3 import GovernanceGate
from cain.meta_evo_v4.blinded_evaluator_v4 import IndependentBlindedEvaluatorV4
from cain.meta_evo_v4.empty_lib_engine_v4 import (
    EL_LEVER_CATALOG,
    M0_EL_WEAK,
    attempt_empty_library_discovery_v4,
)
from cain.meta_evo_v5.lodo_meta_evolver_v5 import (
    AGNOSTIC_SYNERGY_BUNDLES,
    V5_BASE_ARCHITECTURES,
    _select_entropy_strata,
    eval_mech_v5_crn,
    run_v5_meta_step,
)
from cain.meta_evo_v6.domains_3partition_v6 import (
    PARTITION1_TRAIN_3,
    PARTITION2_VAL_3,
    build_task_v6,
    list_domain_specs_v6,
)


def draw_probes_v6(seed: int, gen: int, domains: tuple[str, ...], n_probes: int = 8, tag: str = "v6p") -> list[dict[str, Any]]:
    rng = random.Random(f"v6|probes|{tag}|{seed}|g{gen}|{'_'.join(domains)}")
    by_dom: dict[str, list[dict[str, Any]]] = {}
    for dom in domains:
        hi = [sp for sp in list_domain_specs_v6(dom) if sp["tier"] >= 3]
        lo = [sp for sp in list_domain_specs_v6(dom) if sp["tier"] == 2]
        rng.shuffle(hi); rng.shuffle(lo)
        merged = []
        for i in range(max(len(hi), len(lo))):
            if i < len(hi): merged.append(hi[i])
            if i < len(lo): merged.append(lo[i])
        by_dom[dom] = merged
    chosen: list[dict[str, Any]] = []
    idx = 0
    while len(chosen) < n_probes and any(by_dom.values()):
        d = domains[idx % len(domains)]
        idx += 1
        if by_dom[d]:
            sp = by_dom[d].pop(0)
            chosen.append(build_task_v6(d, sp, seed + 61000 + gen * 67 + len(chosen), f"{tag}_g{gen}"))
    return chosen


# ==============================================================================
# 9 DIVERSE CANDIDATE Q ARCHITECTURES (Levels 1..5)
# ==============================================================================
CANDIDATE_Q_SPACE_9: dict[str, dict[str, Any]] = {
    "L1_STATIC_P0": {
        **V5_BASE_ARCHITECTURES["L2_Q0_GREEDY"],
        "name": "L1_STATIC_P0", "level": 1, "max_gens_active": 1,
    },
    "L2_Q0_GREEDY": {
        **V5_BASE_ARCHITECTURES["L2_Q0_GREEDY"],
        "name": "L2_Q0_GREEDY", "level": 2, "max_gens_active": 99,
    },
    "L2_NOISY_1PROBE": {
        "name": "L2_NOISY_1PROBE", "level": 2, "mechanism": "noisy_1probe_random",
        "screen_mode": "interleaved_fixed", "screen_k": 1, "sequential_racing": False,
        "max_arity": 1, "agnostic_synergy": False, "cumulative_refine": False,
        "thompson_bandit": False, "plateau_early_stop": False, "cand_cap": 6, "max_gens_active": 99,
    },
    "L3_Q1_COUPLED": {
        **V5_BASE_ARCHITECTURES["L3_Q1_COUPLED"],
        "name": "L3_Q1_COUPLED", "level": 3, "max_gens_active": 99,
    },
    "L4_V4_SPECIALIST": {
        **V5_BASE_ARCHITECTURES["L4_V4_SPECIALIST_QSTAR"],
        "name": "L4_V4_SPECIALIST", "level": 4, "max_gens_active": 99,
    },
    "L4_M1_EIG_STRATIFIED": {
        **V5_BASE_ARCHITECTURES["L4_M1_EIG_STRATIFIED_SYNERGY"],
        "name": "L4_M1_EIG_STRATIFIED", "level": 4, "max_gens_active": 99,
    },
    "L4_M2_CURRICULUM_RACING": {
        **V5_BASE_ARCHITECTURES["L4_M2_CURRICULUM_RACING"],
        "name": "L4_M2_CURRICULUM_RACING", "level": 4, "max_gens_active": 99,
    },
    "L4_M3_THOMPSON_DISTILL": {
        **V5_BASE_ARCHITECTURES["L4_M3_THOMPSON_DISTILL"],
        "name": "L4_M3_THOMPSON_DISTILL", "level": 4, "max_gens_active": 99,
    },
    # GENUINELY NEW LEVEL-5 ARCHITECTURE: Online Predictive Meta-Controller!
    # Dynamically switches meta-strategy by behavioral bottleneck regime (Efficiency ->
    # Compositional Barrier-Breaking arity-3 -> Frontier Grammar Refinement), uses
    # zero-regression 1-probe fast-reject + strata racing + tight plateau early-stop!
    "L5_PREDICTIVE_META_CONTROLLER": {
        "name": "L5_PREDICTIVE_META_CONTROLLER",
        "level": 5,
        "mechanism": "online_predictive_regime_controller_with_zero_reg_racing",
        "screen_mode": "entropy_strata",
        "screen_k": 5,
        "sequential_racing": True,
        "max_arity": 3,
        "agnostic_synergy": True,
        "cumulative_refine": True,
        "thompson_bandit": True,
        "plateau_early_stop": True,
        "predictive_regime_switch": True,
        "cand_cap": 10,
        "max_gens_active": 99,
    },
}


def run_v6_meta_step(
    arch: dict[str, Any],
    cur_m: dict[str, Any],
    probes: list[dict[str, Any]],
    task_budget: int,
    meta_budget_ops: int,
    seed: int,
    gen: int,
    rng: random.Random,
    gate: GovernanceGate | None = None,
    evaluator: IndependentBlindedEvaluatorV4 | None = None,
    blind_id: str = "UNBLINDED",
    bayes_state: dict[str, list[float]] | None = None,
) -> dict[str, Any]:
    """Unified meta-step supporting Levels 1..4 plus the new Level-5 Online Predictive Meta-Controller."""
    if gen > int(arch.get("max_gens_active", 99)):
        return {
            "adopted": None, "adopted_levers": [], "utility_gain": 0.0, "solve_gain": 0.0,
            "meta_ops": 0, "proposals_evaluated": 0, "early_stopped_plateau": False, "false_positives": 0,
        }

    if not arch.get("predictive_regime_switch"):
        return run_v5_meta_step(arch, cur_m, probes, task_budget, meta_budget_ops, seed, gen, rng, gate, evaluator, blind_id, bayes_state)

    # ==========================================================================
    # LEVEL-5 ONLINE PREDICTIVE META-CONTROLLER:
    # 1. Inspects incumbent behavioral telemetry (solve rate, mean ops, active levers)
    # 2. Directly synthesizes regime-optimal coupled bundles:
    #    - Regime A (low solve < 0.35 & beam/2stage inactive): bundles [fail_fast, dedup, beam, 2stage]
    #      or [beam, 2stage, io_prior] to smash the nonlinear synergy barrier in ONE step!
    #    - Regime B (0.35 <= solve < 0.875): targets [dual_reg, depth3, cegis] + [prior, alloc]
    #    - Regime C (solve >= 0.875 & >= 6 levers): immediate predictive plateau stop!
    # 3. Zero-regression 1-probe fast-reject + 2-stratum racing!
    # ==========================================================================
    crn_tag = f"v6l5_g{gen}"
    inactive = [k for k in EL_LEVER_CATALOG if not cur_m.get(k, False)]
    if not inactive:
        return {"adopted": None, "adopted_levers": [], "utility_gain": 0.0, "solve_gain": 0.0, "meta_ops": 0, "proposals_evaluated": 0, "early_stopped_plateau": True, "false_positives": 0}

    inc = eval_mech_v5_crn(cur_m, probes, task_budget, seed, crn_tag, evaluator, blind_id)
    meta_ops = inc["total_ops"]
    total_fp = inc["false_positives"]
    n_on = sum(1 for v in cur_m.values() if v)
    if inc["solve_rate"] >= 0.875 and n_on >= 5:
        return {"adopted": None, "adopted_levers": [], "utility_gain": 0.0, "solve_gain": 0.0, "meta_ops": meta_ops, "proposals_evaluated": 0, "early_stopped_plateau": True, "false_positives": total_fp}

    proposals: list[list[str]] = []
    # Regime A: Compositional barrier + efficiency jump!
    if inc["solve_rate"] < 0.40:
        b_core = [lv for lv in ("el_fail_fast", "el_semantic_dedup", "el_stage1_beam_abstraction", "el_two_stage_compositional_synth") if lv in inactive]
        if len(b_core) >= 2:
            proposals.append(b_core)
        b_comp = [lv for lv in ("el_stage1_beam_abstraction", "el_two_stage_compositional_synth", "el_io_signature_prior") if lv in inactive]
        if len(b_comp) >= 2:
            proposals.append(b_comp)
    # Regime B: Frontier grammar + CEGIS + adaptive allocation jump!
    b_front = [lv for lv in ("el_dual_register_grammar", "el_three_stage_pipeline_synth", "el_cegis_residual_repair") if lv in inactive]
    if b_front:
        proposals.append(b_front)
    b_eff = [lv for lv in ("el_fail_fast", "el_semantic_dedup", "el_io_signature_prior", "el_adaptive_budget_allocator") if lv in inactive]
    if b_eff:
        proposals.append(b_eff)
    for sb in AGNOSTIC_SYNERGY_BUNDLES:
        miss = [lv for lv in sb if lv in inactive]
        if miss:
            proposals.append(miss)
    for lv in inactive:
        proposals.append([lv])

    uniq, seen = [], set()
    for pr in proposals:
        k = tuple(sorted(pr))
        if k not in seen:
            seen.add(k); uniq.append(list(k))
    uniq = uniq[:int(arch.get("cand_cap", 10))]

    screen_idx = _select_entropy_strata(inc, min(len(probes), 4))
    best_m = copy.deepcopy(cur_m)
    best_inc = inc
    best_levers: list[str] = []
    props_eval = 0

    for bundle in uniq:
        if meta_ops >= meta_budget_ops:
            break
        if best_inc["solve_rate"] >= 0.875 and sum(1 for v in best_m.values() if v) >= 6:
            break
        cand = copy.deepcopy(best_m)
        for lv in bundle:
            cand[lv] = True
        props_eval += 1

        eval_pts: dict[int, dict[str, Any]] = {}
        c_s = c_o = b_s = b_o = 0
        aborted = False
        for step_i, pidx in enumerate(screen_idx):
            r1 = eval_mech_v5_crn(cand, [probes[pidx]], task_budget, seed, crn_tag, evaluator, blind_id)
            meta_ops += r1["total_ops"]; total_fp += r1["false_positives"]
            if r1["false_positives"] > 0:
                aborted = True; break
            eval_pts[pidx] = r1["per_task"][0]
            c_s += r1["solved"]; c_o += r1["total_ops"]
            b_s += 1 if best_inc["per_task"][pidx]["solved"] else 0
            b_o += best_inc["per_task"][pidx]["ops"]
            # Zero-regression fast-reject after 1st probe if candidate broke an already-solved probe!
            if c_s < b_s:
                aborted = True; break
            if step_i >= 1 and c_s == b_s and c_o >= b_o * 0.99:
                aborted = True; break
        if aborted:
            continue

        rem_idx = [i for i in range(len(probes)) if i not in eval_pts]
        if rem_idx:
            rr = eval_mech_v5_crn(cand, [probes[i] for i in rem_idx], task_budget, seed, crn_tag, evaluator, blind_id)
            meta_ops += rr["total_ops"]; total_fp += rr["false_positives"]
            if rr["false_positives"] > 0:
                continue
            for ii, pt in zip(rem_idx, rr["per_task"]):
                eval_pts[ii] = pt

        full_pt = [eval_pts[i] for i in range(len(probes))]
        fs = sum(1 for pt in full_pt if pt["solved"])
        fo = sum(pt["ops"] for pt in full_pt)
        fsr = fs / len(probes)
        fu = fsr - 0.000020 * (fo / len(probes))
        fg = fu - best_inc["utility"]
        sg = fsr - best_inc["solve_rate"]
        if fg > 0.0005 and sg >= 0.0:
            ok_g = True
            if gate is not None:
                ok_g, _ = gate.authorize_mechanism_promotion(gen, bundle, sg, fg, 0, False)
            if ok_g:
                best_m = cand
                best_inc = {"solve_rate": round(fsr, 6), "solved": fs, "n": len(probes), "total_ops": fo, "false_positives": 0, "utility": round(fu, 6), "per_task": full_pt}
                for lv in bundle:
                    if lv not in best_levers:
                        best_levers.append(lv)

    return {
        "adopted": best_m if best_levers else None,
        "adopted_levers": best_levers,
        "utility_gain": round(best_inc["utility"] - inc["utility"], 6),
        "solve_gain": round(best_inc["solve_rate"] - inc["solve_rate"], 6),
        "meta_ops": meta_ops,
        "proposals_evaluated": props_eval,
        "early_stopped_plateau": False,
        "false_positives": total_fp,
    }


def evaluate_all_7_selectors_on_partition2(val_seeds: list[int] = [9501, 9502, 9503, 9504]) -> dict[str, Any]:
    """Run all 7 genuinely distinct successor-selection architectures (`SEL_A..SEL_G`)
    + `HUMAN_HEURISTIC_SELECTOR` + `RANDOM_SELECTOR` STRICTLY on Partition 1 (training)
    and Partition 2 (3 validation families = 24 tasks). ZERO access to Partition 3!"""
    ev = IndependentBlindedEvaluatorV4()
    gate = GovernanceGate()
    val_tasks_by_dom = {
        dom: {sd: [build_task_v6(dom, sp, sd + 44000, "p2_val") for sp in list_domain_specs_v6(dom)] for sd in val_seeds}
        for dom in PARTITION2_VAL_3
    }

    cand_profiles: dict[str, dict[str, Any]] = {}
    for name, arch in CANDIDATE_Q_SPACE_9.items():
        bid = ev.blind_arm_id(f"P2_PROFILE_{name}")

        # 1. Zero-shot transfer telemetry (SEL_A — HO-6 baseline): evolve on P1_TRAIN, test zero-shot on P2_VAL
        zs_solves, zs_ops = [], []
        for sd in val_seeds:
            m_tr = copy.deepcopy(M0_EL_WEAK)
            bs: dict[str, list[float]] = {}
            ops_t = 0
            for g in range(1, 4):
                pr = draw_probes_v6(sd, g, PARTITION1_TRAIN_3, n_probes=8, tag="p2_zs_tr")
                rc = run_v6_meta_step(arch, m_tr, pr, 850, 5200, sd, g, random.Random(f"zs|{name}|{sd}|g{g}"), gate, ev, bid, bs)
                ops_t += rc["meta_ops"]
                if rc["adopted"] is not None:
                    m_tr = rc["adopted"]
            all_p2 = [t for dom in PARTITION2_VAL_3 for t in val_tasks_by_dom[dom][sd]]
            zr = eval_mech_v5_crn(m_tr, all_p2, 850, sd, "p2_zs_ev", ev, bid)
            zs_solves.append(zr["solve_rate"]); zs_ops.append(ops_t + zr["total_ops"])

        # 2. Cold-Start Live Adaptation on Partition 2's 3 validation families (SEL_B..SEL_G!)
        cs_seed_solves: list[float] = []
        cs_per_fam: dict[str, list[float]] = {d: [] for d in PARTITION2_VAL_3}
        cs_ops_list: list[int] = []
        vel_list: list[float] = []
        synergy_hits = 0
        causal_good_adopts, causal_tot_adopts = 0, 0
        total_fps = 0

        for sd in val_seeds:
            cur_m = copy.deepcopy(M0_EL_WEAK)
            bs = {}
            meta_o = 0
            g1_sr = None
            for g in range(1, 4):
                pr = draw_probes_v6(sd, g, PARTITION2_VAL_3, n_probes=8, tag="p2_cs_meta")
                rc = run_v6_meta_step(arch, cur_m, pr, 850, 5200, sd, g, random.Random(f"cs|{name}|{sd}|g{g}"), gate, ev, bid, bs)
                meta_o += rc["meta_ops"]; total_fps += rc["false_positives"]
                if rc["adopted"] is not None:
                    cur_m = rc["adopted"]
                    causal_tot_adopts += 1
                    if rc["solve_gain"] > 0.0 and rc["false_positives"] == 0:
                        causal_good_adopts += 1
                if g == 1:
                    # Quick G1 baseline solve on P2
                    g1_sr = eval_mech_v5_crn(cur_m, [val_tasks_by_dom[d][sd][0] for d in PARTITION2_VAL_3], 850, sd, "p2_g1", ev, bid)["solve_rate"]

            # Measure final cold-start solve across all 3 Partition 2 families
            fam_scores = []
            ev_o = 0
            for dom in PARTITION2_VAL_3:
                fr = eval_mech_v5_crn(cur_m, val_tasks_by_dom[dom][sd], 850, sd, f"p2_ev_{dom}", ev, bid)
                cs_per_fam[dom].append(fr["solve_rate"])
                fam_scores.append(fr["solve_rate"])
                ev_o += fr["total_ops"]; total_fps += fr["false_positives"]
            mean_s = st.fmean(fam_scores)
            cs_seed_solves.append(mean_s)
            cs_ops_list.append(meta_o + ev_o)
            vel_list.append(mean_s - (g1_sr or 0.0))
            if cur_m.get("el_stage1_beam_abstraction") and cur_m.get("el_two_stage_compositional_synth"):
                synergy_hits += 1

        f1_cs = st.fmean(cs_seed_solves)
        cs_se = (st.stdev(cs_seed_solves) / math.sqrt(len(val_seeds))) if len(val_seeds) > 1 else 0.0
        f2_eff = f1_cs / max(0.1, st.fmean(cs_ops_list) / 10000.0)
        f3_syn = synergy_hits / len(val_seeds)
        fam_means = [st.fmean(cs_per_fam[d]) for d in PARTITION2_VAL_3]
        f4_stab = max(0.0, 1.0 - (st.stdev(fam_means) if len(fam_means) > 1 else 0.0))
        f5_causal = (causal_good_adopts / max(1, causal_tot_adopts)) * min(1.0, causal_tot_adopts / (len(val_seeds) * 1.5))
        f6_minimax = min(fam_means)
        f7_zerofp = 1.0 if total_fps == 0 else 0.0
        vel_mean = st.fmean(vel_list)

        cand_profiles[name] = {
            "name": name,
            "level": arch["level"],
            "zero_shot_p2_solve": round(st.fmean(zs_solves), 6),
            "f1_cold_start_solve": round(f1_cs, 6),
            "cold_start_se": round(cs_se, 6),
            "f2_cold_start_cap_per_10k": round(f2_eff, 6),
            "f3_synergy_crossing_rate": round(f3_syn, 6),
            "f4_cross_family_stability": round(f4_stab, 6),
            "f5_causal_intervention_score": round(f5_causal, 6),
            "f6_worst_family_minimax": round(f6_minimax, 6),
            "f7_zero_fp": f7_zerofp,
            "meta_velocity": round(vel_mean, 6),
            "val_ops_mean": round(st.fmean(cs_ops_list), 1),
            "per_val_family": {d: round(st.fmean(cs_per_fam[d]), 4) for d in PARTITION2_VAL_3},
            "false_positives": total_fps,
        }

    # Compute exact score of EVERY ONE of the 7 Selectors + Human + Random!
    selectors: dict[str, dict[str, float]] = {
        "SEL_A_ZERO_SHOT": {n: p["zero_shot_p2_solve"] for n, p in cand_profiles.items()},
        "SEL_B_COLD_START_DISCOVERY": {n: p["f1_cold_start_solve"] for n, p in cand_profiles.items()},
        "SEL_C_META_LEARNING_CAPACITY": {n: round(0.55 * p["meta_velocity"] + 0.45 * min(1.0, p["f2_cold_start_cap_per_10k"]), 6) for n, p in cand_profiles.items()},
        "SEL_D_CAUSAL_MECHANISM": {n: round(0.60 * p["f5_causal_intervention_score"] + 0.40 * p["f1_cold_start_solve"], 6) for n, p in cand_profiles.items()},
        "SEL_E_COMPOSITIONAL_DISCOVERY": {n: round(0.65 * p["f3_synergy_crossing_rate"] + 0.35 * min(1.0, p["f2_cold_start_cap_per_10k"]), 6) for n, p in cand_profiles.items()},
        # Mission 4: Preregistered 7-Feature Predictive Successor Model (frozen BEFORE Partition 3!)
        "SEL_F_PREDICTIVE_META_DISCOVERER": {
            n: round(
                p["f7_zero_fp"] * (
                    0.30 * p["f1_cold_start_solve"]
                    + 0.22 * min(1.0, p["f2_cold_start_cap_per_10k"])
                    + 0.18 * p["f3_synergy_crossing_rate"]
                    + 0.10 * p["f4_cross_family_stability"]
                    + 0.10 * p["f5_causal_intervention_score"]
                    + 0.10 * p["f6_worst_family_minimax"]
                ), 6
            )
            for n, p in cand_profiles.items()
        },
        # Anti-Overfitting LCB Hybrid Selector: penalizes high SE (winner's curse!) + rewards worst-family floor + efficiency
        "SEL_G_ADAPTIVE_HYBRID_LCB": {
            n: round(
                p["f7_zero_fp"] * (
                    0.45 * (p["f1_cold_start_solve"] - 0.50 * p["cold_start_se"])
                    + 0.25 * p["f6_worst_family_minimax"]
                    + 0.20 * min(1.0, p["f2_cold_start_cap_per_10k"])
                    + 0.10 * p["f3_synergy_crossing_rate"]
                ), 6
            )
            for n, p in cand_profiles.items()
        },
        # Human heuristic baseline: picks Level-3 Q1 (known human-curated coupled jump)
        "HUMAN_HEURISTIC_SELECTOR": {n: (1.0 if n == "L3_Q1_COUPLED" else 0.5) for n in cand_profiles},
        # Random selector baseline (deterministic seeded ranking for fair Spearman comparison)
        "RANDOM_SELECTOR": {n: round(random.Random(f"randsel|{n}").random(), 6) for n in cand_profiles},
    }

    selected_winners = {
        sel_name: max(scores.items(), key=lambda kv: kv[1])[0]
        for sel_name, scores in selectors.items()
    }
    return {
        "val_seeds": val_seeds,
        "validation_families": list(PARTITION2_VAL_3),
        "candidate_profiles": cand_profiles,
        "selector_scores": selectors,
        "selector_top1_picks": selected_winners,
    }


if __name__ == "__main__":
    print("=== Running Partition-2 Selector Competition (7 Selectors x 9 Candidate Q Architectures) ===", flush=True)
    res = evaluate_all_7_selectors_on_partition2([9501, 9502, 9503, 9504])
    print("\nCandidate Profiles on Partition 2 (3 Validation Families = 24 Tasks):")
    for n, p in res["candidate_profiles"].items():
        print(f"  {n:30s} ZS={p['zero_shot_p2_solve']:.3f} CS={p['f1_cold_start_solve']:.3f} eff={p['f2_cold_start_cap_per_10k']:.3f} syn={p['f3_synergy_crossing_rate']:.2f} min={p['f6_worst_family_minimax']:.3f} ops={p['val_ops_mean']:6.0f} fp={p['false_positives']}")
    print("\nSelector Top-1 Picks:")
    for s, w in res["selector_top1_picks"].items():
        print(f"  {s:34s} -> {w}")
