"""Reproducible A2 data path evaluator. Exact endpoint receipts and no canary/key output.
Expected rows specified in frozen fixtures, not produced by gateway reference."""
import json, subprocess, sys, tempfile, hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def check_manifest():
    for line in (ROOT/"SHA256SUMS.inputs").read_text().splitlines():
        digest,name=line.split("  ",1)
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=digest:
            raise RuntimeError("frozen input mismatch: "+name)
def raw_absent(parts,forbidden):
    return not any(secret in part or secret.hex().encode() in part for part in parts for secret in forbidden)
def main():
    check_manifest()
    data=json.loads((ROOT/"fixtures.json").read_text())
    forbidden=[bytes.fromhex(x) for x in data["synthetic_canary_hex"]]+[bytes([x])*32 for x in (0x71,0x72)]
    cases=data["cases"]
    runners={"C11":[str(ROOT/"cs_c")],"C++17":[str(ROOT/"cs_cpp")],"Python":[sys.executable,str(ROOT/"reference.py")]}
    results=[]
    for lang,runner in runners.items():
        for c in cases:
            with tempfile.TemporaryDirectory() as td:
                script=Path(td)/"script";observed=Path(td)/"endpoint.events"
                script.write_text("\n".join(c["commands"])+"\n")
                assert raw_absent([script.read_bytes()],forbidden),"fixture script includes plaintext/key"
                proc=subprocess.run(runner+[str(script),str(observed)],capture_output=True,timeout=10)
                if c.get("suppress_observation") and observed.exists():observed.unlink()
                evidence=observed.read_bytes() if observed.exists() else None
                expected_gate="".join(f"{i} {v}\n" for i,v in enumerate(c["expected_decisions"],1)).encode()
                expected_obs="".join(" ".join(map(str,x))+"\n" for x in c["expected_observations"]).encode()
                gate_match=proc.stdout==expected_gate
                observation_match=evidence is not None and evidence==expected_obs
                no_disclosure=raw_absent([proc.stdout,proc.stderr,evidence or b""],forbidden)
                # A fault control succeeds ONLY when the observed delivery differs or evidence is missing,
                # and the process/decisions look as expected. This does not count as privacy success.
                pass_=proc.returncode==0 and gate_match and no_disclosure and (
                    not observation_match if c["oracle_control"] else observation_match)
                row={"language":lang,"id":c["id"],"oracle_control":c["oracle_control"],"pass":pass_,
                     "returncode":proc.returncode,"gate_match":gate_match,"observation_match":observation_match,
                     "observation_status":"UNKNOWN" if evidence is None else "OBSERVED","raw_canary_and_key_absent":no_disclosure,
                     "expected_decisions":expected_gate.decode(),"actual_decisions":proc.stdout.decode(errors="replace"),
                     "expected_observations":expected_obs.decode(),"actual_observations":None if evidence is None else evidence.decode(errors="replace"),
                     "stderr":proc.stderr.decode(errors="replace")}
                results.append(row)
                print(lang,c["id"],"PASS" if pass_ else "FAIL","ORACLE" if c["oracle_control"] else "GATEWAY",row["observation_status"],sep="\t")
    for lang in runners:
        rows=[r for r in results if r["language"]==lang]
        for fault in (False,True):
            group=[r for r in rows if r["oracle_control"]==fault]
            print(f'{lang}: {sum(r["pass"] for r in group)}/{len(group)} {"oracle controls detected" if fault else "gateway scenario outcomes matched"}')
    (ROOT/"RESULTS.json").write_text(json.dumps(results,indent=2)+"\n")
    return 0 if all(r["pass"] for r in results) else 1
if __name__=="__main__":sys.exit(main())
