# OpenROAD EDA Intelligence Framework

Independent engineering extensions for [OpenROAD-flow-scripts (ORFS)](https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts), focused on explainable EDA analysis rather than replacing the upstream RTL-to-GDSII flow.

## What is independent here?

```mermaid
flowchart LR
  A[RTL / SDC / LEF / Liberty / reports] --> B[Preflight + technology consistency]
  B --> C[STA path diagnosis]
  B --> D[SDC constraint intelligence]
  C --> E[Stage-aware QoR diagnosis]
  A --> F[Congestion evidence analyzer]
  E --> G[Constrained PPA frontier]
  G --> H[Resource-aware experiment scheduler]
```

The six contributions are:

1. **Technology Library Analyzer** — correlates LEF macros and Liberty cells, compares logical/physical PIN sets, classifies power-only differences, and extracts database units and routing-layer resources.
2. **SDC Constraint Intelligence** — token-aware clock, generated-clock, I/O-delay and exception analysis with duplicate and unsupported-command diagnostics.
3. **STA Critical Path Diagnosis** — parses path structure, endpoint/cell evidence, delay contributions and repeated-cell bottlenecks from timing reports.
4. **Congestion Risk Analyzer** — computes an evidence-based risk score from overflow, density and GCell indicators; it never invents hotspot coordinates.
5. **Stage-aware QoR Regression Diagnosis** — compares normalized stage metrics and identifies the first threshold-crossing regression.
6. **Constrained PPA Explorer** — validates feasible experiment records, classifies failures, fingerprints configurations and computes a minimization Pareto frontier.

The Resource Scheduler is supporting infrastructure: bounded CPU/memory admission, subprocess execution, timeout/failure states and Linux RSS sampling.

## Evidence from real repository files

Using ORFS Nangate45 files:

- 134 LEF cells, 135 Liberty cells, 134 same-name matches.
- Liberty-only cell: `TAPCELL_X1`; no LEF-only cells.
- Eight clock-gating cells expose a physical/logical modeling difference: LEF-only `VDD,VSS`, Liberty-only `IQ`.
- Technology LEF database units: 2000; 10 routing layers were extracted.
- Sky130 gcd SDC: 2 clocks and 2 I/O delays; unsupported commands are reported explicitly.

OpenROAD 26Q2 was actually executed against Nangate45 technology LEF and Liberty. It reported 22 layers, 27 vias, and `get_lib_cells *` returned 135 cells. This is a tool-level library/database validation, not a completed chip flow.

## Reproduce

```text
python -m unittest discover -s eda_enhancements/tests -v
python -m compileall -q eda_enhancements
```

OpenROAD probes, when OpenROAD 26Q2 is installed, are in `eda_enhancements/examples/`. They require local ORFS Nangate45 files and do not download PDKs.

## Scope and limitations

The available WSL environment has OpenROAD 26Q2, Yosys 0.33 and KLayout 0.28.16. Complete gcd RTL-to-GDSII was not completed because Yosys 0.33 is incompatible with this ORFS snapshot. This repository therefore makes no claims about WNS, TNS, DRC, routed congestion, area, power or PPA improvement. STA/congestion/PPA results here are report/static-data algorithms and controlled tests unless explicitly marked as OpenROAD tool validation.

This is an independent layer, not an upstream ORFS contribution. The source snapshot had no `.git` metadata, so no upstream commit or personal Git history is asserted.

## License and upstream attribution

ORFS build/run scripts use the BSD 3-Clause license; see [LICENSE](LICENSE) and [NOTICE](NOTICE). Third-party tools, platforms and designs retain their own licenses. No ORFS source tree or PDK is redistributed by this repository.
