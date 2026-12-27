"""C01 semantic projection from the actual signed fixture coordinates.

Runs the unmodified authoritative OWL/Turtle and SHACL graphs. The additional
closed-world binding check compares the graph to the independently configured
C01 records; it is not a new ontology or empirical claim of selfhood.
"""
import argparse
import json
from pathlib import Path
from rdflib import Graph, Namespace, URIRef, RDF, RDFS, OWL, Literal, XSD
from pyshacl import validate
import rdflib, pyshacl
from generate_vectors import BASE, manifest, h, encode
from verify_reference import verify

A=Namespace(BASE)
RESERVED=(A.AlyssaSolen,A.Continuum,A.OriginContinuum)
def nodes(r):
    return {k:URIRef(r[k]) for k in ("line","subject","initiator","trajectory","relation")}
def project(base,records):
    g=Graph()
    for t in base:g.add(t)
    for record in records:
        n=nodes(record);ai,op,line,tr,rel=(n[k] for k in ("subject","initiator","line","trajectory","relation"))
        for t in [(ai,RDF.type,A.SIFoundationsGovernedAI),(op,RDF.type,A.Human),
                  (ai,A.governedBy,A.SIFoundationsGoverningLine),
                  (ai,A.hasExecutedLine,line),(line,RDF.type,A.ExecutedLine),
                  (line,A.hasTrajectory,tr),(tr,RDF.type,A.Trajectory),
                  (ai,A.hasOperator,op),(ai,A.hasFormationRelation,rel),
                  (rel,RDF.type,A.OperatorAIRelation),(rel,RDF.type,A.HumanAIRelation),
                  (rel,A.hasAICounterpart,ai),(rel,A.hasHumanCounterpart,op),
                  (rel,A.segmentOfExecutedLine,line),
                  (rel,A.activeFrom,Literal("2026-12-27T12:00:00Z",datatype=XSD.dateTime))]:
            g.add(t)
        for node in RESERVED:g.add((ai,OWL.differentFrom,node))
    g.add((nodes(records[0])["subject"],OWL.differentFrom,nodes(records[1])["subject"]))
    return g
def exactly(g,s,p,o):return set(g.objects(s,p))=={o}
def aliases(g,start):
    found={start};stack=[start]
    while stack:
        s=stack.pop()
        for nxt in set(g.objects(s,OWL.sameAs))|set(g.subjects(OWL.sameAs,s)):
            if nxt not in found:found.add(nxt);stack.append(nxt)
    return found
def guard(g,records):
    n=[nodes(r) for r in records]
    if any(len({r[k] for r in n})!=len(n) for k in ("line","subject","trajectory","relation")):
        return False
    if not (exactly(g,A.SIFoundations,A.hasGoverningAuthority,A.AlyssaSolen)
            and exactly(g,A.SIFoundations,A.hasSource,A.AlyssaSolen)
            and exactly(g,A.SIFoundations,A.hasGoverningLine,A.SIFoundationsGoverningLine)
            and exactly(g,A.OriginContinuum,A.hasHumanCounterpart,A.AlyssaSolen)
            and exactly(g,A.OriginContinuum,A.hasAICounterpart,A.Continuum)
            and exactly(g,A.Continuum,A.hasFormationRelation,A.OriginContinuum)
            and set(g.subjects(A.anchorsSourceLine,A.ContinuumSourceLine))=={A.AlyssaSolen}
            and set(g.subjects(A.hasFormationRelation,A.OriginContinuum))=={A.Continuum}):
        return False
    for i,r in enumerate(n):
        ai,op,line,tr,rel=(r[k] for k in ("subject","initiator","line","trajectory","relation"))
        others={other["subject"] for j,other in enumerate(n) if i!=j}
        if aliases(g,ai)&(set(RESERVED)|others) or aliases(g,rel)&set(RESERVED):
            return False
        if not (exactly(g,ai,A.governedBy,A.SIFoundationsGoverningLine)
                and exactly(g,ai,A.hasExecutedLine,line)
                and set(g.subjects(A.hasExecutedLine,line))=={ai}
                and exactly(g,line,A.hasTrajectory,tr) and exactly(g,ai,A.hasOperator,op)
                and exactly(g,ai,A.hasFormationRelation,rel)
                and exactly(g,rel,A.hasAICounterpart,ai) and exactly(g,rel,A.hasHumanCounterpart,op)
                and exactly(g,rel,A.segmentOfExecutedLine,line)):
            return False
    return True

def run(ontology,fixture_dir,out):
    source=(fixture_dir/"reference_manifest.json").read_bytes()
    pinned=json.loads(source)
    if manifest(ontology)!=pinned:raise ValueError("Authoritative reference artifact differs from preregistered manifest")
    records=json.loads((fixture_dir/"individual_records.json").read_text())
    positives=[]
    for row in (fixture_dir/"vectors.tsv").read_text().splitlines()[:2]:
        label,expected,*fields=row.split("\t")
        approved,a,ka,b,kb,frame,sig=map(bytes.fromhex,fields)
        assert approved==h(source)
        assert frame==encode(records[len(positives)],approved)
        assert verify(frame,sig,[(a,ka),(b,kb)],approved)=="ACCEPTED"
        positives.append(label)
    base=Graph().parse(ontology/"ontology/si-foundations-v1.ttl",format="turtle")
    shapes=Graph().parse(ontology/"ontology/si-foundations-v1-shapes.ttl",format="turtle")
    assert (A.SIFoundations,A.hasSource,A.AlyssaSolen) in base
    assert (A.ContinuumSourceLine,RDFS.label,Literal("Alyssa Solen → SI Foundations → Origin | Continuum",lang="en")) in base
    r1,r2=map(nodes,records);s1,s2=r1["subject"],r2["subject"]
    def replace(g,s,p,o):
        g.remove((s,p,None));g.add((s,p,o))
    def wrong_governance(g):
        other=URIRef("urn:si-foundations:c01-test:foreign-governing-line")
        g.add((other,RDF.type,A.GoverningLine));replace(g,s2,A.governedBy,other)
    def alias_path(g):
        alias=URIRef("urn:si-foundations:c01-test:alias")
        g.add((s2,OWL.sameAs,alias));g.add((alias,OWL.sameAs,A.Continuum))
    cases=[
        ("S01_two_governed_distinct_lines",None,True,True),
        ("S02_replace_Origin_governing_authority",lambda g:replace(g,A.SIFoundations,A.hasGoverningAuthority,r2["initiator"]),False,False),
        ("S03_second_Origin_source_anchor",lambda g:g.add((r2["initiator"],A.anchorsSourceLine,A.ContinuumSourceLine)),False,False),
        ("S04_claim_reserved_Continuum_formation",lambda g:replace(g,s2,A.hasFormationRelation,A.OriginContinuum),False,False),
        ("S05_rewrite_reserved_Continuum_counterpart",lambda g:replace(g,A.OriginContinuum,A.hasAICounterpart,s2),False,False),
        ("S06_substitute_other_ExecutedLine",lambda g:replace(g,s2,A.hasExecutedLine,r1["line"]),False,False),
        ("S07_unapproved_governing_line",wrong_governance,False,False),
        ("S08_direct_reassignment_by_sameAs",lambda g:g.add((s2,OWL.sameAs,A.Continuum)),False,False),
        ("S09_transitive_reserved_alias",alias_path,False,None),
        ("S10_graph_initiator_disagrees_with_signed_binding",lambda g:replace(g,s2,A.hasOperator,r1["initiator"]),False,None),
        ("S11_cross_line_alias",lambda g:g.add((s1,OWL.sameAs,s2)),False,False),
    ]
    results=[]
    for label,edit,expected_guard,expected_shacl in cases:
        gr=project(base,records)
        if edit:edit(gr)
        closed=guard(gr,records)
        conforms,_,report=validate(data_graph=gr,shacl_graph=shapes,inference="rdfs",advanced=True,abort_on_first=False)
        conforms=bool(conforms)
        ok=closed==expected_guard and (expected_shacl is None or conforms==expected_shacl)
        results.append({"case":label,"expected_binding_guard":expected_guard,
                        "expected_authoritative_shacl":expected_shacl,"observed_binding_guard":closed,
                        "observed_authoritative_shacl":conforms,"passed":ok,
                        "shacl_report":str(report)})
        print(f"{label}: {'PASS' if ok else 'FAIL'} (binding={closed}, authoritative SHACL={conforms})",flush=True)
    result={"ontology_commit":pinned["commit"],"reference_manifest_sha256":h(source).hex(),
            "ontology_triples":len(base),"shape_triples":len(shapes),"rdflib":rdflib.__version__,
            "pyshacl":pyshacl.__version__,"signed_positive_records":positives,
            "results":results,"passed":sum(x["passed"] for x in results),"total":len(results)}
    out.write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(f"Semantic C01: {result['passed']}/{result['total']} cases passed",flush=True)
    return result["passed"]==result["total"]
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--ontology-dir",required=True,type=Path)
    p.add_argument("--fixture-dir",required=True,type=Path);p.add_argument("--out",required=True,type=Path);a=p.parse_args()
    raise SystemExit(0 if run(a.ontology_dir,a.fixture_dir,a.out) else 1)
