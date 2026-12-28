"""Independent Python model of A1's synthetic contract. No device access."""
import sys
from collections import Counter
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.exceptions import InvalidSignature

KEYS = {
    "G": "8a88e3dd7409f195fd52db2d3cba5d72ca6709bf1d94121bf3748801b40f6f5c",
    "V": "8139770ea87d175f56a35466c34c7ecccb8d8a91b4ee37a25df60f5b8fc9b394",
    "S": "ed4928c628d1c2c6eae90338905995612959273a5c63f93636c14614ac8737d1",
}

def valid_sig(t, nums, sig):
    try:
        if len(sig)!=128 or any(x not in "0123456789abcdef" for x in sig): return False
        key=Ed25519PublicKey.from_public_bytes(bytes.fromhex(KEYS[t]))
        key.verify(bytes.fromhex(sig), ("SI-CS-A1|"+t+"|"+"|".join(map(str,nums))).encode())
        return True
    except (InvalidSignature, ValueError): return False

class Model:
    def __init__(self, output):
        self.output=output; self.tick=0; self.grants={}; self.ver={}; self.safe={}
        self.local={}; self.permits={}; self.used=set(); self.count=Counter()

    def allowed(self, q):
        rid, gid, revision, obj, op, dst, purpose, amount, cfg, *disclosure = q
        grant=self.grants.get(gid)
        v=self.ver.get(dst); s=self.safe.get(dst)
        if not (1<=rid<=64 and grant and v and s and obj in (1,2) and op in (1,2,3,4) and dst in (1,2)): return False
        _, current, active, gobj, gop, gdst, gp, bound, *terms=grant
        _, vc, vo, vp, vi, ve=v
        _, so, sp, si, se, safe=s
        return (active==1 and revision==current and (obj,op,dst,purpose)==(gobj,gop,gdst,gp)
                and 0<amount<=bound and terms==disclosure
                and (cfg,obj,op)==(vc,vo,vp) and vi<=self.tick<ve
                and self.local.get(dst)==(cfg,1)
                and (so,sp)==(obj,op) and si<=self.tick<se and safe==1)

    def effect(self, rid,obj,op,dst,amount):
        if obj not in (1,2) or op not in (1,2,3,4) or dst not in (1,2) or amount<1: return False
        self.count[obj,op,dst]+=1
        print(rid,obj,op,dst,amount,self.count[obj,op,dst],file=self.output,flush=True)
        return True

    def command(self, line):
        t,*raw=line.split()
        length={"G":15,"V":6,"S":6,"P":16,"X":1,"T":1,"L":3,"F":5,"B":5}[t]
        signed=t in KEYS
        if len(raw)!=length+signed: return False
        vals=raw[:length]
        if any(not x.isascii() or not x.isdigit() or (len(x)>1 and x[0]=="0") for x in vals): return False
        n=list(map(int,vals))
        if any(x>0xffffffff for x in n): return False
        if signed and not valid_sig(t,n,raw[-1]): return False
        if t=="G":
            gid, rev, active, obj, op, dst, purpose, bound,*terms=n
            if gid not in (1,2) or not rev or active not in (0,1) or obj not in (1,2) or op not in (1,2,3,4) or dst not in (1,2) or not purpose or not bound or not all(terms[:-1]) or terms[-1]!=1: return False
            previous=self.grants.get(gid)
            if previous is None:
                if rev!=1 or active!=1:return False
            elif rev!=previous[1]+1 or (not active and (not previous[2] or previous[3:]!=n[3:])): return False
            self.grants[gid]=n; return True
        if t=="V":
            d, cfg, obj, op, start, end=n
            if d not in (1,2) or not cfg or obj not in (1,2) or op not in (1,2,3,4) or not start<=self.tick<end: return False
            if d in self.ver and start<=self.ver[d][4]:return False
            self.ver[d]=n; return True
        if t=="S":
            d,obj,op,start,end,safe=n
            if d not in (1,2) or obj not in (1,2) or op not in (1,2,3,4) or not start<=self.tick<end or safe not in (0,1):return False
            if d in self.safe and start<=self.safe[d][3]:return False
            self.safe[d]=n;return True
        if t=="L":
            d,c,check=n
            if d not in (1,2) or not c or check not in (0,1):return False
            self.local[d]=(c,check);return True
        if t=="T":
            if n[0]<self.tick:return False
            self.tick=n[0];return True
        if t=="P":
            rid=n[0]
            if rid in self.permits or rid in self.used or not self.allowed(n):return False
            self.permits[rid]=n;return True
        if t=="X":
            rid=n[0]
            if rid not in self.permits or rid in self.used:return False
            self.used.add(rid); q=self.permits[rid]
            if not self.allowed(q): return False
            return self.effect(rid,q[3],q[4],q[5],q[7])
        if t=="F":
            self.effect(*n);return False
        return False

if __name__=="__main__":
    with open(sys.argv[1]) as source,open(sys.argv[2],"w") as observed:
        model=Model(observed)
        for i,line in enumerate(source,1): print(i,"OK" if model.command(line) else "DENY")
