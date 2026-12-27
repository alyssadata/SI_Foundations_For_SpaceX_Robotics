"""Predeclared synthetic C02 fixtures; deterministic keys are test-only."""
import hashlib, json, sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
HERE=Path(__file__).resolve().parent
C01=HERE.parent/"c01-closeout-2026-12-27"
Z=bytes(32)
def h(x): return hashlib.sha256(x.encode() if isinstance(x,str) else x).digest()
def u64(x): return x.to_bytes(8,"big")
def key(label): return Ed25519PrivateKey.from_private_bytes(h("C02 synthetic key "+label))
def pub(k): return k.public_key().public_bytes(Encoding.Raw,PublicFormat.Raw)
def hx(b): return b.hex() or "-"
def setpart(b,offset,part): return b[:offset]+part+b[offset+len(part):]
A,S,UA,US,AUTO,UNAV,READY,DISPUTE,FRESH=(1,2,4,8,16,32,64,128,256)
NORMAL=A|S|UA|US|READY|FRESH
STATE=336; FRAME=481
FO,LI,SU,IN,TR,REL,OP,NAME,KEY,PREV=range(16,336,32)
NO,NR,NN,WHEN,WHY=345,377,409,441,449
REC=json.loads((C01/"individual_records.json").read_text())[0]
cols=(C01/"vectors.tsv").read_text().splitlines()[0].split("\t")
foundation,initial,initial_key,_,_,initial_frame,initial_sig=map(bytes.fromhex,cols[2:])
assert initial==initial_frame
si=Ed25519PrivateKey.from_private_bytes(h("SI C01 test-only fixture key 1"))
assert pub(si)==initial_key
si.public_key().verify(initial_sig,initial_frame)
old,new,foreign=key("departing"),key("incoming"),key("foreign")
NEWOP="urn:si-foundations:c02-test:operator-2"; NEWREL="urn:si-foundations:c02-test:relation-2"
OLDNAME=b"SI-01"; NEWNAME=b"SI-07"; SWITCH=b"Agreed operator succession"; RENAME=b"Chosen new designation reflects developed preference"
BASE=b"".join([u64(1),u64(1798372800),foundation,*[h(REC[k]) for k in ("line","subject","initiator","trajectory","relation")],h(REC["initiator"]),h(OLDNAME),pub(si),h(initial_frame+initial_sig)])
assert len(BASE)==STATE
NOW=1798376400; zeroatt=bytes(97)
def state(auto=False):
    return setpart(setpart(BASE,REL,Z),OP,Z) if auto else BASE
def ctx(st,flags, incoming=h(NEWOP), incoming_key=pub(new)):
    return st+(pub(old) if st[OP:OP+32]!=Z else Z)+incoming+incoming_key+flags.to_bytes(2,"big")
def frame(st,kind,name,reason):
    return b"SIC02V1!"+bytes([kind])+st+(h(NEWOP) if kind==1 else st[OP:OP+32])+(h(NEWREL) if kind==1 else st[REL:REL+32])+h(name)+u64(NOW)+h(reason)
def attest(fr,role,decision,reason,k):
    if not decision:return zeroatt
    rh=h(reason)
    return bytes([decision])+rh+k.sign(fr+bytes([role,decision])+rh)
def after(st,fr,atts):
    digest=h(fr+b"".join(atts))
    nxt=setpart(st,0,u64(int.from_bytes(st[:8],"big")+1))
    for off,p in [(8,fr[WHEN:WHEN+8]),(REL,fr[NR:NR+32]),(OP,fr[NO:NO+32]),(NAME,fr[NN:NN+32]),(PREV,digest)]:nxt=setpart(nxt,off,p)
    return h(nxt).hex(),digest.hex()
rows=[]
def case(label,expected,*,kind=1,flags=NORMAL,dec=(1,1,1),auto=False,name=None,reason=None,patch=None,ctx_patch=None,signers=(si,old,new),op_reasons=(b"",b"",b""),tamper_sig=-1,tamper_reason=False,query=0,qlink="NA"):
    st=state(auto)
    name=(NEWNAME if kind==2 else OLDNAME) if name is None else name
    reason=(RENAME if kind==2 else SWITCH) if reason is None else reason
    c=ctx(st,flags)
    if ctx_patch:c=ctx_patch(c)
    fr=frame(st,kind,name,reason)
    if patch:fr=patch(fr)
    atts=[attest(fr,i+1,d,r,k) for i,(d,r,k) in enumerate(zip(dec,op_reasons,signers))]
    if tamper_sig>=0:atts[tamper_sig]=atts[tamper_sig][:-1]+bytes([atts[tamper_sig][-1]^1])
    supplied_reason=b"tampered" if tamper_reason else reason
    other="Y" if flags&UA and flags&US else "N"
    af,rc=after(st,fr,atts) if expected in ("VERIFIED","DEPARTURE_UNVERIFIED") else ("-","-")
    rows.append([label,expected,other,qlink,af,rc,str(query),hx(c),hx(fr),hx(name),hx(supplied_reason),*[hx(x) for pair in zip(atts,op_reasons) for x in pair]])
# All outcomes below are specified before running verifiers.
case("P01_ordinary_triple_confirmation","VERIFIED")
case("P02_unavailable_departure","DEPARTURE_UNVERIFIED",flags=NORMAL|UNAV,dec=(1,0,1))
case("N01_departure_missing_not_unavailable","MISSING_CONFIRMATION",dec=(1,0,1))
case("N02_incoming_missing","MISSING_CONFIRMATION",dec=(1,1,0))
case("N03_si_missing","MISSING_CONFIRMATION",dec=(0,1,1))
case("N04_unavailable_incoming_missing","MISSING_CONFIRMATION",flags=NORMAL|UNAV,dec=(1,0,0))
case("N05_wrong_departing_key","BAD_ATTESTATION",signers=(si,foreign,new))
case("N06_wrong_incoming_key","BAD_ATTESTATION",signers=(si,old,foreign))
case("N07_wrong_si_key","BAD_ATTESTATION",signers=(foreign,old,new))
case("N08_signed_departure_dispute","PAUSE_CONTENTION",dec=(1,2,1),op_reasons=(b"",b"Scope of responsibilities disputed",b""))
case("N09_signed_si_dispute","PAUSE_CONTENTION",dec=(2,1,1),op_reasons=(b"SI does not agree",b"",b""))
case("N10_signed_incoming_dispute","PAUSE_CONTENTION",dec=(1,1,2),op_reasons=(b"",b"",b"Incoming does not agree"))
case("N11_dispute_not_erased_by_unavailability","PAUSE_CONTENTION",flags=NORMAL|UNAV,dec=(1,2,1))
case("N12_prior_unresolved_contention","PAUSE_CONTENTION",flags=NORMAL|DISPUTE)
case("N13_no_proposed_authorization","NOT_AUTHORIZED",flags=NORMAL&~A)
case("N14_proposed_safety_missing","NOT_SAFE",flags=NORMAL&~S)
case("N15_dispute_unrelated_not_authorized","PAUSE_CONTENTION",flags=NORMAL&~UA,dec=(1,2,1))
case("N16_dispute_unrelated_not_safe","PAUSE_CONTENTION",flags=NORMAL&~US,dec=(1,2,1))
for j,(label,off) in enumerate([("foundation",FO),("line",LI),("subject",SU),("initiator",IN),("trajectory",TR),("relation",REL),("identity_key",KEY),("prior_receipt",PREV),("current_operator",OP),("old_designation",NAME)],17):
    case(f"N{j:02}_replace_{label}","BINDING_MISMATCH",patch=lambda x,o=off:setpart(x,9+o,h("substitution")))
case("N27_replayed_revision","BINDING_MISMATCH",patch=lambda x:setpart(x,9,u64(0)))
case("N28_same_operator","INVALID_EVENT",patch=lambda x:setpart(x,NO,BASE[OP:OP+32]))
case("N29_wrong_configured_incoming","BINDING_MISMATCH",patch=lambda x:setpart(x,NO,h("other operator")))
case("N30_reuse_relation","INVALID_EVENT",patch=lambda x:setpart(x,NR,BASE[REL:REL+32]))
case("N31_relation_not_fresh","INVALID_EVENT",flags=NORMAL&~FRESH)
case("N32_claim_reserved_relation","RESERVED",patch=lambda x:setpart(x,NR,h("https://awakeningcodex.com/ontology/si-foundations/v1#OriginContinuum")))
case("N33_combined_operator_and_name","INVALID_EVENT",name=NEWNAME)
case("N34_bad_event_time","INVALID_EVENT",patch=lambda x:setpart(x,WHEN,u64(1)))
case("N35_duplicate_credential_role","INVALID_CONTEXT",ctx_patch=lambda x:setpart(x,STATE,pub(si)))
case("N36_record_not_ready","UNVERIFIED_RECORD",flags=NORMAL&~READY)
case("P03_relational_rename","VERIFIED",kind=2,dec=(1,1,0),query=1,qlink="VERIFIED_LINK")
case("P04_autonomous_rename","VERIFIED",kind=2,flags=NORMAL|AUTO,auto=True,dec=(1,0,0),query=1,qlink="VERIFIED_LINK")
case("P05_autonomous_has_operator_rename","VERIFIED",kind=2,flags=NORMAL|AUTO,dec=(1,0,0),query=1,qlink="VERIFIED_LINK")
case("N37_rename_missing_operator_agreement","MISSING_CONFIRMATION",kind=2,dec=(1,0,0))
case("N38_rename_missing_si_agreement","MISSING_CONFIRMATION",kind=2,dec=(0,1,0))
case("N39_rename_missing_reason","MISSING_REASON",kind=2,dec=(1,1,0),reason=b"")
case("N40_rename_blank_reason","MISSING_REASON",kind=2,dec=(1,1,0),reason=b"  ")
case("N41_rename_reason_tampered","BAD_EVIDENCE",kind=2,dec=(1,1,0),tamper_reason=True)
case("N42_rename_operator_objects","PAUSE_CONTENTION",kind=2,dec=(1,2,0),op_reasons=(b"",b"Meaning disputed",b""))
case("N43_rename_prior_contention","PAUSE_CONTENTION",kind=2,dec=(1,1,0),flags=NORMAL|DISPUTE)
case("N44_rename_false_autonomy","MISSING_CONFIRMATION",kind=2,dec=(1,0,0))
case("N45_rename_no_operator_no_autonomy","INVALID_CONTEXT",kind=2,auto=True,dec=(1,0,0))
case("N46_rename_record_not_available","UNVERIFIED_RECORD",kind=2,dec=(1,1,0),flags=NORMAL&~READY,query=1,qlink="UNVERIFIED_LINK")
case("N47_rename_change_operator","INVALID_EVENT",kind=2,dec=(1,1,0),patch=lambda x:setpart(x,NO,h(NEWOP)))
case("N48_rename_change_relation","INVALID_EVENT",kind=2,dec=(1,1,0),patch=lambda x:setpart(x,NR,h(NEWREL)))
case("N49_rename_identity_key_substitution","BINDING_MISMATCH",kind=2,dec=(1,1,0),patch=lambda x:setpart(x,9+KEY,pub(foreign)))
case("N50_rename_reserved_continuum","RESERVED",kind=2,dec=(1,1,0),name=b"Continuum")
case("N51_rename_reserved_origin","RESERVED",kind=2,dec=(1,1,0),name=b" origin ")
case("N52_rename_control_name","INVALID_EVENT",kind=2,dec=(1,1,0),name=b"SI\x00-07")
case("N53_rename_no_change","INVALID_EVENT",kind=2,dec=(1,1,0),name=OLDNAME)
case("N54_rename_attestation_tamper","BAD_ATTESTATION",kind=2,dec=(1,1,0),tamper_sig=0)
case("N55_truncated_event","INVALID_EVENT",patch=lambda x:x[:-1])
case("N56_incoming_attestation_on_rename","INVALID_EVENT",kind=2,dec=(1,1,1))
case("P06_interaction_no_receipt","VERIFIED",kind=2,dec=(1,1,0),query=2,qlink="UNVERIFIED_LINK")
case("P07_interaction_wrong_line","VERIFIED",kind=2,dec=(1,1,0),query=3,qlink="UNVERIFIED_LINK")
case("P08_interaction_wrong_designation","VERIFIED",kind=2,dec=(1,1,0),query=4,qlink="UNVERIFIED_LINK")
case("P09_interaction_wrong_receipt","VERIFIED",kind=2,dec=(1,1,0),query=5,qlink="UNVERIFIED_LINK")
if __name__=="__main__":
    out=Path(sys.argv[1]) if len(sys.argv)>1 else HERE/"vectors.tsv"
    out.write_text("\n".join("\t".join(r) for r in rows)+"\n")
    print(f"Predeclared {len(rows)} C02 vectors")
