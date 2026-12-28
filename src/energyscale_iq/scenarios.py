"""Curated reference engineering scenarios covering Terafab EPM, Cathode Ramp, and BESS MOC."""

from __future__ import annotations

from typing import Any

from energyscale_iq.engines.cup_thermal import CUPThermalInput
from energyscale_iq.engines.ifc_governance import DesignPackage, MOCRequest
from energyscale_iq.engines.power_bess import PowerBESSInput
from energyscale_iq.engines.process_spc import ProcessSPCInput


def get_scenarios() -> dict[str, dict[str, Any]]:
    """Return canonical reference scenarios ready for API, CLI, and static workbench."""
    terafab_packages = [
        DesignPackage(
            pkg_id="PKG-CIV-01",
            title="Site Grading, Pad & Substation Foundations",
            discipline="Civil",
            current_stage="90%",
            target_stage="IFB",
            duration_days=28,
            dependencies=[],
            hazop_required=False,
            hazop_signed=False,
            open_hard_clashes=0,
            budget_musd=42.0,
        ),
        DesignPackage(
            pkg_id="PKG-PWR-02",
            title="180 MW Substation & 2XL BESS Microgrid Yard",
            discipline="Electrical",
            current_stage="60%",
            target_stage="90%",
            duration_days=35,
            dependencies=["PKG-CIV-01"],
            hazop_required=True,
            hazop_signed=True,
            open_hard_clashes=0,
            budget_musd=115.0,
        ),
        DesignPackage(
            pkg_id="PKG-CUP-03",
            title="Central Utility Plant (CHW, Cooling Towers & UPW)",
            discipline="Mechanical_CUP",
            current_stage="60%",
            target_stage="90%",
            duration_days=40,
            dependencies=["PKG-CIV-01"],
            hazop_required=False,
            hazop_signed=False,
            open_hard_clashes=0,
            budget_musd=88.5,
        ),
        DesignPackage(
            pkg_id="PKG-CHM-04",
            title="High-Purity Chemical, Gas & Scrubber Distribution",
            discipline="Chem_Gas",
            current_stage="90%",
            target_stage="IFB",
            duration_days=32,
            dependencies=["PKG-CUP-03"],
            hazop_required=True,
            hazop_signed=False,  # Deliberate realistic PSM blocker for panel demo
            open_hard_clashes=2,
            budget_musd=64.0,
        ),
        DesignPackage(
            pkg_id="PKG-CTL-05",
            title="Plant SCADA, EPMS & Safety Interlock Controls",
            discipline="Controls",
            current_stage="60%",
            target_stage="90%",
            duration_days=24,
            dependencies=["PKG-PWR-02", "PKG-CHM-04"],
            hazop_required=True,
            hazop_signed=True,
            open_hard_clashes=0,
            budget_musd=29.0,
        ),
    ]

    return {
        "terafab_grimes_county": {
            "id": "terafab_grimes_county",
            "name": "Terafab Grimes County — 180 MW Utility & IFB Gate",
            "summary": (
                "Greenfield semiconductor & energy campus scaling from 60%/90% to IFB release "
                "under 43°C Texas summer ambient with an open Chem/Gas HAZOP blocker."
            ),
            "power_bess": PowerBESSInput(
                critical_process_mw=62.0,
                cup_utility_mw=34.0,
                compute_whitespace_mw=58.0,
                auxiliary_mw=6.0,
                power_factor=0.92,
                redundancy_scheme="N+1",
                substation_bay_mva=50.0,
                utility_interconnect_mw=150.0,
                onsite_prime_gen_mw=40.0,
                ambient_temp_c=43.0,
                ride_through_hours=2.0,
                bess_block_mwh=3.9,
            ).to_dict(),
            "cup_thermal": CUPThermalInput(
                cooling_load_mw=52.0,
                chw_supply_temp_c=7.0,
                chw_return_temp_c=15.0,
                chiller_unit_tons=2500.0,
                cycles_of_concentration=5.0,
                solid_feed_tph=12.0,
                calciner_target_c=820.0,
                waste_heat_recovery_frac=0.30,
                chem_flow_m3_hr=120.0,
                pipe_inner_diameter_mm=154.0,
                pipe_length_m=240.0,
            ).to_dict(),
            "ifc_packages": [p.to_dict() for p in terafab_packages],
            "sample_moc": MOCRequest(
                moc_id="MOC-2026-042",
                title="Add +25 MW Compute & Calciner Redundancy Bay",
                origin_pkg_id="PKG-PWR-02",
                added_duration_days=14,
                cost_delta_musd=18.5,
                invalidates_hazop=True,
                reason="Revised Plan of Record increases peak power density and BESS yard footprint.",
            ).to_dict(),
            "process_spc": ProcessSPCInput(
                parameter_name="Cathode Residual Lithium",
                unit="wt%",
                lsl=0.10,
                usl=0.30,
                target=0.20,
                measurements=[
                    0.19, 0.21, 0.20, 0.22, 0.21, 0.23, 0.22, 0.24, 0.25, 0.24, 0.26, 0.25
                ],
                traveler_lot_id="LOT-CAT-TX-088",
                calciner_zone_drift_c=11.5,
                filtration_dp_bar=1.8,
                filtration_dp_limit_bar=2.5,
            ).to_dict(),
        },
        "austin_cathode_ramp": {
            "id": "austin_cathode_ramp",
            "name": "Austin Cathode Plant — Calciner & Filtration Ramp Upset",
            "summary": (
                "Commercial battery cathode line experiencing filtration differential-pressure "
                "spike and high-velocity chemical transfer header during pilot-to-HVM ramp."
            ),
            "power_bess": PowerBESSInput(
                critical_process_mw=45.0,
                cup_utility_mw=18.0,
                compute_whitespace_mw=4.0,
                auxiliary_mw=3.0,
                power_factor=0.94,
                redundancy_scheme="N+1",
                substation_bay_mva=40.0,
                utility_interconnect_mw=80.0,
                onsite_prime_gen_mw=10.0,
                ambient_temp_c=41.0,
                ride_through_hours=1.5,
            ).to_dict(),
            "cup_thermal": CUPThermalInput(
                cooling_load_mw=24.0,
                chw_supply_temp_c=8.0,
                chw_return_temp_c=13.5,  # Low delta-T warning
                chiller_unit_tons=2000.0,
                solid_feed_tph=18.0,
                calciner_target_c=850.0,
                waste_heat_recovery_frac=0.20,  # Below 25% ISO 50001 target
                chem_flow_m3_hr=190.0,
                pipe_inner_diameter_mm=154.0,  # Exceeds 2.5 m/s limit
                pipe_length_m=300.0,
            ).to_dict(),
            "ifc_packages": [p.to_dict() for p in terafab_packages[:4]],
            "sample_moc": MOCRequest(
                moc_id="MOC-CAT-109",
                title="Upsize Chemical Feed Header 6-in -> 8-in SS316L",
                origin_pkg_id="PKG-CHM-04",
                added_duration_days=9,
                cost_delta_musd=2.4,
                invalidates_hazop=False,
                reason="Bring slurry transfer velocity below 2.5 m/s ASME B31.3 erosion limit.",
            ).to_dict(),
            "process_spc": ProcessSPCInput(
                parameter_name="Cathode Particle Size D50",
                unit="um",
                lsl=9.5,
                usl=12.5,
                target=11.0,
                measurements=[
                    10.9, 11.1, 11.0, 11.4, 11.6, 11.9, 12.1, 12.4, 12.7, 12.3, 12.8, 12.6
                ],
                traveler_lot_id="LOT-CAT-TX-104",
                calciner_zone_drift_c=9.2,
                filtration_dp_bar=2.85,
                filtration_dp_limit_bar=2.5,
            ).to_dict(),
        },
    }
