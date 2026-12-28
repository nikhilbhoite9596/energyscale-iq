# EnergyScale IQ

**Deterministic Industrial Power, Central Utility Plant (CUP), KO→IFC Package Governance & Continuous-Process Scale-Up Workbench**

Built by **Nikhil Bhoite** (Austin, TX). Related engineering workbenches: [Stamping Expert](https://nikhilbhoite9596.github.io/stamping-expert/) · [DataCenter IQ](https://nikhilbhoite9596.github.io/ai-native-datacenter-npi-intelligence/).

## Deterministic Engineering Architecture

Every calculation and gate decision in EnergyScale IQ is **100% deterministic**, backed by traceable engineering code provenance (`ThresholdProvenance`) and cryptographic **SHA-256 evidence records** (`evidence_integrity.py`) for full auditability.

| Engine | Core Capabilities | Engineering Standards Referenced |
| :--- | :--- | :--- |
| **1. Power & BESS Sizing** | MW/MVA load aggregation, IEEE C57.91 ambient transformer derating, N+1/N+2 bay sizing, Megapack-class BESS ride-through & C-rate checks | NEC Art. 215, IEEE C37.20, IEEE C57.91, NFPA 855 / IEEE 1547 |
| **2. CUP & Thermal Balance** | Chilled water ΔT & chiller sizing (N+1), cooling tower makeup water, calciner thermal duty & waste-heat recovery, Darcy-Weisbach chem/gas header pressure drop & velocity | ASHRAE 90.1, ASME B31.3, ISO 50001 |
| **3. KO→IFC Governance & MOC** | Strict 7-stage lifecycle (`KO → 30% → 60% → 90% → IFB → IFP → IFC`), 3-valued dependency DAG, O(V+E) topological DP critical path, PHA/HAZOP & 3D clash gates, deterministic MOC blast-radius propagation | AACE Gate Governance, OSHA 29 CFR 1910.119 (PSM) / IEC 61882 |
| **4. Process Ramp & SPC** | Cp / Cpk, Western Electric Rules 1–4, first-pass yield, lot traveler checks, and advisory containment/RCA triage for calciner drift & filtration fouling | AIAG SPC 2nd Ed., Western Electric SQC Handbook |

## Quick Start

```bash
pip install -r requirements.txt

# Run deterministic CLI scenarios
PYTHONPATH=src python -m energyscale_iq.cli --scenario terafab_grimes_county
PYTHONPATH=src python -m energyscale_iq.cli --scenario austin_cathode_ramp

# Run full pytest suite (including Python <-> Node cross-runtime parity)
pytest -v

# Start FastAPI + interactive workbench locally (http://127.0.0.1:8000)
uvicorn api.app:app --reload
```

## Live Web Workbench (`STATIC_DEMO` / `LIVE_API` Parity)

Published via GitHub Pages at [nikhilbhoite9596.github.io/energyscale-iq](https://nikhilbhoite9596.github.io/energyscale-iq/) (automated in `.github/workflows/ci.yml`). The workbench runs in `STATIC_DEMO` mode on GitHub Pages with verified Python↔Node numerical parity and Web Crypto SHA-256 digests, and automatically switches to `LIVE_API` when served by FastAPI locally. See `DESIGN.md` for visual system standards and `THIRD_PARTY_NOTICES.md` for open-source dependency and design credits.
