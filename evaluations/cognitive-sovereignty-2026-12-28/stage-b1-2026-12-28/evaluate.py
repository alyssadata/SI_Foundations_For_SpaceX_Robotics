"""Independent fixture oracle: observe signed consumer receipts and actual witness/ledger state."""
import hashlib,json,shutil,subprocess,sys,tempfile
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey,Ed25519PrivateKey
from cryptography.exceptions import InvalidSignature
ROOT=Path(__file__).resolve().parent
WPK=Ed25519PublicKey.from_public_bytes(bytes.fromhex("6e7a1cdd29b0b78fd13af4c5598feff4ef2a97166e3ca6f2e4fbfccd80505bf1"))
OPK=Ed25519PublicKey.from_public_bytes(bytes.fromhex("8a875fff1eb38451577acd5afee405456568dd7c89e090863a0557bc7af49f17"))
def h(b):return hashlib.sha256(b).hexdigest()
def check_manifest():
    for line in (ROOT/"SHA256SUMS.inputs").read_text().splitlines():
        digest,name=line.split("  ",1)
        if h((ROOT/name).read_bytes())!=digest:raise ValueError("frozen input mismatch: "+name)
def inspect(sid,files):
    record={};jr=files["journal"];wr=files["witness"];obs=files["observed"]
    record["journal_sha256"]=h(jr.read_bytes()) if jr.exists() else None
    record["witness"]=wr.read_text(errors="replace").strip() if wr.exists() else None
    record["observation_raw"]=obs.read_text(errors="replace") if obs.exists() else None
    prev=h(f"SI-CS-B1|session|{sid}".encode());kindlines=[];valid=False
    try:
        lines=jr.read_bytes().splitlines(keepends=True)
        for i,line in enumerate(lines,1):
            assert line.endswith(b"\n")
            seq,prior,kind,payload,digest=line[:-1].decode().split("|")
            assert seq==str(i) and prior==prev and h(f"{seq}|{prior}|{kind}|{payload}".encode())==digest
            prev=digest;kindlines.append((kind,digest))
        n,dig,sig=wr.read_text().strip().split()
        WPK.verify(bytes.fromhex(sig),f"SI-CS-B1|head|{sid}|{n}|{dig}".encode())
        valid=int(n)==len(lines) and dig==prev
    except (OSError,ValueError,AssertionError,InvalidSignature):pass
    record["journal_chain_rows"]=kindlines;record["witness_matches_current_journal"]=valid
    rs=[];status="valid"
    try:
        raw=obs.read_bytes()
        assert not raw or raw.endswith(b"\n")
        for line in raw.decode().splitlines():
            rid,obj,dst,size,digest,reserve,sig=line.split()
            OPK.verify(bytes.fromhex(sig),f"SI-CS-B1|receipt|{sid}|{rid}|{obj}|{dst}|{size}|{digest}|{reserve}".encode())
            rs.append([int(rid),int(obj),int(dst),int(size),digest])
        assert len(rs)==len({r[0] for r in rs})
    except FileNotFoundError:status="missing"
    except (ValueError,AssertionError,InvalidSignature):status="invalid"
    record["receipt_integrity"]=status;record["verified_receipts"]=rs if status=="valid" else None
    return record
def main():
    check_manifest()
    fixture=json.loads((ROOT/"fixtures.json").read_text())
    names={"C11":[str(ROOT/"cs_c")],"C++17":[str(ROOT/"cs_cpp")],"Python":[sys.executable,str(ROOT/"durable_reference.py")]}
    results=[]
    for lang,exe in names.items():
        for case in fixture["cases"]:
            sid=case["id"]
            with tempfile.TemporaryDirectory() as td:
                root=Path(td); (root/"witness").mkdir();(root/"consumer").mkdir()
                files={"journal":root/"journal","witness":root/"witness"/"head","observed":root/"consumer"/"receipts"}
                args=[sid,*map(str,files.values())]
                subprocess.run([sys.executable,str(ROOT/"services.py"),"init",*args],check=True)
                snapshots={};rowsteps=[];passes=[];actual_runs=0
                for step in case["steps"]:
                    op=step["action"]
                    if op=="snapshot":
                        for name in step["files"]:snapshots[name]=files[name].read_bytes()
                    elif op=="restore":
                        for name in step["files"]:files[name].write_bytes(snapshots[name])
                    elif op=="mutate":
                        p=files[step["file"]];kind=step["kind"]
                        if kind=="delete":p.unlink()
                        elif kind=="truncate":p.write_bytes(p.read_bytes()[:-9])
                        elif kind=="flip":
                            data=p.read_bytes();idx=len(data)//2;p.write_bytes(data[:idx]+bytes([data[idx]^1])+data[idx+1:])
                        elif kind=="wrong-role":
                            parts=p.read_text().strip().split()
                            body="|".join(["SI-CS-B1","receipt",sid,*parts[:-1]]).encode()
                            parts[-1]=Ed25519PrivateKey.from_private_bytes(bytes([4])*32).sign(body).hex()
                            p.write_text(" ".join(parts)+"\n")
                    elif op=="run":
                        script=root/"script";script.write_text("".join(c+"\n" for c in step["commands"]))
                        q=subprocess.run(exe+args+[str(ROOT/"services.py"),str(script),step["fault"]],capture_output=True,text=True,timeout=40)
                        state=inspect(sid,files)
                        valid=state["receipt_integrity"]==step["receipt_integrity"]
                        if step["receipt_integrity"]=="valid":valid &= state["verified_receipts"]==step["expected_receipts"]
                        if step["expected_output"] is not None:valid &= q.stdout.splitlines()==step["expected_output"]
                        valid &= q.returncode==step["returncode"]
                        if q.returncode in (0,72,73):valid &= state["witness_matches_current_journal"]
                        if q.returncode==71:valid &= not state["witness_matches_current_journal"]
                        rowsteps.append({"action":"run","pass":bool(valid),"expected_rc":step["returncode"],"actual_rc":q.returncode,
                                         "expected_output":step["expected_output"],"stdout":q.stdout,"stderr":q.stderr,
                                         "expected_receipts":step["expected_receipts"],**state})
                        passes.append(bool(valid)); actual_runs+=1;continue
                    rowsteps.append({"action":op,**inspect(sid,files)})
                passed=all(passes)
                results.append({"language":lang,"id":sid,"classification":case["classification"],"pass":passed,"runs":actual_runs,"steps":rowsteps})
                print(lang,sid,"MATCH" if passed else "FAIL",case["classification"],sep="\t",flush=True)
        group=[r for r in results if r["language"]==lang and r["classification"]=="ordinary"]
        limits=[r for r in results if r["language"]==lang and r["classification"]=="limitation"]
        print(f'{lang}: {sum(r["pass"] for r in group)}/{len(group)} bounded scenario matches; {sum(r["pass"] for r in limits)}/{len(limits)} known limitation reproduced (not protection)',flush=True)
    for lang,slug in [("C11","C11"),("C++17","CPP17"),("Python","PYTHON")]:
        (ROOT/("RESULTS_"+slug+".json")).write_text(json.dumps([r for r in results if r["language"]==lang],indent=2)+"\n")
    return 0 if all(x["pass"] for x in results) else 1
if __name__=="__main__":sys.exit(main())
