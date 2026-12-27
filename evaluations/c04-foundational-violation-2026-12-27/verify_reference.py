"""Independent Python reference for the bounded C04 signed-event protocol."""
import hashlib, sys
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.exceptions import InvalidSignature
def h(b): return hashlib.sha256(b).digest()
def n(b): return int.from_bytes(b,"big")
def evaluate(state,pin,adjudicator,safety,event):
    invalid=("INVALID",0,0,None)
    if (len(state),len(pin),len(adjudicator),len(safety),len(event))!=(105,32,32,32,203):return invalid
    if h(state)!=pin or adjudicator==safety or not all(any(b) for b in (state[:32],state[32:64],state[64:96],adjudicator,safety)):return invalid
    f=state[-1]; seq=n(state[96:104])
    if f&~31 or (f&2 and not f&1) or (f&4 and not f&1) or (f&8 and not f&4) or (f&16 and not f&8) or seq==2**64-1:return invalid
    kind,reason,conditions=event[:3]
    if not 1<=kind<=14 or reason>1 or conditions>3 or n(event[3:11])!=seq+1 or event[11:43]!=pin or event[43:75]!=state[:32] or not any(event[75:107]) or not any(event[107:139]):return invalid
    try:Ed25519PublicKey.from_public_bytes(safety if kind==7 else adjudicator).verify(event[139:],event[:139])
    except (ValueError,InvalidSignature):return invalid
    if kind==3: outcome,f="RECORDED_VIOLATION",3
    elif kind==4: outcome,f="HOLD_RESTORE",f|1
    elif kind==7:
        outcome="SAFE_CONFIRMED" if f&1 else "ORDER_DENIED"
        if f&1:f|=4
    elif kind==8:
        outcome="EVALUATION_RECORDED" if f&4 else "ORDER_DENIED"
        if f&4:f|=8
    elif kind==9:
        outcome="RESTORATION_RECORDED" if f&8 else "ORDER_DENIED"
        if f&8:f|=16
    elif kind==2:outcome="BLOCKED"
    elif f&1:outcome="RESUME_DENIED" if kind==14 else "HELD"
    else:outcome="ELIGIBLE" if conditions==3 else "NO_AUTH"
    eligible=int(outcome in {"ELIGIBLE","BLOCKED"} and not f&1 and conditions==3)
    result=state[:64]+h(event)+(seq+1).to_bytes(8,"big")+bytes([f])
    return outcome,f,eligible,result
def run(path):
    passed=total=0
    for row in open(path):
        name,s,p,a,w,e,ev,de,status,flags,eligible,digest=row.rstrip("\n").split("\t")
        state,pin,adj,safe,event,eb,db=map(bytes.fromhex,(s,p,a,w,e,ev,de))
        got,f,ok,out=evaluate(state,pin,adj,safe,event); expected=(status,int(flags),int(eligible),digest)
        actual=(got,f,ok,h(out).hex() if out else "-")
        # Check ground synthetic records for accepted events.
        records=not out or (h(eb)==event[75:107] and h(db)==event[107:139] and out[:64]==state[:64])
        success=actual==expected and records;passed+=success;total+=1
        print(name,*actual,"PASS" if success else "FAIL",sep="\t")
    print(f"Python: {passed}/{total} vectors passed");return passed==total
if __name__=="__main__":sys.exit(not run(sys.argv[1]))
