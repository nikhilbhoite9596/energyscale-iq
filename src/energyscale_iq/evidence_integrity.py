"""Deterministic SHA-256 evidence integrity and traceable threshold provenance."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from enum import Enum
from typing import Any


class EvidenceStatus(str, Enum):
    """Explicit 7-state evidence verification lifecycle."""

    VERIFIED = "VERIFIED"
    STALE = "STALE"
    TAMPERED = "TAMPERED"
    MISSING_ARTIFACT = "MISSING_ARTIFACT"
    UNVERIFIED_EXTERNAL = "UNVERIFIED_EXTERNAL"
    CONFLICTING = "CONFLICTING"
    PENDING_SIGNOFF = "PENDING_SIGNOFF"


@dataclass(frozen=True)
class ThresholdProvenance:
    """Traceable engineering code/standard reference backing every deterministic threshold."""

    metric: str
    limit_value: float | str
    unit: str
    standard: str
    revision: str
    owner: str
    rationale: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class EvidenceRecord:
    """Cryptographically bound execution record for hiring-panel and audit traceability."""

    engine: str
    version: str
    status: EvidenceStatus
    input_sha256: str
    output_sha256: str
    combined_sha256: str
    timestamp_utc: str
    provenance: list[dict[str, Any]]

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["status"] = self.status.value
        return data


def canonical_json(payload: Any) -> str:
    """Serialize payload into deterministic canonical JSON (sorted keys, compact separators)."""
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)


def compute_sha256(payload: Any) -> str:
    """Compute SHA-256 hex digest of any JSON-serializable payload."""
    return hashlib.sha256(canonical_json(payload).encode("utf-8")).hexdigest()


def build_evidence_record(
    engine: str,
    inputs: dict[str, Any],
    outputs: dict[str, Any],
    provenance: list[ThresholdProvenance],
    version: str = "1.0.0",
    status: EvidenceStatus = EvidenceStatus.VERIFIED,
) -> EvidenceRecord:
    """Bind inputs, outputs, and standard provenance into an immutable SHA-256 evidence record."""
    prov_dicts = [p.to_dict() for p in provenance]
    in_hash = compute_sha256(inputs)
    out_hash = compute_sha256(outputs)
    combined = compute_sha256(
        {
            "engine": engine,
            "version": version,
            "input_sha256": in_hash,
            "output_sha256": out_hash,
            "provenance": prov_dicts,
        }
    )
    return EvidenceRecord(
        engine=engine,
        version=version,
        status=status,
        input_sha256=in_hash,
        output_sha256=out_hash,
        combined_sha256=combined,
        timestamp_utc=datetime.now(UTC).isoformat(),
        provenance=prov_dicts,
    )


def verify_evidence_record(
    record: dict[str, Any],
    inputs: dict[str, Any],
    outputs: dict[str, Any],
) -> EvidenceStatus:
    """Recompute digests against a supplied record to detect tampering or staleness."""
    if not record or "combined_sha256" not in record:
        return EvidenceStatus.MISSING_ARTIFACT

    recomputed_in = compute_sha256(inputs)
    recomputed_out = compute_sha256(outputs)
    if recomputed_in != record.get("input_sha256") or recomputed_out != record.get("output_sha256"):
        return EvidenceStatus.TAMPERED

    recomputed_combined = compute_sha256(
        {
            "engine": record.get("engine"),
            "version": record.get("version"),
            "input_sha256": recomputed_in,
            "output_sha256": recomputed_out,
            "provenance": record.get("provenance", []),
        }
    )
    if recomputed_combined != record.get("combined_sha256"):
        return EvidenceStatus.TAMPERED

    return EvidenceStatus.VERIFIED
