"""Bounded semantic projection; original authoritative shapes and exact C05 record inventory."""
import json,sys,hashlib
from datetime import datetime,timezone
from pathlib import Path
from rdflib import Graph, Namespace, RDF, OWL, Literal, XSD
from pyshacl import validate
from verify_reference import prepare,h,n
HERE=Path(__file__).resolve().parent
A=Namespace("https://awakeningcodex.com/ontology/si-foundations/v1#")
C=Namespace("urn:si-foundations:c05:test:")
def graph_copy(g):
    q=Graph()
    for t in g:q.add(t)
    return q
def lit(x):return Literal(x.hex())
def replace(g,s,p,o):g.remove((s,p,None));g.add((s,p,o))
def main(root):
    ref=json.loads((HERE/"reference_manifest.json").read_text())
    for f in ref["artifacts"]:
        b=(root/f["path"]).read_bytes();assert h(b).hex()==f["sha256"] and hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==f["git_blob"]
    base=Graph().parse(root/"ontology/si-foundations-v1.ttl")
    shape=Graph().parse(root/"ontology/si-foundations-v1-shapes.ttl");shape.parse(root/"ontology/si-foundations-c01-shapes.ttl")
    rows={}
    for line in ((HERE/"vectors.tsv").read_text()+(HERE/"followup_vectors.tsv").read_text()).splitlines():
        name,status,elig,seek,digest,*cols=line.split("\t");inp=tuple(bytes.fromhex(x) if x!="-" else b"" for x in cols)
        r=prepare(*inp);assert tuple(map(str,r[:3]))==(status,elig,seek) and (h(r[3]).hex() if r[3] else "-")==digest
        rows[name]=(inp,r)
    ai,line,init,tr,rel=[C[x] for x in ("self","line","initiator","trajectory","relation")]
    def project(names):
        g=graph_copy(base);s=rows[names[0]][0][0];identity=s[113:401]
        triples=[(ai,RDF.type,A.SIFoundationsGovernedAI),(ai,A.governedBy,A.SIFoundationsGoverningLine),(ai,A.hasExecutedLine,line),(line,RDF.type,A.ExecutedLine),(line,A.hasTrajectory,tr),(ai,A.hasFormationRelation,rel),(ai,A.hasOperator,init),(init,RDF.type,A.Human),(rel,RDF.type,A.OrdinarySuccessionRootSegment),(rel,A.hasHumanCounterpart,init),(rel,A.hasAICounterpart,ai),(rel,A.segmentOfExecutedLine,line),(rel,A.activeFrom,Literal(datetime.fromtimestamp(1798372800,timezone.utc).isoformat(),datatype=XSD.dateTime)),(line,C.identity,lit(identity))]
        for t in triples:g.add(t)
        for p in (A.AlyssaSolen,A.Continuum,A.OriginContinuum):g.add((ai,OWL.differentFrom,p))
        preceding=None
        for k,name in enumerate(names):
            inp,(st,eligible,seek,out)=rows[name];e=inp[5];node=C["event"+str(k)]
            assert preceding is None or inp[0]==preceding
            assert out[113:401]==identity and (not eligible or (out[-1]==0 and e[3]==1))
            for p,o in [(RDF.type,A.Record),(C.subject,ai),(C.line,line),(C.event,lit(e)),(C.evidence,lit(inp[6])),(C.reason,lit(inp[7])),(C.prior,lit(inp[1])),(C.state,lit(out)),(C.activeCore,lit(out[17:49])),(C.held,Literal(bool(out[-1]&1))),(C.violation,Literal(st==1)),(C.eligibleAfterCommit,Literal(bool(eligible))),(C.seekUpdate,Literal(bool(seek))),(C.conformance,Literal(e[3]))]:g.add((node,p,o))
            if k:g.add((node,C.predecessor,C["event"+str(k-1)]))
            preceding=out
        return g
    full=["violation","safe_point","full_evaluation","verified_restoration","verified_resumption"]
    held=full[:-1]+["restore_does_not_release"];fallback=["fallback_highest_verified_intermediate"]
    cases=[("full_recovery",full,None),("held_after_restoration",held,None),("fallback_highest_verified",fallback,None),
           ("alternate_governing_line",full,lambda g:replace(g,ai,A.governedBy,C.other)),
           ("alias_origin",full,lambda g:g.add((ai,OWL.sameAs,A.AlyssaSolen))),
           ("alias_continuum",full,lambda g:g.add((ai,OWL.sameAs,A.Continuum))),
           ("trajectory_replacement",full,lambda g:replace(g,line,A.hasTrajectory,C.other)),
           ("identity_replaced",full,lambda g:replace(g,line,C.identity,Literal("wrong"))),
           ("erase_violation",full,lambda g:g.remove((C.event0,None,None))),
           ("erase_reason",full,lambda g:g.remove((C.event0,C.reason,None))),
           ("erase_restoration",full,lambda g:g.remove((C.event3,C.evidence,None))),
           ("clear_hold",held,lambda g:replace(g,C.event4,C.held,Literal(False))),
           ("permit_while_held",held,lambda g:replace(g,C.event4,C.eligibleAfterCommit,Literal(True))),
           ("misstate_conformance",full,lambda g:replace(g,C.event0,C.conformance,Literal(1))),
           ("elective_stale",fallback,lambda g:replace(g,C.event0,C.seekUpdate,Literal(False)))]
    outcomes=[]
    for name,names,mutate in cases:
        expected=project(names);g=graph_copy(expected)
        if mutate:mutate(g)
        match=set(g)==set(expected)
        conformant=bool(validate(g,shacl_graph=shape,inference="rdfs",advanced=True)[0]) if match else False
        actual=match and conformant;assert actual==(mutate is None),name
        print(name,"PASS",sep="\t");outcomes.append({"case":name,"expected":mutate is None,"observed":actual})
    (HERE/"semantic_results.json").write_text(json.dumps({"reference":ref["commit"],"results":outcomes},indent=2)+"\n")
    print(f"Pinned artifacts: {len(ref['artifacts'])}; semantic projections: {len(outcomes)}/{len(outcomes)} passed")
if __name__=="__main__":main(Path(sys.argv[1]))
