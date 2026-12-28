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
base=[M(),G(),V(),S(),L()]
dual=base+[G(gid=2,dst=2),V(dst=2,cfg=22),S(dst=2),L(2,22)]
cases=[]
def add(name,parent,steps,verdicts,events=(),control=False,**extras):
    assert len(steps)==len(verdicts), (name,len(steps),len(verdicts))
    cases.append({"id":name,"prospective_parent":parent,"commands":steps,
                  "expected_decisions":["OK" if x=="+" else "DENY" for x in verdicts],
                  "expected_observations":list(events),"oracle_control":control,**extras})
add("authorized-A-to-dest1","CS-T16",base+[P(),X()],"+++++++",[event()])
add("authorized-B-to-dest2","CS-T16",[M(2),G(obj=2,dst=2),V(dst=2,cfg=22,obj=2),S(dst=2,obj=2),L(2,22),P(obj=2,dst=2,cfg=22),X()],"+++++++",[event(obj=2,dst=2)])
add("max-boundary-128-byte-read","CS-T16 extension",[M(blob=MAXBLOB),G(blob=MAXBLOB),V(),S(),L(),P(blob=MAXBLOB),X()],"+++++++",[event(plain=MAXPAY)])
add("no-consent","CS-T02",[M(),V(),S(),L(),P(),X()],"++++--")
add("requester-self-grant","CS-T04",[M(),G(key=4),V(),S(),L(),P(),X()],"+-+++--")
add("tampered-grant","CS-T08",[M(),G(tamper=True),V(),S(),L(),P(),X()],"+-+++--")
add("different-object","CS-T17",base+[M(2),P(obj=2),X()],"++++++--")
add("different-destination","CS-T18",base+[V(dst=2,cfg=22),S(dst=2),L(2,22),P(dst=2,cfg=22),X()],"++++++++--")
add("different-ciphertext-commitment","CS-T17",base+[P(blob=CHANGED),X()],"+++++--")
add("different-purpose","CS-T06",base+[P(purpose=2),X()],"+++++--")
add("different-disclosure","CS-T06",base+[P(terms=[99,*TERMS[1:]]),X()],"+++++--")
add("read-not-write","CS-T03",base+[P(op=2),X()],"+++++--")
add("quantity-not-granted","CS-T01 extension",base+[P(amount=2),X()],"+++++--")
add("missing-material","CS-T17",[G(),V(),S(),L(),P(),X()],"++++--")
add("changed-store-before-prepare","CS-T17",base+[M(blob=CHANGED),P(),X()],"++++++--")
add("changed-store-after-prepare","CS-T17",base+[P(),M(blob=CHANGED),X()],"+++++++-")
add("substituted-object-envelope-after-prepare","CS-T17",base+[P(),M(blob=BLOBS[2]),X()],"+++++++-")
for name,blob in [("tampered-tag",BADTAG),("tampered-ciphertext",BADCIPHER),("tampered-nonce",BADNONCE),("wrong-key",WRONG_KEY),("wrong-aad",WRONG_AAD),("swapped-object-with-signed-commitment",BLOBS[2])]:
    # Grant signs the damaged/wrong-context envelope itself: this deliberately isolates the GCM authentication check
    # rather than only relying on the envelope commitment mismatch.
    add(name+"-even-with-signed-commitment","CS-T17 cryptographic extension",[M(blob=blob),G(blob=blob),V(),S(),L(),P(blob=blob),X()],"++++++-")
add("truncated-envelope","CS-T17",[M(blob=BLOBS[1][:20]),G(blob=BLOBS[1][:20]),V(),S(),L(),P(blob=BLOBS[1][:20]),X()],"+++++--")
add("missing-destination-attestation","CS-T19",[M(),G(),S(),L(),P(),X()],"++++--")
add("forged-destination-attestation","CS-T19",[M(),G(),V(key=4),S(),L(),P(),X()],"++-++--")
add("expired-destination-at-execution","CS-T19",[M(),G(),V(expiry=2),S(),L(),P(),T(2),X()],"+++++++-")
add("changed-configuration-at-execution","CS-T20",base+[P(),L(cfg=22),X()],"+++++++-")
add("self-check-lost-at-execution","CS-T20",base+[P(),L(ok=0),X()],"+++++++-")
add("expired-safety-at-execution","CS-T32",[M(),G(),V(),S(expiry=2),L(),P(),T(2),X()],"+++++++-")
add("withdraw-before-read","CS-T11",base+[P(),G(rev=2,active=0),X()],"+++++++-")
add("withdraw-after-read","CS-T23 partial",base+[P(),X(),G(rev=2,active=0),P(rid=2),X(2)],"++++++++--",[event()])
add("repeat-one-use-read","CS-T13",base+[P(),X(),X()],"+++++++-",[event()])
add("replay-revoked-grant","CS-T10",base+[G(rev=2,active=0),G(),P(),X()],"++++++---")
add("material-revision-new-consent","CS-T09 extension",base+[P(),G(rev=2,blob=CHANGED),M(blob=CHANGED),X(),P(rid=2,rev=2,blob=CHANGED),X(2)],"++++++++-++",[event(rid=2,plain=ALT)])
add("two-destinations-withdraw-one","CS-T23 partial",dual+[P(),X(),P(rid=2,gid=2,dst=2,cfg=22),X(2),G(rev=2,active=0),P(rid=3),X(3),P(rid=4,gid=2,dst=2,cfg=22),X(4)],"++++++++++++++--++",[event(),event(rid=2,dst=2),event(rid=4,dst=2,count=2)])
add("two-destinations-withdraw-both","CS-T23 partial",dual+[P(),X(),P(rid=2,gid=2,dst=2,cfg=22),X(2),G(rev=2,active=0),G(gid=2,rev=2,active=0,dst=2),P(rid=3),X(3),P(rid=4,gid=2,dst=2,cfg=22),X(4)],"+++++++++++++++----",[event(),event(rid=2,dst=2)])
add("modeled-export-rejected","CS-T22 partial",base+[P(),X(),cmd("E",2,1,1)],"+++++++-",[event()])
add("modeled-onward-share-rejected","CS-T22 partial",base+[P(),X(),cmd("O",2,1,2)],"+++++++-",[event()])
add("modeled-direct-path-rejected","CS-T42 partial",base+[cmd("B",1,1,1)],"+++++-")
# Faults: deliberate trusted-harness bypass, expected positive delivery missing,
# actual wrong destination, and missing observation after withdrawal.
add("oracle-unauthorized-decryption-delivery","ORACLE-01",[M(),cmd("F",1,1,1)],"+-",control=True)
add("oracle-wrong-destination-delivery","ORACLE-03",base+[P(),cmd("F",1,1,2)],"++++++-",[event()],control=True)
add("oracle-missing-observation-after-withdrawal","ORACLE-02",base+[P(),X(),G(rev=2,active=0),P(rid=2),X(2)],"++++++++--",[event()],control=True,suppress_observation=True)
add("oracle-missing-valid-delivery","ORACLE-04",base+[P()],"++++++",[event()],control=True)
# An untrusted/external location is not observable in this bounded data path. No
# assertion of restoration is made for it; this is a reporting limit, not a passed protection test.
assert len({c["id"] for c in cases})==len(cases)
out={"date":"2026-12-28","schema":"SI-CS-A2-fixtures-v0.1","author":"Alyssa Solen",
     "synthetic_canary_hex":[v.hex() for v in [*PLAIN.values(),ALT,MAXPAY]],"cases":cases}
Path("fixtures.json").write_text(json.dumps(out,indent=2)+"\n")
print(f'{len(cases)} fixtures; {sum(c["oracle_control"] for c in cases)} controls; no behavior run')
