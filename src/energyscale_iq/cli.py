"""Command-line interface for EnergyScale IQ deterministic verification."""

from __future__ import annotations

import argparse
import json
import sys

from energyscale_iq.engines.cup_thermal import CUPThermalInput, evaluate_cup_thermal
from energyscale_iq.engines.ifc_governance import (
    DesignPackage,
    MOCRequest,
    evaluate_ifc_governance,
    propagate_moc,
)
from energyscale_iq.engines.power_bess import PowerBESSInput, evaluate_power_bess
from energyscale_iq.engines.process_spc import ProcessSPCInput, evaluate_process_spc
from energyscale_iq.scenarios import get_scenarios


def run_scenario(scenario_id: str) -> dict:
    scenarios = get_scenarios()
    if scenario_id not in scenarios:
        raise ValueError(f"Unknown scenario '{scenario_id}'. Choose from: {list(scenarios)}")

    sc = scenarios[scenario_id]
    packages = [DesignPackage(**p) for p in sc["ifc_packages"]]
    return {
        "scenario": sc["name"],
        "power_bess": evaluate_power_bess(PowerBESSInput(**sc["power_bess"])),
        "cup_thermal": evaluate_cup_thermal(CUPThermalInput(**sc["cup_thermal"])),
        "ifc_governance": evaluate_ifc_governance(packages),
        "moc_impact": propagate_moc(packages, MOCRequest(**sc["sample_moc"])),
        "process_spc": evaluate_process_spc(ProcessSPCInput(**sc["process_spc"])),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="energyscale-iq",
        description="EnergyScale IQ — Deterministic Power, CUP, KO-to-IFC & Process SPC Workbench",
    )
    parser.add_argument(
        "--scenario",
        default="terafab_grimes_county",
        help="Scenario ID to evaluate (default: terafab_grimes_county)",
    )
    parser.add_argument("--list", action="store_true", help="List available scenarios")
    parser.add_argument("--json", action="store_true", help="Emit full canonical JSON output")

    args = parser.parse_args(argv)
    scenarios = get_scenarios()
    if args.list:
        for sid, sc in scenarios.items():
            print(f"{sid}: {sc['name']}")
        return 0

    result = run_scenario(args.scenario)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"=== EnergyScale IQ v1.0 | {result['scenario']} ===")
        print(
            f"[Power & BESS]   {result['power_bess']['outputs']['gate_status']} | "
            f"Load: {result['power_bess']['outputs']['total_real_mw']} MW | "
            f"BESS Blocks: {result['power_bess']['outputs']['bess_blocks_required']} | "
            f"SHA-256: {result['power_bess']['evidence']['combined_sha256'][:12]}"
        )
        print(
            f"[CUP & Thermal]  {result['cup_thermal']['outputs']['gate_status']} | "
            f"Chillers (N+1): {result['cup_thermal']['outputs']['total_chillers_n_plus_1']} | "
            f"Calciner Net: {result['cup_thermal']['outputs']['effective_thermal_mw']} MW | "
            f"Chem Vel: {result['cup_thermal']['outputs']['chem_velocity_m_s']} m/s"
        )
        print(
            f"[KO->IFC Gate]   {result['ifc_governance']['outputs']['gate_status']} | "
            f"Critical Path: {' -> '.join(result['ifc_governance']['outputs']['critical_path'])} "
            f"({result['ifc_governance']['outputs']['project_duration_days']}d) | "
            f"Blockers: {result['ifc_governance']['outputs']['blocked_packages_count']}"
        )
        print(
            f"[MOC Impact]     {result['moc_impact']['outputs']['moc_id']} | "
            f"Slip: +{result['moc_impact']['outputs']['schedule_slip_days']}d | "
            f"Cost: +${result['moc_impact']['outputs']['cost_delta_musd']}M"
        )
        print(
            f"[Process SPC]    {result['process_spc']['outputs']['gate_status']} | "
            f"Cpk: {result['process_spc']['outputs']['cpk']} | "
            f"Yield: {result['process_spc']['outputs']['first_pass_yield_pct']}% | "
            f"Readiness: {result['process_spc']['outputs']['ramp_readiness']}"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
