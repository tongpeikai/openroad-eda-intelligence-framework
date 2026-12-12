# ORFS Engineering Extensions

This directory is an independent, dependency-free analysis layer for OpenROAD-flow-scripts (ORFS). It intentionally does not modify ORFS flow scripts or claim a P&R improvement.

Implemented contributions:

1. **Preflight and technology validator** checks RTL existence/top, SDC clock and I/O constraints, and correlates LEF macro/Liberty cell/pin populations plus routing-layer metadata before a run.
2. **STA diagnosis** parses path structure, cell/net-delay evidence, depth, endpoints and repeated cells from timing reports.
3. **Congestion risk** scores only reported overflow/density/GCell evidence and leaves hotspots empty when spatial data is absent.
4. **Stage-aware regression** finds the first stage whose candidate metrics exceed configurable relative thresholds.
5. **Resource scheduler** plans jobs against CPU and memory budgets, records retries and prevents unsafe admission.
6. **Constrained PPA explorer core** records deterministic configuration fingerprints, classifies failed/infeasible records with reasons, filters constraints before minimization Pareto ranking, and is suitable for checkpointed caller-owned orchestration.

The scheduler now executes an admitted subprocess, captures return status/stdout/stderr/runtime, and samples Linux `/proc` RSS when available. It returns `N/A` rather than fabricating memory on unsupported hosts.

`sdc.py` provides token-aware clock/generated-clock/I/O-delay/exception analysis. `examples/openroad_tech_probe.tcl` is a real OpenROAD 26Q2 technology-LEF smoke test; it reports Nangate45 layer/via inventory without pretending that a technology-only database is a placed design.

Run tests: `python -m unittest discover -s eda_enhancements/tests -v`.

The host used for this delivery exposed Python 3.13, Docker 29.9.3 and WSL2 6.18. WSL now has OpenROAD 26Q2, Yosys 0.33 and KLayout 0.28.16; Docker's Linux daemon is unavailable. Nangate45 LEF/LIB/GDS files are present in ORFS. Complete gcd RTL-to-GDS verification remains blocked by the incompatible Yosys version; no fabricated chip-flow QoR is reported.
