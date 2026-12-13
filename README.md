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

OpenROAD 26Q2 was actually executed against Nangate45 technology LEF and Liberty. It reported 22 layers, 27 vias, and `get_lib_cells *` returned 135 cells.

## Real gcd RTL-to-GDSII validation

Using the existing Yosys 0.33, OpenROAD 26Q2 and Nangate45 files, the gcd design completed synthesis through floorplan, PDN, placement, CTS, global routing and detailed routing. The synthesis was an external Yosys netlist imported through ORFS (`SYNTH_NETLIST_FILES`); it was not the incompatible native ORFS Yosys path.

Measured routing evidence:

- Global routing overflow: 0; wirelength: 6027 µm.
- Detailed routing wirelength: 3463 µm; vias: 3163.
- Final GDS: `eda_enhancements/experiments/gcd_rtl_to_gds/6_final.gds`, 585,810 bytes.
- GDS SHA256: `edbf5193e1c0f10c1340ba1ad5f2bfec0a210b2461713cf5c70535eadf3f1c05`.
- KLayout 0.28.16 embedded `pya` validation: top cell `gcd`, 20 layers, no empty cells, no orphan cells.

Reproduce the conversion/validation without rerunning RTL-to-route:

```text
cd OpenROAD-flow-scripts-master
klayout -b -r eda_enhancements/experiments/gcd_rtl_to_gds/run_def2stream_embedded.py
klayout -b -r eda_enhancements/experiments/gcd_rtl_to_gds/verify_gds_embedded.py
```

The final DEF/ODB/GDS and route guide are retained with the experiment record. This is a real routed GDS generation and database conversion result, not a claim of signoff DRC/LVS. Power is N/A; RCX extraction was skipped because the available platform flow did not provide a compatible extraction command. The detailed-route report/logs must be consulted for router violations; an empty report file alone is not treated as signoff.

## Reproduce

```text
python -m unittest discover -s eda_enhancements/tests -v
python -m compileall -q eda_enhancements
```

OpenROAD probes, when OpenROAD 26Q2 is installed, are in `eda_enhancements/examples/`. They require local ORFS Nangate45 files and do not download PDKs.

## Scope and limitations

The available WSL environment has OpenROAD 26Q2, Yosys 0.33 and KLayout 0.28.16. Native ORFS synthesis remains incompatible with Yosys 0.33; the validated flow therefore uses an explicitly recorded external Yosys netlist. The result is not a signoff claim: WNS/TNS and power are not used to claim optimization improvement, RCX extraction/LVS were not completed, and no signoff DRC is asserted. STA/congestion/PPA results are report/static-data algorithms and controlled tests unless explicitly marked as OpenROAD tool validation.

This is an independent layer, not an upstream ORFS contribution. The source snapshot had no `.git` metadata, so no upstream commit or personal Git history is asserted.

## License and upstream attribution

ORFS build/run scripts use the BSD 3-Clause license; see [LICENSE](LICENSE) and [NOTICE](NOTICE). Third-party tools, platforms and designs retain their own licenses. No ORFS source tree or PDK is redistributed by this repository.
