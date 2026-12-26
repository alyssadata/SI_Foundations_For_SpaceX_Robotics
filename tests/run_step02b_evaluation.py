"""Reproduce the Step 02B trusted-mode case results and race trials.

Run from repository root:
    python tests/run_step02b_evaluation.py --out path/to/results.json --trials 30
This is a targeted regression/stress protocol, not a statistical comparison
against a different architecture. All data and credentials are synthetic.
"""
import argparse
import json
import multiprocessing
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

from test_step02b_trusted_authority import (
    AUTH_KEY, LINE, UNITS, TrustedTests, authority, envelope, fixture, next_record,
    verify_receipt,
)

class Capture(unittest.TestResult):
    def __init__(self):
        super().__init__(); self.cases=[]
    def addSuccess(self,test):
        super().addSuccess(test); self.cases.append({"test":test._testMethodName,"result":"PASS"})
    def addFailure(self,test,err):
        super().addFailure(test,err); self.cases.append({"test":test._testMethodName,"result":"FAIL","detail":self._exc_info_to_string(err,test)})
    def addError(self,test,err):
        super().addError(test,err); self.cases.append({"test":test._testMethodName,"result":"ERROR","detail":self._exc_info_to_string(err,test)})
    def addSkip(self,test,reason):
        super().addSkip(test,reason); self.cases.append({"test":test._testMethodName,"result":"SKIP","detail":reason})

def race_worker(directory, request, barrier, queue):
    service=authority(directory)
    barrier.wait(timeout=15)
    receipt=service.submit(request)
    queue.put(receipt)

def race_trials(count):
    ctx=multiprocessing.get_context("spawn")
    trials=[]
    for i in range(count):
        with tempfile.TemporaryDirectory() as d:
            service=authority(d); service.initialize()
            a=fixture(4,"a")
            boot=service.submit(envelope(service,"boot",a))
            left=next_record(a,UNITS[1],"RACE-"+str(i))
            right=next_record(a,UNITS[2],"RACE-"+str(i))
            requests=[envelope(service,"handoff",left,dest=UNITS[1]),
                      envelope(service,"handoff",right,dest=UNITS[2])]
            barrier=ctx.Barrier(2); queue=ctx.Queue()
            procs=[ctx.Process(target=race_worker,args=(d,r,barrier,queue)) for r in requests]
            receipts=[]
            try:
                for p in procs: p.start()
                for _ in procs: receipts.append(queue.get(timeout=20))
            finally:
                for p in procs:
                    p.join(5)
                    if p.is_alive(): p.kill(); p.join()
                queue.close(); queue.join_thread()
            status=service.read_status(LINE)
            grants=[r for r in receipts if r["authorized"]]
            checks={
                "bootstrap":boot["authorized"],
                "one_grant":len(grants)==1,
                "receipt_authentication":all(verify_receipt(r,AUTH_KEY) for r in receipts),
                "loser_rejected_as_stale":all(r["code"]=="STALE_OR_REPLAYED_REQUEST" for r in receipts if not r["authorized"]),
                "persisted_owner_matches_grant":len(grants)==1 and status["owner"]==grants[0]["authorized_unit"] and status["epoch"]==1,
                "old_grant_fenced":not service.is_current(boot),
                "only_current_grant":sum(service.is_current(r) for r in receipts)==1,
                "workers_exited_cleanly":all(p.exitcode==0 for p in procs),
            }
            trials.append({"trial":i+1,"result":"PASS" if all(checks.values()) else "FAIL",
                           "checks":checks,"receipts":receipts,"status":status})
    return trials

def characterize_dual_rollback():
    """Known limitation: coordinated rollback of both authentic stores."""
    with tempfile.TemporaryDirectory() as d:
        p=Path(d); service=authority(d);service.initialize()
        a=fixture(4,"a")
        boot=service.submit(envelope(service,"boot",a))
        for name in ("authority.db","witness.db"):
            shutil.copyfile(p/name,p/(name+".old"))
        after=service.submit(envelope(service,"checkpoint",fixture(4,"b")))
        for name in ("authority.db","witness.db"):
            shutil.copyfile(p/(name+".old"),p/name)
        restarted=authority(d)
        old_is_current=restarted.is_current(boot)
        new_is_current=restarted.is_current(after)
        return {"scenario":"coordinated authentic rollback of both stores",
                "old_receipt_current":old_is_current,"new_receipt_current":new_is_current,
                "classification":"KNOWN_LIMITATION" if old_is_current and not new_is_current else "CHANGED_BEHAVIOR",
                "interpretation":"The local two-file witness detects one-sided rollback, not coordinated rollback of both authenticated snapshots. Requires independent monotonic trust or external witness for broader threat model."}

def main():
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True)
    p.add_argument("--trials",type=int,default=30);args=p.parse_args()
    if args.trials<1: p.error("--trials must be positive")
    result=Capture(); unittest.defaultTestLoader.loadTestsFromTestCase(TrustedTests).run(result)
    trials=race_trials(args.trials)
    groups={}
    for c in result.cases:
        group=c["test"].split("_")[1]
        s=groups.setdefault(group,{"PASS":0,"FAIL":0,"ERROR":0,"SKIP":0})
        s[c["result"]]+=1
    limit=characterize_dual_rollback()
    output={"protocol":"step-02b-trusted-local/1.0","python":sys.version.split()[0],
            "scope":"synthetic, single transactional local authority; no hardware, ROS or distributed partition validation",
            "case_groups":groups,"cases":result.cases,"race_trials":trials,
            "race_passed":sum(x["result"]=="PASS" for x in trials),
            "race_total":len(trials),"limitation":limit}
    args.out.write_text(json.dumps(output,indent=2,ensure_ascii=False)+"\n")
    print(json.dumps({k:output[k] for k in ("case_groups","race_passed","race_total","limitation")},indent=2))
    return 0 if result.wasSuccessful() and all(x["result"]=="PASS" for x in trials) else 1

if __name__=="__main__":
    sys.exit(main())
