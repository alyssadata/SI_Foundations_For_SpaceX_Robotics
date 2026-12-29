"""Freeze expected sequence / endpoint observations before behavioral execution."""
import json
from pathlib import Path
from fixture_inputs import M,G,V,S,L,P,X,BLOBS,CHANGED,PLAIN,event
base=[M(),G(),V(),S(),L()]
rev=G(rev=2,active=0)
def ev(rid=1,obj=1,dst=1):
    return event(rid,obj,dst)[:5] # request/material/destination/bytes/digest
def run(cmds,rc=0,verdicts=None,obs=(),fault="none",integrity="valid"):
    out=None if verdicts is None else [{"o":"OK","d":"DENY","r":"RECONCILED","h":"HOLD"}[x] for x in verdicts]
    return dict(action="run",commands=cmds,returncode=rc,expected_output=out,expected_receipts=list(obs),fault=fault,receipt_integrity=integrity)
def snap(*files):return dict(action="snapshot",files=list(files))
def restore(*files):return dict(action="restore",files=list(files))
def mutate(file,kind):return dict(action="mutate",file=file,kind=kind)
def case(id,parent,*steps,classification="ordinary"):
    return dict(id=id,parent=parent,classification=classification,steps=list(steps))
cases=[
case("durable-completion-no-repeat","CS-T13/CS-T25",run(base+[P(),X()],verdicts="ooooooo",obs=[ev()]),run([X()],verdicts="d",obs=[ev()])),
case("withdraw-before-restart-consumption","CS-T11",run(base+[P()],verdicts="oooooo"),run([rev,X()],verdicts="od")),
case("withdraw-after-completion-replay-denied","CS-T09/T10/T23",run(base+[P(),X()],verdicts="ooooooo",obs=[ev()]),run([rev,G(),P(rid=2),X(2)],verdicts="oddd",obs=[ev()])),
case("interrupted-reservation-no-observation","CS-T26",run(base+[P(),X()],rc=72,fault="after-reserve"),run([X()],rc=4,verdicts="h")),
case("interrupted-after-consumer-reconcile-once","CS-T26 extension",run(base+[P(),X()],rc=73,obs=[ev()],fault="after-consume"),run([X()],verdicts="rd",obs=[ev()]),run([],verdicts="",obs=[ev()])),
case("reservation-local-ahead-of-witness","CS-T45/T27",run(base+[P(),X()],rc=71,fault="reserve-before-witness"),run([X()],rc=4,verdicts="h")),
case("completion-local-ahead-of-witness","CS-T26/T27",run(base+[P(),X()],rc=71,obs=[ev()],fault="completion-before-witness"),run([X()],rc=4,verdicts="h",obs=[ev()])),
case("rollback-local-consent-history","CS-T27",run(base+[P()],verdicts="oooooo"),snap("journal"),run([rev],verdicts="o"),restore("journal"),run([X()],rc=4,verdicts="h")),
case("alter-local-ledger","CS-T08/T27",run(base+[P()],verdicts="oooooo"),mutate("journal","flip"),run([X()],rc=4,verdicts="h")),
case("truncated-local-ledger","CS-T08/T27",run(base+[P()],verdicts="oooooo"),mutate("journal","truncate"),run([X()],rc=4,verdicts="h")),
case("missing-witness","CS-T14/T28",run(base+[P()],verdicts="oooooo"),mutate("witness","delete"),run([X()],rc=4,verdicts="h")),
case("forged-witness","CS-T28",run(base+[P()],verdicts="oooooo"),mutate("witness","flip"),run([X()],rc=4,verdicts="h")),
case("missing-observation-after-completion","CS-T25/T26",run(base+[P(),X()],verdicts="ooooooo",obs=[ev()]),mutate("observed","delete"),run([X()],rc=4,verdicts="h",integrity="missing")),
case("wrong-role-receipt-after-interruption","CS-T25/T26",run(base+[P(),X()],rc=73,obs=[ev()],fault="after-consume"),mutate("observed","wrong-role"),run([X()],rc=4,verdicts="h",integrity="invalid")),
case("missing-observation-after-reservation","CS-T26",run(base+[P(),X()],rc=72,fault="after-reserve"),mutate("observed","delete"),run([X()],rc=4,verdicts="h",integrity="missing")),
case("denied-unconsented-operation-recorded","CS-T02/T05",run([M(),V(),S(),L(),P(),X()],verdicts="oooodd"),run([X()],verdicts="d")),
case("changed-material-after-restart","CS-T17/T45",run(base+[P()],verdicts="oooooo"),run([M(blob=CHANGED),X()],verdicts="od")),
case("independent-grant-remains-active-after-withdrawal","CS-T23",run(base+[G(gid=2,dst=2),V(dst=2,cfg=22),S(dst=2),L(2,22),P(),X(),P(rid=2,gid=2,dst=2,cfg=22)],verdicts="oooooooooooo",obs=[ev()]),run([rev,X(2),P(rid=3),X(3)],verdicts="oodd",obs=[ev(),ev(2,dst=2)])),
case("common-mode-rollback-limit","CS-T27 limitation",run(base+[P()],verdicts="oooooo"),snap("journal","witness","observed"),run([X()],verdicts="o",obs=[ev()]),restore("journal","witness","observed"),run([X()],verdicts="o",obs=[ev()]),classification="limitation"),
]
assert len({x["id"] for x in cases})==len(cases)
Path("fixtures.json").write_text(json.dumps({"date":"2026-12-28","schema":"SI-CS-B1-v0.1","author":"Alyssa Solen","cases":cases},indent=2)+"\n")
print(len(cases),"scenario fixtures (one limitation control); no behavior executed")
