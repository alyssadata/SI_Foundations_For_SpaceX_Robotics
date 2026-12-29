"""Deterministic synthetic encrypted fixtures. Generates inputs, never runs behavior."""
import json,hashlib,struct
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
KEYS={i:Ed25519PrivateKey.from_private_bytes(bytes([i])*32) for i in range(1,5)}
PLAIN={1:b"synthetic-private-A-not-real-neural-data-v1\x00\x01",2:b"synthetic-private-B-not-real-neural-data-v1\x02\xff"}
ALT=b"synthetic-private-A-revised-object-v2"
def enc(obj,seq,payload,*,keyobj=None,aadobj=None):
    # distinct deterministic nonce per test key/encryption. Do not use fixture keys/nonces in production.
    nonce=seq.to_bytes(12,"big")
    return nonce+AESGCM(bytes([0x70+(keyobj or obj)])*32).encrypt(nonce,payload,f"SI-CS-A2|object={aadobj or obj}|version=1".encode())
BLOBS={1:enc(1,1,PLAIN[1]),2:enc(2,2,PLAIN[2])}
CHANGED=enc(1,3,ALT)
WRONG_KEY=enc(1,4,PLAIN[1],keyobj=2)
WRONG_AAD=enc(1,5,PLAIN[1],aadobj=2)
MAXPAY=bytes(range(128)); MAXBLOB=enc(1,6,MAXPAY)
def flip(blob,idx):return blob[:idx]+bytes([blob[idx]^1])+blob[idx+1:]
BADTAG=flip(BLOBS[1],-1 if False else len(BLOBS[1])-1)
BADCIPHER=flip(BLOBS[1],12)
BADNONCE=flip(BLOBS[1],0)
def commitment(blob):return list(struct.unpack(">8I",hashlib.sha256(blob).digest()))
def cmd(t,*nums,key=None,tamper=False):
    base=f"{t} "+" ".join(map(str,nums))
    if key:
        sig=KEYS[key].sign(("SI-CS-A2|"+t+"|"+"|".join(map(str,nums))).encode()).hex()
        if tamper:sig=("0" if sig[0]!="0" else "1")+sig[1:]
        return base+" "+sig
    return base
TERMS=[10,20,30,40,50,60,1]
def G(gid=1,rev=1,active=1,obj=1,op=1,dst=1,purpose=1,limit=1,terms=TERMS,key=1,tamper=False,blob=None):
    return cmd("G",gid,rev,active,obj,op,dst,purpose,limit,*terms,*commitment(BLOBS[obj] if blob is None else blob),key=key,tamper=tamper)
def P(rid=1,gid=1,rev=1,obj=1,op=1,dst=1,purpose=1,amount=1,cfg=11,terms=TERMS,blob=None):
    return cmd("P",rid,gid,rev,obj,op,dst,purpose,amount,cfg,*terms,*commitment(BLOBS[obj] if blob is None else blob))
def V(dst=1,cfg=11,obj=1,op=1,issue=0,expiry=20,key=2):return cmd("V",dst,cfg,obj,op,issue,expiry,key=key)
def S(dst=1,obj=1,op=1,issue=0,expiry=20,ok=1,key=3):return cmd("S",dst,obj,op,issue,expiry,ok,key=key)
def L(dst=1,cfg=11,ok=1):return cmd("L",dst,cfg,ok)
def M(obj=1,blob=None):return f"M {obj} {(BLOBS[obj] if blob is None else blob).hex()}"
def X(rid=1):return cmd("X",rid)
def T(tick):return cmd("T",tick)
def event(rid=1,obj=1,dst=1,count=1,plain=None):
    p=PLAIN[obj] if plain is None else plain
    return [rid,obj,dst,len(p),hashlib.sha256(p).hexdigest(),count]
