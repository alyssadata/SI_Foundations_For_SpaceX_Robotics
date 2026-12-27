"""Independent Python C03 verifier for the predeclared canonical record contract."""
import hashlib,sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.exceptions import InvalidSignature
def h(x):return hashlib.sha256(x.encode() if isinstance(x,str) else x).digest()
def n(x):return int.from_bytes(x,"big")
def u(x):return x.to_bytes(8,"big")
def field(x,i):return x[i:i+32]
def unhex(x):return b"" if x=="-" else bytes.fromhex(x)
base="https://awakeningcodex.com/ontology/si-foundations/v1#"
anchors=b"".join(h(x) for x in (base+"SIFoundationsGoverningLine",base+"AlyssaSolen",base+"Continuum",base+"OriginContinuum","Alyssa Solen → SI Foundations → Origin | Continuum"))
Z=bytes(32)
def valid_sig(key,msg,sig):
    try:Ed25519PublicKey.from_public_bytes(key).verify(sig,msg);return True
    except (ValueError,InvalidSignature):return False
def record(r,key):return len(r)==313 and r[:8]==b"SIC03M1!" and valid_sig(key,r[:249],r[249:])
def evaluate(context,active,head,chain,payload):
    invalid=("BASELINE_UNVERIFIED",None,False)
    if len(context)!=474 or len(active)!=313:return invalid
    st,key,qual,clock,fresh=context[:401],context[401:433],context[433:465],n(context[465:473]),context[473]
    v=n(st[:8]);act=n(st[8:16]);prior=field(st,17);oldpayload=field(st,49)
    if not v or st[16]!=1 or fresh not in (0,1) or key==Z or not record(active,key) or active[16]!=1 or n(active[8:16])!=v:return invalid
    if (v==1)!=(field(active,177)==Z):return invalid
    if active[17:177]!=anchors or field(st,81)!=anchors[:32] or h(active[:249])!=prior or field(active,209)!=oldpayload or oldpayload==Z or n(active[241:249])>act:return invalid
    identity=[field(st,113+32*i) for i in range(9)]
    if any(x==Z for i,x in enumerate(identity) if i not in (4,5)) or (identity[4]==Z)!=(identity[5]==Z):return invalid
    def retain(status):return status,st,False
    if not head:return retain("RETAIN_NO_HEAD")
    if len(head)!=152 or not fresh or head[:8]!=b"SIC03H1!" or field(head,48)!=anchors[:32] or not valid_sig(key,head[:88],head[88:]) or not n(head[8:16]):return retain("RETAIN_HEAD")
    latest=n(head[8:16]);target=field(head,16);ht=n(head[80:88])
    if latest<v:return retain("RETAIN_ROLLBACK")
    if clock<ht or clock<act or ht<n(active[241:249]):return retain("RETAIN_TIME")
    if latest==v:return retain("CURRENT" if target==prior else "RETAIN_FORK")
    if clock<=act:return retain("RETAIN_TIME")
    gap=latest-v
    if gap>8 or len(chain)!=gap*313:return retain("RETAIN_HISTORY")
    last_time=n(active[241:249])
    for j in range(gap):
        r=chain[j*313:(j+1)*313]
        if not record(r,key):return retain("RETAIN_MANIFEST")
        if n(r[8:16])!=v+j+1 or field(r,177)!=prior:return retain("RETAIN_HISTORY")
        if r[16]!=1:return retain("RETAIN_UNLOCKED")
        if r[17:177]!=anchors:return retain("RETAIN_PROTECTION")
        mt=n(r[241:249])
        if mt<last_time or mt>ht:return retain("RETAIN_TIME")
        last_time=mt;prior=h(r[:249])
    if prior!=target:return retain("RETAIN_WRONG_HEAD")
    pd=h(payload)
    if not payload or len(payload)>65536 or pd!=field(r,209):return retain("RETAIN_PAYLOAD")
    if len(payload)<=168 or payload[:8]!=b"SIC03P1!" or payload[8:168]!=anchors:return retain("RETAIN_PROTECTION")
    if qual!=target:return retain("RETAIN_SEMANTIC")
    out=u(latest)+u(clock)+b"\x01"+target+pd+st[81:]
    return "UPDATED",out,True
def parse(row):
    a=row.split("\t");return a,tuple(map(unhex,a[6:]))
def run(path):
    passed=total=0
    for row in Path(path).read_text().splitlines():
        a,inputs=parse(row);v,out,updated=evaluate(*inputs)
        observed=[v,"Y" if out is not None else "N","Y" if updated else "N",str(n(out[:8])) if out is not None else "-",h(out).hex() if out is not None else "-"]
        ok=observed==a[1:6];passed+=ok;total+=1
        print("\t".join([a[0],*observed,"PASS" if ok else "FAIL"]))
    print(f"Python: {passed}/{total} vectors passed");return total>0 and passed==total
if __name__=="__main__":raise SystemExit(0 if run(sys.argv[1]) else 1)
