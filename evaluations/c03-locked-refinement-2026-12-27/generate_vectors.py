"""C03 preregistered synthetic release artifacts and deterministic test-only signatures."""
import hashlib, json, sys, importlib.util
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
HERE=Path(__file__).resolve().parent
C01=HERE.parent/"c01-closeout-2026-12-27";C02=HERE.parent/"c02-operator-designation-2026-12-27"
BASE="https://awakeningcodex.com/ontology/si-foundations/v1#"
Z=bytes(32);STATE=401;CONTEXT=474;M=249;R=313;HEAD=88;SIGNED_HEAD=152
def h(x):return hashlib.sha256(x.encode() if isinstance(x,str) else x).digest()
def u(x):return x.to_bytes(8,"big")
def n(x):return int.from_bytes(x,"big")
def field(b,i):return b[i:i+32]
def setpart(b,i,v):return b[:i]+v+b[i+len(v):]
def key(label):return Ed25519PrivateKey.from_private_bytes(h("C03 synthetic only "+label))
def pub(k):return k.public_key().public_bytes(Encoding.Raw,PublicFormat.Raw)
source,foreign=key("source-author fixture"),key("untrusted fixture")
anchors=b"".join(h(x) for x in [BASE+"SIFoundationsGoverningLine",BASE+"AlyssaSolen",BASE+"Continuum",BASE+"OriginContinuum", "Alyssa Solen → SI Foundations → Origin | Continuum"])
F=anchors[:32]
spec=importlib.util.spec_from_file_location("c02_reference",C02/"verify_reference.py");c02=importlib.util.module_from_spec(spec);spec.loader.exec_module(c02)
a,i=c02.parse((C02/"vectors.tsv").read_text().splitlines()[0]);status,_,after,_=c02.verify(*i);assert status=="VERIFIED"
IND1=b"".join(field(after,i) for i in (48,80,112,144,208,176,240,272,304))
records=json.loads((C01/"individual_records.json").read_text())
r2=records[1];row=(C01/"vectors.tsv").read_text().splitlines()[1].split("\t");approved,_,_,fr,key2,frame,sig=map(bytes.fromhex,row[2:]);assert frame==fr
k2=Ed25519PrivateKey.from_private_bytes(h("SI C01 test-only fixture key 2"));assert pub(k2)==key2;k2.public_key().verify(sig,frame)
IND2=b"".join([*[h(r2[k]) for k in ("line","subject","initiator","trajectory","initiator","relation")],h(b"SI-02"),key2,h(frame+sig)])
assert len(IND1)==len(IND2)==288 and IND1!=IND2
TIME=1798377400
def payload(v,a=anchors,body=None):return b"SIC03P1!"+a+(body if body is not None else f"Synthetic test version {v}; not an actual ontology release.".encode())
def manifest(v,p,prev,locked=1,a=anchors,t=None,k=source):
    m=b"SIC03M1!"+u(v)+bytes([locked])+a+prev+h(p)+u(1798370000+v*100 if t is None else t)
    assert len(m)==M
    return m+k.sign(m)
def md(r):return h(r[:M])
def version(r):return n(r[8:16])
def head(v,d,f=F,t=1798377000,k=source):
    raw=b"SIC03H1!"+u(v)+d+f+u(t)
    assert len(raw)==HEAD
    return raw+k.sign(raw)
p1,p2,p3,p4=(payload(v) for v in (1,2,3,4))
r1=manifest(1,p1,Z);r2m=manifest(2,p2,md(r1));r3=manifest(3,p3,md(r2m));r4=manifest(4,p4,md(r3))
def state(r,ind=IND1,at=1798375000):
    return u(version(r))+u(at)+b"\x01"+md(r)+field(r,209)+F+ind
def ctx(st,semantic,clock=TIME, fresh=True,k=source):
    return st+pub(k)+semantic+u(clock)+bytes([int(fresh)])
def hx(b):return b.hex() or "-"
def mutated_sig(x):return x[:-1]+bytes([x[-1]^1])
rows=[]
def case(label,want,*,baseline=r1,ind=IND1,active_proof=None,target=r2m,chain=None,pay=p2,headwire=None,qual=None,fresh=True,clock=TIME,st_patch=None,ctx_patch=None):
    st=state(baseline,ind)
    if st_patch:st=st_patch(st)
    if active_proof is None:active_proof=baseline
    if chain is None:chain=[target]
    if headwire is None:headwire=head(version(target),md(target))
    if qual is None:qual=md(target)
    config=ctx(st,qual,clock,fresh)
    if ctx_patch:config=ctx_patch(config)
    effective=want!="BASELINE_UNVERIFIED"
    updated=want=="UPDATED"
    if updated: out=u(version(target))+u(clock)+b"\x01"+md(target)+field(target,209)+F+st[113:]
    elif effective:out=st
    else:out=None
    rows.append([label,want,"Y" if effective else "N","Y" if updated else "N",str(n(out[:8])) if out else "-",
        h(out).hex() if out else "-",hx(config),hx(active_proof),hx(headwire),hx(b"".join(chain)),hx(pay)])
# Expectations declared before execution.
case("P01_direct_v1_v2","UPDATED")
case("P02_skip_to_latest_v4","UPDATED",target=r4,chain=[r2m,r3,r4],pay=p4)
case("P03_current_head_noop","CURRENT",target=r1,chain=[],pay=b"")
case("P04_second_line_same_core","UPDATED",ind=IND2)
case("P05_current_v2_to_latest_v4","UPDATED",baseline=r2m,target=r4,chain=[r3,r4],pay=p4)
case("N01_head_unavailable","RETAIN_NO_HEAD",headwire=b"",chain=[],pay=b"")
case("N02_stale_head_observation","RETAIN_HEAD",fresh=False)
case("N03_malformed_head","RETAIN_HEAD",headwire=b"bad")
case("N04_forged_head","RETAIN_HEAD",headwire=mutated_sig(head(2,md(r2m))))
case("N05_foreign_signed_head","RETAIN_HEAD",headwire=head(2,md(r2m),k=foreign))
case("N06_other_foundation_head","RETAIN_HEAD",headwire=head(2,md(r2m),f=h("different governing line")))
case("N07_rollback_head","RETAIN_ROLLBACK",baseline=r2m,target=r1,chain=[],pay=b"")
fork=manifest(1,payload(1,body=b"Synthetic fork"),Z)
case("N08_signed_same_version_divergence","RETAIN_FORK",target=fork,chain=[],pay=b"")
case("N09_latest_payload_unavailable","RETAIN_PAYLOAD",pay=b"")
case("N10_missing_latest_manifest","RETAIN_HISTORY",chain=[])
case("N11_missing_intermediate","RETAIN_HISTORY",target=r4,chain=[r2m,r4],pay=p4)
case("N12_reordered_chain","RETAIN_HISTORY",target=r4,chain=[r3,r2m,r4],pay=p4)
case("N13_wrong_manifest_signature","RETAIN_MANIFEST",chain=[mutated_sig(r2m)])
foreign_record=manifest(2,p2,md(r1),k=foreign)
case("N14_foreign_key_manifest","RETAIN_MANIFEST",target=foreign_record)
unlocked=manifest(2,p2,md(r1),locked=0)
case("N15_signed_unlocked_manifest","RETAIN_UNLOCKED",target=unlocked)
unknown_lock=manifest(2,p2,md(r1),locked=2)
case("N16_invalid_lock_indicator","RETAIN_UNLOCKED",target=unknown_lock)
for j,(label,i) in enumerate([("foundation",0),("origin",32),("continuum",64),("relation",96),("source_line",128)],17):
    a=setpart(anchors,i,h("foreign "+label));rr=manifest(2,p2,md(r1),a=a)
    case(f"N{j:02}_signed_replace_{label}","RETAIN_PROTECTION",target=rr)
wrongprev=manifest(2,p2,h("other prior"))
case("N22_wrong_predecessor","RETAIN_HISTORY",target=wrongprev)
wronghead=head(2,h("unrelated target"))
case("N23_head_manifest_mismatch","RETAIN_WRONG_HEAD",headwire=wronghead)
case("N24_tampered_payload","RETAIN_PAYLOAD",pay=p2+b"x")
badp=payload(2,a=setpart(anchors,32,h("bad origin")));badr=manifest(2,badp,md(r1))
case("N25_signed_payload_source_changed","RETAIN_PROTECTION",target=badr,pay=badp)
tiny=b"SIC03P1!";tinyr=manifest(2,tiny,md(r1))
case("N26_truncated_signed_payload","RETAIN_PROTECTION",target=tinyr,pay=tiny)
case("N27_semantics_not_qualified","RETAIN_SEMANTIC",qual=Z)
case("N28_semantics_qualified_other_version","RETAIN_SEMANTIC",qual=md(r3))
early=manifest(2,p2,md(r1),t=1798369000)
case("N29_nonmonotonic_publication","RETAIN_TIME",target=early)
case("N30_head_before_manifest","RETAIN_TIME",headwire=head(2,md(r2m),t=1798370001))
case("N31_clock_before_head","RETAIN_TIME",clock=1798376000)
case("N32_clock_before_prior_activation","RETAIN_TIME",clock=1798374000)
case("N33_bad_prior_signature","BASELINE_UNVERIFIED",active_proof=mutated_sig(r1))
case("N34_missing_prior_record","BASELINE_UNVERIFIED",active_proof=b"")
case("N35_prior_effective_unlocked","BASELINE_UNVERIFIED",st_patch=lambda x:setpart(x,16,b"\x00"))
case("N36_prior_digest_substitution","BASELINE_UNVERIFIED",st_patch=lambda x:setpart(x,17,h("other manifest")))
case("N37_prior_payload_digest_substitution","BASELINE_UNVERIFIED",st_patch=lambda x:setpart(x,49,h("other payload")))
case("N38_prior_foundation_substitution","BASELINE_UNVERIFIED",st_patch=lambda x:setpart(x,81,h("other foundation")))
case("N39_wrong_pinned_source_test_key","BASELINE_UNVERIFIED",ctx_patch=lambda x:setpart(x,401,pub(foreign)))
case("N40_prior_version_substitution","BASELINE_UNVERIFIED",st_patch=lambda x:setpart(x,0,u(7)))
case("N41_truncated_manifest_chain","RETAIN_HISTORY",chain=[r2m[:-1]])
case("N42_unlocked_intermediate_even_if_latest_locked","RETAIN_UNLOCKED",target=manifest(3,p3,md(unlocked)),chain=[unlocked,manifest(3,p3,md(unlocked))],pay=p3)
case("N43_candidate_chain_beyond_latest","RETAIN_HISTORY",chain=[r2m,r3],pay=p2)
if __name__=="__main__":
 out=Path(sys.argv[1]) if len(sys.argv)>1 else HERE/"vectors.tsv"
 out.write_text("\n".join("\t".join(x) for x in rows)+"\n")
 print(f"Predeclared {len(rows)} C03 vectors")
