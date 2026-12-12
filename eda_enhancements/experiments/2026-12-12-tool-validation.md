# 2026-12-12 tool validation

This record separates tool integration from unit tests and does not claim a completed chip flow.

| Item | Result |
|---|---|
| WSL | Ubuntu 24.04.5, amd64, WSL2 kernel 6.18 |
| OpenROAD | 26Q2-1164-g08f67ee5ec, official Ubuntu 24.04 package, 63.8 MB |
| Yosys | 0.33 Ubuntu package; incompatible with this ORFS synthesis entry |
| KLayout | 0.28.16 |
| Nangate45 inputs | LEF/LIB/GDS present in `flow/platforms/nangate45` |
| Docker | installed on Windows, Linux daemon unavailable |

## OpenROAD tool-level result

Command:

```text
ORFS_NANGATE_TECH_LEF=flow/platforms/nangate45/lef/NangateOpenCellLibrary.tech.lef
openroad -exit eda_enhancements/examples/openroad_tech_probe.tcl
```

Observed real OpenROAD output: the LEF was loaded with **22 layers and 27 vias**. The area command then returned `no network has been linked`, which is expected because the probe intentionally loads technology LEF only.

## Negative gcd result

The official gcd make invocation reached the synthesis entry but failed before producing RTLIL because the available Yosys 0.33 could not execute the current ORFS canonicalization entry. The original terminal log was `/tmp/orfs-gcd.log` during execution; no result was promoted to a successful experiment. The compatible OSS CAD Suite download was stopped due to impractical transfer speed, and its incomplete temporary archive was removed.

## Static real-file analyses

Using repository Nangate45 macro LEF and typical Liberty: 134 LEF cells, 135 Liberty cells, 134 name matches. The complete cell-set difference is `Liberty-only: TAPCELL_X1`; there are no LEF-only cells. Of the common cells, 126 differences are power-only LEF pins (physical VDD/VSS pins absent from logical Liberty pin declarations). The 8 non-power differences are exactly `CLKGATETST_X1`, `CLKGATETST_X2`, `CLKGATETST_X4`, `CLKGATETST_X8`, `CLKGATE_X1`, `CLKGATE_X2`, `CLKGATE_X4`, and `CLKGATE_X8`: each has LEF-only `VDD,VSS` and Liberty-only `IQ`. These are clock-gating cell modeling differences, not silently treated as equivalent. The technology LEF reports database units 2000 and 10 routing layers.

Using `flow/designs/sky130hd/gcd/constraint.sdc`: 2 clocks, 2 I/O delays, 0 generated clocks, 0 path exceptions, 0 warnings. The analyzer explicitly reports unsupported commands such as `current_design` and `set_clock_latency`; it does not silently discard them.

## OpenROAD library probe

Command:

```text
openroad -exit eda_enhancements/examples/openroad_library_probe.tcl
```

Real output: technology LEF created 22 layers and 27 vias; `read_liberty` completed and the OpenROAD Tcl collection `get_lib_cells *` returned 135 cells. The probe also exposed compatibility warnings when the macro LEF is loaded without its technology LEF (undefined `metal1` and site references); this is a real configuration-order diagnostic, not a suppressed error.
