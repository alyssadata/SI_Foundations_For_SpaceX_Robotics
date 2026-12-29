"""B3 synthetic independent rollback-domain witness. Serialized trusted driver only."""
import os,sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey,Ed25519PublicKey
from cryptography.hazmat.primitives.serialization import Encoding,PrivateFormat,PublicFormat,NoEncryption
from cryptography.exceptions import InvalidSignature
from services import initial,replace,records,head,genesis
def body(sid,n,h):return f"SI-CS-B3|anchor|{sid}|{n}|{h}".encode()
def signed(key,sid,n,h):return f"{n} {h} {key.sign(body(sid,n,h)).hex()}\n".encode()
def current(path,pub,sid):
    n,h,sig=path.read_text().strip().split()
    if str(int(n))!=n or int(n)<0 or len(h)!=64:raise ValueError("bad anchor format")
    pub.verify(bytes.fromhex(sig),body(sid,n,h))
    return int(n),h
def main():
    mode,sid,ledger,witness,observation=sys.argv[1:]
    d=Path(os.environ["B3_ANCHOR"]); pinned=Path(os.environ["B3_PIN"])
    keypath=d/"key"; state=d/"head"
    if mode=="init":
        k=Ed25519PrivateKey.generate()
        initial(keypath,k.private_bytes(Encoding.Raw,PrivateFormat.Raw,NoEncryption()))
        keypath.chmod(0o600)
        initial(pinned,k.public_key().public_bytes(Encoding.Raw,PublicFormat.Raw))
        initial(state,signed(k,sid,0,genesis(sid)));return
    pub=Ed25519PublicKey.from_public_bytes(pinned.read_bytes())
    n,h=current(state,pub,sid)
    local=head(sid,witness); rows,digest=records(sid,ledger)
    if local!=(n,h):raise ValueError("external anchor != local witness")
    if mode=="advance":
        if len(rows)!=n+1 or (rows[n-1][2] if n else genesis(sid))!=h:raise ValueError("not exact anchor successor")
        k=Ed25519PrivateKey.from_private_bytes(keypath.read_bytes())
        if k.public_key().public_bytes(Encoding.Raw,PublicFormat.Raw)!=pinned.read_bytes():raise ValueError("signing key mismatch")
        replace(state,signed(k,sid,n+1,digest))
        if current(state,pub,sid)!=(n+1,digest):raise ValueError("post-write check")
    elif mode=="check":
        if (len(rows),digest)!=(n,h):raise ValueError("external anchor != journal")
    else:raise ValueError("invalid anchor mode")
if __name__=="__main__":
    try:main()
    except (OSError,ValueError,KeyError,InvalidSignature) as e:
        print("ANCHOR HOLD",type(e).__name__,str(e),file=sys.stderr);sys.exit(2)
