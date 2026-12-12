"""Fail-fast validation of RTL/SDC/platform inputs without requiring OR binaries."""
from pathlib import Path
import re

def validate_design(config: dict) -> dict:
    errors, warnings, checks = [], [], []
    rtl = [Path(x) for x in config.get("rtl", [])]
    for p in rtl:
        if not p.exists(): errors.append(f"missing RTL: {p}")
    checks.append({"name":"rtl_files", "status":"error" if errors else "pass", "count":len(rtl)})
    top = config.get("top")
    text = "\n".join(p.read_text(errors="ignore") for p in rtl if p.exists())
    if top and not re.search(rf"\bmodule\s+{re.escape(top)}\b", text): errors.append(f"top module not found: {top}")
    sdc_path = Path(config.get("sdc", ""))
    sdc = sdc_path.read_text(errors="ignore") if sdc_path.exists() else ""
    if not sdc_path.exists(): errors.append(f"missing SDC: {sdc_path}")
    clocks = re.findall(r"create_clock\b", sdc)
    if not clocks: errors.append("SDC has no create_clock")
    if not re.search(r"set_(input|output)_delay\b", sdc): warnings.append("SDC has no input/output delay")
    checks.append({"name":"sdc_constraints", "status":"error" if not clocks else "pass", "clocks":len(clocks)})
    for key in ("lef", "lib", "techlef"):
        val = config.get(key)
        if val and not Path(val).exists(): errors.append(f"missing {key}: {val}")
    return {"status":"error" if errors else ("warning" if warnings else "pass"), "errors":errors, "warnings":warnings, "checks":checks}
