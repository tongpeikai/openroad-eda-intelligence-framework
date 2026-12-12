"""Stage-aware first-regression attribution, distinct from ORFS metric generation."""
def diagnose_regression(baseline: dict, candidate: dict, thresholds=None) -> dict:
    thresholds=thresholds or {"timing":.05,"area":.05,"wirelength":.10,"congestion":.10,"drc":0}
    stages=[]
    for stage, b in baseline.items():
        c=candidate.get(stage,{}); changes={}
        for k,bv in b.items():
            cv=c.get(k)
            if isinstance(bv,(int,float)) and isinstance(cv,(int,float)) and bv!=0:
                changes[k]=round((cv-bv)/abs(bv),4)
        bad=[k for k,v in changes.items() if v>thresholds.get(k,0.05)]
        stages.append({"stage":stage,"changes":changes,"regressions":bad})
    first=next((x["stage"] for x in stages if x["regressions"]),None)
    return {"first_regression_stage":first,"stages":stages,"evidence":"relative candidate/baseline metric deltas"}
