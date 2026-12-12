"""Evidence-based congestion scoring; never invents hotspot coordinates."""
import re
def analyze_congestion(report: str, density=None, wirelength=None) -> dict:
    def num(pattern):
        m=re.search(pattern,report,re.I); return float(m.group(1)) if m else None
    overflow=num(r"(?:total\s+)?overflow\s*[:=]\s*([\d.]+)")
    gcell=num(r"(?:gcell|global routing).*?(?:overflow|utilization)\s*[:=]\s*([\d.]+)")
    score=sum(v for v in (overflow and min(1,overflow/100), density and max(0,min(1,(density-.7)/.3)), gcell and min(1,gcell/100)) if v is not None)/max(1,sum(v is not None for v in (overflow,density,gcell)))
    return {"risk_score":round(score,4),"risk":"high" if score>=.66 else "medium" if score>=.33 else "low","metrics":{"overflow":overflow,"density":density,"wirelength":wirelength,"gcell_indicator":gcell},"hotspots":[],"hotspots_note":"No spatial hotspot reported; coordinates intentionally omitted."}
