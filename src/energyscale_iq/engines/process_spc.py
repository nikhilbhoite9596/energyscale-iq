"""Engine 4: Continuous-Process Ramp, Lot Traveler Validation & SPC Upset Triage."""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any

from energyscale_iq.evidence_integrity import (
    ThresholdProvenance,
    build_evidence_record,
)

PROCESS_SPC_PROVENANCE = [
    ThresholdProvenance(
        metric="minimum_hvm_cpk",
        limit_value=1.33,
        unit="index",
        standard="AIAG SPC 2nd Edition / IATF 16949",
        revision="2023",
        owner="Process & Yield Engineering Lead",
        rationale="Minimum process capability required to graduate from pilot to HVM steady state.",
    ),
    ThresholdProvenance(
        metric="western_electric_rules",
        limit_value="Rules 1-4",
        unit="control_rules",
        standard="Western Electric Statistical Quality Control Handbook",
        revision="Canonical",
        owner="Statistical Process Control Team",
        rationale="Detects special-cause drift before out-of-spec scrap reaches downstream cell build.",
    ),
]


@dataclass(frozen=True)
class ProcessSPCInput:
    """Deterministic inputs for continuous chemical/thermal/fab process SPC and traveler check."""

    parameter_name: str
    unit: str
    lsl: float
    usl: float
    target: float
    measurements: list[float]
    traveler_lot_id: str = "LOT-CAT-2026-001"
    calciner_zone_drift_c: float = 0.0
    filtration_dp_bar: float = 1.2
    filtration_dp_limit_bar: float = 2.5

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _detect_western_electric(values: list[float], mean: float, std: float) -> list[dict[str, Any]]:
    """Evaluate Western Electric Rules 1-4 on an ordered run chart."""
    if std <= 0:
        return []

    violations: list[dict[str, Any]] = []
    z_scores = [(x - mean) / std for x in values]

    r1_idx = [i for i, z in enumerate(z_scores) if abs(z) > 3.0]
    if r1_idx:
        violations.append(
            {
                "rule": "WE-1",
                "description": "Single point beyond ±3σ control limit",
                "indices": r1_idx,
            }
        )

    r2_idx: list[int] = []
    for i in range(len(z_scores) - 2):
        window = z_scores[i : i + 3]
        if sum(1 for z in window if z > 2.0) >= 2 or sum(1 for z in window if z < -2.0) >= 2:
            r2_idx.append(i + 2)
    if r2_idx:
        violations.append(
            {
                "rule": "WE-2",
                "description": "2 of 3 consecutive points beyond ±2σ on same side",
                "indices": r2_idx,
            }
        )

    r3_idx: list[int] = []
    for i in range(len(z_scores) - 4):
        window = z_scores[i : i + 5]
        if sum(1 for z in window if z > 1.0) >= 4 or sum(1 for z in window if z < -1.0) >= 4:
            r3_idx.append(i + 4)
    if r3_idx:
        violations.append(
            {
                "rule": "WE-3",
                "description": "4 of 5 consecutive points beyond ±1σ on same side",
                "indices": r3_idx,
            }
        )

    r4_idx: list[int] = []
    for i in range(len(z_scores) - 7):
        window = z_scores[i : i + 8]
        if all(z > 0 for z in window) or all(z < 0 for z in window):
            r4_idx.append(i + 7)
    if r4_idx:
        violations.append(
            {
                "rule": "WE-4",
                "description": "8 consecutive points on same side of centerline (mean shift)",
                "indices": r4_idx,
            }
        )

    return violations


def evaluate_process_spc(inp: ProcessSPCInput) -> dict[str, Any]:
    """Compute Cp/Cpk, Western Electric rules, OOS count, and advisory RCA triage actions."""
    if inp.usl <= inp.lsl:
        raise ValueError("usl must be strictly greater than lsl.")
    if len(inp.measurements) < 5:
        raise ValueError("At least 5 measurements are required for SPC capability analysis.")

    n = len(inp.measurements)
    mean = sum(inp.measurements) / n
    variance = sum((x - mean) ** 2 for x in inp.measurements) / (n - 1)
    std = math.sqrt(variance)

    if std == 0:
        cp = 999.0
        # Zero-variance constant signal outside spec limits must report 0.0 capability, not 999.0
        cpk = 999.0 if (inp.lsl <= mean <= inp.usl) else 0.0
    else:
        cp = (inp.usl - inp.lsl) / (6.0 * std)
        cpk = min((inp.usl - mean) / (3.0 * std), (mean - inp.lsl) / (3.0 * std))

    ucl = mean + 3.0 * std
    lcl = mean - 3.0 * std
    oos_indices = [i for i, x in enumerate(inp.measurements) if x < inp.lsl or x > inp.usl]
    yield_pct = ((n - len(oos_indices)) / n) * 100.0
    we_violations = _detect_western_electric(inp.measurements, mean, std)

    triage_actions: list[dict[str, str]] = []
    if oos_indices:
        triage_actions.append(
            {
                "priority": "P0_CONTAINMENT",
                "trigger": f"{len(oos_indices)} out-of-spec measurement(s) on {inp.traveler_lot_id}",
                "action": (
                    "Quarantine suspect lot material and halt downstream blending/cell transfer "
                    "pending MRB disposition."
                ),
            }
        )

    if abs(inp.calciner_zone_drift_c) > 8.0:
        triage_actions.append(
            {
                "priority": "P1_THERMAL_RCA",
                "trigger": f"Calciner zone drift {inp.calciner_zone_drift_c:+.1f}°C (> ±8°C band)",
                "action": (
                    "Inspect rotary kiln burner PID loop, thermocouple calibration, and feed "
                    "moisture content; verify waste-heat damper stability."
                ),
            }
        )

    if inp.filtration_dp_bar > inp.filtration_dp_limit_bar:
        triage_actions.append(
            {
                "priority": "P1_FILTRATION_RCA",
                "trigger": (
                    f"Filtration ΔP {inp.filtration_dp_bar:.2f} bar exceeds "
                    f"{inp.filtration_dp_limit_bar:.2f} bar limit"
                ),
                "action": (
                    "Initiate filter-cloth backwash/changeover and check upstream precipitation "
                    "particle-size D50 distribution for fine-slurry blinding."
                ),
            }
        )

    if we_violations:
        rule_names = ", ".join(v["rule"] for v in we_violations)
        triage_actions.append(
            {
                "priority": "P2_SPC_DRIFT",
                "trigger": f"Western Electric special-cause signal ({rule_names})",
                "action": (
                    "Audit recent raw-material lot changeover, control narrative setpoint edits, "
                    "and inline metrology calibration offset."
                ),
            }
        )

    if oos_indices or (cpk < 1.0) or inp.filtration_dp_bar > inp.filtration_dp_limit_bar:
        gate_status = "FAIL"
        ramp_readiness = "HOLD_CONTAINMENT"
    elif cpk < 1.33 or we_violations or abs(inp.calciner_zone_drift_c) > 8.0:
        gate_status = "WARN"
        ramp_readiness = "PILOT_MONITORING"
    else:
        gate_status = "PASS"
        ramp_readiness = "HVM_READY"
        triage_actions.append(
            {
                "priority": "NOMINAL",
                "trigger": f"Cpk {cpk:.2f} >= 1.33 with zero OOS or special-cause signals",
                "action": "Maintain standard inline SPC cadence and release lot to next operation.",
            }
        )

    outputs = {
        "gate_status": gate_status,
        "ramp_readiness": ramp_readiness,
        "traveler_lot_id": inp.traveler_lot_id,
        "parameter_name": inp.parameter_name,
        "unit": inp.unit,
        "sample_count": n,
        "mean": round(mean, 4),
        "std_dev": round(std, 4),
        "cp": round(cp, 3),
        "cpk": round(cpk, 3),
        "ucl": round(ucl, 4),
        "lcl": round(lcl, 4),
        "oos_count": len(oos_indices),
        "oos_indices": oos_indices,
        "first_pass_yield_pct": round(yield_pct, 2),
        "western_electric_violations": we_violations,
        "triage_actions": triage_actions,
    }

    evidence = build_evidence_record(
        engine="process_spc",
        inputs=inp.to_dict(),
        outputs=outputs,
        provenance=PROCESS_SPC_PROVENANCE,
        version="1.1.0",
    )
    return {"inputs": inp.to_dict(), "outputs": outputs, "evidence": evidence.to_dict()}
