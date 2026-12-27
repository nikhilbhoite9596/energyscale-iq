"""FastAPI backend serving EnergyScale IQ deterministic engines and static workbench."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from energyscale_iq import __version__
from energyscale_iq.engines.cup_thermal import CUPThermalInput, evaluate_cup_thermal
from energyscale_iq.engines.ifc_governance import (
    DesignPackage,
    MOCRequest,
    evaluate_ifc_governance,
    propagate_moc,
)
from energyscale_iq.engines.power_bess import PowerBESSInput, evaluate_power_bess
from energyscale_iq.engines.process_spc import ProcessSPCInput, evaluate_process_spc
from energyscale_iq.evidence_integrity import verify_evidence_record
from energyscale_iq.scenarios import get_scenarios

app = FastAPI(
    title="EnergyScale IQ API",
    version=__version__,
    description=(
        "Deterministic AI-Native Industrial Power, Central Utility Plant (CUP), "
        "KO-to-IFC Governance & Continuous-Process Scale-Up Workbench."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class PowerBESSPayload(BaseModel):
    critical_process_mw: float = 62.0
    cup_utility_mw: float = 34.0
    compute_whitespace_mw: float = 58.0
    auxiliary_mw: float = 6.0
    power_factor: float = 0.92
    redundancy_scheme: str = "N+1"
    substation_bay_mva: float = 50.0
    utility_interconnect_mw: float = 150.0
    onsite_prime_gen_mw: float = 40.0
    ambient_temp_c: float = 43.0
    ride_through_hours: float = 2.0
    bess_block_mwh: float = 3.9
    bess_round_trip_eff: float = 0.88
    bess_usable_dod: float = 0.90
    bess_eol_retention: float = 0.85


class CUPThermalPayload(BaseModel):
    cooling_load_mw: float = 52.0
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


class DesignPackagePayload(BaseModel):
    pkg_id: str
    title: str
    discipline: str
    current_stage: str
    target_stage: str
    duration_days: int
    dependencies: list[str] = Field(default_factory=list)
    dependency_states: dict[str, str] = Field(default_factory=dict)
    hazop_required: bool = False
    hazop_signed: bool = False
    open_hard_clashes: int = 0
    budget_musd: float = 0.0


class IFCGovernancePayload(BaseModel):
    packages: list[DesignPackagePayload]


class MOCPayload(BaseModel):
    moc_id: str
    title: str
    origin_pkg_id: str
    added_duration_days: int
    cost_delta_musd: float
    invalidates_hazop: bool = False
    reason: str = ""
    packages: list[DesignPackagePayload]


class ProcessSPCPayload(BaseModel):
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


class EvidenceVerifyPayload(BaseModel):
    record: dict[str, Any]
    inputs: dict[str, Any]
    outputs: dict[str, Any]


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "energyscale-iq", "version": __version__}


@app.get("/api/scenarios")
def list_scenarios() -> dict[str, Any]:
    return {"scenarios": get_scenarios()}


@app.post("/api/power-bess/evaluate")
def api_power_bess(payload: PowerBESSPayload) -> dict[str, Any]:
    try:
        return evaluate_power_bess(PowerBESSInput(**payload.model_dump()))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post("/api/cup-thermal/evaluate")
def api_cup_thermal(payload: CUPThermalPayload) -> dict[str, Any]:
    try:
        return evaluate_cup_thermal(CUPThermalInput(**payload.model_dump()))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post("/api/ifc-governance/evaluate")
def api_ifc_governance(payload: IFCGovernancePayload) -> dict[str, Any]:
    try:
        pkgs = [DesignPackage(**p.model_dump()) for p in payload.packages]
        return evaluate_ifc_governance(pkgs)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post("/api/moc/propagate")
def api_moc_propagate(payload: MOCPayload) -> dict[str, Any]:
    try:
        pkgs = [DesignPackage(**p.model_dump()) for p in payload.packages]
        moc = MOCRequest(
            moc_id=payload.moc_id,
            title=payload.title,
            origin_pkg_id=payload.origin_pkg_id,
            added_duration_days=payload.added_duration_days,
            cost_delta_musd=payload.cost_delta_musd,
            invalidates_hazop=payload.invalidates_hazop,
            reason=payload.reason,
        )
        return propagate_moc(pkgs, moc)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post("/api/process-spc/evaluate")
def api_process_spc(payload: ProcessSPCPayload) -> dict[str, Any]:
    try:
        return evaluate_process_spc(ProcessSPCInput(**payload.model_dump()))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post("/api/evidence/verify")
def api_evidence_verify(payload: EvidenceVerifyPayload) -> dict[str, str]:
    status = verify_evidence_record(payload.record, payload.inputs, payload.outputs)
    return {"status": status.value}


DOCS_DIR = Path(__file__).resolve().parent.parent / "docs"
if DOCS_DIR.exists():
    app.mount("/", StaticFiles(directory=str(DOCS_DIR), html=True), name="workbench")
