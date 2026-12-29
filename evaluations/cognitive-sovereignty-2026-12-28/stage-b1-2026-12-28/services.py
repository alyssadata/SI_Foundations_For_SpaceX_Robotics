"""Separate witness and actual byte-consumer subprocesses; test-only trust domain."""
import hashlib, os, sys, tempfile
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.exceptions import InvalidSignature

def hash_(b):return hashlib.sha256(b).hexdigest()
def genesis(sid):return hash_(f"SI-CS-B1|session|{sid}".encode())
def key(role):return Ed25519PrivateKey.from_private_bytes(bytes([role])*32)
def signed(role,parts):return key(role).sign("|".join(map(str,parts)).encode()).hex()
def verify(role,parts,sig):
    try:
        if len(sig)!=128:return False
        key(role).public_key().verify(bytes.fromhex(sig),"|".join(map(str,parts)).encode());return True
    except (ValueError,InvalidSignature):return False
def fsdir(path):
    fd=os.open(str(Path(path).parent),os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)
def initial(path,body):
    with open(path,"xb") as f:f.write(body);f.flush();os.fsync(f.fileno())
    fsdir(path)
def replace(path,body):
    with tempfile.NamedTemporaryFile(dir=Path(path).parent,delete=False) as f:
        tmp=f.name;f.write(body);f.flush();os.fsync(f.fileno())
    os.replace(tmp,path);fsdir(path)
def append(path,body):
    with open(path,"ab") as f:f.write(body);f.flush();os.fsync(f.fileno())
def records(sid,ledger):
    raw=Path(ledger).read_bytes()
    if raw and not raw.endswith(b"\n"):raise ValueError("partial ledger")
    prev=genesis(sid);rows=[]
    for i,line in enumerate(raw.decode("ascii").splitlines(),1):
        seq,prior,kind,data,h=line.split("|")
        if seq!=str(i) or prior!=prev or kind not in ("C","R","D","Q") or hash_(f"{seq}|{prior}|{kind}|{data}".encode())!=h:raise ValueError("ledger integrity")
        rows.append((kind,data,h));prev=h
    return rows,prev
def head(sid,path):
    n,h,sig=Path(path).read_text().strip().split()
    if str(int(n))!=n or int(n)<0 or len(h)!=64 or not verify(5,["SI-CS-B1","head",sid,n,h],sig):raise ValueError("witness signature")
    return int(n),h
def headbody(sid,n,h):
    return f'{n} {h} {signed(5,["SI-CS-B1","head",sid,n,h])}\n'.encode()
def receipts(sid,path):
    raw=Path(path).read_bytes()
    if raw and not raw.endswith(b"\n"):raise ValueError("partial receipt")
    rows={}
    for row in raw.decode("ascii").splitlines():
        rid,obj,dst,size,digest,reserve,sig=row.split()
        if rid in rows or not verify(6,["SI-CS-B1","receipt",sid,rid,obj,dst,size,digest,reserve],sig):raise ValueError("receipt integrity")
        rows[rid]=row
    return rows
def main():
    mode,sid,ledger,witness,observation=sys.argv[1:]
    if mode=="init":
        initial(ledger,b"");initial(observation,b"");initial(witness,headbody(sid,0,genesis(sid)));return
    rows,current=records(sid,ledger);n,old=head(sid,witness)
    if mode=="advance":
        if len(rows)!=n+1 or old!=(rows[n-1][2] if n else genesis(sid)):raise ValueError("not exact witnessed successor")
        replace(witness,headbody(sid,len(rows),current));return
    if len(rows)!=n or current!=old:raise ValueError("witness mismatch")
    if mode=="check":return
    if mode!="consume" or not rows or rows[-1][0]!="R":raise ValueError("no witnessed reservation")
    rid,obj,dst,size,digest=rows[-1][1].split()
    reservation=rows[-1][2]
    previous=receipts(sid,observation)
    if rid in previous:raise ValueError("duplicate consumer request")
    # The consumer receives actual bytes on a pipe, checks reserved length/digest,
    # then creates its own signed, locally flushed receipt. No raw content persisted.
    payload=sys.stdin.buffer.read(129)
    if len(payload)!=int(size) or hash_(payload)!=digest:raise ValueError("actual bytes mismatch")
    sig=signed(6,["SI-CS-B1","receipt",sid,rid,obj,dst,size,digest,reservation])
    append(observation,f"{rid} {obj} {dst} {size} {digest} {reservation} {sig}\n".encode())
if __name__=="__main__":
    try:main()
    except (ValueError,OSError,OverflowError) as e:
        print("SERVICE HOLD",str(e),file=sys.stderr);sys.exit(2)
