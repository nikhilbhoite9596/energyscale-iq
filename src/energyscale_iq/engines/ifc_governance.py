"""Engine 3: Design-Build Package Gate (KO -> IFC), O(V+E) Critical Path & MOC Engine."""

from __future__ import annotations

from collections import deque
from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any

from energyscale_iq.evidence_integrity import (
    ThresholdProvenance,
    build_evidence_record,
)

IFC_GOVERNANCE_PROVENANCE = [
    ThresholdProvenance(
        metric="stage_gate_sequence",
        limit_value="KO->30->60->90->IFB->IFP->IFC",
        unit="stage",
        standard="AACE / Industrial Design-Build Gate Governance",
        revision="2024",
        owner="Infrastructure EPM / Design Manager",
        rationale="Strict monotonic package progression prevents premature field mobilization.",
    ),
    ThresholdProvenance(
        metric="pha_hazop_signoff_before_ifb",
        limit_value="REQUIRED",
        unit="boolean",
        standard="OSHA 29 CFR 1910.119 (PSM) / IEC 61882",
        revision="2022",
        owner="Process Safety Lead",
        rationale="Chemical/gas and high-energy packages cannot release IFB/IFC without HAZOP signoff.",
    ),
    ThresholdProvenance(
        metric="design_clash_tolerance",
        limit_value=0,
        unit="hard_clashes",
        standard="BIM / 3D Model Coordination Standard",
        revision="2023",
        owner="BIM & Factory Integration Lead",
        rationale="Zero unresolved P0/hard 3D clashes permitted prior to IFC issuance.",
    ),
]


class PackageStage(str, Enum):
    """Canonical 7-stage industrial facility design-build lifecycle."""

    KO = "KO"
    PCT_30 = "30%"
    PCT_60 = "60%"
    PCT_90 = "90%"
    IFB = "IFB"
    IFP = "IFP"
    IFC = "IFC"


STAGE_ORDER = [
    PackageStage.KO,
    PackageStage.PCT_30,
    PackageStage.PCT_60,
    PackageStage.PCT_90,
    PackageStage.IFB,
    PackageStage.IFP,
    PackageStage.IFC,
]
STAGE_INDEX = {stage: idx for idx, stage in enumerate(STAGE_ORDER)}


class DependencyState(str, Enum):
    """3-valued dependency truth state."""

    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"
    UNKNOWN = "UNKNOWN"


@dataclass(frozen=True)
class DesignPackage:
    """Single engineering design-build package in a greenfield site master plan."""

    pkg_id: str
    title: str
    discipline: str
    current_stage: str
    target_stage: str
    duration_days: int
    dependencies: list[str] = field(default_factory=list)
    dependency_states: dict[str, str] = field(default_factory=dict)
    hazop_required: bool = False
    hazop_signed: bool = False
    open_hard_clashes: int = 0
    budget_musd: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class MOCRequest:
    """Engineering Management of Change (MOC) record for deterministic blast-radius analysis."""

    moc_id: str
    title: str
    origin_pkg_id: str
    added_duration_days: int
    cost_delta_musd: float
    invalidates_hazop: bool = False
    reason: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def validate_stage_transition(current_stage: str, target_stage: str) -> tuple[bool, str]:
    """Enforce strict monotonic stage transitions (at most +1 gate per controlled release)."""
    try:
        curr = PackageStage(current_stage)
        targ = PackageStage(target_stage)
    except ValueError as exc:
        return False, f"Invalid stage value: {exc}"

    diff = STAGE_INDEX[targ] - STAGE_INDEX[curr]
    if diff < 0:
        return False, f"Regressive transition {curr.value} -> {targ.value} requires formal MOC."
    if diff > 1:
        return (
            False,
            (
                f"Skipped intermediate gate(s) between {curr.value} and {targ.value}; "
                "advance one gate at a time."
            ),
        )
    return True, f"Valid transition {curr.value} -> {targ.value}."


def evaluate_ifc_governance(packages: list[DesignPackage]) -> dict[str, Any]:
    """Evaluate 3-valued dependency DAG, O(V+E) topological DP critical path, and gate blockers."""
    if not packages:
        raise ValueError("At least one DesignPackage is required.")

    pkg_map: dict[str, DesignPackage] = {}
    for p in packages:
        if p.pkg_id in pkg_map:
            raise ValueError(f"Duplicate pkg_id: {p.pkg_id}")
        if p.duration_days < 0:
            raise ValueError(f"Negative duration_days on {p.pkg_id}")
        pkg_map[p.pkg_id] = p

    adj: dict[str, list[str]] = {p.pkg_id: [] for p in packages}
    in_degree: dict[str, int] = {p.pkg_id: 0 for p in packages}
    unknown_edges: list[dict[str, str]] = []

    for p in packages:
        for dep_id in p.dependencies:
            if dep_id not in pkg_map:
                raise ValueError(f"Package {p.pkg_id} references unknown dependency '{dep_id}'.")
            state = p.dependency_states.get(dep_id, DependencyState.ACTIVE.value)
            if state == DependencyState.INACTIVE.value:
                continue
            if state == DependencyState.UNKNOWN.value:
                unknown_edges.append({"from": dep_id, "to": p.pkg_id})
            adj[dep_id].append(p.pkg_id)
            in_degree[p.pkg_id] += 1

    queue = deque(sorted(pid for pid, deg in in_degree.items() if deg == 0))
    topo_order: list[str] = []
    while queue:
        u = queue.popleft()
        topo_order.append(u)
        for v in sorted(adj[u]):
            in_degree[v] -= 1
            if in_degree[v] == 0:
                queue.append(v)

    if len(topo_order) != len(packages):
        raise ValueError("Cycle detected in design package dependency graph.")

    es: dict[str, int] = {pid: 0 for pid in topo_order}
    ef: dict[str, int] = {}
    for u in topo_order:
        ef[u] = es[u] + pkg_map[u].duration_days
        for v in adj[u]:
            es[v] = max(es[v], ef[u])

    project_duration_days = max(ef.values()) if ef else 0

    lf: dict[str, int] = {pid: project_duration_days for pid in topo_order}
    ls: dict[str, int] = {}
    for u in reversed(topo_order):
        if adj[u]:
            lf[u] = min(ls[v] for v in adj[u])
        ls[u] = lf[u] - pkg_map[u].duration_days

    slack: dict[str, int] = {pid: ls[pid] - es[pid] for pid in topo_order}
    critical_path = [pid for pid in topo_order if slack[pid] == 0]

    blockers: list[dict[str, Any]] = []
    package_schedule: list[dict[str, Any]] = []
    total_budget_musd = 0.0

    for pid in topo_order:
        p = pkg_map[pid]
        total_budget_musd += p.budget_musd
        pkg_blockers: list[str] = []

        valid_trans, trans_msg = validate_stage_transition(p.current_stage, p.target_stage)
        if not valid_trans:
            pkg_blockers.append(trans_msg)

        try:
            target_idx = STAGE_INDEX[PackageStage(p.target_stage)]
        except ValueError:
            target_idx = -1

        if (
            target_idx >= STAGE_INDEX[PackageStage.IFB]
            and p.hazop_required
            and not p.hazop_signed
        ):
            pkg_blockers.append(
                f"HAZOP/PHA signoff required before releasing {p.target_stage} "
                "(OSHA 1910.119 / IEC 61882)."
            )

        if target_idx >= STAGE_INDEX[PackageStage.IFC] and p.open_hard_clashes > 0:
            pkg_blockers.append(
                f"{p.open_hard_clashes} unresolved 3D hard clash(es) block IFC release."
            )

        for dep_id in p.dependencies:
            dep_state = p.dependency_states.get(dep_id, DependencyState.ACTIVE.value)
            if dep_state == DependencyState.UNKNOWN.value:
                pkg_blockers.append(f"Upstream dependency '{dep_id}' status is UNKNOWN.")

        if pkg_blockers:
            blockers.append({"pkg_id": pid, "title": p.title, "reasons": pkg_blockers})

        package_schedule.append(
            {
                "pkg_id": pid,
                "title": p.title,
                "discipline": p.discipline,
                "current_stage": p.current_stage,
                "target_stage": p.target_stage,
                "duration_days": p.duration_days,
                "es": es[pid],
                "ef": ef[pid],
                "ls": ls[pid],
                "lf": lf[pid],
                "slack_days": slack[pid],
                "on_critical_path": slack[pid] == 0,
                "gate_ready": len(pkg_blockers) == 0,
                "blockers": pkg_blockers,
            }
        )

    gate_status = "PASS"
    if blockers:
        gate_status = "FAIL"
    elif unknown_edges:
        gate_status = "WARN"

    outputs = {
        "gate_status": gate_status,
        "project_duration_days": project_duration_days,
        "total_budget_musd": round(total_budget_musd, 2),
        "critical_path": critical_path,
        "unknown_dependencies": unknown_edges,
        "blocked_packages_count": len(blockers),
        "blockers": blockers,
        "package_schedule": package_schedule,
    }

    inputs_dict = {"packages": [p.to_dict() for p in packages]}
    evidence = build_evidence_record(
        engine="ifc_governance",
        inputs=inputs_dict,
        outputs=outputs,
        provenance=IFC_GOVERNANCE_PROVENANCE,
        version="1.1.0",
    )
    return {"inputs": inputs_dict, "outputs": outputs, "evidence": evidence.to_dict()}


def propagate_moc(packages: list[DesignPackage], moc: MOCRequest) -> dict[str, Any]:
    """Deterministically propagate an Engineering MOC through the package dependency DAG."""
    pkg_map = {p.pkg_id: p for p in packages}
    if moc.origin_pkg_id not in pkg_map:
        raise ValueError(f"MOC origin package '{moc.origin_pkg_id}' not found.")

    baseline = evaluate_ifc_governance(packages)["outputs"]

    adj: dict[str, list[str]] = {p.pkg_id: [] for p in packages}
    for p in packages:
        for dep_id in p.dependencies:
            if p.dependency_states.get(dep_id, DependencyState.ACTIVE.value) != "INACTIVE":
                adj[dep_id].append(p.pkg_id)

    impacted: list[str] = []
    visited = {moc.origin_pkg_id}
    q = deque([moc.origin_pkg_id])
    while q:
        u = q.popleft()
        impacted.append(u)
        for v in sorted(adj[u]):
            if v not in visited:
                visited.add(v)
                q.append(v)

    updated_packages: list[DesignPackage] = []
    invalidated_hazop_pkgs: list[str] = []
    for p in packages:
        if p.pkg_id == moc.origin_pkg_id:
            new_hazop = False if (moc.invalidates_hazop and p.hazop_required) else p.hazop_signed
            if moc.invalidates_hazop and p.hazop_required:
                invalidated_hazop_pkgs.append(p.pkg_id)
            updated_packages.append(
                DesignPackage(
                    pkg_id=p.pkg_id,
                    title=p.title,
                    discipline=p.discipline,
                    current_stage=p.current_stage,
                    target_stage=p.target_stage,
                    duration_days=max(0, p.duration_days + moc.added_duration_days),
                    dependencies=list(p.dependencies),
                    dependency_states=dict(p.dependency_states),
                    hazop_required=p.hazop_required,
                    hazop_signed=new_hazop,
                    open_hard_clashes=p.open_hard_clashes,
                    budget_musd=round(p.budget_musd + moc.cost_delta_musd, 2),
                )
            )
        elif p.pkg_id in visited and moc.invalidates_hazop and p.hazop_required:
            invalidated_hazop_pkgs.append(p.pkg_id)
            updated_packages.append(
                DesignPackage(
                    pkg_id=p.pkg_id,
                    title=p.title,
                    discipline=p.discipline,
                    current_stage=p.current_stage,
                    target_stage=p.target_stage,
                    duration_days=p.duration_days,
                    dependencies=list(p.dependencies),
                    dependency_states=dict(p.dependency_states),
                    hazop_required=p.hazop_required,
                    hazop_signed=False,
                    open_hard_clashes=p.open_hard_clashes,
                    budget_musd=p.budget_musd,
                )
            )
        else:
            updated_packages.append(p)

    post_moc = evaluate_ifc_governance(updated_packages)["outputs"]
    schedule_slip_days = post_moc["project_duration_days"] - baseline["project_duration_days"]

    outputs = {
        "moc_id": moc.moc_id,
        "origin_pkg_id": moc.origin_pkg_id,
        "impacted_packages": impacted,
        "invalidated_hazop_packages": invalidated_hazop_pkgs,
        "baseline_duration_days": baseline["project_duration_days"],
        "post_moc_duration_days": post_moc["project_duration_days"],
        "schedule_slip_days": schedule_slip_days,
        "cost_delta_musd": round(moc.cost_delta_musd, 2),
        "new_critical_path": post_moc["critical_path"],
        "post_moc_gate_status": post_moc["gate_status"],
        "post_moc_blockers": post_moc["blockers"],
    }

    inputs_dict = {"moc": moc.to_dict(), "packages": [p.to_dict() for p in packages]}
    evidence = build_evidence_record(
        engine="ifc_moc_propagation",
        inputs=inputs_dict,
        outputs=outputs,
        provenance=IFC_GOVERNANCE_PROVENANCE,
        version="1.1.0",
    )
    return {"inputs": inputs_dict, "outputs": outputs, "evidence": evidence.to_dict()}
