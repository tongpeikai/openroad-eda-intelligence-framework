"""Constrained experiment ledger and Pareto filtering."""
import hashlib, json
def experiment_fingerprint(config, tool_versions=None):
    payload=json.dumps({"config":config,"tool_versions":tool_versions or {}},sort_keys=True,separators=(",",":"))
    return hashlib.sha256(payload.encode()).hexdigest()[:16]

def classify_experiments(points, constraints=None):
    constraints=constraints or {}
    out=[]
    for p in points:
        reason=p.get("failure")
        if not reason:
            for key,limit in constraints.items():
                if p.get(key) is None: reason=f"missing_{key}"; break
                if p[key]>limit: reason=f"constraint_{key}"; break
        q=dict(p); q["feasible"]=not reason; q["infeasible_reason"]=reason; out.append(q)
    return out

def pareto_frontier(points, objectives=("timing","area","power"), constraints=None):
    # all objectives are minimized; missing values are not silently imputed
    valid=[p for p in classify_experiments(points,constraints) if p["feasible"] and all(isinstance(p.get(k),(int,float)) for k in objectives)]
    out=[]
    for p in valid:
        if not any(all(q[k]<=p[k] for k in objectives) and any(q[k]<p[k] for k in objectives) for q in valid): out.append(p)
    return out
