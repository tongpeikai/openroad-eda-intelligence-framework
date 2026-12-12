# Project Development Report

## Scope and provenance

The inspected directory is an ORFS source snapshot, but has no `.git` directory. Branch, HEAD, remotes, upstream commit and submodule checkout state are therefore **unavailable**, not inferred. `.gitmodules` declares `tools/yosys` and `tools/OpenROAD`; neither was downloaded or changed. The visible top-level license artifact is `LICENSE_BUILD_RUN_SCRIPTS`; no license file was added or removed.

Existing evidence: `flow/util/genMetrics.py` and `checkQorMetrics.py` collect/check scalar QoR; `flow/scripts/run_command.py` records command timing/resource information; `flow/util/endpointSlack.py` provides endpoint slack analysis. No independent implementation of the six capabilities below was found in the targeted paths.

## Contributions

| Contribution | Independent implementation | Files | Verification |
|---|---|---|---|
| RTL/SDC/platform preflight | Structured errors/warnings for missing files, top, clocks, I/O delays and technology inputs | `eda_enhancements/preflight.py` | Valid temporary RTL/SDC fixture passes; missing inputs are classified |
| STA critical-path diagnosis | Path records, endpoint/cell evidence, delay accumulation and repeated-cell ranking | `eda_enhancements/timing.py` | Controlled timing-report fragment yields one negative-slack path |
| Congestion risk | Evidence-only normalized score from overflow/density/GCell indicators; no invented coordinates | `eda_enhancements/congestion.py` | Overflow/density fixture produces score and empty hotspot list |
| Stage-aware regression | Relative per-stage deltas and first regressing stage | `eda_enhancements/regression.py` | Place-stage timing regression is identified before route |
| Resource-aware scheduler | CPU/memory admission plan, deferred jobs, retry/failure state | `eda_enhancements/scheduler.py` | 1-CPU/100-MB plan defers second 80-MB job |
| Multi-objective PPA core | Strict measured-record validation and minimization Pareto filter | `eda_enhancements/explorer.py` | Dominated candidate is removed |

### Tool-constrained depth additions

The compatible Yosys upgrade was stopped under the explicit download/compile stop-loss policy. Existing Ubuntu Yosys is 0.33; the gcd synthesis attempt failed at the synthesis entry and its negative log was retained. OpenROAD 26Q2 and KLayout 0.28.16 are installed. The incomplete OSS CAD Suite archive was removed.

`tech.py` correlates Nangate45 LEF macro blocks with Liberty cells, compares pin sets, and extracts routing-layer metadata. On repository inputs it observed 134 LEF cells, 135 Liberty cells and 134 name matches; the current 134 pin-mismatch result is retained as a parser-calibration negative diagnostic. `sdc.py` found 2 clocks, 2 I/O delays, no generated clocks, no exceptions and no warnings in the repository gcd SDC. This is static constraint analysis, not OpenSTA timing.

`examples/openroad_tech_probe.tcl` loaded the real Nangate45 technology LEF through OpenROAD; OpenROAD reported 22 layers and 27 vias. The subsequent area query correctly failed because no design network was loaded.

## Testing and quantitative claims

The test suite contains 5 tests and exercises all six modules, including a real local Python subprocess launch, scheduler state transition, LEF/Liberty semantic fixture, SDC semantic fixture, and real Nangate45 cross-file integration. The test command is:

```text
python -m unittest discover -s eda_enhancements/tests -v
```

Result on 2026-12-12: `Ran 5 tests ... OK`; Python bytecode compilation passed and OpenROAD LEF/Liberty loading passed. WSL2 has OpenROAD 26Q2, Yosys 0.33 and KLayout 0.28.16; Docker's Linux daemon is unavailable. Complete gcd integration was not possible after the compatible Yosys upgrade was stopped. No timing, area, wirelength, congestion, DRC, runtime, memory-saving or PPA improvement is claimed.

## Limitations and next step

The STA and congestion parsers intentionally support common report patterns rather than every OR/OpenSTA version. A future Git-backed checkout with built tools should add golden reports from a small public platform/design and a thin ORFS flow adapter. The scheduler now launches and samples local subprocesses, but does not yet perform full multi-process admission orchestration. Power extraction, OpenDB bindings, and real gcd RTL-to-GDSII evidence remain blocked on the missing toolchain.

## Compliance

All new code is under `eda_enhancements/` and does not alter original flow data, submodules, Tcl contracts or Makefile contracts. Upstream source and licensing remain untouched; this report does not assert an upstream commit or contribution attribution.
