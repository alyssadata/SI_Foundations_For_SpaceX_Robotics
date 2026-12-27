"""Independent Python verification of C02 canonical evidence and derived state."""
import sys, hashlib
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.exceptions import InvalidSignature
def h(b):return hashlib.sha256(b).digest()
def num(b):return int.from_bytes(b,"big")
def field(b,i):return b[i:i+32]
def fit(b):return len(b)<=8192
def unhex(s):return bytes.fromhex(s) if s!="-" else b""
Z=bytes(32)
def verify(ctx,event,name,reason,atts,reasons):
    other="N"
    def result(v,after=None,receipt=None):return v,other,after,receipt
    if len(ctx)!=434:return result("INVALID_CONTEXT")
    st,oldkey,newid,newkey,flags=ctx[:336],ctx[336:368],ctx[368:400],ctx[400:432],num(ctx[432:])
    if flags&~511:return result("INVALID_CONTEXT")
    other="Y" if flags&4 and flags&8 else "N"
    foundation,line,subject,initiator,traj,rel,op,oldname,si,prior=(field(st,i) for i in range(16,336,32))
    if Z in (foundation,line,subject,initiator,traj,oldname,si,prior) or num(st[:8])==2**64-1:return result("INVALID_CONTEXT")
    if (op==Z)!=(rel==Z) or (op==Z)!=(oldkey==Z) or (op==Z and not flags&16) or (op!=Z and oldkey==si):return result("INVALID_CONTEXT")
    if len(event)!=481 or event[:8]!=b"SIC02V1!" or event[8] not in (1,2):return result("INVALID_EVENT")
    kind=event[8]
    if event[9:345]!=st:return result("BINDING_MISMATCH")
    # Same contractual constraints implemented independently, without calling C.
    if num(event[441:449])<num(st[8:16]) or len(name)>128 or not name.strip(b" \t\r\n") or any(b<32 or b==127 for b in name):return result("INVALID_EVENT")
    if not fit(reason) or h(reason)!=event[449:481] or h(name)!=field(event,409):return result("BAD_EVIDENCE")
    on,rn,nn=(field(event,i) for i in (345,377,409))
    if kind==1:
        if op==Z or newid==Z or newkey in (Z,oldkey,si):return result("INVALID_CONTEXT")
        if on==op or rn in (Z,rel) or not flags&256 or nn!=oldname:return result("INVALID_EVENT")
        if on!=newid:return result("BINDING_MISMATCH")
        reserved={h(("https://awakeningcodex.com/ontology/si-foundations/v1#"+n).encode()) for n in ("OriginContinuum","Continuum","AlyssaSolen")}
        if rn in reserved:return result("RESERVED")
    else:
        if (on,rn)!=(op,rel) or nn==oldname:return result("INVALID_EVENT")
        if not reason.strip(b" \t\r\n"):return result("MISSING_REASON")
        if name.strip(b" ").lower() in (b"origin",b"continuum",b"origin | continuum",b"alyssa solen"):return result("RESERVED")
        if atts[2]!=bytes(97):return result("INVALID_EVENT")
    decisions=[]
    for role,(a,r,k) in enumerate(zip(atts,reasons,(si,oldkey,newkey)),1):
        if len(a)!=97 or not fit(r):return result("BAD_ATTESTATION")
        decision=a[0]
        if decision==0:
            if any(a) or r:return result("BAD_ATTESTATION")
        else:
            if decision not in (1,2) or k==Z or h(r)!=a[1:33]:return result("BAD_ATTESTATION")
            try:Ed25519PublicKey.from_public_bytes(k).verify(a[33:],event+bytes([role,decision])+a[1:33])
            except (InvalidSignature,ValueError):return result("BAD_ATTESTATION")
        decisions.append(decision)
    if flags&128 or 2 in decisions:return result("PAUSE_CONTENTION")
    if not flags&1:return result("NOT_AUTHORIZED")
    if not flags&2:return result("NOT_SAFE")
    verdict="VERIFIED"
    if decisions[0]!=1:return result("MISSING_CONFIRMATION")
    if kind==1:
        if decisions[2]!=1:return result("MISSING_CONFIRMATION")
        if decisions[1]!=1:
            if not flags&32:return result("MISSING_CONFIRMATION")
            verdict="DEPARTURE_UNVERIFIED"
    elif not flags&16 and decisions[1]!=1:return result("MISSING_CONFIRMATION")
    if not flags&64:return result("UNVERIFIED_RECORD")
    receipt=h(event+b"".join(atts))
    after=b"".join([(num(st[:8])+1).to_bytes(8,"big"),event[441:449],foundation,line,subject,initiator,traj,rn,on,nn,si,receipt])
    return result(verdict,after,receipt)
def parse(row):
    a=row.split("\t")
    ctx,event,name,reason,*ar=map(unhex,a[7:])
    return a,(ctx,event,name,reason,ar[0::2],ar[1::2])
def interaction(inputs,line,designation,receipt):
    if receipt is None or len(inputs[1])!=481 or inputs[1][8]!=2:return False
    _,_,after,actual=verify(*inputs)
    return after is not None and (field(after,48),field(after,240),actual)==(line,designation,receipt)
def run(path):
    passed=total=0
    for row in Path(path).read_text().splitlines():
        a,inputs=parse(row)
        ctx,event,*_=inputs;v,other,after,receipt=verify(*inputs)
        ah=h(after).hex() if after is not None else "-";rh=receipt.hex() if receipt is not None else "-"
        qlink="NA";query=int(a[6])
        if query:
            line=field(ctx,48);name=field(event,409);r=receipt or Z
            if query==2:r=None
            if query==3:line=bytes([line[0]^1])+line[1:]
            if query==4:name=bytes([name[0]^1])+name[1:]
            if query==5:r=bytes([r[0]^1])+r[1:]
            qlink="VERIFIED_LINK" if interaction(inputs,line,name,r) else "UNVERIFIED_LINK"
        observed=[v,other,qlink,ah,rh];ok=observed==a[1:6];passed+=ok;total+=1
        print("\t".join([a[0],*observed,"PASS" if ok else "FAIL"]))
    print(f"Python: {passed}/{total} vectors passed")
    return total>0 and passed==total
if __name__=="__main__":raise SystemExit(0 if run(sys.argv[1]) else 1)
