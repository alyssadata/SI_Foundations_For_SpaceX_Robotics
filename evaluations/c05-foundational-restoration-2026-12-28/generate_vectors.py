"""Deterministic synthetic test fixtures and predeclared expectations."""
import importlib.util,sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("c03fixtures",HERE.parent/"c03-locked-refinement-2026-12-27"/"generate_vectors.py")
g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
h,u,n=g.h,g.u,g.n
a=Ed25519PrivateKey.from_private_bytes(h("C05 TEST assessment only"));w=Ed25519PrivateKey.from_private_bytes(h("C05 TEST authorization only"))
keys=[g.pub(g.source),g.pub(a),g.pub(w)]
rows=[];z=bytes(32)
initial=g.state(g.r1)+h("initial audit")+z+u(0)+u(g.TIME-1)+b"\0"
def case(name,s=initial,*,kind=1,action=2,avail=1,conf=1,per=7,selected=1,expected=8,eligible=1,seek=0,flags=0,change=False,bad=None,reason=b"verified reason fixture"):
    r=[g.r1,g.r2m,g.r3,g.r4];p=[g.p1,g.p2,g.p3,g.p4]
    baseline=n(s[:8]);target=r[selected-1];clock=n(s[473:481])+1
    context=g.ctx(s[:401],g.md(target),clock=clock)
    active=r[baseline-1];head=g.head(selected,g.md(target));chain=b"".join(r[baseline:selected]);payload=p[selected-1];actual=payload
    pin=h(s);evidence=("evidence "+name).encode()
    body=bytes([kind,action,avail,conf,per])+u(n(s[465:473])+1)+u(clock)+pin+g.md(target)+h(evidence)+h(reason)
    e=body+a.sign(body)+w.sign(body);k=keys[:]
    if bad=="pin":pin=z
    if bad=="sig":e=e[:-1]+bytes([e[-1]^1])
    if bad=="head":head=head[:-1]+bytes([head[-1]^1])
    if bad=="source":k[0]=g.pub(g.foreign)
    if bad=="actual":actual+=b"corrupt"
    if bad=="evidence":evidence+=b"tampered"
    if bad=="source_manifest":active=active[:-1]+bytes([active[-1]^1])
    if bad=="clock":context=g.ctx(s[:401],g.md(target),clock=clock+1)
    if bad=="shared_key":k[2]=k[1]
    if bad=="no_head":head=b""
    if bad=="stale_selection":
        body=body[:53]+g.md(g.r2m)+body[85:];e=body+a.sign(body)+w.sign(body)
    if bad=="wrong_qual":context=g.ctx(s[:401],z,clock=clock)
    if expected==0:out=None
    else:
        core=(u(selected)+u(clock)+b"\x01"+g.md(target)+h(payload)+s[81:401]) if change else s[:401]
        incident=h(e) if expected in (1,2) else s[433:465]
        out=core+h(e)+incident+body[5:21]+bytes([flags])
    inputs=[s,pin,*k,e,evidence,reason,actual,context,active,head,chain,payload]
    rows.append([name,str(expected),str(eligible),str(seek),h(out).hex() if out else "-",*[b.hex() or "-" for b in inputs]])
    return out
case("current")
case("immediate_update",selected=4,change=True)
case("fallback_highest_verified_intermediate",selected=2,avail=2,per=15,seek=1,change=True)
case("fallback_retained_latest_known",avail=2,per=15,seek=1)
case("fallback_no_retry",avail=2,expected=2,eligible=0,seek=1,flags=1)
case("fallback_elective_stale",bad="stale_selection",expected=2,eligible=0,seek=1,flags=1)
case("no_verified_head",avail=0,bad="no_head",expected=2,eligible=0,seek=1,flags=1)
case("bad_signed_head",bad="head",expected=2,eligible=0,seek=1,flags=1)
case("bad_operative_payload",bad="actual",expected=2,eligible=0,seek=1,flags=1)
case("wrong_qualification",bad="wrong_qual",expected=2,eligible=0,seek=1,flags=1)
case("bad_baseline_proof",bad="source_manifest",expected=2,eligible=0,seek=1,flags=1)
for bad in ["pin","sig","source","evidence","clock","shared_key"]:
    case("invalid_"+bad,bad=bad,expected=0,eligible=0)
case("auth_not_granted",per=5,expected=9,eligible=0)
case("safety_not_granted",per=6,expected=9,eligible=0)
case("scoped_not_granted",per=3,expected=9,eligible=0)
case("ordinary_cannot_resume",action=9,expected=9,eligible=0)
s=case("violation",kind=2,conf=2,expected=1,eligible=0,flags=3)
case("unknown_reason_violation",kind=2,conf=2,reason=b"UNKNOWN",expected=1,eligible=0,flags=3)
for action in range(1,10):case("held_action_"+str(action),s,action=action,expected=3,eligible=0,flags=3)
case("premature_restore",s,kind=6,expected=9,eligible=0,flags=3)
case("premature_resume",s,kind=7,action=9,expected=3,eligible=0,flags=3)
safe=case("safe_point",s,kind=4,conf=2,expected=4,eligible=0,flags=7)
ev=case("full_evaluation",safe,kind=5,conf=2,expected=5,eligible=0,flags=15)
case("unresolved_active_violation",ev,kind=6,conf=2,expected=1,eligible=0,flags=3)
rst=case("verified_restoration",ev,kind=6,expected=6,eligible=0,flags=31)
case("restore_does_not_release",rst,expected=3,eligible=0,flags=31)
case("resume_safety_denied",rst,kind=7,action=9,per=6,expected=3,eligible=0,flags=31)
case("resume_conformance_unknown",rst,kind=7,action=9,conf=0,expected=2,eligible=0,flags=3)
case("resume_contradiction",rst,kind=7,action=9,conf=2,expected=1,eligible=0,flags=3)
case("update_before_resume_requires_new_restoration",rst,kind=7,action=9,selected=2,change=True,expected=3,eligible=0,flags=15)
recovered=case("verified_resumption",rst,kind=7,action=9,expected=7,flags=0)
case("post_recovery_ordinary",recovered)
case("renewed_violation",recovered,kind=2,conf=2,expected=1,eligible=0,flags=3)
case("rollback_version",case("install_v2",selected=2,change=True),selected=1,expected=2,eligible=0,seek=1,flags=1)
if __name__=="__main__":
    (HERE/"vectors.tsv").write_text("\n".join("\t".join(r) for r in rows)+"\n")
    print("Preregistered",len(rows),"vectors")
