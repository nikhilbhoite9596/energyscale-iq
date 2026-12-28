# EnergyScale IQ — DESIGN.md

Canonical design system specification following `google-labs-code/design.md`, `google-gemini/demolab` subtractive craft, `Nutlope/hallmark` anti-slop floor, `wheresryan22/anatomy` math-driven schematics, and `transitions.dev` reduced-motion guards.

## 1. Visual Philosophy (Subtractive Engineering Craft)
- **Zero AI-Slop:** No decorative neon gradients, no heavy drop-shadows, no gratuitous pill clutter, no ornamental icons that carry no data.
- **Flat, High-Contrast Ground:** Default crisp light engineering-sheet ground (`#FFFFFF` / `#F8FAFC`) with an optional WCAG AA dark telemetry theme (`#0B1117` / `#111822`).
- **One Restrained Accent:** Industrial Blueprint Blue (`#0369A1` light / `#38BDF8` dark) for active controls and flow lines; reserve semantic colors strictly for deterministic engineering gates (`PASS`, `WARN`, `FAIL`).
- **Tabular Precision:** Every numeric readout, table cell, chart label, and SHA-256 digest enforces `font-variant-numeric: tabular-nums`.

## 2. Typography & Hierarchy
- **UI Sans:** `Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif`
- **Telemetry / Code Mono:** `ui-monospace, SFMono-Regular, Menlo, Consolas, monospace`
- **Scale:** Compact header (`1.125rem`), section titles (`0.95rem`), uppercase micro-labels (`0.72rem`, `0.06em` tracking), KPI figures (`1.35rem`, `700`).

## 3. Math-Driven Plant Schematic (`Anatomy` / `Inkworks` Pattern)
- Live SVG process & utility flow diagram (`Grid & Prime Gen → Substation & BESS → Central Utility Plant → Calciner & Chem Header → Process Ramp / SPC`).
- Every node's badge, flow label (MW, MVA, GPM, m/s, Cpk), and stroke status is computed directly from the 4 deterministic engines—never static artwork.

## 4. Motion & Accessibility Floor
- All transitions capped at `140ms cubic-bezier(0.2, 0, 0, 1)` on opacity/border/color only.
- Strict `@media (prefers-reduced-motion: reduce)` override disables all animations and transitions.
- Every SVG chart uses responsive `viewBox` + `width: 100%; height: auto` with guaranteed label padding to prevent right-edge clipping across desktop, tablet, and mobile viewports.
