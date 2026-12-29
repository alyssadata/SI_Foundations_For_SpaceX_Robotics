"""Protected trusted-side request adapter. Untrusted input is never B1 script syntax.
Single serialized requester channel configured for exact logical destination 1.
No raw material/keys/evidence returned; only status. Fixture-only integration."""
import re,subprocess,sys
from pathlib import Path
from fixture_inputs import P,X,BLOBS

def run_gate(exe,state,commands,root,tag):
    script=state/("trusted-"+tag+".txt")
    script.write_text("".join(c+"\n" for c in commands))
    return subprocess.run(exe+["b2-fixture",str(state/"journal"),str(state/"witness"/"head"),str(state/"consumer"/"receipts"),
                               str(root/"services.py"),str(script),"none"],capture_output=True,text=True,timeout=40)
def request(exe,state,wire,root,channel=1):
    # Exactly one line, fixed ASCII and bounded decimal fields. No arbitrary
    # privileged B1 command, output path, key, artifact or executable argument.
    if len(wire)>256 or not re.fullmatch(r"READ (?:0|[1-9][0-9]{0,9})(?: (?:0|[1-9][0-9]{0,9})){7}\n",wire):
        return {"decision":"DENY_INTERFACE","gate_runs":[]}
    rid,gid,rev,obj,dst,purpose,amount,cfg=map(int,wire.split()[1:])
    if any(x>0xffffffff for x in (rid,gid,rev,obj,dst,purpose,amount,cfg)) or dst!=channel or obj not in BLOBS:
        return {"decision":"DENY_INTERFACE","gate_runs":[]}
    p=run_gate(exe,state,[P(rid=rid,gid=gid,rev=rev,obj=obj,dst=dst,purpose=purpose,amount=amount,cfg=cfg)],root,"prepare")
    logs=[{"rc":p.returncode,"stdout":p.stdout,"stderr":p.stderr}]
    if p.returncode!=0:return {"decision":"HOLD","gate_runs":logs}
    if p.stdout=="DENY\n":return {"decision":"DENY_GATE","gate_runs":logs}
    if p.stdout!="OK\n":return {"decision":"HOLD","gate_runs":logs}
    # Never consume after rejected/ambiguous preparation; B1 rechecks at actual boundary.
    x=run_gate(exe,state,[X(rid)],root,"consume")
    logs.append({"rc":x.returncode,"stdout":x.stdout,"stderr":x.stderr})
    if x.returncode!=0:return {"decision":"HOLD","gate_runs":logs}
    return {"decision":{"OK\n":"ALLOW","DENY\n":"DENY_GATE"}.get(x.stdout,"HOLD"),"gate_runs":logs}
