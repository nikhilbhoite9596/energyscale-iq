"""Engine 2: Central Utility Plant (CUP), Calciner Thermal & High-Purity Chem/Gas Piping."""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any

from energyscale_iq.evidence_integrity import (
    ThresholdProvenance,
    build_evidence_record,
)

CUP_THERMAL_PROVENANCE = [
    ThresholdProvenance(
        metric="chilled_water_delta_t_min",
        limit_value=6.5,
        unit="degC",
        standard="ASHRAE 90.1 / Green Grid CUP Guide",
        revision="2022",
        owner="Mechanical / CUP Lead",
        rationale="Prevents low-delta-T syndrome and excessive parasitic pumping power.",
    ),
    ThresholdProvenance(
        metric="chem_pipe_max_velocity",
        limit_value=2.5,
        unit="m/s",
        standard="ASME B31.3 Process Piping",
        revision="2022",
        owner="Chemical & Gas Systems Lead",
        rationale="Limits erosion-corrosion and static charge buildup in high-purity process lines.",
    ),
    ThresholdProvenance(
        metric="calciner_waste_heat_recovery_target",
        limit_value=25.0,
        unit="%",
        standard="ISO 50001 Industrial Energy Management",
        revision="2018",
        owner="Thermal Process Engineering",
        rationale="Minimum flue-gas recuperation benchmark for commercial cathode calcination.",
    ),
]


@dataclass(frozen=True)
class CUPThermalInput:
    """Deterministic inputs for CUP cooling, calciner thermal duty, and chem/gas line hydraulics."""

    cooling_load_mw: float
    chw_supply_temp_c: float = 7.0
    chw_return_temp_c: float = 15.0
    chiller_unit_tons: float = 2500.0
    cycles_of_concentration: float = 5.0
    solid_feed_tph: float = 12.0
    solid_cp_kj_kg_k: float = 0.92
    calciner_inlet_c: float = 25.0
    calciner_target_c: float = 820.0
    endothermic_rxn_kj_kg: float = 410.0
    thermal_efficiency: float = 0.68
    waste_heat_recovery_frac: float = 0.30
    chem_flow_m3_hr: float = 120.0
    pipe_inner_diameter_mm: float = 154.0
    pipe_length_m: float = 240.0
    fluid_density_kg_m3: float = 1050.0
    fluid_viscosity_pa_s: float = 0.0012
    pipe_roughness_mm: float = 0.015

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def evaluate_cup_thermal(inp: CUPThermalInput) -> dict[str, Any]:
    """Run closed-loop CUP chilled-water, calciner thermal duty, and Darcy-Weisbach checks."""
    delta_t_c = inp.chw_return_temp_c - inp.chw_supply_temp_c
    if delta_t_c <= 0:
        raise ValueError("chw_return_temp_c must be greater than chw_supply_temp_c.")
    if inp.chiller_unit_tons <= 0 or inp.cycles_of_concentration <= 1.0:
        raise ValueError("chiller_unit_tons must be > 0 and cycles_of_concentration > 1.0.")
    if inp.pipe_inner_diameter_mm <= 0 or inp.pipe_length_m <= 0:
        raise ValueError("Pipe dimensions must be positive.")
    if not (0.0 < inp.thermal_efficiency <= 1.0):
        raise ValueError("thermal_efficiency must be in (0, 1.0].")
    if not (0.0 <= inp.waste_heat_recovery_frac <= 1.0):
        raise ValueError("waste_heat_recovery_frac must be in [0.0, 1.0].")
    if any(
        v < 0
        for v in (
            inp.cooling_load_mw,
            inp.solid_feed_tph,
            inp.chem_flow_m3_hr,
            inp.fluid_density_kg_m3,
        )
    ) or inp.fluid_viscosity_pa_s <= 0:
        raise ValueError("Load, flow, feed, density must be non-negative and viscosity > 0.")

    # 1. Central Utility Plant (CHW / Cooling Tower)
    cp_water = 4.186
    chw_mass_flow_kg_s = (inp.cooling_load_mw * 1000.0) / (cp_water * delta_t_c)
    chw_flow_gpm = (chw_mass_flow_kg_s / 998.0) * 15850.323
    cooling_tons = (inp.cooling_load_mw * 1000.0) / 3.51685
    active_chillers = math.ceil(cooling_tons / inp.chiller_unit_tons) if cooling_tons > 0 else 0
    total_chillers_n_plus_1 = active_chillers + 1 if active_chillers > 0 else 0

    delta_t_f = delta_t_c * 1.8
    evaporation_gpm = 0.00085 * chw_flow_gpm * delta_t_f
    blowdown_gpm = evaporation_gpm / (inp.cycles_of_concentration - 1.0)
    makeup_water_gpm = evaporation_gpm + blowdown_gpm

    # 2. Continuous Thermal / Calciner Energy Balance
    mass_rate_kg_s = (inp.solid_feed_tph * 1000.0) / 3600.0
    sensible_kw = mass_rate_kg_s * inp.solid_cp_kj_kg_k * (
        inp.calciner_target_c - inp.calciner_inlet_c
    )
    reaction_kw = mass_rate_kg_s * inp.endothermic_rxn_kj_kg
    net_process_thermal_mw = (sensible_kw + reaction_kw) / 1000.0
    gross_fuel_or_elec_mw = net_process_thermal_mw / inp.thermal_efficiency
    flue_and_shell_loss_mw = gross_fuel_or_elec_mw - net_process_thermal_mw
    recovered_heat_mw = flue_and_shell_loss_mw * inp.waste_heat_recovery_frac
    effective_thermal_mw = gross_fuel_or_elec_mw - recovered_heat_mw

    # 3. High-Purity Chemical / Gas Header Hydraulics (Darcy-Weisbach + Swamee-Jain)
    d_m = inp.pipe_inner_diameter_mm / 1000.0
    area_m2 = math.pi * (d_m**2) / 4.0
    q_m3_s = inp.chem_flow_m3_hr / 3600.0
    velocity_m_s = q_m3_s / area_m2
    reynolds = (inp.fluid_density_kg_m3 * velocity_m_s * d_m) / inp.fluid_viscosity_pa_s

    if reynolds <= 0:
        friction_factor = 0.0
    elif reynolds < 2300.0:
        friction_factor = 64.0 / reynolds
    else:
        rel_roughness = (inp.pipe_roughness_mm / 1000.0) / d_m
        friction_factor = 0.25 / (
            math.log10((rel_roughness / 3.7) + (5.74 / (reynolds**0.9))) ** 2
        )

    pressure_drop_pa = (
        friction_factor
        * (inp.pipe_length_m / d_m)
        * 0.5
        * inp.fluid_density_kg_m3
        * (velocity_m_s**2)
    )
    pressure_drop_bar = pressure_drop_pa / 1e5
    hydraulic_pump_kw = (pressure_drop_pa * q_m3_s) / 1000.0

    findings: list[str] = []
    gate_status = "PASS"

    if delta_t_c < 6.5:
        gate_status = "WARN"
        findings.append(
            f"Low CHW delta-T ({delta_t_c:.1f}°C < 6.5°C ASHRAE benchmark) increases pumping energy."
        )

    if velocity_m_s > 2.5:
        gate_status = "FAIL"
        findings.append(
            f"Chemical header velocity {velocity_m_s:.2f} m/s exceeds 2.5 m/s ASME B31.3 limit; "
            "upsize pipe diameter to prevent erosion/static buildup."
        )

    if inp.solid_feed_tph > 0 and inp.waste_heat_recovery_frac < 0.25:
        gate_status = "WARN" if gate_status == "PASS" else gate_status
        findings.append(
            f"Calciner waste-heat recovery ({inp.waste_heat_recovery_frac * 100:.0f}%) is below "
            "25% ISO 50001 target."
        )

    if not findings:
        findings.append(
            f"CUP & thermal checks PASS: {total_chillers_n_plus_1} chillers (N+1), "
            f"{effective_thermal_mw:.2f} MW net calciner duty, {velocity_m_s:.2f} m/s chem velocity."
        )

    outputs = {
        "gate_status": gate_status,
        "chw_delta_t_c": round(delta_t_c, 2),
        "chw_flow_gpm": round(chw_flow_gpm, 1),
        "cooling_tons": round(cooling_tons, 1),
        "active_chillers": active_chillers,
        "total_chillers_n_plus_1": total_chillers_n_plus_1,
        "evaporation_gpm": round(evaporation_gpm, 1),
        "blowdown_gpm": round(blowdown_gpm, 1),
        "makeup_water_gpm": round(makeup_water_gpm, 1),
        "net_process_thermal_mw": round(net_process_thermal_mw, 3),
        "gross_fuel_or_elec_mw": round(gross_fuel_or_elec_mw, 3),
        "recovered_heat_mw": round(recovered_heat_mw, 3),
        "effective_thermal_mw": round(effective_thermal_mw, 3),
        "chem_velocity_m_s": round(velocity_m_s, 3),
        "reynolds_number": round(reynolds, 1),
        "friction_factor": round(friction_factor, 5),
        "pressure_drop_bar": round(pressure_drop_bar, 4),
        "hydraulic_pump_kw": round(hydraulic_pump_kw, 3),
        "findings": findings,
    }

    evidence = build_evidence_record(
        engine="cup_thermal",
        inputs=inp.to_dict(),
        outputs=outputs,
        provenance=CUP_THERMAL_PROVENANCE,
        version="1.1.0",
    )
    return {"inputs": inp.to_dict(), "outputs": outputs, "evidence": evidence.to_dict()}
