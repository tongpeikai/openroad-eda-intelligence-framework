# Changelog

## 1.0.0-final

- Added real Nangate45 gcd RTL-to-GDSII experiment artifacts: final DEF, ODB, route guide and GDS.
- Recorded global-routing overflow 0 / 6027 µm and detailed-routing 3463 µm / 3163 vias.
- Added embedded KLayout `pya` DEF-to-GDS conversion and structural GDS verification scripts.
- Verified GDS top cell `gcd`, 20 layers, no empty cells and no orphan cells; signoff DRC/LVS remains out of scope.

## 1.0.0

- Initial independent release of six EDA intelligence contributions and the Resource Scheduler.
- Added real Nangate45 LEF/Liberty analysis records and OpenROAD 26Q2 probes.
- Added lightweight Python CI and 5/5 local tests.
