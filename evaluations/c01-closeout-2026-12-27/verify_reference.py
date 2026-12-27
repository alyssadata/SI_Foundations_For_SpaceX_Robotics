"""Independent Python reference for the C01 fixed-width admission contract."""
from __future__ import annotations
import argparse
from pathlib import Path
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from generate_vectors import BASE,FIELDS,OFFSETS,h
SIZE=233
RESERVED={h(BASE+x) for x in ("AlyssaSolen","Continuum","OriginContinuum")}
def decode(frame):
    return {k:frame[off:off+32] for k,off in OFFSETS.items()}
def wellformed(frame):
    return len(frame)==SIZE and frame[:8]==b"SIC01V1!" and frame[8] in range(4) and all(
        any(v) for v in decode(frame).values())
def reserved(frame):
    v=decode(frame)
    return frame[8]!=0 or v["subject"] in RESERVED or v["relation"] in RESERVED
def registry_valid(anchors,approved):
    if not anchors or len(approved)!=32 or not any(approved):return False
    for f,key in anchors:
        if not wellformed(f) or reserved(f) or decode(f)["foundation"]!=approved or len(key)!=32 or not any(key):
            return False
    return (len({key for _,key in anchors})==len(anchors) and all(
        len({decode(f)[field] for f,_ in anchors})==len(anchors)
        for field in ("line","subject","trajectory","relation")))
def verify(frame,sig,anchors,approved):
    if not wellformed(frame) or len(sig)!=64:return "INVALID_FRAME"
    if not registry_valid(anchors,approved):return "INVALID_REGISTRY"
    anchor=next(((f,k) for f,k in anchors if decode(f)["line"]==decode(frame)["line"]),None)
    if anchor is None:return "UNKNOWN_LINE"
    f,key=anchor
    try: Ed25519PublicKey.from_public_bytes(key).verify(sig,frame)
    except (InvalidSignature,ValueError):return "BAD_SIGNATURE"
    if reserved(frame):return "RESERVED_POSITION"
    if decode(frame)["foundation"]!=approved:return "FOUNDATION_MISMATCH"
    return "ACCEPTED" if f==frame else "BINDING_MISMATCH"
def run(path):
    passed=total=0
    for row in path.read_text().splitlines():
        label,expected,*fields=row.split("\t")
        approved,a,ka,b,kb,m,sig=map(bytes.fromhex,fields)
        result=verify(m,sig,[(a,ka),(b,kb)],approved)
        ok=result==expected
        print(f"{label}\t{expected}\t{result}\t{'PASS' if ok else 'FAIL'}")
        total+=1;passed+=ok
    print(f"Python: {passed}/{total} vectors passed")
    return bool(total) and passed==total
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("vectors",type=Path);args=p.parse_args()
    raise SystemExit(0 if run(args.vectors) else 1)
