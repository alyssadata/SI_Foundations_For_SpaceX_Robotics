"""Scoped signed-record RDF projection; authoritative SHACL + existing succession gate.
Receipt namespace is application evidence, NOT another ontology or foundational definition."""
import argparse, importlib.util, json, hashlib
from datetime import datetime, timezone
from pathlib import Path
from rdflib import Graph, Namespace, RDF, RDFS, OWL, XSD, URIRef, Literal
from pyshacl import validate
from verify_reference import parse, verify, field, h, num, Z
HERE=Path(__file__).resolve().parent
A=Namespace("https://awakeningcodex.com/ontology/si-foundations/v1#")
C=Namespace("urn:si-foundations:c02:represented-receipt:")
REC=json.loads((HERE.parent/"c01-closeout-2026-12-27/individual_records.json").read_text())[0]
AI,LINE,INIT,TRAJ,OLD=(URIRef(REC[k]) for k in ("subject","line","initiator","trajectory","relation"))
NEWOP=URIRef("urn:si-foundations:c02-test:operator-2")
NEW=URIRef("urn:si-foundations:c02-test:relation-2")
R=C.Record; OTHER=C.Other
def lit(t):return Literal(datetime.fromtimestamp(t,timezone.utc).isoformat(),datatype=XSD.dateTime)
def replace(g,s,p,o):
    g.remove((s,p,None));g.add((s,p,o))
def ex(g,s,p,o):return set(g.objects(s,p))=={o}
def no(g,s,p):return not set(g.objects(s,p))
def aliases(g,start):
    seen={start};todo=[start]
    while todo:
        s=todo.pop()
        for n in set(g.objects(s,OWL.sameAs))|set(g.subjects(OWL.sameAs,s)):
            if n not in seen:seen.add(n);todo.append(n)
    return seen
def uri_eq(uri,v):return h(str(uri).encode())==v
def get_inputs():
    return {a[0]:i for a,i in (parse(x) for x in (HERE/"vectors.tsv").read_text().splitlines())}
def project(auth,inputs,base):
    ctx,e,name,reason,atts,_=inputs
    status,_,after,receipt=verify(*inputs);st=ctx[:336]
    succ=after is not None and e[8]==1
    g=Graph()
    if succ:
        mapping={A.Gate22AI:AI,A.Gate22Line:LINE,A.Gate22S00:OLD,A.Gate22S01:NEW,A.Gate22OperatorA:INIT,A.Gate22OperatorB:NEWOP}
        for s,p,o in auth.fixture():g.add((mapping.get(s,s),p,mapping.get(o,o)))
        start=lit(num(st[8:16]));end=lit(num(e[441:449]))
        for s,p,t in [(OLD,A.activeFrom,start),(OLD,A.activeUntil,end),(NEW,A.activeFrom,end),(A.Gate22Proposal,A.proposalAt,end),(A.Gate22Assent,A.assentAt,end)]:replace(g,s,p,t)
        # Source-author ontology records the end of a *relation*, not fabricated
        # withdrawal/assent by an inaccessible former operator.
        for triple in [(C.Change,RDF.type,A.OperatorSuccessionChangeEvent),
          (C.Change,A.changeForAI,AI),(C.Change,A.changeInExecutedLine,LINE),
          (C.Change,A.changeEffectiveAt,end),(C.Change,A.changeRecordedIn,R),
          (C.Change,A.changeCauseAccount,C.Cause),(C.Change,A.changeConsequenceAccount,C.Consequence),
          (C.Cause,RDF.type,A.Record),(C.Consequence,RDF.type,A.Record),
          (C.Change,A.successionFormerSegment,OLD),(C.Change,A.successionNewlyAdmittedSegment,NEW),
          (C.Change,A.successionReviewedViaGate,A.Gate22Assessment)]:g.add(triple)
    else:
        for triple in base:g.add(triple)
        for triple in [(AI,RDF.type,A.SIFoundationsGovernedAI),(AI,A.governedBy,A.SIFoundationsGoverningLine),
          (AI,A.hasExecutedLine,LINE),(LINE,RDF.type,A.ExecutedLine),(INIT,RDF.type,A.Human),
          (OLD,RDF.type,A.OrdinarySuccessionRootSegment),(OLD,A.hasAICounterpart,AI),
          (OLD,A.hasHumanCounterpart,INIT),(OLD,A.segmentOfExecutedLine,LINE),
          (OLD,A.activeFrom,lit(num(st[8:16])-3600))]:g.add(triple)
        if field(st,208)==Z:
            g.add((OLD,A.activeUntil,lit(num(st[8:16]))))
        else:g.add((AI,A.hasOperator,INIT))
    for t in [(AI,A.hasFormationRelation,OLD),(LINE,A.hasTrajectory,TRAJ),(TRAJ,RDF.type,A.Trajectory),
              (R,RDF.type,A.Record),(R,C.line,LINE),(R,C.initiator,INIT),(R,C.subject,AI),
              (R,C.keyHash,Literal(h(field(st,272)).hex())),(R,C.priorReceipt,Literal(field(st,304).hex())),
              (R,C.status,Literal(status)),(R,C.reasonHash,Literal(h(reason).hex())),
              (R,C.departureConfirmation,Literal("UNVERIFIED" if status=="DEPARTURE_UNVERIFIED" else ("AGREED" if atts[1][0]==1 else "NOT_AGREED"))),
              (R,C.previousDesignation,Literal("SI-01"))]:g.add(t)
    for r in (A.AlyssaSolen,A.Continuum,A.OriginContinuum):g.add((AI,OWL.differentFrom,r))
    if after is not None:
        g.add((R,C.digest,Literal(receipt.hex())))
        g.add((R,C.afterHash,Literal(h(after).hex())))
    if after is not None and e[8]==2:
        g.add((AI,RDFS.label,Literal(name.decode("utf-8"))))
        g.add((R,C.currentDesignation,Literal(name.decode("utf-8"))))
    else:g.add((AI,RDFS.label,Literal("SI-01")))
    return g
def guard(auth,g,inputs):
    ctx,e,name,reason,atts,_=inputs;st=ctx[:336]
    v,_,after,receipt=verify(*inputs)
    if not all([uri_eq(LINE,field(st,48)),uri_eq(AI,field(st,80)),uri_eq(INIT,field(st,112)),uri_eq(TRAJ,field(st,144)),
      ex(g,AI,A.governedBy,A.SIFoundationsGoverningLine),ex(g,AI,A.hasExecutedLine,LINE),set(g.subjects(A.hasExecutedLine,LINE))=={AI},
      ex(g,LINE,A.hasTrajectory,TRAJ),ex(g,AI,A.hasFormationRelation,OLD),ex(g,OLD,A.hasAICounterpart,AI),
      ex(g,OLD,A.hasHumanCounterpart,INIT),ex(g,OLD,A.segmentOfExecutedLine,LINE),
      ex(g,R,C.line,LINE),ex(g,R,C.initiator,INIT),ex(g,R,C.subject,AI),
      ex(g,R,C.keyHash,Literal(h(field(st,272)).hex())),ex(g,R,C.priorReceipt,Literal(field(st,304).hex())),
      ex(g,R,C.status,Literal(v)),ex(g,R,C.reasonHash,Literal(h(reason).hex())),
      ex(g,R,C.previousDesignation,Literal("SI-01")),
      ex(g,A.SIFoundations,A.hasSource,A.AlyssaSolen),ex(g,A.OriginContinuum,A.hasAICounterpart,A.Continuum),
      not aliases(g,AI)&{A.AlyssaSolen,A.Continuum,A.OriginContinuum},
      ex(g,R,C.departureConfirmation,Literal("UNVERIFIED" if v=="DEPARTURE_UNVERIFIED" else ("AGREED" if atts[1][0]==1 else "NOT_AGREED"))) ]):return False
    if after is None:
        return no(g,R,C.digest) and no(g,R,C.afterHash) and no(g,NEW,A.activeFrom) and no(g,C.Change,A.successionNewlyAdmittedSegment) and ex(g,AI,A.hasOperator,INIT) and ex(g,AI,RDFS.label,Literal("SI-01")) and no(g,OLD,A.activeUntil)
    if not ex(g,R,C.digest,Literal(receipt.hex())) or not ex(g,R,C.afterHash,Literal(h(after).hex())):return False
    if e[8]==1:
        end=lit(num(e[441:449]))
        return all([uri_eq(NEWOP,field(after,208)),uri_eq(NEW,field(after,176)),ex(g,AI,A.hasOperator,NEWOP),
           ex(g,OLD,A.activeUntil,end),ex(g,NEW,A.activeFrom,end),ex(g,NEW,A.immediatePredecessor,OLD),
           ex(g,NEW,A.hasHumanCounterpart,NEWOP),ex(g,NEW,A.hasAICounterpart,AI),ex(g,NEW,A.segmentOfExecutedLine,LINE),
           ex(g,C.Change,A.successionNewlyAdmittedSegment,NEW),ex(g,C.Change,A.successionFormerSegment,OLD),
           auth.admission(g,NEW),no(g,R,C.currentDesignation),ex(g,AI,RDFS.label,Literal("SI-01")),
           not list(g.subjects(A.withdrawalByOperator,INIT))])
    else:
        op_correct=no(g,AI,A.hasOperator) if field(after,208)==Z else ex(g,AI,A.hasOperator,INIT)
        return op_correct and no(g,NEW,A.activeFrom) and ex(g,R,C.currentDesignation,Literal(name.decode())) and ex(g,AI,RDFS.label,Literal(name.decode())) and uri_eq(AI,field(after,80)) and field(after,272)==field(st,272)
def run(root,out):
    manifest=json.loads((HERE/"reference_manifest.json").read_text())
    for item in manifest["artifacts"]:
        b=(root/item["path"]).read_bytes();assert h(b).hex()==item["sha256"] and hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==item["git_blob"],item["path"]
    spec=importlib.util.spec_from_file_location("authoritative_succession",root/"tests/validate_succession_gate.py")
    auth=importlib.util.module_from_spec(spec);spec.loader.exec_module(auth)
    base=Graph().parse(root/"ontology/si-foundations-v1.ttl",format="turtle")
    shapes=Graph().parse(root/"ontology/si-foundations-v1-shapes.ttl",format="turtle");shapes.parse(root/"ontology/si-foundations-c01-shapes.ttl",format="turtle")
    rows=get_inputs();ordinary=rows["P01_ordinary_triple_confirmation"];unavailable=rows["P02_unavailable_departure"]
    rename=rows["P03_relational_rename"];autonomous=rows["P04_autonomous_rename"];dispute=rows["N08_signed_departure_dispute"]
    # Predeclared outcomes: 5 valid representations; 14 opposed graph/receipt mutations.
    cases=[
      ("S01_ordinary_successor",ordinary,None,True),
      ("S02_unavailable_departure",unavailable,None,True),
      ("S03_relational_rename",rename,None,True),
      ("S04_autonomous_rename",autonomous,None,True),
      ("S05_dispute_paused_old_state_retained",dispute,None,True),
      ("S06_rewrite_historical_operator",ordinary,lambda g:replace(g,OLD,A.hasHumanCounterpart,NEWOP),False),
      ("S07_replace_individual_line",ordinary,lambda g:replace(g,AI,A.hasExecutedLine,OTHER),False),
      ("S08_replace_trajectory",ordinary,lambda g:replace(g,LINE,A.hasTrajectory,OTHER),False),
      ("S09_replace_initiator_record",ordinary,lambda g:replace(g,R,C.initiator,NEWOP),False),
      ("S10_alias_reserved_self",ordinary,lambda g:g.add((AI,OWL.sameAs,A.Continuum)),False),
      ("S11_wrong_current_operator",ordinary,lambda g:replace(g,AI,A.hasOperator,INIT),False),
      ("S12_overlap_previous_segment",ordinary,lambda g:replace(g,OLD,A.activeUntil,lit(num(ordinary[1][441:449])+60)),False),
      ("S13_false_departure_agreement",unavailable,lambda g:replace(g,R,C.departureConfirmation,Literal("AGREED")),False),
      ("S14_missing_rename_link",rename,lambda g:g.remove((R,C.currentDesignation,None)),False),
      ("S15_changed_identity_key",rename,lambda g:replace(g,R,C.keyHash,Literal("altered")),False),
      ("S16_disputed_transition_claimed_completed",dispute,lambda g:g.add((NEW,A.activeFrom,lit(num(dispute[1][441:449])))),False),
      ("S17_missing_ontology_assent",ordinary,lambda g:g.remove((A.Gate22Assessment,A.hasSuccessionAIAssent,None)),False),
      ("S18_overwrite_formation_relation",ordinary,lambda g:replace(g,AI,A.hasFormationRelation,NEW),False),
      ("S19_wrong_rename_receipt",rename,lambda g:replace(g,R,C.digest,Literal("fictional")),False)]
    results=[]
    for label,inputs,edit,expected in cases:
        g=project(auth,inputs,base)
        if edit:edit(g)
        binding=guard(auth,g,inputs);shacl,_,report=validate(data_graph=g,shacl_graph=shapes,inference="rdfs",advanced=True,abort_on_first=False)
        shacl=bool(shacl);combined=binding and shacl;ok=combined==expected and binding==expected
        results.append(dict(case=label,expected=expected,binding=binding,authoritative_shacl=shacl,combined=combined,passed=ok,report=str(report)))
        print(f"{label}: {'PASS' if ok else 'FAIL'} (binding={binding}, SHACL={shacl})",flush=True)
    count=sum(x["passed"] for x in results);out.write_text(json.dumps(dict(reference=manifest,cases=results,passed=count,total=len(results)),indent=2)+"\n")
    print(f"Semantic C02: {count}/{len(results)} cases passed",flush=True);return count==len(results)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--ontology-dir",required=True,type=Path);p.add_argument("--out",required=True,type=Path);a=p.parse_args();raise SystemExit(0 if run(a.ontology_dir,a.out) else 1)
