"""Engine 1: Deterministic Industrial Power Generation & BESS Microgrid Sizing."""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any

from energyscale_iq.evidence_integrity import (
    ThresholdProvenance,
    build_evidence_record,
)

POWER_BESS_PROVENANCE = [
    ThresholdProvenance(
        metric="continuous_switchgear_loading",
        limit_value=80.0,
        unit="%",
        standard="NEC Article 215 / IEEE C37.20",
        revision="2023",
        owner="Electrical Infrastructure Lead",
        rationale="Continuous load derating ceiling on primary switchgear and feeders.",
    ),
    ThresholdProvenance(
        metric="bess_max_c_rate",
        limit_value=0.5,
        unit="C",
        standard="NFPA 855 / IEEE 1547",
        revision="2023",
        owner="Energy Storage Engineering",
        rationale="Utility-scale LFP BESS thermal stability and warranty C-rate envelope.",
    ),
    ThresholdProvenance(
        metric="ambient_transformer_derating",
        limit_value=40.0,
        unit="degC",
        standard="IEEE C57.91",
        revision="2011",
        owner="Substation Engineering",
        rationale="Texas summer ambient above 40°C requires 0.75%/°C oil-cooled transformer derating.",
    ),
]


@dataclass(frozen=True)
class PowerBESSInput:
    """Deterministic inputs for industrial site power & BESS microgrid sizing."""

    critical_process_mw: float
    cup_utility_mw: float
    compute_whitespace_mw: float
    auxiliary_mw: float = 5.0
    power_factor: float = 0.92
    redundancy_scheme: str = "N+1"  # "N", "N+1", "N+2"
    substation_bay_mva: float = 50.0
    utility_interconnect_mw: float = 180.0
    onsite_prime_gen_mw: float = 40.0
    ambient_temp_c: float = 43.0
    ride_through_hours: float = 2.0
    bess_block_mwh: float = 3.9  # Megapack-class 2XL block nameplate MWh
    bess_round_trip_eff: float = 0.88
    bess_usable_dod: float = 0.90
    bess_eol_retention: float = 0.85

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def evaluate_power_bess(inp: PowerBESSInput) -> dict[str, Any]:
    """Run deterministic load-flow, transformer derating, and BESS ride-through sizing."""
    if inp.power_factor <= 0 or inp.power_factor > 1.0:
        raise ValueError("power_factor must be in (0, 1.0].")
    if inp.substation_bay_mva <= 0 or inp.bess_block_mwh <= 0:
        raise ValueError("substation_bay_mva and bess_block_mwh must be positive.")
    if inp.redundancy_scheme not in {"N", "N+1", "N+2"}:
        raise ValueError("redundancy_scheme must be 'N', 'N+1', or 'N+2'.")
    if any(
        v < 0
        for v in (
            inp.critical_process_mw,
            inp.cup_utility_mw,
            inp.compute_whitespace_mw,
            inp.auxiliary_mw,
            inp.utility_interconnect_mw,
            inp.onsite_prime_gen_mw,
            inp.ride_through_hours,
        )
    ):
        raise ValueError("Power and duration inputs must be non-negative.")

    total_real_mw = (
        inp.critical_process_mw
        + inp.cup_utility_mw
        + inp.compute_whitespace_mw
        + inp.auxiliary_mw
    )
    apparent_mva = total_real_mw / inp.power_factor

    # IEEE C57.91 simplified ambient derating above 40°C (0.75% per °C)
    temp_excess_c = max(0.0, inp.ambient_temp_c - 40.0)
    ambient_derate_factor = max(0.70, 1.0 - 0.0075 * temp_excess_c)
    effective_bay_mva = inp.substation_bay_mva * ambient_derate_factor * 0.80  # 80% continuous rule

    active_bays_required = math.ceil(apparent_mva / effective_bay_mva) if apparent_mva > 0 else 0
    redundant_bays = {"N": 0, "N+1": 1, "N+2": 2}[inp.redundancy_scheme]
    total_bays_required = active_bays_required + redundant_bays
    installed_firm_mva = active_bays_required * effective_bay_mva
    bay_utilization_pct = (
        (apparent_mva / (active_bays_required * inp.substation_bay_mva * ambient_derate_factor))
        * 100.0
        if active_bays_required > 0
        else 0.0
    )

    # Supply & islanding margin
    total_supply_mw = inp.utility_interconnect_mw + inp.onsite_prime_gen_mw
    supply_margin_mw = total_supply_mw - total_real_mw
    supply_margin_pct = (supply_margin_mw / total_real_mw * 100.0) if total_real_mw > 0 else 100.0

    # BESS sizing for critical ride-through (process + compute + CUP)
    critical_ride_through_mw = (
        inp.critical_process_mw + inp.compute_whitespace_mw + inp.cup_utility_mw
    )
    net_energy_needed_mwh = critical_ride_through_mw * inp.ride_through_hours
    usable_factor = inp.bess_round_trip_eff * inp.bess_usable_dod * inp.bess_eol_retention
    if usable_factor <= 0:
        raise ValueError("BESS efficiency, DoD, and EOL retention must be positive.")

    gross_bess_mwh_required = net_energy_needed_mwh / usable_factor
    bess_blocks_required = math.ceil(gross_bess_mwh_required / inp.bess_block_mwh)
    installed_bess_mwh = bess_blocks_required * inp.bess_block_mwh
    effective_c_rate = (
        critical_ride_through_mw / installed_bess_mwh if installed_bess_mwh > 0 else 0.0
    )

    # Infrastructure Overhead Factor (Facility PUE analog for industrial + compute sites)
    productive_mw = inp.critical_process_mw + inp.compute_whitespace_mw
    site_overhead_ratio = (total_real_mw / productive_mw) if productive_mw > 0 else 0.0

    findings: list[str] = []
    gate_status = "PASS"

    if supply_margin_mw < 0:
        gate_status = "FAIL"
        findings.append(
            f"Supply deficit of {abs(supply_margin_mw):.2f} MW: total site load "
            f"({total_real_mw:.2f} MW) exceeds interconnect + prime gen ({total_supply_mw:.2f} MW)."
        )
    elif supply_margin_pct < 10.0:
        gate_status = "WARN"
        findings.append(
            f"Thin power reserve margin ({supply_margin_pct:.1f}% < 10.0% target); "
            "add utility capacity or on-site generation before IFB release."
        )

    if effective_c_rate > 0.50:
        gate_status = "FAIL" if gate_status != "FAIL" else gate_status
        findings.append(
            f"BESS discharge rate {effective_c_rate:.2f}C exceeds 0.50C LFP thermal envelope "
            "(NFPA 855); increase block count or split ride-through load."
        )

    if bay_utilization_pct > 80.0:
        gate_status = "WARN" if gate_status == "PASS" else gate_status
        findings.append(
            f"Active transformer bay loading ({bay_utilization_pct:.1f}%) exceeds 80% continuous "
            "duty rule under ambient derating."
        )

    if not findings:
        findings.append(
            f"All power & BESS checks PASS: {supply_margin_mw:.1f} MW reserve margin, "
            f"{total_bays_required} bays ({inp.redundancy_scheme}), and {bess_blocks_required} "
            f"BESS blocks at {effective_c_rate:.2f}C."
        )

    outputs = {
        "gate_status": gate_status,
        "total_real_mw": round(total_real_mw, 3),
        "apparent_mva": round(apparent_mva, 3),
        "ambient_derate_factor": round(ambient_derate_factor, 4),
        "effective_bay_mva": round(effective_bay_mva, 3),
        "active_bays_required": active_bays_required,
        "total_bays_required": total_bays_required,
        "installed_firm_mva": round(installed_firm_mva, 3),
        "bay_utilization_pct": round(bay_utilization_pct, 2),
        "total_supply_mw": round(total_supply_mw, 3),
        "supply_margin_mw": round(supply_margin_mw, 3),
        "supply_margin_pct": round(supply_margin_pct, 2),
        "net_energy_needed_mwh": round(net_energy_needed_mwh, 3),
        "gross_bess_mwh_required": round(gross_bess_mwh_required, 3),
        "bess_blocks_required": bess_blocks_required,
        "installed_bess_mwh": round(installed_bess_mwh, 3),
        "effective_c_rate": round(effective_c_rate, 3),
        "site_overhead_ratio": round(site_overhead_ratio, 3),
        "findings": findings,
    }

    evidence = build_evidence_record(
        engine="power_bess",
        inputs=inp.to_dict(),
        outputs=outputs,
        provenance=POWER_BESS_PROVENANCE,
    )
    return {"inputs": inp.to_dict(), "outputs": outputs, "evidence": evidence.to_dict()}
