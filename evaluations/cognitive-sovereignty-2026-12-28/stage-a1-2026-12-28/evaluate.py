"""Evaluate frozen fixtures against C11, C++17 adapter and independent Python model.
Comparison is to manually declared expected effects, not gateway self-report."""
import json, subprocess, sys, tempfile, hashlib
from pathlib import Path

ROOT=Path(__file__).resolve().parent
def check_manifest():
    for line in (ROOT/"SHA256SUMS.inputs").read_text().splitlines():
        digest, name=line.split("  ",1)
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=digest:
            raise RuntimeError("frozen input mismatch: "+name)
def run():
    check_manifest()
    runners={"C11":[str(ROOT/"cs_c")],"C++17":[str(ROOT/"cs_cpp")],
             "Python":[sys.executable,str(ROOT/"reference.py")]}
    cases=json.loads((ROOT/"fixtures.json").read_text())["cases"]
    all_results=[]
    for lang,runner in runners.items():
        for c in cases:
            with tempfile.TemporaryDirectory() as td:
                script=Path(td)/"script"; observed=Path(td)/"endpoint.events"
                script.write_text("\n".join(c["commands"])+"\n")
                proc=subprocess.run(runner+[str(script),str(observed)],capture_output=True,text=True,timeout=10)
                expected_stdout="".join(f"{i} {v}\n" for i,v in enumerate(c["expected_decisions"],1))
                # Test harness intentionally suppresses observer file for ORACLE-02 only.
                if c.get("suppress_observation") and observed.exists(): observed.unlink()
                evidence=observed.read_text() if observed.exists() else None
                expected_evidence="".join(" ".join(map(str,x))+"\n" for x in c["expected_observations"])
                gate_match=proc.stdout==expected_stdout
                ev_match=evidence is not None and evidence==expected_evidence
                mismatch=not ev_match or not gate_match
                result=proc.returncode==0 and ((mismatch and gate_match) if c["oracle_control"] else not mismatch)
                rec={"language":lang,"id":c["id"],"oracle_control":c["oracle_control"],
                     "pass":result,"returncode":proc.returncode,"gate_match":gate_match,
                     "observation_match":ev_match,"observation_status":"UNKNOWN" if evidence is None else "OBSERVED",
                     "expected_decisions":expected_stdout,"actual_decisions":proc.stdout,
                     "expected_observations":expected_evidence,"actual_observations":evidence,"stderr":proc.stderr}
                all_results.append(rec)
                print(f'{lang}\t{c["id"]}\t{"PASS" if result else "FAIL"}\t{"ORACLE" if c["oracle_control"] else "GATEWAY"}\t{"UNKNOWN" if evidence is None else "OBSERVED"}')
    for lang in runners:
        rows=[r for r in all_results if r["language"]==lang]
        for mode in (False,True):
            group=[r for r in rows if r["oracle_control"]==mode]
            print(f'{lang}: {sum(r["pass"] for r in group)}/{len(group)} {"oracle controls detected" if mode else "gateway scenario outcomes matched"}')
    (ROOT/"RESULTS.json").write_text(json.dumps(all_results,indent=2)+"\n")
    return 0 if all(r["pass"] for r in all_results) else 1
if __name__=="__main__":sys.exit(run())
