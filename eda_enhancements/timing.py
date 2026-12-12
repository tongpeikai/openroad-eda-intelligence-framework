"""Structure-aware parser for common OpenSTA report_timing output."""
import re

def diagnose_timing(report: str, top_n: int = 10) -> dict:
    paths=[]; current=None
    for line in report.splitlines():
        m=re.search(r"Startpoint:\s*(\S+).*", line); n=re.search(r"Endpoint:\s*(\S+)", line)
        if m: current={"startpoint":m.group(1),"cells":[],"net_delay":0.0,"cell_delay":0.0,"lines":[]}
        if current is None: continue
        if n: current["endpoint"]=n.group(1)
        current["lines"].append(line)
        cols=line.split()
        if len(cols)>=4 and re.match(r"^[+-]?\d", cols[-1]):
            try:
                delay=float(cols[-1]); current["cell_delay"] += delay
                if "fanout" in line.lower() or "net" in line.lower(): current["net_delay"] += delay
            except ValueError: pass
        cm=re.search(r"\b([A-Za-z0-9_/$]+)\s+\(([^)]+)\)", line)
        if cm: current["cells"].append({"pin":cm.group(1),"cell":cm.group(2)})
        if "slack (" in line.lower():
            sm=re.search(r"slack \([^)]*\)\s+([+-]?\d+(?:\.\d+)?)", line, re.I)
            if sm:
                current["slack"]=float(sm.group(1)); paths.append(current); current=None
    paths.sort(key=lambda x:x.get("slack",0))
    freq={}
    for p in paths:
        for c in p["cells"]: freq[c["cell"]]=freq.get(c["cell"],0)+1
    return {"path_count":len(paths),"paths":paths[:top_n],"repeated_cells":sorted(freq.items(),key=lambda x:-x[1])[:top_n]}
