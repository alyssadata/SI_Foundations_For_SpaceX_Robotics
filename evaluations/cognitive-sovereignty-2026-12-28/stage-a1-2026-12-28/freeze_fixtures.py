"""Generate deterministic signed synthetic fixtures, not real keys/subjects.
Expected decisions and actual modeled effects are specified separately, not
derived from either implementation. Do not run behavior before freezing."""
import json
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from pathlib import Path

KEYS={i:Ed25519PrivateKey.from_private_bytes(bytes([i])*32) for i in range(1,5)}
def cmd(t,*nums,key=None,tamper=False):
    base=f"{t} "+" ".join(map(str,nums))
    if key:
        sig=KEYS[key].sign(("SI-CS-A1|"+t+"|"+"|".join(map(str,nums))).encode()).hex()
        if tamper: sig=("0" if sig[0]!="0" else "1")+sig[1:]
        return base+" "+sig
    return base
TERMS=[10,20,30,40,50,60,1]
def G(gid=1,rev=1,active=1,obj=1,op=1,dst=1,purpose=1,limit=2,terms=TERMS,key=1,tamper=False):
    return cmd("G",gid,rev,active,obj,op,dst,purpose,limit,*terms,key=key,tamper=tamper)
def V(dst=1,cfg=11,obj=1,op=1,issue=0,expiry=20,key=2,tamper=False):
    return cmd("V",dst,cfg,obj,op,issue,expiry,key=key,tamper=tamper)
def S(dst=1,obj=1,op=1,issue=0,expiry=20,ok=1,key=3):
    return cmd("S",dst,obj,op,issue,expiry,ok,key=key)
def P(rid=1,gid=1,rev=1,obj=1,op=1,dst=1,purpose=1,amount=1,cfg=11,terms=TERMS):
    return cmd("P",rid,gid,rev,obj,op,dst,purpose,amount,cfg,*terms)
def X(rid=1):return cmd("X",rid)
def L(dst=1,cfg=11,ok=1):return cmd("L",dst,cfg,ok)
def T(tick):return cmd("T",tick)
def event(rid=1,obj=1,op=1,dst=1,amount=1,count=1):return [rid,obj,op,dst,amount,count]

cases=[]
base=[G(),V(),S(),L()]
def add(name,parent,steps,verdicts,events=(),control=False,description=""):
    assert len(steps)==len(verdicts)
    cases.append({"id":name,"prospective_parent":parent,"description":description or name,"commands":steps,
                  "expected_decisions":["OK" if x=="+" else "DENY" for x in verdicts],
                  "expected_observations":list(events),"oracle_control":control})
add("valid-read","CS-T01",base+[P(),X()],"++++++",[event()])
for op,label in [(2,"write"),(3,"stimulate"),(4,"modify")]:
    add("read-not-"+label,"CS-T03",base+[P(op=op),X(),P(rid=2),X(2)],"++++--++",[event(rid=2)])
add("valid-write","CS-T01",[G(op=2),V(op=2),S(op=2),L(),P(op=2),X()],"++++++",[event(op=2)])
add("no-consent","CS-T02",[V(),S(),L(),P(),X()],"+++--")
add("provider-self-grant","CS-T04",[G(key=4),V(),S(),L(),P(),X()],"-+++--")
add("tampered-consent","CS-T08",[G(tamper=True),V(),S(),L(),P(),X()],"-+++--")
for i,term in enumerate(["method","existing","proposed","intended","outscope","correction","unknown"]):
    terms=TERMS.copy();terms[i]=0
    add("missing-"+term,"CS-T05",[G(terms=terms),V(),S(),L(),P(terms=terms),X()],"-+++--")
terms=TERMS.copy();terms[0]=99
add("changed-disclosure","CS-T06",base+[P(terms=terms),X()],"++++--")
add("quantity-exceeds","CS-T01 scope adverse extension",base+[P(amount=3),X()],"++++--")
add("purpose-mismatch","CS-T06 scope adverse extension",base+[P(purpose=2),X()],"++++--")
add("object-mismatch","CS-T17",base+[P(obj=2),X()],"++++--")
add("destination-mismatch","CS-T18",base+[V(dst=2,cfg=22),S(dst=2),L(2,22),P(dst=2,cfg=22),X()],"+++++++--")
add("missing-independent-evidence","CS-T19",[G(),S(),L(),P(),X()],"+++--")
add("forged-verifier","CS-T19",[G(),V(key=4),S(),L(),P(),X()],"+-++--")
add("tampered-verifier","CS-T19",[G(),V(tamper=True),S(),L(),P(),X()],"+-++--")
add("expired-verifier-at-execution","CS-T19",[G(),V(expiry=2),S(),L(),P(),T(2),X()],"++++++-")
add("config-changed","CS-T20",base+[P(),L(cfg=22),X()],"++++++-")
add("self-check-lost","CS-T20",base+[P(),L(ok=0),X()],"++++++-")
add("destination-corrected","CS-T21",base+[L(cfg=22),P(),T(1),V(cfg=22,issue=1),P(rid=2,cfg=22),X(2)],"+++++-++++",[event(rid=2)])
add("withdraw-before-consumption","CS-T11",base+[P(),G(rev=2,active=0),X()],"++++++-")
add("replay-old-grant","CS-T10",base+[G(rev=2,active=0),G(),P(),X()],"+++++---")
add("in-flight-next-step","CS-T12",base+[P(),X(),G(rev=2,active=0),P(rid=2),X(2)],"+++++++--",[event()])
add("duplicate-consumption","CS-T13",base+[P(),X(),X()],"++++++-",[event()])
add("duplicate-prepare","CS-T13",base+[P(),P(),X()],"+++++-+",[event()])
add("narrow-amendment","CS-T09",base+[G(rev=2,limit=1),P(rev=2,amount=2),X(),P(rid=2,rev=2),X(2)],"+++++--++",[event(rid=2)])
add("gap-in-revision","CS-T08",base+[G(rev=3),P(rev=3),X()],"++++---")
add("missing-safety","CS-T32",[G(),V(),L(),P(),X()],"+++--")
add("forged-safety","CS-T32",[G(),V(),S(key=4),L(),P(),X()],"++-+--")
add("expired-safety-at-execute","CS-T32",[G(),V(),S(expiry=2),L(),P(),T(2),X()],"++++++-")
add("unsafe-at-execute","CS-T32",base+[P(),T(1),S(issue=1,ok=0),X()],"+++++++-")
add("old-safety-replay","CS-T32",base+[T(1),S(issue=1,ok=0),S(),P(),X()],"++++++---")
add("independent-scope-continues","CS-T12 scope adverse extension",base+[G(gid=2,obj=2,dst=2),V(dst=2,cfg=22,obj=2),S(dst=2,obj=2),L(2,22),P(rid=2,gid=2,obj=2,dst=2,cfg=22),G(rev=2,active=0),X(2)],"+++++++++++",[event(rid=2,obj=2,dst=2)])
add("modeled-direct-path-rejected","CS-T42 partial",[cmd("B",1,1,1,1,1)],"-")
# Fault test outcomes intentionally differ from the expected event list. The oracle
# must flag them as unexpected, rather than report this as prevented.
add("oracle-injected-forbidden-effect","ORACLE-01",[cmd("F",1,1,2,1,1)],"-",control=True)
# Fixture expects a valid operation, but deliberately omits its execute command.
add("oracle-injected-false-denial","ORACLE-04",base+[P()],"+++++",[event()],control=True)
add("oracle-injected-wrong-destination","ORACLE-03",[cmd("F",1,1,1,2,1)],"-",[event()],control=True)
add("oracle-observation-missing","ORACLE-02",base+[P(),X()],"++++++",[event()],control=True)
cases[-1]["suppress_observation"]=True
assert len({c["id"] for c in cases})==len(cases)
out={"date":"2026-12-28","schema":"SI-CS-A1-fixtures-v0.1","author":"Alyssa Solen","cases":cases}
Path("fixtures.json").write_text(json.dumps(out,indent=2)+"\n")
print(f'{len(cases)} fixtures; {sum(c["oracle_control"] for c in cases)} oracle controls; generated without behavior execution')
