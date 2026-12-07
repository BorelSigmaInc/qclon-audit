"""Aggregated scientific evaluation report with precise measurements."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from app.core.bv import run_bv
from app.core.config import settings
from app.core.nocloning import (
    NoCloningViolation,
    exact_clone,
    ket0,
    linearity_contradiction_demo,
    monte_carlo_attack,
    unknown_nonorthogonal_state,
)
from app.core.qprotocols import (
    adversary_information_proxy,
    approximate_clone_fidelity,
    chsh_bell_test,
    finite_key_bb84_estimate,
    helstrom_discrimination,
)


def _f(x: float, n: int = 6) -> float:
    return float(f"{float(x):.{n}f}")


def build_scientific_dossier(seed: int = 11) -> dict[str, Any]:
    """Run the core evaluation battery and return a structured dossier."""
    generated_at = datetime.now(timezone.utc).isoformat()

    mc = monte_carlo_attack(n=128, trials=40, strategy="random", seed=seed)
    qber_mean = float(mc.get("qber_mean", 0.0))
    bh = approximate_clone_fidelity(samples=32, seed=seed)
    helstrom = helstrom_discrimination()
    chsh = chsh_bell_test(shots=2048, seed=seed)
    bv = run_bv(secret="1011", shots=2048, noise_level=0.0)
    finite = finite_key_bb84_estimate(n_sifted=128, qber=qber_mean)
    info = adversary_information_proxy(qber_mean)
    linearity = linearity_contradiction_demo()

    orthogonal = exact_clone(ket0())
    unknown_error = None
    try:
        exact_clone(unknown_nonorthogonal_state(seed=seed))
        unknown_ok = True
    except NoCloningViolation as exc:
        unknown_ok = False
        unknown_error = str(exc)

    measurements = {
        "intercept_resend_monte_carlo": {
            "n_photons": mc.get("n_photons", 128),
            "trials": mc.get("trials", 40),
            "strategy": "random",
            "qber_mean": _f(qber_mean, 6),
            "qber_std": _f(mc.get("qber_std", 0.0), 6),
            "qber_p05": _f(mc.get("qber_p05", 0.0), 6),
            "qber_p50": _f(mc.get("qber_p50", 0.0), 6),
            "qber_p95": _f(mc.get("qber_p95", 0.0), 6),
            "alarm_rate": _f(mc.get("alarm_rate", 0.0), 6),
            "abort_threshold": _f(settings.qber_alarm_threshold, 4),
            "asymptotic_expectation": 0.25,
            "histogram": mc.get("histogram") or [],
        },
        "buzek_hillery_cloner": {
            "samples": bh["samples"],
            "mean_copy_fidelity": _f(bh["mean_copy_fidelity"], 6),
            "std": _f(bh["std"], 6),
            "p05": _f(bh["p05"], 6),
            "p95": _f(bh["p95"], 6),
            "analytic_ceiling": _f(bh["analytic_ceiling"], 6),
            "gap_to_ceiling": _f(abs(bh["mean_copy_fidelity"] - bh["analytic_ceiling"]), 6),
            "exact_cloning_permitted": False,
        },
        "helstrom_discrimination": {
            "state_overlap": _f(helstrom["state_overlap"], 6),
            "prior_0": _f(helstrom["prior_0"], 6),
            "optimal_success_probability": _f(helstrom["optimal_success_probability"], 6),
            "minimum_error_probability": _f(helstrom["minimum_error_probability"], 6),
        },
        "chsh_bell_test": {
            "shots_per_setting": chsh["shots_per_setting"],
            "correlators": {k: _f(v, 6) for k, v in chsh["correlators"].items()},
            "S_CHSH": _f(chsh["S_CHSH"], 6),
            "classical_bound": 2.0,
            "tsirelson_bound": _f(chsh["tsirelson_bound"], 6),
            "violates_local_realism": bool(chsh["violates_local_realism"]),
        },
        "bernstein_vazirani": {
            "secret": "1011",
            "measured": bv.measured,
            "success": bool(bv.success),
            "success_probability": _f(bv.success_probability, 6),
            "shots": bv.shots,
            "noise_level": 0.0,
            "noise_meta": bv.noise,
        },
        "finite_key_proxy": {
            "n_sifted": finite["n_sifted"],
            "observed_qber": _f(finite["observed_qber"], 6),
            "failure_probability_epsilon": finite["failure_probability_epsilon"],
            "hoeffding_delta": _f(finite["hoeffding_delta"], 6),
            "phase_error_upper_bound": _f(finite["phase_error_upper_bound"], 6),
            "binary_entropy_qber": _f(finite["binary_entropy_qber"], 6),
            "secret_key_rate_lower_proxy": _f(finite["secret_key_rate_lower_proxy"], 6),
            "positive_rate": bool(finite["positive_rate"]),
        },
        "information_proxies": {
            "mutual_information_AB_proxy": _f(info["mutual_information_AB_proxy"], 6),
            "holevo_AE_proxy": _f(info["holevo_AE_proxy"], 6),
            "devetak_winter_proxy": _f(info["devetak_winter_proxy"], 6),
        },
        "exact_clone_control": {
            "computational_basis_fidelity": 1.0,
            "computational_basis_permitted": True,
            "unknown_nonorthogonal_exact_clone_permitted": unknown_ok,
            "unknown_error": unknown_error,
            "orthogonal_label": orthogonal.label,
        },
        "linearity": linearity,
    }

    facts = [
        f"Intercept-resend mean QBER = {measurements['intercept_resend_monte_carlo']['qber_mean']} "
        f"(asymptotic expectation 0.250000; abort threshold {settings.qber_alarm_threshold:.4f}).",
        f"Alarm rate under random IR = {measurements['intercept_resend_monte_carlo']['alarm_rate']}.",
        f"Bužek–Hillery mean copy fidelity = {measurements['buzek_hillery_cloner']['mean_copy_fidelity']} "
        f"± {measurements['buzek_hillery_cloner']['std']} (ceiling 0.833333).",
        f"Helstrom optimal success probability = {measurements['helstrom_discrimination']['optimal_success_probability']} "
        f"at overlap {measurements['helstrom_discrimination']['state_overlap']}.",
        f"CHSH S = {measurements['chsh_bell_test']['S_CHSH']} "
        f"(classical 2; Tsirelson {measurements['chsh_bell_test']['tsirelson_bound']}).",
        f"Bernstein–Vazirani measured={measurements['bernstein_vazirani']['measured']} "
        f"with success_probability={measurements['bernstein_vazirani']['success_probability']}.",
        f"Finite-key secret-rate lower proxy = {measurements['finite_key_proxy']['secret_key_rate_lower_proxy']} "
        f"at n_sifted={measurements['finite_key_proxy']['n_sifted']}.",
        "Exact independent cloning of unknown non-orthogonal states is excluded.",
    ]

    return {
        "title": "MAER 1.0 Scientific Evaluation Report",
        "classification_marking": "RESEARCH EVALUATION ARTIFACT — NOT AN OPERATIONAL ACCREDITATION",
        "organization": "BorelSigma Inc.",
        "service": settings.app_name,
        "version": settings.app_version,
        "generated_at_utc": generated_at,
        "seed": seed,
        "host_public_base": "http://46.224.200.113:8443",
        "abstract": (
            "This report aggregates reproducible measurements from the MAER 1.0 evaluation "
            "service: intercept-resend disturbance on a BB84-style channel, Bužek–Hillery "
            "approximate cloning fidelity, Helstrom discrimination, CHSH correlators, "
            "Bernstein–Vazirani recovery, and finite-key rate proxies."
        ),
        "facts": facts,
        "measurements": measurements,
        "citations": [
            "Wootters & Zurek, Nature 299, 802 (1982)",
            "Dieks, Phys. Lett. A 92, 271 (1982)",
            "Bennett & Brassard, BB84 (1984)",
            "Bužek & Hillery, Phys. Rev. A 54, 1844 (1996)",
            "Bernstein & Vazirani, SIAM J. Comput. 26, 1411 (1997)",
            "Clauser, Horne, Shimony, Holt, Phys. Rev. Lett. 23, 880 (1969)",
            "Helstrom, Quantum Detection and Estimation Theory (1976)",
            "Devetak & Winter, Proc. R. Soc. A 461, 207 (2005)",
            "Scarani et al., Rev. Mod. Phys. 81, 1301 (2009)",
        ],
        "disclaimer": (
            "Values are simulation-backed research measurements. They do not constitute "
            "cryptographic accreditation of a physical quantum link."
        ),
    }


def dossier_to_markdown(dossier: dict[str, Any]) -> str:
    m = dossier["measurements"]
    lines = [
        f"# {dossier['title']}",
        "",
        f"**Marking:** {dossier['classification_marking']}",
        f"**Organization:** {dossier['organization']}",
        f"**Service:** {dossier['service']} v{dossier['version']}",
        f"**Generated (UTC):** {dossier['generated_at_utc']}",
        f"**Seed:** {dossier['seed']}",
        f"**Host:** {dossier['host_public_base']}",
        "",
        "## Abstract",
        dossier["abstract"],
        "",
        "## Measured facts",
    ]
    for i, fact in enumerate(dossier["facts"], 1):
        lines.append(f"{i}. {fact}")

    ir = m["intercept_resend_monte_carlo"]
    bh = m["buzek_hillery_cloner"]
    he = m["helstrom_discrimination"]
    ch = m["chsh_bell_test"]
    bv = m["bernstein_vazirani"]
    fk = m["finite_key_proxy"]
    info = m["information_proxies"]
    ex = m["exact_clone_control"]

    lines += [
        "",
        "## Precise measurements",
        "",
        "### 1. Intercept-resend Monte Carlo",
        f"- n_photons: `{ir['n_photons']}`",
        f"- trials: `{ir['trials']}`",
        f"- qber_mean: `{ir['qber_mean']}`",
        f"- qber_std: `{ir['qber_std']}`",
        f"- alarm_rate: `{ir['alarm_rate']}`",
        f"- abort_threshold: `{ir['abort_threshold']}`",
        f"- asymptotic_expectation: `{ir['asymptotic_expectation']}`",
        "",
        "### 2. Bužek–Hillery approximate cloner",
        f"- samples: `{bh['samples']}`",
        f"- mean_copy_fidelity: `{bh['mean_copy_fidelity']}`",
        f"- std: `{bh['std']}`",
        f"- p05: `{bh['p05']}`",
        f"- p95: `{bh['p95']}`",
        f"- analytic_ceiling: `{bh['analytic_ceiling']}`",
        f"- gap_to_ceiling: `{bh['gap_to_ceiling']}`",
        "",
        "### 3. Helstrom discrimination",
        f"- state_overlap: `{he['state_overlap']}`",
        f"- optimal_success_probability: `{he['optimal_success_probability']}`",
        f"- minimum_error_probability: `{he['minimum_error_probability']}`",
        "",
        "### 4. CHSH Bell test",
        f"- shots_per_setting: `{ch['shots_per_setting']}`",
        f"- S_CHSH: `{ch['S_CHSH']}`",
        f"- classical_bound: `{ch['classical_bound']}`",
        f"- tsirelson_bound: `{ch['tsirelson_bound']}`",
        f"- violates_local_realism: `{ch['violates_local_realism']}`",
    ]
    for k, v in ch["correlators"].items():
        lines.append(f"- correlator {k}: `{v}`")

    lines += [
        "",
        "### 5. Bernstein–Vazirani",
        f"- secret: `{bv['secret']}`",
        f"- measured: `{bv['measured']}`",
        f"- success_probability: `{bv['success_probability']}`",
        f"- shots: `{bv['shots']}`",
        f"- noise_level: `{bv['noise_level']}`",
        "",
        "### 6. Finite-key proxy",
        f"- n_sifted: `{fk['n_sifted']}`",
        f"- observed_qber: `{fk['observed_qber']}`",
        f"- hoeffding_delta: `{fk['hoeffding_delta']}`",
        f"- phase_error_upper_bound: `{fk['phase_error_upper_bound']}`",
        f"- binary_entropy_qber: `{fk['binary_entropy_qber']}`",
        f"- secret_key_rate_lower_proxy: `{fk['secret_key_rate_lower_proxy']}`",
        f"- epsilon: `{fk['failure_probability_epsilon']}`",
        "",
        "### 7. Information proxies (from mean QBER)",
        f"- I(A:B) proxy: `{info['mutual_information_AB_proxy']}`",
        f"- Holevo AE proxy: `{info['holevo_AE_proxy']}`",
        f"- Devetak–Winter proxy: `{info['devetak_winter_proxy']}`",
        "",
        "### 8. Exact-clone control",
        f"- computational_basis_permitted: `{ex['computational_basis_permitted']}`",
        f"- computational_basis_fidelity: `{ex['computational_basis_fidelity']}`",
        f"- unknown_nonorthogonal_exact_clone_permitted: `{ex['unknown_nonorthogonal_exact_clone_permitted']}`",
        f"- unknown_error: `{ex['unknown_error']}`",
        "",
        "## Citations",
    ]
    for c in dossier["citations"]:
        lines.append(f"- {c}")
    lines += ["", "## Disclaimer", dossier["disclaimer"], ""]
    return "\n".join(lines)
