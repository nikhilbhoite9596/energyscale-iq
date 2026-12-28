# EnergyScale IQ v1.1.1

**AI-Native Industrial Power, Central Utility Plant (CUP), KO→IFC Package Governance & Continuous-Process Scale-Up Workbench**

Built by **Nikhil Bhoite** (Austin, TX) as the third pillar of an AI-native EPM/OPM engineering portfolio:
1. **[Stamping Expert v5.7](https://nikhilbhoite9596.github.io/stamping-expert/)** — Discrete high-volume automotive tooling & press physics.
2. **[DataCenter IQ v1.5.2](https://nikhilbhoite9596.github.io/ai-native-datacenter-npi-intelligence/)** — AI compute white-space & cooling commissioning.
3. **EnergyScale IQ v1.1.1** *(this repo)* — Front-of-meter power generation, BESS microgrids, Central Utility Plants, `KO → IFC` design-build governance, and continuous energy-material process ramp.

## Why "Evals Over Roadmaps"

Every calculation and gate decision in EnergyScale IQ is **100% deterministic**, backed by traceable engineering code provenance (`ThresholdProvenance`) and cryptographic **SHA-256 evidence records** (`evidence_integrity.py`) so hiring panels and program leads can audit every number without LLM math hallucinations.

| Engine | Core Capabilities | Engineering Standards Referenced |
| :--- | :--- | :--- |
| **1. Power & BESS Sizing** | MW/MVA load aggregation, IEEE C57.91 ambient transformer derating, N+1/N+2 bay sizing, Megapack-class BESS ride-through & C-rate checks | NEC Art. 215, IEEE C37.20, IEEE C57.91, NFPA 855 / IEEE 1547 |
| **2. CUP & Thermal Balance** | Chilled water $\Delta T$ & chiller sizing (N+1), cooling tower makeup water, calciner thermal duty & waste-heat recovery, Darcy-Weisbach chem/gas header pressure drop & velocity | ASHRAE 90.1, ASME B31.3, ISO 50001 |
| **3. KO→IFC Governance & MOC** | Strict 7-stage lifecycle (`KO → 30% → 60% → 90% → IFB → IFP → IFC`), 3-valued dependency DAG, $O(V+E)$ topological DP critical path, PHA/HAZOP & 3D clash gates, deterministic MOC blast-radius propagation | AACE Gate Governance, OSHA 29 CFR 1910.119 (PSM) / IEC 61882 |
| **4. Process Ramp & SPC** | $C_p / C_{pk}$, Western Electric Rules 1–4, first-pass yield, lot traveler checks, and advisory containment/RCA triage for calciner drift & filtration fouling | AIAG SPC 2nd Ed., Western Electric SQC Handbook |

## Quick Start

```bash
pip install -r requirements.txt

# Run deterministic CLI scenarios
PYTHONPATH=src python -m energyscale_iq.cli --scenario terafab_grimes_county
PYTHONPATH=src python -m energyscale_iq.cli --scenario austin_cathode_ramp

# Run full pytest suite
pytest -v

# Start FastAPI + interactive workbench locally (http://127.0.0.1:8000)
uvicorn api.app:app --reload
```

## GitHub Pages Live Demo (`STATIC_DEMO` / `LIVE_API` Parity)

Publish `docs/` via GitHub Pages (automated in `.github/workflows/ci.yml`). The workbench automatically runs in `STATIC_DEMO` mode on GitHub Pages with deterministic browser parity and switches to `LIVE_API` when served by FastAPI locally.
