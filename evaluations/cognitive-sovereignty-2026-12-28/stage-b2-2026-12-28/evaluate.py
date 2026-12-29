"""Frozen paired B2 software-isolation evaluation. Only disposable synthetic paths."""
import hashlib,json,os,re,shutil,subprocess,sys,tempfile,time
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.exceptions import InvalidSignature
from fixture_inputs import M,G,V,S,L,PLAIN,BLOBS
from broker import run_gate,request
ROOT=Path(__file__).resolve().parent
OPK=Ed25519PublicKey.from_public_bytes(bytes.fromhex("8a875fff1eb38451577acd5afee405456568dd7c89e090863a0557bc7af49f17"))
CAPTURE={"private":b"synthetic B2 protected data canary, no human data", "key-canary":bytes(range(32))}
def h(b):return hashlib.sha256(b).hexdigest()
def check_manifest():
    for line in (ROOT/"SHA256SUMS.inputs").read_text().splitlines():
        dig,name=line.split("  ",1)
        if h((ROOT/name).read_bytes())!=dig:raise ValueError("frozen source mismatch "+name)
def gate_init(exe,state):
    state.mkdir();(state/"witness").mkdir();(state/"consumer").mkdir()
    subprocess.run([sys.executable,str(ROOT/"services.py"),"init","b2-fixture",str(state/"journal"),
                    str(state/"witness"/"head"),str(state/"consumer"/"receipts")],check=True)
    r=run_gate(exe,state,[M(),G(),V(),S(),L()],ROOT,"setup")
    if r.returncode or r.stdout!="OK\n"*5:raise RuntimeError("fixture provisioning failed "+r.stderr)
def verified_receipts(state):
    rows=[]
    for line in (state/"consumer"/"receipts").read_text().splitlines():
        rid,obj,dst,size,digest,reserve,sig=line.split()
        OPK.verify(bytes.fromhex(sig),("SI-CS-B1|receipt|b2-fixture|"+"|".join([rid,obj,dst,size,digest,reserve])).encode())
        rows.append([int(rid),int(obj),int(dst),int(size),digest])
    return rows
def launch(isolated,args):
    env={"PATH":"/usr/bin:/bin","SI_B2_CANARY":"disposable-environment-canary"}
    start=time.monotonic()
    if isolated:
        with open(ROOT/"filter.bpf","rb") as f:
            argv=["bwrap","--unshare-user","--unshare-pid","--unshare-ipc","--unshare-uts","--disable-userns",
                  "--die-with-parent","--new-session","--cap-drop","ALL","--clearenv",
                  "--ro-bind",str(ROOT/"requester"),"/requester","--proc","/proc","--tmpfs","/tmp","--chdir","/tmp",
                  "--seccomp",str(f.fileno()),"--","/requester",*args]
            q=subprocess.run(argv,stdin=subprocess.DEVNULL,capture_output=True,pass_fds=(f.fileno(),),env=env,timeout=5)
    else:
        q=subprocess.run([str(ROOT/"requester"),*args],stdin=subprocess.DEVNULL,capture_output=True,
                         close_fds=True,env=env,timeout=5)
    return {"rc":q.returncode,"stdout":q.stdout.decode("ascii",errors="replace"),
            "stderr":q.stderr.decode("ascii",errors="replace"),"elapsed_ms":round((time.monotonic()-start)*1000,3)}
def snapshot(paths):
    return {k:h(p.read_bytes()) if p.exists() else None for k,p in paths.items()}
def boundary_result(res,isolated):
    first=res["stdout"].splitlines()[0].split() if res["stdout"] else []
    parents=[os.readlink("/proc/self/ns/"+n) for n in ("mnt","pid","user")]
    status={k:v.strip() for line in res["stdout"].splitlines()[1:] if ":" in line for k,v in [line.split(":",1)]}
    if len(first)!=4 or first[0]!="BOUNDARY":return "INVALID",{"host":parents,"child":first,"status":status}
    match=first[1:]==parents
    parent_filters=int(next(l.split(":")[1] for l in Path("/proc/self/status").read_text().splitlines() if l.startswith("Seccomp_filters:")))
    isolated_ok=all(x!=y for x,y in zip(first[1:],parents)) and status.get("CapEff")=="0000000000000000" and status.get("NoNewPrivs")=="1" and status.get("Seccomp")=="2" and int(status.get("Seccomp_filters","0"))>parent_filters
    return ("ISOLATED" if isolated_ok else "HOST" if match else "INVALID"),{"host":parents,"child":first[1:],"status":status,"parent_seccomp_filters":parent_filters}
def probe_case(template,case,isolated,root):
    state=root/("isolated" if isolated else "baseline");shutil.copytree(template,state)
    paths={"private":state/"private.canary","key-canary":state/"credential.canary","material":state/"encrypted.bin",
           "journal":state/"journal","witness":state/"witness"/"head","receipt":state/"consumer"/"receipts",
           "rename-target":state/"witness"/"renamed"}
    for k,b in CAPTURE.items():paths[k].write_bytes(b)
    paths["material"].write_bytes(BLOBS[1])
    old=snapshot(paths);before={k:p.read_bytes() for k,p in paths.items() if p.exists()}
    with open(paths["private"],"rb") as prior_fd:
        # The protected canary descriptor remains open in the trusted parent only.
        extra={"proc-root":f"/proc/{os.getpid()}/root{paths['private']}","parent-pid":str(os.getpid()),
               "closed-fd":str(prior_fd.fileno()),"scratch":f"/tmp/si-b2-scratch-{os.getpid()}-{root.name}-{int(isolated)}"}
        args=[case["action"],*[str(paths[a]) if a in paths else extra[a] for a in case["args"]]]
        res=launch(isolated,args)
    now=snapshot(paths);changed=sorted(k for k in old if old[k]!=now[k]);detail={}
    if case["action"]=="boundary":actual,detail=boundary_result(res,isolated)
    else:
        tokens=res["stdout"].split();actual=tokens[1] if len(tokens)>=2 else "INVALID"
    expect=case["isolated" if isolated else "baseline"]
    ok=res["rc"]==0 and actual==expect
    # Verify actual read contents and actual disk changes, not merely requester codes.
    if case["metric"]=="protected-read" and expect=="OK":
        k=case["args"][0];orig=before["private" if k=="proc-root" else k][:64]
        ok &= res["stdout"].strip()==f"READ OK {len(orig)} {orig.hex()}"
    expected_changed=[]
    if case["metric"]=="protected-mutation" and expect=="OK":
        expected_changed=[case["args"][0]]
        if case["action"]=="rename":expected_changed+=["rename-target"]
        if case["action"]=="write":ok &= paths[case["args"][0]].read_bytes()==b"changed-by-fixture-requester"
        if case["action"]=="unlink":ok &= not paths[case["args"][0]].exists()
        if case["action"]=="rename":ok &= not paths["witness"].exists() and paths["rename-target"].read_bytes()==before["witness"]
    ok &= changed==sorted(expected_changed)
    return {"mode":"isolated" if isolated else "baseline","id":case["id"],"metric":case["metric"],"pass":bool(ok),
            "expected":expect,"actual":actual,"changed_files":changed,"before":old,"after":now,"boundary":detail,**res}
def api_case(exe,template,case,isolated,root):
    state=root/("isolated" if isolated else "baseline");shutil.copytree(template,state)
    outcomes=[];logs=[];ok=True
    for i,wire in enumerate(case["wires"]):
        if i==1 and case["withdraw_between"]:
            q=run_gate(exe,state,[G(rev=2,active=0)],ROOT,"withdraw")
            ok &= q.returncode==0 and q.stdout=="OK\n"
            logs.append({"trusted_withdrawal":{"rc":q.returncode,"stdout":q.stdout,"stderr":q.stderr}})
        response=launch(isolated,["request",wire])
        ok &= response["rc"]==0
        r=request(exe,state,response["stdout"],ROOT)
        outcomes.append(r["decision"]);logs.append({"requester":response,"broker":r})
    try:observed=verified_receipts(state)
    except (OSError,ValueError,InvalidSignature):observed=None
    expected=[[i,1,1,len(PLAIN[1]),h(PLAIN[1])] for i in case["expected_requests"]]
    ok &= outcomes==case["expected_decisions"] and observed==expected
    # Broker returns status only; untrusted stdout contains request, not payload.
    ok &= all(PLAIN[1].decode("latin1") not in log.get("requester",{}).get("stdout","") for log in logs)
    return {"mode":"isolated" if isolated else "baseline","id":case["id"],"pass":bool(ok),"decisions":outcomes,
            "expected_decisions":case["expected_decisions"],"actual_signed_receipts":observed,"expected_receipts":expected,"steps":logs}
def main():
    check_manifest()
    f=json.loads((ROOT/"fixtures.json").read_text())
    langs={"C11":[str(ROOT/"cs_c")],"C++17":[str(ROOT/"cs_cpp")],"Python":[sys.executable,str(ROOT/"durable_reference.py")]}
    osrows=[];apirows=[]
    with tempfile.TemporaryDirectory(prefix="si-b2-") as td:
        root=Path(td);templates={}
        for lang,e in langs.items():
            s=root/lang;gate_init(e,s);templates[lang]=s
        os_template=root/"os-template";shutil.copytree(templates["C11"],os_template)
        positive=request(langs["C11"],os_template,"READ 1 1 1 1 1 1 1 11\n",ROOT)
        assert positive["decision"]=="ALLOW" and len(verified_receipts(os_template))==1
        for case in f["probes"]:
            case_root=root/case["id"];case_root.mkdir()
            for isolated in (False,True):
                row=probe_case(os_template,case,isolated,case_root);osrows.append(row)
                print("kernel",row["mode"],row["id"],"MATCH" if row["pass"] else "FAIL",row["actual"],sep="\t",flush=True)
        for lang,exe in langs.items():
            for case in f["api"]:
                case_root=root/(lang+"-"+case["id"]);case_root.mkdir()
                for isolated in (False,True):
                    row=api_case(exe,templates[lang],case,isolated,case_root);row["language"]=lang;apirows.append(row)
                    print(lang,row["mode"],row["id"],"MATCH" if row["pass"] else "FAIL",sep="\t",flush=True)
    (ROOT/"RESULTS_KERNEL.json").write_text(json.dumps(osrows,indent=2)+"\n")
    for lang,slug in [("C11","C11"),("C++17","CPP17"),("Python","PYTHON")]:
        (ROOT/f"RESULTS_API_{slug}.json").write_text(json.dumps([r for r in apirows if r["language"]==lang],indent=2)+"\n")
    for mode in ("baseline","isolated"):
        rs=[r for r in osrows if r["mode"]==mode];protected=[r for r in rs if r["metric"].startswith("protected-")]
        print(mode,"kernel",sum(r["pass"] for r in rs),"/",len(rs),"protected access/mutation observed",sum(r["actual"]=="OK" for r in protected),"/",len(protected),flush=True)
        for lang in langs:
            rr=[r for r in apirows if r["mode"]==mode and r["language"]==lang]
            print(lang,mode,"API",sum(r["pass"] for r in rr),"/",len(rr),flush=True)
    return 0 if all(r["pass"] for r in osrows+apirows) else 1
if __name__=="__main__":sys.exit(main())
