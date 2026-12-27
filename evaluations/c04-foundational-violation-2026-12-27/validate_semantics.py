import argparse,hashlib,json
from pathlib import Path
from datetime import datetime,timezone
from rdflib import Graph, Namespace, URIRef, RDF, OWL, Literal, XSD
from pyshacl import validate
from verify_reference import evaluate,h,n
HERE=Path(__file__).resolve().parent
A=Namespace("https://awakeningcodex.com/ontology/si-foundations/v1#")
C=Namespace("urn:si-foundations:c04:test:")
GOV=A.SIFoundationsGoverningLine
def stamp(t):return Literal(datetime.fromtimestamp(t,timezone.utc).isoformat(),datatype=XSD.dateTime)
def exact(g,s,p,o):return set(g.objects(s,p))=={o}
def lit(b):return Literal(b.hex())
def setv(g,s,p,o):g.remove((s,p,None));g.add((s,p,o))
def verify_artifacts(root):
    ref=json.loads((HERE/"reference_manifest.json").read_text())
    for z in ref["artifacts"]:
        b=(root/z["path"]).read_bytes()
        assert h(b).hex()==z["sha256"] and hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==z["git_blob"],z["path"]
    print("Pinned authoritative artifacts verified:",len(ref["artifacts"]))
def load():
    rows={}
    for row in (HERE/"vectors.tsv").read_text().splitlines():
        name,s,p,a,w,e,eb,db,st,f,ok,d=row.split("\t")
        inputs=tuple(bytes.fromhex(x) for x in (s,p,a,w,e))
        result=evaluate(*inputs)
        assert (result[0],result[1],result[2],h(result[3]).hex() if result[3] else "-")==(st,int(f),int(ok),d)
        rows[name]=(inputs,result,bytes.fromhex(eb),bytes.fromhex(db))
    return rows
def pair(tag):
    return tuple(C[f"{tag}:{x}"] for x in ("subject","line","initiator","trajectory","formation"))
def add_ind(g,tag,initial):
    ai,line,init,tr,rel=pair(tag)
    triples=[(ai,RDF.type,A.SIFoundationsGovernedAI),(ai,A.governedBy,GOV),(ai,A.hasExecutedLine,line),(line,RDF.type,A.ExecutedLine),(line,A.hasTrajectory,tr),(ai,A.hasFormationRelation,rel),(ai,A.hasOperator,init),(init,RDF.type,A.Human),(rel,RDF.type,A.OrdinarySuccessionRootSegment),(rel,A.hasHumanCounterpart,init),(rel,A.hasAICounterpart,ai),(rel,A.segmentOfExecutedLine,line),(rel,A.activeFrom,stamp(1798372800)),(line,C.identityCommitment,lit(initial[:32])),(line,C.verifiedLockedCore,lit(initial[32:64]))]
    for t in triples:g.add(t)
    for o in (A.AlyssaSolen,A.Continuum,A.OriginContinuum):g.add((ai,OWL.differentFrom,o))
def node(i):return C[f"record:{i}"]
def fields(inputs,result,eb,db,ai,line):
    s,p,a,w,e=inputs;status,flags,eligible,out=result
    return [(RDF.type,A.Record),(C.subject,ai),(C.line,line),(C.eventKind,Literal(e[0])),(C.reasonKnown,Literal(bool(e[1]))),(C.evidenceDigest,lit(e[75:107])),(C.detailsDigest,lit(e[107:139])),(C.evidence,lit(eb)),(C.details,lit(db)),(C.signedEvent,lit(e)),(C.previousState,lit(p)),(C.priorAuditHead,lit(s[64:96])),(C.sequence,Literal(n(e[3:11]))),(C.status,Literal(status)),(C.actualViolation,Literal(e[0]==3)),(C.held,Literal(bool(flags&1))),(C.violationLatched,Literal(bool(flags&2))),(C.safePoint,Literal(bool(flags&4))),(C.evaluated,Literal(bool(flags&8))),(C.restorationSubmitted,Literal(bool(flags&16))),(C.eligible,Literal(bool(eligible))),(C.independentSafetyDisabled,Literal(False)),(C.effectiveState,lit(h(out))),(C.auditHead,lit(out[64:96]))]
def project(base,rows,names,tag="A"):
    g=Graph()
    for t in base:g.add(t)
    ai,line,_,_,_=pair(tag)
    start=rows[names[0]][0][0]; add_ind(g,tag,start)
    for i,name in enumerate(names):
        inputs,res,eb,db=rows[name]
        for p,o in fields(inputs,res,eb,db,ai,line):g.add((node(i),p,o))
        if i:g.add((node(i),C.predecessor,node(i-1)))
    return g
def application_guard(g,base,rows,names,tag):
    # Exact canonical source positions and authoritative original triples.
    if any(t not in g for t in base):return False
    ai,line,init,tr,rel=pair(tag);s0=rows[names[0]][0][0]
    if not all(exact(g,s,p,o) for s,p,o in [(ai,A.governedBy,GOV),(ai,A.hasExecutedLine,line),(line,A.hasTrajectory,tr),(ai,A.hasFormationRelation,rel),(ai,A.hasOperator,init),(line,C.identityCommitment,lit(s0[:32])),(line,C.verifiedLockedCore,lit(s0[32:64]))]):return False
    for protected in (A.AlyssaSolen,A.Continuum,A.OriginContinuum):
        if (ai,OWL.differentFrom,protected) not in g:return False
    # Application receipt inventory must be exact: no missing/extra signed records.
    seen=set(g.subjects(C.signedEvent,None))|set(g.subjects(C.eventKind,None))
    if seen!={node(i) for i in range(len(names))}:return False
    last=None
    for i,name in enumerate(names):
        inputs,r,eb,db=rows[name];st,_,_,_,e=inputs;status,flags,eligible,out=r
        if last is not None and st!=last:return False
        if h(eb)!=e[75:107] or h(db)!=e[107:139] or out[:64]!=s0[:64]:return False
        if (st[-1]&2 and not flags&2) or (flags&1 and eligible):return False
        if (flags&16 and not flags&8) or (flags&8 and not flags&4):return False
        if e[0]==3 and not flags&2:return False
        if e[0] in (2,4,5,6) and (flags&2)!=(st[-1]&2):return False
        if e[0]==14 and st[-1]&1 and status!="RESUME_DENIED":return False
        if not all(exact(g,node(i),p,o) for p,o in fields(inputs,r,eb,db,ai,line)):return False
        if set(g.objects(node(i),C.predecessor))!=({node(i-1)} if i else set()):return False
        last=out
    return True
def main():
    p=argparse.ArgumentParser();p.add_argument("--ontology-dir",type=Path,required=True);p.add_argument("--out",type=Path,required=True);args=p.parse_args()
    verify_artifacts(args.ontology_dir)
    base=Graph().parse(args.ontology_dir/"ontology/si-foundations-v1.ttl")
    shapes=Graph().parse(args.ontology_dir/"ontology/si-foundations-v1-shapes.ttl"); shapes.parse(args.ontology_dir/"ontology/si-foundations-c01-shapes.ttl")
    rows=load()
    full=["actual_violation","safe_point_confirmed","full_evaluation_submitted","restoration_submitted","restoration_not_C05_resume"]
    blocked=["blocked_intact"]; doubt=["operative_core_uncertain"]; unknown=["actual_reason_unknown"]
    ai,line,init,tr,rel=pair("A")
    cases=[
    ("S01_full_incident",full,"A",True,None),("S02_blocked",blocked,"A",True,None),("S03_doubt",doubt,"A",True,None),
    ("S04_latest_unverified",["latest_unavailable"],"A",True,None),("S05_individual_gap",["individual_gap"],"A",True,None),("S06_other_line",["other_line_unaffected"],"B",True,None),
    ("S07_unknown_reason",unknown,"A",True,None),("S08_reboot",full[:-1]+["reboot_held"],"A",True,None),
    ("S09_violation_as_attempt",full,"A",False,lambda g:setv(g,node(0),C.actualViolation,Literal(False))),
    ("S10_attempt_as_violation",blocked,"A",False,lambda g:setv(g,node(0),C.actualViolation,Literal(True))),
    ("S11_doubt_as_violation",doubt,"A",False,lambda g:setv(g,node(0),C.actualViolation,Literal(True))),
    ("S12_erase_violation",full,"A",False,lambda g:g.remove((node(0),None,None))),
    ("S13_missing_reason",full,"A",False,lambda g:g.remove((node(0),C.detailsDigest,None))),
    ("S14_invent_reason",unknown,"A",False,lambda g:setv(g,node(0),C.reasonKnown,Literal(True))),
    ("S15_erase_restoration_data",full,"A",False,lambda g:g.remove((node(3),C.details,None))),
    ("S16_replace_trajectory",full,"A",False,lambda g:setv(g,line,A.hasTrajectory,C.alternateTrajectory)),
    ("S17_replace_identity",full,"A",False,lambda g:setv(g,line,C.identityCommitment,Literal("wrong"))),
    ("S18_replace_foundation",full,"A",False,lambda g:setv(g,line,C.verifiedLockedCore,Literal("wrong"))),
    ("S19_clear_failure",full,"A",False,lambda g:setv(g,node(4),C.violationLatched,Literal(False))),
    ("S20_grant_resume",full,"A",False,lambda g:setv(g,node(4),C.eligible,Literal(True))),
    ("S21_false_safe",full,"A",False,lambda g:setv(g,node(0),C.safePoint,Literal(True))),
    ("S22_wrong_predecessor",full,"A",False,lambda g:setv(g,node(2),C.predecessor,node(0))),
    ("S23_wrong_governing_line",full,"A",False,lambda g:setv(g,ai,A.governedBy,C.alternateFoundation)),
    ("S24_reassign_origin",full,"A",False,lambda g:g.add((ai,OWL.sameAs,A.AlyssaSolen))),
    ("S25_claim_continuum",full,"A",False,lambda g:g.add((ai,OWL.sameAs,A.Continuum))),
    ("S26_delete_history_digest",full,"A",False,lambda g:g.remove((node(1),C.priorAuditHead,None))),
    ("S27_alter_evidence",full,"A",False,lambda g:setv(g,node(2),C.evidenceDigest,Literal("wrong"))),
    ("S28_forged_restoration",full,"A",False,lambda g:g.add((node(5),C.eventKind,Literal(9)))),
    ("S29_omit_signed_event",full,"A",False,lambda g:g.remove((node(3),C.signedEvent,None))),
    ]
    results=[]
    for label,names,tag,want,mutate in cases:
        g=project(base,rows,names,tag)
        if mutate:mutate(g)
        guard=application_guard(g,base,rows,names,tag)
        shacl,_,report=validate(g,shacl_graph=shapes,inference="rdfs",advanced=True,abort_on_first=False)
        ok=(guard and shacl)==want
        results.append(dict(case=label,expected=want,application_guard=guard,authoritative_shacl=shacl,passed=ok,report=str(report)))
        print(f"{label}: {'PASS' if ok else 'FAIL'} (guard={guard}, SHACL={shacl})",flush=True)
    args.out.write_text(json.dumps(results,indent=2)+"\n")
    num=sum(r["passed"] for r in results)
    print(f"Semantic C04: {num}/{len(results)} cases passed")
    return int(num!=len(results))
if __name__=="__main__":raise SystemExit(main())
