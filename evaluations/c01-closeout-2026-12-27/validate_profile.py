"""Evaluate the authoritative supplementary C01 SHACL shape, separately dated."""
import argparse
import json
from pathlib import Path
from rdflib import Graph, URIRef, OWL
from pyshacl import validate
from generate_vectors import manifest, h
from validate_semantics import A, project, nodes
def run(ontology,profile,here,out):
    pinned=json.loads((here/"reference_manifest.json").read_text())
    assert manifest(ontology)==pinned
    ref=json.loads((here/"profile_reference.json").read_text())
    assert h(profile.read_bytes()).hex()==ref["sha256"],"Supplement does not match independently recorded reference"
    records=json.loads((here/"individual_records.json").read_text())
    r1,r2=map(nodes,records)
    s1,s2=r1["subject"],r2["subject"]
    base=Graph().parse(ontology/"ontology/si-foundations-v1.ttl",format="turtle")
    shapes=Graph().parse(ontology/"ontology/si-foundations-v1-shapes.ttl",format="turtle")
    shapes.parse(profile,format="turtle")
    alias=URIRef("urn:si-foundations:c01-test:alias")
    x,y=(URIRef("urn:si-foundations:c01-test:"+i) for i in ("unrelated-x","unrelated-y"))
    cases=[
      ("P01_two_distinct_governed_lines",[],True),
      ("N01_indirect_reserved_identity_alias",[(s2,OWL.sameAs,alias),(alias,OWL.sameAs,A.Continuum)],False),
      ("N02_inverse_indirect_reserved_alias",[(alias,OWL.sameAs,s2),(A.AlyssaSolen,OWL.sameAs,alias)],False),
      ("N03_indirect_cross_line_alias",[(s1,OWL.sameAs,alias),(alias,OWL.sameAs,s2)],False),
      ("P02_alias_without_independent_distinctness",[(x,OWL.sameAs,y)],True),
    ]
    results=[]
    for label,triples,expected in cases:
        g=project(base,records)
        for triple in triples:g.add(triple)
        observed,report_graph,report=validate(data_graph=g,shacl_graph=shapes,inference="rdfs",advanced=True,abort_on_first=False)
        observed=bool(observed)
        ok=observed==expected
        results.append({"case":label,"expected":expected,"observed":observed,"passed":ok,"report":str(report)})
        print(f"{label}: {'PASS' if ok else 'FAIL'} (SHACL={observed})",flush=True)
    result={"reference_profile":ref,"base_ontology_commit":pinned["commit"],"cases":results,
            "passed":sum(r["passed"] for r in results),"total":len(results)}
    out.write_text(json.dumps(result,indent=2)+"\n")
    print(f"C01 profile: {result['passed']}/{result['total']} cases passed",flush=True)
    return result["passed"]==result["total"]
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--ontology-dir",required=True,type=Path)
    p.add_argument("--profile",required=True,type=Path);p.add_argument("--out",required=True,type=Path)
    args=p.parse_args()
    raise SystemExit(0 if run(args.ontology_dir,args.profile,Path(__file__).resolve().parent,args.out) else 1)
