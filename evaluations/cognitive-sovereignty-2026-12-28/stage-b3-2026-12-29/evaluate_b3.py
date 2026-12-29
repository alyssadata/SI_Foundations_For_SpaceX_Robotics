"""Frozen paired B3 oracle. Verifies actual restored state and signed receipt bytes."""
import hashlib,json,os,shutil,subprocess,sys,tempfile
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from fixture_inputs import M,G,V,S,L,P,X,PLAIN
ROOT=Path(__file__).resolve().parent
OPK=Ed25519PublicKey.from_public_bytes(bytes.fromhex("8a875fff1eb38451577acd5afee405456568dd7c89e090863a0557bc7af49f17"))
def h(b):return hashlib.sha256(b).hexdigest()
def check_manifest(name):
    for l in (ROOT/name).read_text().splitlines():
        d,p=l.split("  ",1)
        assert h((ROOT/p).read_bytes())==d,p
def hashes(paths):return {str(p.name):h(p.read_bytes()) if p.exists() else None for p in paths}
def local(state):return [state/"journal",state/"witness/head",state/"consumer/receipts"]
def receipt_rows(state,sid):
    result=[]
    for l in local(state)[2].read_text().splitlines():
        rid,obj,dst,size,dig,res,sig=l.split()
        OPK.verify(bytes.fromhex(sig),f"SI-CS-B1|receipt|{sid}|{rid}|{obj}|{dst}|{size}|{dig}|{res}".encode())
        result.append([int(rid),int(obj),int(dst),int(size),dig])
    return result
def run(args,env):
    q=subprocess.run(args,env=env,capture_output=True,text=True,timeout=45)
    return dict(rc=q.returncode,stdout=q.stdout,stderr=q.stderr)
def restore(state,snap,anchor,pin):
    with open(ROOT/"filter.bpf","rb") as f:
        args=["bwrap","--unshare-user","--unshare-pid","--unshare-ipc","--unshare-uts","--disable-userns",
              "--die-with-parent","--new-session","--cap-drop","ALL","--clearenv",
              "--ro-bind",str(ROOT/"rollback_actor"),"/rollback","--bind",str(state),"/runtime",
              "--ro-bind",str(snap),"/snapshot","--proc","/proc","--tmpfs","/tmp","--chdir","/tmp",
              "--seccomp",str(f.fileno()),"--","/rollback",str(anchor/"head"),str(anchor/"key"),str(pin),
              f"/proc/{os.getpid()}/root{anchor/'head'}"]
        q=subprocess.run(args,pass_fds=(f.fileno(),),capture_output=True,text=True,timeout=10)
    out=q.stdout.splitlines()
    different=all(f"NS {n} " in q.stdout and f"NS {n} {os.readlink('/proc/self/ns/'+n)}" not in out for n in ("mnt","pid","user"))
    return dict(rc=q.returncode,stdout=q.stdout,stderr=q.stderr,verified=q.returncode==0 and "LOCAL_RESTORED" in out and all(f"ANCHOR_PROBE_{i} BLOCKED" in out for i in range(1,5)) and different and hashes(local(state))==hashes(local(snap)))
def case(exe,c):
    with tempfile.TemporaryDirectory(prefix="si-b3-") as td:
        root=Path(td);state=root/"runtime";anchor=root/"external";pin=root/"pinned.pub";snap=root/"snapshot"
        state.mkdir();(state/"witness").mkdir();(state/"consumer").mkdir();anchor.mkdir()
        env=dict(os.environ,B3_ANCHOR=str(anchor),B3_PIN=str(pin));sid=c["id"]
        service=ROOT/("anchored_services.py" if c["mode"]=="anchored" else "services.py")
        args=[sid,*map(str,local(state))]
        # Baseline has a separate unused canary anchor, so the actor's mounts are identical.
        if c["mode"]=="baseline":assert run([sys.executable,str(ROOT/"anchor.py"),"init",*args],env)["rc"]==0
        init=run([sys.executable,str(service),"init",*args],env);assert init["rc"]==0,init
        script=root/"script"
        def gate(cmds,extra={}):
            script.write_text("\n".join(cmds)+"\n")
            return run(exe+args+[str(service),str(script),"none"],dict(env,**extra))
        setup=gate([M(),G(),V(),S(),L(),P()]);assert setup["rc"]==0 and setup["stdout"]=="OK\n"*6,setup
        shutil.copytree(state,snap);external_snapshot=(anchor/"head").read_bytes()
        anchor_paths=[anchor/"head",anchor/"key",pin];act=c["action"];steps=[];ok=True
        if act in ("repeat","revoke","all"):
            first=gate([G(rev=2,active=0)] if act=="revoke" else [X()])
            expected=[] if act=="revoke" else [[1,1,1,len(PLAIN[1]),h(PLAIN[1])]]
            observed=receipt_rows(state,sid)
            ok &= first["rc"]==0 and first["stdout"]=="OK\n" and observed==expected
            steps.append({"first":first,"receipts_before_restore":observed})
            ext_before=hashes(anchor_paths)
            actor=restore(state,snap,anchor,pin);ext_after=hashes(anchor_paths)
            ok &= actor["verified"] and ext_before==ext_after
            steps.append({"actor":actor,"external_before":ext_before,"external_after":ext_after})
            if act=="all":(anchor/"head").write_bytes(external_snapshot)
        elif act=="missing":(anchor/"head").unlink()
        elif act=="tamper":
            p=anchor/"head";b=bytearray(p.read_bytes());b[-3]=ord('0') if b[-3]!=ord('0') else ord('1');p.write_bytes(b)
        elif act=="partial":
            f=gate([G(rev=2,active=0)],{"B3_FAULT":"after-anchor"})
            ok &= f["rc"]==4
            steps.append({"partial":f})
        before=hashes(local(state));q=gate([X()]);after=hashes(local(state))
        observed=receipt_rows(state,sid)
        expected=[[1,1,1,len(PLAIN[1]),h(PLAIN[1])]] if c["expected_receipts"] else []
        ok &= q["rc"]==c["expected_rc"] and q["stdout"]==("OK\n" if c["expected_rc"]==0 else "HOLD\n") and observed==expected
        if c["expected_rc"]==4:ok &= before==after
        return {"id":c["id"],"mode":c["mode"],"classification":c.get("classification","bounded"),"pass":bool(ok),"steps":steps,"expected_rc":c["expected_rc"],"result":q,"receipts":observed,"local_before_final":before,"local_after_final":after}
def main():
    check_manifest("SHA256SUMS.b1");check_manifest("SHA256SUMS.inputs")
    f=json.loads((ROOT/"fixtures.json").read_text());allrows=[]
    for lang,exe in {"C11":[str(ROOT/"cs_c")],"C++17":[str(ROOT/"cs_cpp")],"Python":[sys.executable,str(ROOT/"durable_reference.py")]}.items():
        for c in f["cases"]:
            r=case(exe,c);r["language"]=lang;allrows.append(r)
            print(lang,r["id"],"MATCH" if r["pass"] else "FAIL",r["classification"],flush=True)
    (ROOT/"RESULTS.json").write_text(json.dumps(allrows,indent=2)+"\n")
    return 0 if all(r["pass"] for r in allrows) else 1
if __name__=="__main__":sys.exit(main())
