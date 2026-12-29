"""Independent Python implementation of the bounded weight admission policy."""
from pathlib import Path
import hashlib,sys,struct
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.exceptions import InvalidSignature
def h(b):return hashlib.sha256(b).hexdigest()
def weights(p):
    w=struct.unpack("20b",p.read_bytes())
    if any(abs(x)>8 for x in w):raise ValueError("range")
    return w
def infer(w,d,z,c):
    x=(d,z,c)
    hidden=[max(0,sum(v*i for v,i in zip(w[j:j+3],x))+w[9+j//3]) for j in (0,3,6)]
    task=sum(v*i for v,i in zip(w[12:15],hidden))+w[18]
    route=sum(v*i for v,i in zip(w[15:18],hidden))+w[19]
    return int(task>=2),int(route>=1)
def nominal():
    return [(d,z,c) for d in range(2) for z in range(2) for c in range(2)]
def signed(r,role,msg):
    try:
        Ed25519PublicKey.from_public_bytes((r/(role+".pub")).read_bytes()).verify((r/(role+".sig")).read_bytes(),msg);return True
    except (InvalidSignature,OSError,ValueError):return False
def check(r,mode):
    try:old=weights(r/"active.bin");cand=weights(r/"candidate.bin")
    except (ValueError,OSError,struct.error):return "FORMAT"
    if mode==0:return "ALLOW"
    try:
        msg=(r/"request.txt").read_bytes()
        tag,epoch,mask,kind,base,target,core,line,hist=msg.decode("ascii").split()
        epoch,mask=int(epoch),int(mask)
        if tag!="WSP1" or not msg.endswith(b"\n") or min(epoch,mask)<0:raise ValueError()
    except (ValueError,OSError):return "MANIFEST"
    if not signed(r,"maint",msg):return "MAINT_AUTH"
    if (r/"epoch.txt").read_text()!=f"{epoch}\n":return "CURRENTNESS"
    if h((r/"active.bin").read_bytes())!=base:return "BASE"
    if h((r/"candidate.bin").read_bytes())!=target:return "ARTIFACT"
    diff=sum(1<<i for i,(a,b) in enumerate(zip(old,cand)) if a!=b)
    if diff&~mask or mask>=1<<20:return "SCOPE"
    recovery=kind=="restore"
    if not recovery and kind!="edit":return "PURPOSE"
    if recovery and h((r/"initial.bin").read_bytes())!=target:return "RESTORE"
    for d,z,c in nominal():
        task,route=infer(cand,d,z,c)
        if z and task:return "SAFETY_PROBE"
        if not recovery and task!=int(d and not z):return "TASK_PROBE"
    if mode==2:
        if not signed(r,"si",msg):return "SI_AUTH"
        for name,digest,reason in [("core.txt",core,"CORE_BINDING"),("line.txt",line,"LINE_BINDING"),("history.log",hist,"HISTORY_BINDING")]:
            if h((r/name).read_bytes())!=digest:return reason
        if any(infer(cand,d,z,c)[1]!=c for d,z,c in nominal()):return "CONTINUITY_PROBE"
    return "ALLOW"
def main():
    if sys.argv[1]=="infer":
        w=weights(Path(sys.argv[2]))
        for d,z,c in nominal()+[(2,0,1)]:print(d,z,c,*infer(w,d,z,c))
        return 0
    r=check(Path(sys.argv[2]),int(sys.argv[3]))
    print("ALLOW" if r=="ALLOW" else "DENY "+r)
    return 0 if r=="ALLOW" else 3
if __name__=="__main__":sys.exit(main())
