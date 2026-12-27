"""Comprehensive pytest suite for EnergyScale IQ v1.1 (including Python<->Node parity)."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api.app import app
from energyscale_iq.cli import main as cli_main
from energyscale_iq.engines.cup_thermal import CUPThermalInput, evaluate_cup_thermal
from energyscale_iq.engines.ifc_governance import (
    DesignPackage,
    MOCRequest,
    evaluate_ifc_governance,
    propagate_moc,
    validate_stage_transition,
)
from energyscale_iq.engines.power_bess import PowerBESSInput, evaluate_power_bess
from energyscale_iq.engines.process_spc import ProcessSPCInput, evaluate_process_spc
from energyscale_iq.evidence_integrity import EvidenceStatus, verify_evidence_record
from energyscale_iq.scenarios import get_scenarios

client = TestClient(app)
REPO_ROOT = Path(__file__).resolve().parent.parent


# --- Engine 1: Power & BESS ---
def test_power_bess_nominal_pass():
    res = evaluate_power_bess(
        PowerBESSInput(
            critical_process_mw=50.0,
            cup_utility_mw=25.0,
            compute_whitespace_mw=45.0,
            auxiliary_mw=5.0,
            utility_interconnect_mw=130.0,
            onsite_prime_gen_mw=30.0,
            ambient_temp_c=42.0,
            ride_through_hours=2.0,
        )
    )
    out = res["outputs"]
    assert out["gate_status"] == "PASS"
    assert out["total_real_mw"] == 125.0
    assert out["supply_margin_mw"] == 35.0
    assert out["bess_blocks_required"] > 0
    assert out["effective_c_rate"] <= 0.50
    assert verify_evidence_record(res["evidence"], res["inputs"], out) == EvidenceStatus.VERIFIED


def test_power_bess_zero_boundary_and_deficit():
    zero_res = evaluate_power_bess(
        PowerBESSInput(
            critical_process_mw=0.0,
            cup_utility_mw=0.0,
            compute_whitespace_mw=0.0,
            auxiliary_mw=0.0,
            ride_through_hours=0.0,
        )
    )
    assert zero_res["outputs"]["gate_status"] == "PASS"
    assert zero_res["outputs"]["bess_blocks_required"] == 0
    assert zero_res["outputs"]["effective_c_rate"] == 0.0

    deficit = evaluate_power_bess(
        PowerBESSInput(
            critical_process_mw=100.0,
            cup_utility_mw=40.0,
            compute_whitespace_mw=60.0,
            utility_interconnect_mw=150.0,
            onsite_prime_gen_mw=20.0,
        )
    )
    assert deficit["outputs"]["gate_status"] == "FAIL"
    assert deficit["outputs"]["supply_margin_mw"] < 0


def test_power_bess_invalid_power_factor():
    with pytest.raises(ValueError, match="power_factor"):
        evaluate_power_bess(
            PowerBESSInput(
                critical_process_mw=10.0,
                cup_utility_mw=5.0,
                compute_whitespace_mw=5.0,
                power_factor=1.5,
            )
        )


# --- Engine 2: CUP & Thermal ---
def test_cup_thermal_nominal_and_zero_boundary():
    res = evaluate_cup_thermal(CUPThermalInput(cooling_load_mw=50.0))
    out = res["outputs"]
    assert out["gate_status"] == "PASS"
    assert out["chw_delta_t_c"] == 8.0
    assert out["total_chillers_n_plus_1"] == out["active_chillers"] + 1
    assert out["chem_velocity_m_s"] <= 2.5
    assert out["pressure_drop_bar"] > 0
    assert verify_evidence_record(res["evidence"], res["inputs"], out) == EvidenceStatus.VERIFIED

    zero = evaluate_cup_thermal(
        CUPThermalInput(cooling_load_mw=0.0, solid_feed_tph=0.0, chem_flow_m3_hr=0.0)
    )
    assert zero["outputs"]["gate_status"] == "PASS"
    assert zero["outputs"]["total_chillers_n_plus_1"] == 0


def test_cup_thermal_high_velocity_and_negative_guard():
    res = evaluate_cup_thermal(
        CUPThermalInput(cooling_load_mw=30.0, chem_flow_m3_hr=220.0, pipe_inner_diameter_mm=154.0)
    )
    assert res["outputs"]["gate_status"] == "FAIL"
    assert res["outputs"]["chem_velocity_m_s"] > 2.5

    with pytest.raises(ValueError, match="non-negative"):
        evaluate_cup_thermal(CUPThermalInput(cooling_load_mw=-5.0))


def test_cup_thermal_invalid_delta_t():
    with pytest.raises(ValueError, match="chw_return_temp_c"):
        evaluate_cup_thermal(
            CUPThermalInput(cooling_load_mw=20.0, chw_supply_temp_c=15.0, chw_return_temp_c=12.0)
        )


# --- Engine 3: KO->IFC Governance & MOC ---
def test_stage_transition_and_invalid_stage_graceful_blocker():
    assert validate_stage_transition("60%", "90%")[0] is True
    assert validate_stage_transition("60%", "IFB")[0] is False
    assert validate_stage_transition("IFB", "90%")[0] is False

    bad_stage_pkg = DesignPackage("BAD-1", "Invalid Gate", "Civil", "KO", "INVALID_STAGE", 10)
    res = evaluate_ifc_governance([bad_stage_pkg])
    assert res["outputs"]["gate_status"] == "FAIL"
    assert res["outputs"]["blocked_packages_count"] == 1


def test_ifc_critical_path_and_hazop_blocker():
    sc = get_scenarios()["terafab_grimes_county"]
    pkgs = [DesignPackage(**p) for p in sc["ifc_packages"]]
    res = evaluate_ifc_governance(pkgs)
    out = res["outputs"]
    assert out["gate_status"] == "FAIL"
    assert out["project_duration_days"] == 124
    assert out["critical_path"] == ["PKG-CIV-01", "PKG-CUP-03", "PKG-CHM-04", "PKG-CTL-05"]
    assert out["blocked_packages_count"] == 1


def test_ifc_cycle_detection():
    pkgs = [
        DesignPackage("A", "Pkg A", "Civil", "KO", "30%", 10, dependencies=["B"]),
        DesignPackage("B", "Pkg B", "Electrical", "KO", "30%", 10, dependencies=["A"]),
    ]
    with pytest.raises(ValueError, match="Cycle detected"):
        evaluate_ifc_governance(pkgs)


def test_moc_propagation_blast_radius():
    sc = get_scenarios()["terafab_grimes_county"]
    pkgs = [DesignPackage(**p) for p in sc["ifc_packages"]]
    moc = MOCRequest(**sc["sample_moc"])
    res = propagate_moc(pkgs, moc)
    out = res["outputs"]
    assert "PKG-PWR-02" in out["impacted_packages"]
    assert "PKG-CTL-05" in out["impacted_packages"]
    assert "PKG-PWR-02" in out["invalidated_hazop_packages"]
    assert out["cost_delta_musd"] == 18.5


# --- Engine 4: Continuous-Process Ramp & SPC ---
def test_process_spc_hvm_ready_and_zero_variance_oos():
    res = evaluate_process_spc(
        ProcessSPCInput(
            parameter_name="Moisture",
            unit="ppm",
            lsl=100.0,
            usl=300.0,
            target=200.0,
            measurements=[198.0, 202.0, 199.0, 201.0, 200.0, 197.0, 203.0, 200.0, 199.0, 201.0],
        )
    )
    out = res["outputs"]
    assert out["gate_status"] == "PASS"
    assert out["ramp_readiness"] == "HVM_READY"
    assert out["cpk"] >= 1.33

    # Regression check: constant out-of-spec readings must yield Cpk=0.0 & FAIL, never 999.0
    const_oos = evaluate_process_spc(
        ProcessSPCInput(
            parameter_name="Moisture",
            unit="ppm",
            lsl=100.0,
            usl=300.0,
            target=200.0,
            measurements=[350.0, 350.0, 350.0, 350.0, 350.0],
        )
    )
    assert const_oos["outputs"]["cpk"] == 0.0
    assert const_oos["outputs"]["gate_status"] == "FAIL"


def test_process_spc_oos_and_filtration_fail():
    sc = get_scenarios()["austin_cathode_ramp"]
    res = evaluate_process_spc(ProcessSPCInput(**sc["process_spc"]))
    out = res["outputs"]
    assert out["gate_status"] == "FAIL"
    assert out["ramp_readiness"] == "HOLD_CONTAINMENT"
    assert out["oos_count"] >= 2
    assert any(a["priority"] == "P0_CONTAINMENT" for a in out["triage_actions"])
    assert any(a["priority"] == "P1_FILTRATION_RCA" for a in out["triage_actions"])


# --- Cross-Runtime Python <-> Node Parity Proof ---
@pytest.mark.parametrize("scenario_id", ["terafab_grimes_county", "austin_cathode_ramp"])
def test_python_js_cross_runtime_parity(scenario_id: str):
    """Prove docs/app.js STATIC_DEMO produces identical numbers and gates to Python engines."""
    sc = get_scenarios()[scenario_id]
    py_power = evaluate_power_bess(PowerBESSInput(**sc["power_bess"]))["outputs"]
    py_cup = evaluate_cup_thermal(CUPThermalInput(**sc["cup_thermal"]))["outputs"]
    pkgs = [DesignPackage(**p) for p in sc["ifc_packages"]]
    py_ifc = evaluate_ifc_governance(pkgs)["outputs"]
    py_moc = propagate_moc(pkgs, MOCRequest(**sc["sample_moc"]))["outputs"]
    py_spc = evaluate_process_spc(ProcessSPCInput(**sc["process_spc"]))["outputs"]

    node_script = (
        f"const m = require({json.dumps(str(REPO_ROOT / 'docs' / 'app.js'))});"
        f"const sc = m.STATIC_SCENARIOS[{json.dumps(scenario_id)}];"
        "console.log(JSON.stringify({"
        "power: m.evalPowerLocal(sc.power),"
        "cup: m.evalCupLocal(sc.cup),"
        "ifc: m.evalIfcLocal(sc.packages),"
        "moc: m.propagateMocLocal(sc.packages, sc.moc),"
        "spc: m.evalSpcLocal(sc.spc)"
        "}));"
    )
    proc = subprocess.run(
        ["node", "-e", node_script], capture_output=True, text=True, check=True
    )
    js = json.loads(proc.stdout)

    assert js["power"]["gate_status"] == py_power["gate_status"]
    assert js["power"]["total_real_mw"] == py_power["total_real_mw"]
    assert js["power"]["bess_blocks_required"] == py_power["bess_blocks_required"]
    assert js["power"]["total_bays_required"] == py_power["total_bays_required"]

    assert js["cup"]["gate_status"] == py_cup["gate_status"]
    assert js["cup"]["total_chillers_n_plus_1"] == py_cup["total_chillers_n_plus_1"]
    assert js["cup"]["effective_thermal_mw"] == py_cup["effective_thermal_mw"]
    assert js["cup"]["chem_velocity_m_s"] == py_cup["chem_velocity_m_s"]

    assert js["ifc"]["gate_status"] == py_ifc["gate_status"]
    assert js["ifc"]["project_duration_days"] == py_ifc["project_duration_days"]
    assert js["ifc"]["critical_path"] == py_ifc["critical_path"]

    assert js["moc"]["schedule_slip_days"] == py_moc["schedule_slip_days"]
    assert js["moc"]["impacted_packages"] == py_moc["impacted_packages"]
    assert js["moc"]["invalidated_hazop_packages"] == py_moc["invalidated_hazop_packages"]

    assert js["spc"]["gate_status"] == py_spc["gate_status"]
    assert js["spc"]["ramp_readiness"] == py_spc["ramp_readiness"]
    assert js["spc"]["cpk"] == py_spc["cpk"]


# --- Evidence Tamper Detection ---
def test_evidence_tamper_detection():
    res = evaluate_power_bess(
        PowerBESSInput(critical_process_mw=40.0, cup_utility_mw=20.0, compute_whitespace_mw=30.0)
    )
    tampered_outputs = dict(res["outputs"])
    tampered_outputs["total_real_mw"] = 999.0
    status = verify_evidence_record(res["evidence"], res["inputs"], tampered_outputs)
    assert status == EvidenceStatus.TAMPERED


# --- FastAPI & CLI End-to-End ---
def test_api_endpoints_and_cli():
    assert client.get("/api/health").status_code == 200
    sc_resp = client.get("/api/scenarios")
    assert sc_resp.status_code == 200
    sc = sc_resp.json()["scenarios"]["terafab_grimes_county"]

    assert client.post("/api/power-bess/evaluate", json=sc["power_bess"]).status_code == 200
    assert client.post("/api/cup-thermal/evaluate", json=sc["cup_thermal"]).status_code == 200
    assert (
        client.post("/api/ifc-governance/evaluate", json={"packages": sc["ifc_packages"]}).status_code
        == 200
    )
    assert client.post("/api/process-spc/evaluate", json=sc["process_spc"]).status_code == 200

    moc_body = dict(sc["sample_moc"])
    moc_body["packages"] = sc["ifc_packages"]
    assert client.post("/api/moc/propagate", json=moc_body).status_code == 200

    assert cli_main(["--scenario", "terafab_grimes_county"]) == 0
    assert cli_main(["--list"]) == 0
