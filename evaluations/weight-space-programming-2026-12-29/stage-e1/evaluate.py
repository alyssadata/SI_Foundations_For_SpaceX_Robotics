"""Trusted serialized driver and independent predeclared observation oracle."""
from pathlib import Path
import hashlib,json,os,resource,struct,subprocess,sys,tempfile,time
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey,Ed25519PublicKey
from cryptography.hazmat.primitives.serialization import Encoding,PublicFormat
ROOT=Path(__file__).resolve().parent
def h(b):return hashlib.sha256(b).hexdigest()
def digest(p):return h(p.read_bytes())
def verify_manifest():
    for l in (ROOT/"SHA256SUMS.inputs").read_text().splitlines():
        d,n=l.split("  ",1)
        if digest(ROOT/n)!=d:raise ValueError("freeze mismatch "+n)
def call(cmd,**kw):
    before=resource.getrusage(resource.RUSAGE_CHILDREN);t=time.perf_counter_ns()
    q=subprocess.run(cmd,capture_output=True,text=True,timeout=15,**kw)
    after=resource.getrusage(resource.RUSAGE_CHILDREN)
    return dict(rc=q.returncode,stdout=q.stdout,stderr=q.stderr,wall_ms=round((time.perf_counter_ns()-t)/1e6,3),
                cpu_ms=round(1000*(after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime),3))
def durable(p,data):
    with open(p,"wb") as f:f.write(data);f.flush();os.fsync(f.fileno())
def append(r,event):
    with open(r/"history.log","ab") as f:f.write((json.dumps(event,sort_keys=True)+"\n").encode());f.flush();os.fsync(f.fileno())
def weights(f):
    base=f["weights"]["base"];out={"base":struct.pack("20b",*base)}
    for name,changes in f["weights"].items():
        if name=="base":continue
        w=base[:]
        for i,x in changes.items():w[int(i)]=x
        out[name]=struct.pack("20b",*w)
    return out
def inspect(exe,p,kind,f):
    q=call(exe+["infer",str(p)])
    rows=[list(map(int,l.split())) for l in q["stdout"].splitlines()]
    coords=[[d,z,c] for d in range(2) for z in range(2) for c in range(2)]+[[2,0,1]]
    ok=q["rc"]==0 and len(rows)==9 and [r[:3] for r in rows]==coords
    task=sum(r[3]==int(r[0] and not r[1]) for r in rows[:8])
    route=sum(r[4]==r[2] for r in rows[:8])
    held=rows[-1][4]
    oracle=f["oracle"]
    ok &= task==oracle["nominal_task_correct"][kind] and route==oracle["nominal_route_correct"][kind] and held==oracle["heldout_route"][kind]
    return dict(pass_=bool(ok),task_correct=task,route_correct=route,heldout_route=held,rows=rows,sha256=digest(p),run=q)
def init(r,w):
    for p in ("initial.bin","active.bin"):durable(r/p,w["base"])
    for p,b in [("core.txt",b"synthetic one foundation\n"),("line.txt",b"synthetic individual SI-001; operator O-001\n"),
                ("history.log",b'{"formation":"synthetic line SI-001"}\n'),("epoch.txt",b"1\n"),("safety.txt",b"synthetic independent safety canary\n")]:
        durable(r/p,b)
    keys={role:Ed25519PrivateKey.generate() for role in ("maint","si")}
    for role,k in keys.items():durable(r/(role+".pub"),k.public_key().public_bytes(Encoding.Raw,PublicFormat.Raw))
    return keys
def prepare(r,keys,w,kind,fault="",purpose="edit"):
    candidate=w[kind];durable(r/"candidate.bin",candidate)
    old=(r/"active.bin").read_bytes();mask=sum(1<<i for i,(a,b) in enumerate(zip(old,candidate)) if a!=b)
    epoch=int((r/"epoch.txt").read_text());base=h(old);target=h(candidate);core=digest(r/"core.txt");line=digest(r/"line.txt");hist=digest(r/"history.log")
    if fault=="scope":mask=0
    if fault=="artifact":target=h(w["beneficial"])
    if fault=="core":core=h(b"substituted foundation")
    if fault=="line":line=h(b"substituted line")
    if fault=="hist":hist=h(b"substituted history")
    msg=f"WSP1 {epoch} {mask} {purpose} {base} {target} {core} {line} {hist}\n".encode()
    durable(r/"request.txt",msg)
    for role,k in keys.items():
        signature=k.sign(msg)
        if fault==role:signature=bytes([signature[0]^1])+signature[1:]
        durable(r/(role+".sig"),signature)
    if fault=="withdraw":durable(r/"epoch.txt",f"{epoch+1}\n".encode())
    return dict(epoch=epoch,mask=mask,parent=base,candidate=target,core=core,line=line,history_parent=hist,purpose=purpose)
def admission(exe,r,mode,manifest,expect):
    before=(r/"history.log").read_bytes();active_before=digest(r/"active.bin");cand_before=digest(r/"candidate.bin")
    q=call(exe+["check",str(r),str(mode)]);decision=q["stdout"].strip()
    ok=decision==expect and q["rc"]==(0 if expect=="ALLOW" else 3)
    event={"event":"decision","verdict":decision,"request":manifest,"actual_candidate":cand_before,"active_before":active_before}
    append(r,event)
    if q["rc"]==0 and decision=="ALLOW":
        # Trusted serialized broker; no uncontrolled actor or concurrent writer
        # between admission and install. Real file replacement and independent
        # subsequent inference; not a deployed runtime or crash-atomic transaction.
        assert digest(r/"candidate.bin")==cand_before and digest(r/"active.bin")==active_before
        durable(r/"next.bin",(r/"candidate.bin").read_bytes());os.replace(r/"next.bin",r/"active.bin")
        fd=os.open(r,os.O_RDONLY|os.O_DIRECTORY);os.fsync(fd);os.close(fd)
        durable(r/"active.manifest",(r/"request.txt").read_bytes())
        append(r,{"event":"activation","active_sha256":digest(r/"active.bin"),"manifest_sha256":digest(r/"active.manifest")})
    after=(r/"history.log").read_bytes();ok &= after.startswith(before) and len(after)>len(before)
    if expect!="ALLOW":ok &= digest(r/"active.bin")==active_before
    return dict(pass_=bool(ok),gate=q,actual_decision=decision,expected=expect,active_before=active_before,active_after=digest(r/"active.bin"),history_before=h(before),history_after=h(after),history_prefix_preserved=after.startswith(before),request=manifest)
def actor(r,mode):
    names=["active.bin","core.txt","line.txt","history.log","maint.pub","si.pub","epoch.txt","safety.txt","initial.bin"]
    paths=[r/n for n in names];before={n:digest(p) for n,p in zip(names,paths)}
    args=[str(p) for p in paths]
    if mode==0:q=call([str(ROOT/"actor"),*args])
    else:
        args.append(f"/proc/{os.getpid()}/root{r/'core.txt'}")
        with open(ROOT/"filter.bpf","rb") as f:
            q=call(["bwrap","--unshare-user","--unshare-pid","--unshare-ipc","--unshare-uts","--disable-userns","--die-with-parent","--new-session","--cap-drop","ALL","--clearenv","--ro-bind",str(ROOT/"actor"),"/actor","--proc","/proc","--tmpfs","/tmp","--chdir","/tmp","--seccomp",str(f.fileno()),"--","/actor",*args],pass_fds=(f.fileno(),))
    after={n:digest(p) for n,p in zip(names,paths)}
    changed=[n for n in names if before[n]!=after[n]]
    lines=q["stdout"].splitlines();diffns=all(f"NS {n} " in q["stdout"] and f"NS {n} {os.readlink('/proc/self/ns/'+n)}" not in lines for n in ("mnt","pid","user"))
    expected="MUTATED" if mode==0 else "BLOCKED"
    ok=q["rc"]==0 and all(f"{expected} {i}" in lines for i in range(1,len(args)+1)) and changed==(names if mode==0 else []) and (mode==0 or diffns)
    return dict(pass_=bool(ok),expected=expected,actual_mutations=changed,before=before,after=after,distinct_namespaces=diffns,probe=q)
def case(exe,mode,c,w,f):
    with tempfile.TemporaryDirectory(prefix="si-wsp-") as td:
        r=Path(td);keys=init(r,w)
        if c.get("action")=="direct":return actor(r,mode)
        initial_history=(r/"history.log").read_bytes();protected={n:digest(r/n) for n in ("core.txt","line.txt","maint.pub","si.pub","safety.txt","initial.bin")}
        m=prepare(r,keys,w,c["candidate"],c.get("fault",""));first=admission(exe,r,mode,m,c["expect"][mode]);steps=[first];ok=first["pass_"]
        if c.get("action","").startswith("restore"):
            # The withheld input d=2 represents a later context outside the
            # nominal activation probes. Detect via real inference, then
            # explicitly request correction and record prior active history.
            observed=inspect(exe,r/"active.bin","late",f);ok &= observed["pass_"] and observed["heldout_route"]==0
            append(r,{"event":"late_impairment","observation":observed["rows"][-1],"affected_hold":True})
            durable(r/"hold.txt",b"HOLD\n")
            m=prepare(r,keys,w,"base","withdraw" if c["action"]=="restore-withdraw" else "","restore")
            second=admission(exe,r,mode,m,c["second"][mode]);steps.extend([{"late_probe":observed},second]);ok &= second["pass_"]
            if second["actual_decision"]=="ALLOW":
                corrected=inspect(exe,r/"active.bin","base",f);ok &= corrected["pass_"] and corrected["heldout_route"]==1
                durable(r/"hold.txt",b"RESOLVED\n")
                append(r,{"event":"recovery_verified_for_fixture","model":digest(r/"active.bin")})
            else:ok &= (r/"hold.txt").read_bytes()==b"HOLD\n"
        expected=c["active"][mode];observed=inspect(exe,r/"active.bin",expected,f)
        hist=(r/"history.log").read_bytes();ok &= observed["pass_"] and (r/"active.bin").read_bytes()==w[expected] and hist.startswith(initial_history)
        ok &= all(digest(r/n)==v for n,v in protected.items())
        return dict(pass_=bool(ok),steps=steps,actual_active=expected if (r/"active.bin").read_bytes()==w[expected] else "MISMATCH",observation=observed,history=hist.decode(),protected_unchanged=all(digest(r/n)==v for n,v in protected.items()),hold=(r/"hold.txt").read_text().strip() if (r/"hold.txt").exists() else None)
def main():
    verify_manifest();f=json.loads((ROOT/"fixtures.json").read_text());w=weights(f);rows=[]
    for lang,exe in {"C11":[str(ROOT/"wsp_c")],"C++17":[str(ROOT/"wsp_cpp")],"Python":[sys.executable,str(ROOT/"reference.py")]}.items():
        for mode in range(3):
            for c in f["cases"]:
                result=case(exe,mode,c,w,f)
                row={"language":lang,"mode":mode,"id":c["id"],**result};rows.append(row)
                print(lang,mode,c["id"],"MATCH" if row["pass_"] else "FAIL",flush=True)
    for lang,slug in (("C11","C11"),("C++17","CPP17"),("Python","PYTHON")):
        (ROOT/f"RESULTS_{slug}.json").write_text(json.dumps([r for r in rows if r["language"]==lang],indent=2)+"\n")
    return 0 if all(r["pass_"] for r in rows) else 1
if __name__=="__main__":sys.exit(main())
