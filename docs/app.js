/* EnergyScale IQ v2.0 — True Dual-Mode (LIVE_API / STATIC_DEMO) Deterministic Workbench */
"use strict";

const STATIC_SCENARIOS = {
  terafab_grimes_county: {
    power: {
      critical_process_mw: 62.0,
      cup_utility_mw: 34.0,
      compute_whitespace_mw: 58.0,
      auxiliary_mw: 6.0,
      power_factor: 0.92,
      redundancy_scheme: "N+1",
      substation_bay_mva: 50.0,
      utility_interconnect_mw: 150.0,
      onsite_prime_gen_mw: 40.0,
      ambient_temp_c: 43.0,
      ride_through_hours: 2.0,
      bess_block_mwh: 3.9,
      bess_round_trip_eff: 0.88,
      bess_usable_dod: 0.90,
      bess_eol_retention: 0.85,
    },
    cup: {
      cooling_load_mw: 52.0,
      chw_supply_temp_c: 7.0,
      chw_return_temp_c: 15.0,
      chiller_unit_tons: 2500.0,
      cycles_of_concentration: 5.0,
      solid_feed_tph: 12.0,
      solid_cp_kj_kg_k: 0.92,
      calciner_inlet_c: 25.0,
      calciner_target_c: 820.0,
      endothermic_rxn_kj_kg: 410.0,
      thermal_efficiency: 0.68,
      waste_heat_recovery_frac: 0.30,
      chem_flow_m3_hr: 120.0,
      pipe_inner_diameter_mm: 154.0,
      pipe_length_m: 240.0,
    },
    spc: {
      parameter_name: "Cathode Residual Lithium",
      unit: "wt%",
      lsl: 0.10,
      usl: 0.30,
      target: 0.20,
      traveler_lot_id: "LOT-CAT-TX-088",
      calciner_zone_drift_c: 11.5,
      filtration_dp_bar: 1.8,
      filtration_dp_limit_bar: 2.5,
      measurements: [0.19, 0.21, 0.20, 0.22, 0.21, 0.23, 0.22, 0.24, 0.25, 0.24, 0.26, 0.25],
    },
    packages: [
      { pkg_id: "PKG-CIV-01", title: "Site Grading, Pad & Substation Foundations", discipline: "Civil", current_stage: "90%", target_stage: "IFB", duration_days: 28, dependencies: [], dependency_states: {}, hazop_required: false, hazop_signed: false, open_hard_clashes: 0, budget_musd: 42.0 },
      { pkg_id: "PKG-PWR-02", title: "180 MW Substation & 2XL BESS Microgrid Yard", discipline: "Electrical", current_stage: "60%", target_stage: "90%", duration_days: 35, dependencies: ["PKG-CIV-01"], dependency_states: {}, hazop_required: true, hazop_signed: true, open_hard_clashes: 0, budget_musd: 115.0 },
      { pkg_id: "PKG-CUP-03", title: "Central Utility Plant (CHW, Cooling Towers & UPW)", discipline: "Mechanical_CUP", current_stage: "60%", target_stage: "90%", duration_days: 40, dependencies: ["PKG-CIV-01"], dependency_states: {}, hazop_required: false, hazop_signed: false, open_hard_clashes: 0, budget_musd: 88.5 },
      { pkg_id: "PKG-CHM-04", title: "High-Purity Chemical, Gas & Scrubber Distribution", discipline: "Chem_Gas", current_stage: "90%", target_stage: "IFB", duration_days: 32, dependencies: ["PKG-CUP-03"], dependency_states: {}, hazop_required: true, hazop_signed: false, open_hard_clashes: 2, budget_musd: 64.0 },
      { pkg_id: "PKG-CTL-05", title: "Plant SCADA, EPMS & Safety Interlock Controls", discipline: "Controls", current_stage: "60%", target_stage: "90%", duration_days: 24, dependencies: ["PKG-PWR-02", "PKG-CHM-04"], dependency_states: {}, hazop_required: true, hazop_signed: true, open_hard_clashes: 0, budget_musd: 29.0 },
    ],
    moc: { moc_id: "MOC-2026-042", origin_pkg_id: "PKG-PWR-02", added_duration_days: 14, cost_delta_musd: 18.5, invalidates_hazop: true, title: "Add +25 MW Compute & Calciner Redundancy Bay", reason: "Revised Plan of Record increases peak power density and BESS yard footprint." },
  },
  austin_cathode_ramp: {
    power: {
      critical_process_mw: 45.0,
      cup_utility_mw: 18.0,
      compute_whitespace_mw: 4.0,
      auxiliary_mw: 3.0,
      power_factor: 0.94,
      redundancy_scheme: "N+1",
      substation_bay_mva: 40.0,
      utility_interconnect_mw: 80.0,
      onsite_prime_gen_mw: 10.0,
      ambient_temp_c: 41.0,
      ride_through_hours: 1.5,
      bess_block_mwh: 3.9,
      bess_round_trip_eff: 0.88,
      bess_usable_dod: 0.90,
      bess_eol_retention: 0.85,
    },
    cup: {
      cooling_load_mw: 24.0,
      chw_supply_temp_c: 8.0,
      chw_return_temp_c: 13.5,
      chiller_unit_tons: 2000.0,
      cycles_of_concentration: 5.0,
      solid_feed_tph: 18.0,
      solid_cp_kj_kg_k: 0.92,
      calciner_inlet_c: 25.0,
      calciner_target_c: 850.0,
      endothermic_rxn_kj_kg: 410.0,
      thermal_efficiency: 0.68,
      waste_heat_recovery_frac: 0.20,
      chem_flow_m3_hr: 190.0,
      pipe_inner_diameter_mm: 154.0,
      pipe_length_m: 300.0,
    },
    spc: {
      parameter_name: "Cathode Particle Size D50",
      unit: "um",
      lsl: 9.5,
      usl: 12.5,
      target: 11.0,
      traveler_lot_id: "LOT-CAT-TX-104",
      calciner_zone_drift_c: 9.2,
      filtration_dp_bar: 2.85,
      filtration_dp_limit_bar: 2.5,
      measurements: [10.9, 11.1, 11.0, 11.4, 11.6, 11.9, 12.1, 12.4, 12.7, 12.3, 12.8, 12.6],
    },
    packages: [
      { pkg_id: "PKG-CIV-01", title: "Site Grading, Pad & Substation Foundations", discipline: "Civil", current_stage: "90%", target_stage: "IFB", duration_days: 28, dependencies: [], dependency_states: {}, hazop_required: false, hazop_signed: false, open_hard_clashes: 0, budget_musd: 42.0 },
      { pkg_id: "PKG-PWR-02", title: "180 MW Substation & 2XL BESS Microgrid Yard", discipline: "Electrical", current_stage: "60%", target_stage: "90%", duration_days: 35, dependencies: ["PKG-CIV-01"], dependency_states: {}, hazop_required: true, hazop_signed: true, open_hard_clashes: 0, budget_musd: 115.0 },
      { pkg_id: "PKG-CUP-03", title: "Central Utility Plant (CHW, Cooling Towers & UPW)", discipline: "Mechanical_CUP", current_stage: "60%", target_stage: "90%", duration_days: 40, dependencies: ["PKG-CIV-01"], dependency_states: {}, hazop_required: false, hazop_signed: false, open_hard_clashes: 0, budget_musd: 88.5 },
      { pkg_id: "PKG-CHM-04", title: "High-Purity Chemical, Gas & Scrubber Distribution", discipline: "Chem_Gas", current_stage: "90%", target_stage: "IFB", duration_days: 32, dependencies: ["PKG-CUP-03"], dependency_states: {}, hazop_required: true, hazop_signed: false, open_hard_clashes: 2, budget_musd: 64.0 },
    ],
    moc: { moc_id: "MOC-CAT-109", origin_pkg_id: "PKG-CHM-04", added_duration_days: 9, cost_delta_musd: 2.4, invalidates_hazop: false, title: "Upsize Chemical Feed Header 6-in -> 8-in SS316L", reason: "Bring slurry transfer velocity below 2.5 m/s ASME B31.3 erosion limit." },
  },
};

const STAGE_INDEX = { KO: 0, "30%": 1, "60%": 2, "90%": 3, IFB: 4, IFP: 5, IFC: 6 };
let liveApiAvailable = false;
let currentScenarioKey = "terafab_grimes_county";

function round(val, digits) {
  const f = 10 ** digits;
  return Math.round((val + Number.EPSILON) * f) / f;
}

async function sha256Hex(obj) {
  const text = JSON.stringify(obj);
  if (typeof globalThis !== "undefined" && globalThis.crypto && globalThis.crypto.subtle) {
    const data = new TextEncoder().encode(text);
    const buf = await globalThis.crypto.subtle.digest("SHA-256", data);
    return Array.from(new Uint8Array(buf)).map((b) => b.toString(16).padStart(2, "0")).join("");
  }
  return "000000000000";
}

function evalPowerLocal(inp) {
  const totalMw = inp.critical_process_mw + inp.cup_utility_mw + inp.compute_whitespace_mw + inp.auxiliary_mw;
  const apparentMva = totalMw / inp.power_factor;
  const derate = Math.max(0.70, 1.0 - 0.0075 * Math.max(0.0, inp.ambient_temp_c - 40.0));
  const effBay = inp.substation_bay_mva * derate * 0.80;
  const activeBays = apparentMva > 0 ? Math.ceil(apparentMva / effBay) : 0;
  const redMap = { N: 0, "N+1": 1, "N+2": 2 };
  const totalBays = activeBays + (redMap[inp.redundancy_scheme] ?? 1);
  const bayUtil = activeBays > 0 ? (apparentMva / (activeBays * inp.substation_bay_mva * derate)) * 100.0 : 0.0;
  const totalSupply = inp.utility_interconnect_mw + inp.onsite_prime_gen_mw;
  const marginMw = totalSupply - totalMw;
  const marginPct = totalMw > 0 ? (marginMw / totalMw) * 100.0 : 100.0;
  const critMw = inp.critical_process_mw + inp.compute_whitespace_mw + inp.cup_utility_mw;
  const netMwh = critMw * inp.ride_through_hours;
  const usableFactor = inp.bess_round_trip_eff * inp.bess_usable_dod * inp.bess_eol_retention;
  const grossMwh = netMwh / usableFactor;
  const blocks = Math.ceil(grossMwh / inp.bess_block_mwh);
  const installedMwh = blocks * inp.bess_block_mwh;
  const cRate = installedMwh > 0 ? critMw / installedMwh : 0.0;

  const findings = [];
  let status = "PASS";
  if (marginMw < 0) {
    status = "FAIL";
    findings.push(`Supply deficit of ${Math.abs(marginMw).toFixed(2)} MW: total site load (${totalMw.toFixed(2)} MW) exceeds interconnect + prime gen (${totalSupply.toFixed(2)} MW).`);
  } else if (marginPct < 10.0) {
    status = "WARN";
    findings.push(`Thin power reserve margin (${marginPct.toFixed(1)}% < 10.0% target); add utility capacity or on-site generation before IFB release.`);
  }
  if (cRate > 0.50) {
    status = "FAIL";
    findings.push(`BESS discharge rate ${cRate.toFixed(2)}C exceeds 0.50C LFP thermal envelope (NFPA 855).`);
  }
  if (bayUtil > 80.0 && status === "PASS") {
    status = "WARN";
    findings.push(`Active transformer bay loading (${bayUtil.toFixed(1)}%) exceeds 80% continuous duty rule.`);
  }
  if (!findings.length) {
    findings.push(`All power & BESS checks PASS: ${marginMw.toFixed(1)} MW reserve margin, ${totalBays} bays (${inp.redundancy_scheme}), and ${blocks} BESS blocks at ${cRate.toFixed(2)}C.`);
  }

  return {
    gate_status: status,
    total_real_mw: round(totalMw, 3),
    apparent_mva: round(apparentMva, 3),
    total_bays_required: totalBays,
    supply_margin_mw: round(marginMw, 3),
    bess_blocks_required: blocks,
    effective_c_rate: round(cRate, 3),
    findings,
  };
}

function evalCupLocal(inp) {
  const dt = inp.chw_return_temp_c - inp.chw_supply_temp_c;
  if (dt <= 0) {
    return { gate_status: "FAIL", chw_delta_t_c: round(dt, 2), chw_flow_gpm: 0, total_chillers_n_plus_1: 0, effective_thermal_mw: 0, chem_velocity_m_s: 0, findings: ["CHW return temperature must exceed supply temperature."] };
  }
  const mDot = (inp.cooling_load_mw * 1000.0) / (4.186 * dt);
  const gpm = (mDot / 998.0) * 15850.323;
  const tons = (inp.cooling_load_mw * 1000.0) / 3.51685;
  const activeChillers = tons > 0 ? Math.ceil(tons / inp.chiller_unit_tons) : 0;
  const totalChillers = activeChillers > 0 ? activeChillers + 1 : 0;
  const massRate = (inp.solid_feed_tph * 1000.0) / 3600.0;
  const netMw = (massRate * (inp.solid_cp_kj_kg_k * (inp.calciner_target_c - inp.calciner_inlet_c) + inp.endothermic_rxn_kj_kg)) / 1000.0;
  const grossMw = netMw / inp.thermal_efficiency;
  const effMw = grossMw - (grossMw - netMw) * inp.waste_heat_recovery_frac;
  const dM = inp.pipe_inner_diameter_mm / 1000.0;
  const vel = (inp.chem_flow_m3_hr / 3600.0) / (Math.PI * dM * dM / 4.0);

  const findings = [];
  let status = "PASS";
  if (dt < 6.5) {
    status = "WARN";
    findings.push(`Low CHW delta-T (${dt.toFixed(1)}°C < 6.5°C ASHRAE benchmark) increases pumping energy.`);
  }
  if (vel > 2.5) {
    status = "FAIL";
    findings.push(`Chemical header velocity ${vel.toFixed(2)} m/s exceeds 2.5 m/s ASME B31.3 limit.`);
  }
  if (inp.solid_feed_tph > 0 && inp.waste_heat_recovery_frac < 0.25) {
    if (status === "PASS") status = "WARN";
    findings.push(`Calciner waste-heat recovery ${(inp.waste_heat_recovery_frac * 100).toFixed(0)}% is below 25% ISO 50001 target.`);
  }
  if (!findings.length) {
    findings.push(`CUP & thermal checks PASS: ${totalChillers} chillers (N+1), ${effMw.toFixed(2)} MW net calciner duty, ${vel.toFixed(2)} m/s chem velocity.`);
  }
  return {
    gate_status: status,
    chw_delta_t_c: round(dt, 2),
    chw_flow_gpm: round(gpm, 1),
    total_chillers_n_plus_1: totalChillers,
    effective_thermal_mw: round(effMw, 3),
    chem_velocity_m_s: round(vel, 3),
    findings,
  };
}

function evalIfcLocal(packages) {
  const pkgMap = Object.fromEntries(packages.map((p) => [p.pkg_id, p]));
  const adj = Object.fromEntries(packages.map((p) => [p.pkg_id, []]));
  const inDeg = Object.fromEntries(packages.map((p) => [p.pkg_id, 0]));
  const unknownEdges = [];

  packages.forEach((p) => {
    const states = p.dependency_states || {};
    (p.dependencies || []).forEach((dep) => {
      const st = states[dep] || "ACTIVE";
      if (st === "INACTIVE") return;
      if (st === "UNKNOWN") unknownEdges.push({ from: dep, to: p.pkg_id });
      adj[dep].push(p.pkg_id);
      inDeg[p.pkg_id] += 1;
    });
  });

  const queue = Object.keys(inDeg).filter((k) => inDeg[k] === 0).sort();
  const topo = [];
  while (queue.length) {
    const u = queue.shift();
    topo.push(u);
    adj[u].slice().sort().forEach((v) => {
      inDeg[v] -= 1;
      if (inDeg[v] === 0) queue.push(v);
    });
  }
  if (topo.length !== packages.length) {
    throw new Error("Cycle detected in design package dependency graph.");
  }

  const es = Object.fromEntries(topo.map((id) => [id, 0]));
  const ef = {};
  topo.forEach((u) => {
    ef[u] = es[u] + pkgMap[u].duration_days;
    adj[u].forEach((v) => { es[v] = Math.max(es[v], ef[u]); });
  });
  const totalDays = Math.max(...Object.values(ef));

  const lf = Object.fromEntries(topo.map((id) => [id, totalDays]));
  const ls = {};
  topo.slice().reverse().forEach((u) => {
    if (adj[u].length) lf[u] = Math.min(...adj[u].map((v) => ls[v]));
    ls[u] = lf[u] - pkgMap[u].duration_days;
  });

  const blockers = [];
  const schedule = topo.map((id) => {
    const p = pkgMap[id];
    const pkgBlockers = [];
    const currIdx = STAGE_INDEX[p.current_stage];
    const targIdx = STAGE_INDEX[p.target_stage];
    if (currIdx === undefined || targIdx === undefined) {
      pkgBlockers.push("Invalid stage value.");
    } else if (targIdx - currIdx < 0) {
      pkgBlockers.push(`Regressive transition ${p.current_stage} -> ${p.target_stage} requires formal MOC.`);
    } else if (targIdx - currIdx > 1) {
      pkgBlockers.push(`Skipped intermediate gate(s) between ${p.current_stage} and ${p.target_stage}.`);
    }
    if (targIdx >= STAGE_INDEX.IFB && p.hazop_required && !p.hazop_signed) {
      pkgBlockers.push(`HAZOP/PHA signoff required before releasing ${p.target_stage} (OSHA 1910.119).`);
    }
    if (targIdx >= STAGE_INDEX.IFC && p.open_hard_clashes > 0) {
      pkgBlockers.push(`${p.open_hard_clashes} unresolved 3D hard clash(es) block IFC release.`);
    }
    const states = p.dependency_states || {};
    (p.dependencies || []).forEach((d) => {
      if (states[d] === "UNKNOWN") pkgBlockers.push(`Upstream dependency '${d}' status is UNKNOWN.`);
    });
    if (pkgBlockers.length) blockers.push({ pkg_id: id, title: p.title, reasons: pkgBlockers });
    const slack = ls[id] - es[id];
    return { ...p, es: es[id], ef: ef[id], ls: ls[id], lf: lf[id], slack_days: slack, on_critical_path: slack === 0, gate_ready: pkgBlockers.length === 0, blockers: pkgBlockers };
  });

  const criticalPath = schedule.filter((s) => s.on_critical_path).map((s) => s.pkg_id);
  let gateStatus = "PASS";
  if (blockers.length) gateStatus = "FAIL";
  else if (unknownEdges.length) gateStatus = "WARN";

  return {
    gate_status: gateStatus,
    project_duration_days: totalDays,
    critical_path: criticalPath,
    blocked_packages_count: blockers.length,
    blockers,
    package_schedule: schedule,
  };
}

function propagateMocLocal(packages, moc) {
  const baseline = evalIfcLocal(packages);
  const adj = Object.fromEntries(packages.map((p) => [p.pkg_id, []]));
  packages.forEach((p) => {
    const states = p.dependency_states || {};
    (p.dependencies || []).forEach((d) => {
      if (states[d] !== "INACTIVE") adj[d].push(p.pkg_id);
    });
  });

  const impacted = [];
  const visited = new Set([moc.origin_pkg_id]);
  const q = [moc.origin_pkg_id];
  while (q.length) {
    const u = q.shift();
    impacted.push(u);
    (adj[u] || []).slice().sort().forEach((v) => {
      if (!visited.has(v)) { visited.add(v); q.push(v); }
    });
  }

  const invalidatedHazop = [];
  const updated = packages.map((p) => {
    if (p.pkg_id === moc.origin_pkg_id) {
      const inv = Boolean(moc.invalidates_hazop && p.hazop_required);
      if (inv) invalidatedHazop.push(p.pkg_id);
      return { ...p, duration_days: Math.max(0, p.duration_days + moc.added_duration_days), hazop_signed: inv ? false : p.hazop_signed, budget_musd: round(p.budget_musd + moc.cost_delta_musd, 2) };
    }
    if (visited.has(p.pkg_id) && moc.invalidates_hazop && p.hazop_required) {
      invalidatedHazop.push(p.pkg_id);
      return { ...p, hazop_signed: false };
    }
    return p;
  });

  const post = evalIfcLocal(updated);
  return {
    moc_id: moc.moc_id,
    origin_pkg_id: moc.origin_pkg_id,
    impacted_packages: impacted,
    invalidated_hazop_packages: invalidatedHazop,
    baseline_duration_days: baseline.project_duration_days,
    post_moc_duration_days: post.project_duration_days,
    schedule_slip_days: post.project_duration_days - baseline.project_duration_days,
    cost_delta_musd: round(moc.cost_delta_musd, 2),
    new_critical_path: post.critical_path,
    post_moc_gate_status: post.gate_status,
  };
}

function detectWesternElectric(vals, mean, std) {
  if (std <= 0) return [];
  const z = vals.map((x) => (x - mean) / std);
  const violations = [];
  if (z.some((v) => Math.abs(v) > 3.0)) violations.push({ rule: "WE-1" });
  for (let i = 0; i <= z.length - 3; i++) {
    const w = z.slice(i, i + 3);
    if (w.filter((v) => v > 2.0).length >= 2 || w.filter((v) => v < -2.0).length >= 2) {
      violations.push({ rule: "WE-2" }); break;
    }
  }
  for (let i = 0; i <= z.length - 5; i++) {
    const w = z.slice(i, i + 5);
    if (w.filter((v) => v > 1.0).length >= 4 || w.filter((v) => v < -1.0).length >= 4) {
      violations.push({ rule: "WE-3" }); break;
    }
  }
  for (let i = 0; i <= z.length - 8; i++) {
    const w = z.slice(i, i + 8);
    if (w.every((v) => v > 0) || w.every((v) => v < 0)) {
      violations.push({ rule: "WE-4" }); break;
    }
  }
  return violations;
}

function evalSpcLocal(inp) {
  const vals = inp.measurements;
  if (!vals || vals.length < 5 || inp.usl <= inp.lsl) {
    return { gate_status: "FAIL", ramp_readiness: "HOLD_CONTAINMENT", mean: 0, std_dev: 0, cp: 0, cpk: 0, first_pass_yield_pct: 0, oos_count: 0, western_electric_violations: [], triage_actions: [{ priority: "P0_INPUT", action: "Provide at least 5 numeric measurements with USL > LSL." }] };
  }
  const n = vals.length;
  const mean = vals.reduce((a, b) => a + b, 0) / n;
  const std = Math.sqrt(vals.reduce((a, b) => a + (b - mean) ** 2, 0) / (n - 1));
  const cp = std === 0 ? 999.0 : (inp.usl - inp.lsl) / (6.0 * std);
  const cpk = std === 0 ? (mean >= inp.lsl && mean <= inp.usl ? 999.0 : 0.0) : Math.min((inp.usl - mean) / (3.0 * std), (mean - inp.lsl) / (3.0 * std));
  const oos = vals.filter((x) => x < inp.lsl || x > inp.usl).length;
  const yieldPct = ((n - oos) / n) * 100.0;
  const we = detectWesternElectric(vals, mean, std);

  const actions = [];
  if (oos > 0) actions.push({ priority: "P0_CONTAINMENT", action: `Quarantine ${inp.traveler_lot_id} (${oos} OOS measurement(s)).` });
  if (Math.abs(inp.calciner_zone_drift_c) > 8.0) actions.push({ priority: "P1_THERMAL_RCA", action: `Calciner zone drift ${inp.calciner_zone_drift_c}°C exceeds ±8°C band.` });
  if (inp.filtration_dp_bar > inp.filtration_dp_limit_bar) actions.push({ priority: "P1_FILTRATION_RCA", action: `Filtration ΔP ${inp.filtration_dp_bar} bar > ${inp.filtration_dp_limit_bar} bar limit.` });
  if (we.length) actions.push({ priority: "P2_SPC_DRIFT", action: `Western Electric special-cause signal (${we.map((v) => v.rule).join(", ")}).` });

  let status = "PASS";
  let readiness = "HVM_READY";
  if (oos > 0 || cpk < 1.0 || inp.filtration_dp_bar > inp.filtration_dp_limit_bar) {
    status = "FAIL"; readiness = "HOLD_CONTAINMENT";
  } else if (cpk < 1.33 || we.length > 0 || Math.abs(inp.calciner_zone_drift_c) > 8.0) {
    status = "WARN"; readiness = "PILOT_MONITORING";
  } else {
    actions.push({ priority: "NOMINAL", action: "Maintain inline SPC cadence and release lot." });
  }

  return {
    gate_status: status,
    ramp_readiness: readiness,
    mean: round(mean, 4),
    std_dev: round(std, 4),
    cp: round(cp, 3),
    cpk: round(cpk, 3),
    first_pass_yield_pct: round(yieldPct, 2),
    oos_count: oos,
    western_electric_violations: we,
    triage_actions: actions,
  };
}

function renderMetrics(elId, pairs) {
  document.getElementById(elId).innerHTML = pairs.map(([k, v]) => `<div class="metric-tile"><span>${k}</span><strong>${v}</strong></div>`).join("");
}

function statusColor(st) {
  if (st === "PASS") return "var(--pass)";
  if (st === "WARN") return "var(--warn)";
  return "var(--fail)";
}

function renderPlantSchematic(pOut, cOut, iOut, sOut) {
  const host = document.getElementById("plant-schematic");
  if (!host) return;
  const nodes = [
    { x: 16,  title: "1. GRID + PRIME GEN",   l1: `${pOut.total_real_mw} MW Load`,        l2: `${pOut.supply_margin_mw >= 0 ? "+" : ""}${pOut.supply_margin_mw} MW Margin`, st: pOut.gate_status },
    { x: 204, title: "2. SUBSTATION + BESS",  l1: `${pOut.total_bays_required} Bays · ${pOut.bess_blocks_required} BESS`, l2: `${pOut.apparent_mva} MVA · ${pOut.effective_c_rate}C`, st: pOut.gate_status },
    { x: 392, title: "3. CENTRAL UTILITY",    l1: `${cOut.total_chillers_n_plus_1} Chillers (N+1)`, l2: `${cOut.chw_delta_t_c}°C ΔT · ${cOut.chem_velocity_m_s} m/s`, st: cOut.gate_status },
    { x: 580, title: "4. KO→IFC DESIGN GATE", l1: `${iOut.project_duration_days}d Critical Path`,   l2: `${iOut.blocked_packages_count} Open Blocker(s)`, st: iOut.gate_status },
    { x: 768, title: "5. PROCESS RAMP / SPC", l1: `Cpk ${sOut.cpk} · ${sOut.first_pass_yield_pct}% FPY`, l2: `${sOut.ramp_readiness}`, st: sOut.gate_status },
  ];
  const arrows = [184, 372, 560, 748].map((x) =>
    `<line x1="${x}" y1="48" x2="${x + 18}" y2="48" stroke="var(--border-strong)" stroke-width="1.5" />
     <polygon points="${x + 18},44 ${x + 24},48 ${x + 18},52" fill="var(--accent)" />`
  ).join("");
  const boxes = nodes.map((n) => `
    <g>
      <rect x="${n.x}" y="12" width="168" height="72" rx="6" fill="var(--surface)" stroke="${statusColor(n.st)}" stroke-width="1.5" />
      <rect x="${n.x}" y="12" width="168" height="4" rx="2" fill="${statusColor(n.st)}" />
      <text x="${n.x + 10}" y="31" fill="var(--muted)" font-size="9.5" font-weight="700">${n.title}</text>
      <text x="${n.x + 10}" y="52" fill="var(--text)" font-size="11.5" font-weight="700">${n.l1}</text>
      <text x="${n.x + 10}" y="70" fill="var(--muted)" font-size="10">${n.l2}</text>
    </g>
  `).join("");
  host.innerHTML = `<svg viewBox="0 0 952 96" role="img" aria-label="Live plant utility and ramp schematic">${arrows}${boxes}</svg>`;
}

function renderGantt(schedule, totalDays) {
  const width = 760;
  const rowH = 32;
  const height = schedule.length * rowH + 34;
  const scale = (width - 285) / Math.max(1, totalDays);
  const rows = schedule.map((p, idx) => {
    const y = 20 + idx * rowH;
    const x = 180 + p.es * scale;
    const w = Math.max(8, p.duration_days * scale);
    const fill = p.on_critical_path ? "#ef4444" : "#38bdf8";
    return `<text x="8" y="${y + 16}" fill="currentColor" font-size="11" font-weight="600">${p.pkg_id} (${p.target_stage})</text>
      <rect x="${x.toFixed(1)}" y="${y + 4}" width="${w.toFixed(1)}" height="18" rx="4" fill="${fill}" opacity="0.88"></rect>
      <text x="${(x + w + 6).toFixed(1)}" y="${y + 16}" fill="currentColor" font-size="10">${p.duration_days}d${p.on_critical_path ? " [CP]" : ""}</text>`;
  }).join("");
  document.getElementById("ifc-gantt").innerHTML = `<svg viewBox="0 0 ${width} ${height}" role="img">${rows}</svg>`;
}

function renderSpcChart(vals, lsl, usl, mean) {
  if (!vals.length) return;
  const width = 520;
  const height = 160;
  const minV = Math.min(lsl, ...vals) - (usl - lsl) * 0.15;
  const maxV = Math.max(usl, ...vals) + (usl - lsl) * 0.15;
  const yOf = (v) => height - 20 - ((v - minV) / Math.max(1e-6, maxV - minV)) * (height - 40);
  const xOf = (i) => 35 + (i / Math.max(1, vals.length - 1)) * (width - 55);
  const pts = vals.map((v, i) => `${xOf(i).toFixed(1)},${yOf(v).toFixed(1)}`).join(" ");
  const dots = vals.map((v, i) => `<circle cx="${xOf(i).toFixed(1)}" cy="${yOf(v).toFixed(1)}" r="4" fill="${v < lsl || v > usl ? "#ef4444" : "#22c55e"}" />`).join("");
  document.getElementById("spc-chart").innerHTML = `<svg width="${width}" height="${height}" viewBox="0 0 ${width} ${height}">
    <line x1="35" y1="${yOf(usl).toFixed(1)}" x2="${width - 20}" y2="${yOf(usl).toFixed(1)}" stroke="#ef4444" stroke-dasharray="4 3" />
    <line x1="35" y1="${yOf(lsl).toFixed(1)}" x2="${width - 20}" y2="${yOf(lsl).toFixed(1)}" stroke="#ef4444" stroke-dasharray="4 3" />
    <line x1="35" y1="${yOf(mean).toFixed(1)}" x2="${width - 20}" y2="${yOf(mean).toFixed(1)}" stroke="#38bdf8" stroke-dasharray="2 2" />
    <polyline fill="none" stroke="#38bdf8" stroke-width="2" points="${pts}" />
    ${dots}
  </svg>`;
}

async function callEngine(endpoint, payload, localFn) {
  if (liveApiAvailable) {
    try {
      const resp = await fetch(endpoint, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
      if (resp.ok) {
        const data = await resp.json();
        return { outputs: data.outputs, hash: data.evidence.combined_sha256.slice(0, 12) };
      }
    } catch { /* Fall through to local deterministic engine */ }
  }
  const outputs = localFn(payload);
  const hash = (await sha256Hex(outputs)).slice(0, 12);
  return { outputs, hash };
}

async function refreshAll() {
  const sc = STATIC_SCENARIOS[currentScenarioKey];
  const powerPayload = {
    ...sc.power,
    critical_process_mw: +document.getElementById("p-proc").value,
    cup_utility_mw: +document.getElementById("p-cup").value,
    compute_whitespace_mw: +document.getElementById("p-comp").value,
    utility_interconnect_mw: +document.getElementById("p-util").value,
    onsite_prime_gen_mw: +document.getElementById("p-gen").value,
    ambient_temp_c: +document.getElementById("p-temp").value,
    ride_through_hours: +document.getElementById("p-hours").value,
    redundancy_scheme: document.getElementById("p-red").value,
  };
  const pRes = await callEngine("/api/power-bess/evaluate", powerPayload, evalPowerLocal);
  document.getElementById("kpi-power-status").textContent = pRes.outputs.gate_status;
  document.getElementById("kpi-power-status").className = `kpi-value status-${pRes.outputs.gate_status}`;
  document.getElementById("kpi-power-detail").textContent = `${pRes.outputs.total_real_mw} MW · ${pRes.outputs.bess_blocks_required} BESS Blocks`;
  document.getElementById("power-hash").textContent = `SHA-256: ${pRes.hash}`;
  renderMetrics("power-metrics", [
    ["Total Load", `${pRes.outputs.total_real_mw} MW`],
    ["Apparent Power", `${pRes.outputs.apparent_mva} MVA`],
    ["Substation Bays", `${pRes.outputs.total_bays_required}`],
    ["Supply Margin", `${pRes.outputs.supply_margin_mw} MW`],
    ["BESS Blocks", `${pRes.outputs.bess_blocks_required}`],
    ["BESS C-Rate", `${pRes.outputs.effective_c_rate} C`],
  ]);
  document.getElementById("power-findings").innerHTML = pRes.outputs.findings.map((f) => `<li>${f}</li>`).join("");

  const cupPayload = {
    ...sc.cup,
    cooling_load_mw: +document.getElementById("c-cool").value,
    chw_supply_temp_c: +document.getElementById("c-sup").value,
    chw_return_temp_c: +document.getElementById("c-ret").value,
    solid_feed_tph: +document.getElementById("c-tph").value,
    calciner_target_c: +document.getElementById("c-temp").value,
    waste_heat_recovery_frac: +document.getElementById("c-whr").value,
    chem_flow_m3_hr: +document.getElementById("c-flow").value,
    pipe_inner_diameter_mm: +document.getElementById("c-dia").value,
  };
  const cRes = await callEngine("/api/cup-thermal/evaluate", cupPayload, evalCupLocal);
  document.getElementById("kpi-cup-status").textContent = cRes.outputs.gate_status;
  document.getElementById("kpi-cup-status").className = `kpi-value status-${cRes.outputs.gate_status}`;
  document.getElementById("kpi-cup-detail").textContent = `${cRes.outputs.total_chillers_n_plus_1} Chillers · ${cRes.outputs.chem_velocity_m_s} m/s`;
  document.getElementById("cup-hash").textContent = `SHA-256: ${cRes.hash}`;
  renderMetrics("cup-metrics", [
    ["CHW ΔT", `${cRes.outputs.chw_delta_t_c} °C`],
    ["CHW Flow", `${cRes.outputs.chw_flow_gpm} GPM`],
    ["Chillers (N+1)", `${cRes.outputs.total_chillers_n_plus_1}`],
    ["Calciner Net", `${cRes.outputs.effective_thermal_mw} MW`],
    ["Chem Velocity", `${cRes.outputs.chem_velocity_m_s} m/s`],
  ]);
  document.getElementById("cup-findings").innerHTML = cRes.outputs.findings.map((f) => `<li>${f}</li>`).join("");

  const iRes = await callEngine("/api/ifc-governance/evaluate", { packages: sc.packages }, (p) => evalIfcLocal(p.packages));
  document.getElementById("kpi-ifc-status").textContent = iRes.outputs.gate_status;
  document.getElementById("kpi-ifc-status").className = `kpi-value status-${iRes.outputs.gate_status}`;
  document.getElementById("kpi-ifc-detail").textContent = `${iRes.outputs.project_duration_days}d CP · ${iRes.outputs.blocked_packages_count} Blocker(s)`;
  document.getElementById("ifc-hash").textContent = `SHA-256: ${iRes.hash}`;
  renderGantt(iRes.outputs.package_schedule, iRes.outputs.project_duration_days);
  document.querySelector("#ifc-table tbody").innerHTML = iRes.outputs.package_schedule.map((p) => `
    <tr>
      <td><strong>${p.pkg_id}</strong><br/><small>${p.title}</small></td>
      <td>${p.discipline}</td>
      <td>${p.current_stage} → ${p.target_stage}</td>
      <td>${p.es}–${p.ef}d</td>
      <td>${p.slack_days}d</td>
      <td class="${p.gate_ready ? "status-PASS" : "status-FAIL"}">${p.gate_ready ? "READY" : p.blockers.join(" ")}</td>
    </tr>
  `).join("");

  const vals = document.getElementById("s-data").value.split(",").map((x) => parseFloat(x.trim())).filter((x) => !Number.isNaN(x));
  const spcPayload = {
    ...sc.spc,
    lsl: +document.getElementById("s-lsl").value,
    usl: +document.getElementById("s-usl").value,
    calciner_zone_drift_c: +document.getElementById("s-drift").value,
    filtration_dp_bar: +document.getElementById("s-dp").value,
    measurements: vals,
  };
  const sRes = await callEngine("/api/process-spc/evaluate", spcPayload, evalSpcLocal);
  document.getElementById("kpi-spc-status").textContent = sRes.outputs.gate_status;
  document.getElementById("kpi-spc-status").className = `kpi-value status-${sRes.outputs.gate_status}`;
  document.getElementById("kpi-spc-detail").textContent = `Cpk ${sRes.outputs.cpk} · ${sRes.outputs.ramp_readiness}`;
  document.getElementById("spc-hash").textContent = `SHA-256: ${sRes.hash}`;
  renderSpcChart(vals, spcPayload.lsl, spcPayload.usl, sRes.outputs.mean);
  renderMetrics("spc-metrics", [
    ["Mean", `${sRes.outputs.mean}`],
    ["Std Dev", `${sRes.outputs.std_dev}`],
    ["Cp / Cpk", `${sRes.outputs.cp} / ${sRes.outputs.cpk}`],
    ["FPY Yield", `${sRes.outputs.first_pass_yield_pct}%`],
    ["Readiness", `${sRes.outputs.ramp_readiness}`],
  ]);
  document.getElementById("spc-findings").innerHTML = sRes.outputs.triage_actions.map((a) => `<li><strong>${a.priority}:</strong> ${a.action}</li>`).join("");
  renderPlantSchematic(pRes.outputs, cRes.outputs, iRes.outputs, sRes.outputs);
}

function loadScenario(key) {
  currentScenarioKey = key;
  const sc = STATIC_SCENARIOS[key];
  document.getElementById("p-proc").value = sc.power.critical_process_mw;
  document.getElementById("p-cup").value = sc.power.cup_utility_mw;
  document.getElementById("p-comp").value = sc.power.compute_whitespace_mw;
  document.getElementById("p-util").value = sc.power.utility_interconnect_mw;
  document.getElementById("p-gen").value = sc.power.onsite_prime_gen_mw;
  document.getElementById("p-temp").value = sc.power.ambient_temp_c;
  document.getElementById("p-hours").value = sc.power.ride_through_hours;
  document.getElementById("p-red").value = sc.power.redundancy_scheme;

  document.getElementById("c-cool").value = sc.cup.cooling_load_mw;
  document.getElementById("c-sup").value = sc.cup.chw_supply_temp_c;
  document.getElementById("c-ret").value = sc.cup.chw_return_temp_c;
  document.getElementById("c-tph").value = sc.cup.solid_feed_tph;
  document.getElementById("c-temp").value = sc.cup.calciner_target_c;
  document.getElementById("c-whr").value = sc.cup.waste_heat_recovery_frac;
  document.getElementById("c-flow").value = sc.cup.chem_flow_m3_hr;
  document.getElementById("c-dia").value = sc.cup.pipe_inner_diameter_mm;

  document.getElementById("s-lsl").value = sc.spc.lsl;
  document.getElementById("s-usl").value = sc.spc.usl;
  document.getElementById("s-drift").value = sc.spc.calciner_zone_drift_c;
  document.getElementById("s-dp").value = sc.spc.filtration_dp_bar;
  document.getElementById("s-data").value = sc.spc.measurements.join(", ");
  document.getElementById("moc-output").hidden = true;
  refreshAll();
}

async function init() {
  document.querySelectorAll(".tab").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tab").forEach((t) => { t.classList.remove("active"); t.setAttribute("aria-selected", "false"); });
      document.querySelectorAll(".panel").forEach((p) => p.classList.remove("active"));
      btn.classList.add("active");
      btn.setAttribute("aria-selected", "true");
      document.getElementById(`panel-${btn.dataset.tab}`).classList.add("active");
    });
  });

  document.getElementById("theme-toggle").addEventListener("click", (e) => {
    const html = document.documentElement;
    const next = html.getAttribute("data-theme") === "dark" ? "light" : "dark";
    html.setAttribute("data-theme", next);
    e.target.textContent = next === "dark" ? "Light Theme" : "Dark Theme";
  });

  document.getElementById("scenario-select").addEventListener("change", (e) => loadScenario(e.target.value));
  document.getElementById("run-power").addEventListener("click", refreshAll);
  document.getElementById("run-cup").addEventListener("click", refreshAll);
  document.getElementById("run-spc").addEventListener("click", refreshAll);

  document.getElementById("btn-simulate-moc").addEventListener("click", async () => {
    const sc = STATIC_SCENARIOS[currentScenarioKey];
    const mocPayload = { ...sc.moc, packages: sc.packages };
    const res = await callEngine("/api/moc/propagate", mocPayload, (p) => propagateMocLocal(p.packages, p));
    const o = res.outputs;
    const el = document.getElementById("moc-output");
    el.hidden = false;
    el.innerHTML = `<strong>${o.moc_id} — ${sc.moc.title}</strong><br/>Impacted: <code>${o.impacted_packages.join(" → ")}</code> · Schedule Slip: <strong>+${o.schedule_slip_days}d</strong> (${o.baseline_duration_days}d → ${o.post_moc_duration_days}d) · Cost Delta: <strong>+$${o.cost_delta_musd}M</strong> · Invalidated HAZOP: <strong>${o.invalidated_hazop_packages.length ? o.invalidated_hazop_packages.join(", ") : "None"}</strong>`;
  });

  try {
    const r = await fetch("/api/health");
    if (r.ok) {
      liveApiAvailable = true;
      document.getElementById("mode-badge").textContent = "MODE: LIVE_API";
    }
  } catch { /* Stay in STATIC_DEMO on GitHub Pages */ }

  loadScenario(currentScenarioKey);
}

if (typeof document !== "undefined") {
  document.addEventListener("DOMContentLoaded", init);
}

if (typeof module !== "undefined" && module.exports) {
  module.exports = { STATIC_SCENARIOS, evalPowerLocal, evalCupLocal, evalIfcLocal, propagateMocLocal, evalSpcLocal };
}
