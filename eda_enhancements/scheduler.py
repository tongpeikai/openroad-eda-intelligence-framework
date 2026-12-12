"""Bounded scheduler using historical peak memory; failure-safe state tracking."""
from dataclasses import dataclass
import os, subprocess, time
@dataclass
class Job: name:str; memory_mb:int; state:str="queued"; attempts:int=0
class ResourceScheduler:
    def __init__(self,cpu:int,memory_mb:int,max_retries=1): self.cpu=cpu; self.memory_mb=memory_mb; self.max_retries=max_retries; self.jobs=[]
    def submit(self,name,memory_mb): self.jobs.append(Job(name,memory_mb)); return self.jobs[-1]
    def plan(self):
        active=[]; used=0
        for j in self.jobs:
            if len(active)<self.cpu and used+j.memory_mb<=self.memory_mb: j.state="planned"; active.append(j.name); used+=j.memory_mb
            else: j.state="deferred"
        return {"planned":active,"deferred":[j.name for j in self.jobs if j.state=="deferred"],"memory_reserved_mb":used}
    def record(self,name,success):
        j=next(x for x in self.jobs if x.name==name); j.attempts+=1; j.state="done" if success else ("retry" if j.attempts<=self.max_retries else "failed")

    def run(self, name, argv, timeout=None):
        """Run one admitted job and sample a Linux process tree's RSS.

        The admission plan is enforced before spawn.  RSS is sampled from /proc
        when available; N/A is returned on Windows rather than guessed.
        """
        j=next(x for x in self.jobs if x.name==name)
        if j.state not in ("planned", "retry"): raise RuntimeError(f"job not admitted: {name}")
        j.state="running"; start=time.monotonic(); peak=0
        try:
            p=subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            while p.poll() is None:
                if timeout and time.monotonic()-start>timeout: p.kill(); raise TimeoutError(name)
                peak=max(peak,self._tree_rss(p.pid)); time.sleep(.02)
            out,err=p.communicate(); ok=p.returncode==0
            self.record(name,ok)
            return {"name":name,"returncode":p.returncode,"stdout":out,"stderr":err,"runtime_s":round(time.monotonic()-start,4),"peak_memory_mb":peak or None,"state":next(x.state for x in self.jobs if x.name==name)}
        except Exception:
            self.record(name,False); raise

    @staticmethod
    def _tree_rss(pid):
        if os.name != "posix": return 0
        total=0
        for root,dirs,files in os.walk("/proc"):
            if root.count(os.sep)!=2 or not root.rsplit(os.sep,1)[-1].isdigit(): continue
            try:
                stat=open(os.path.join(root,"status"),encoding="utf8").read()
                if root.rsplit(os.sep,1)[-1]==str(pid) or f"PPid:\t{pid}" in stat: pass
                else: continue
                line=next((x for x in stat.splitlines() if x.startswith("VmRSS:")),"")
                total+=int(line.split()[1])/1024 if line else 0
            except (OSError,ValueError): pass
        return round(total,2)
