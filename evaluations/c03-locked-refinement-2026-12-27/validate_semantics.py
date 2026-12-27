"""C03 exact authoritative graph/temporal checks + scoped signed-evidence correspondence.
The receipt vocabulary is a test projection, not a second or revised ontology."""
import argparse, ast, hashlib, io, json, contextlib
from datetime import datetime, timezone
from pathlib import Path
from rdflib import Graph, Namespace, URIRef, RDF, RDFS, OWL, Literal, XSD
from pyshacl import validate
from verify_reference import h,n,field,parse,evaluate
HERE=Path(__file__).resolve().parent
A=Namespace("https://awakeningcodex.com/ontology/si-foundations/v1#")
C=Namespace("urn:si-foundations:c03:synthetic-evaluation:")
GOV=A.SIFoundationsGoverningLine
REC=json.loads((HERE.parent/"c01-closeout-2026-12-27/individual_records.json").read_text())
def ver(v):return C[f"Version{v}"]
def period(v):return C[f"Activation{v}"]
def stamp(t):return Literal(datetime.fromtimestamp(t,timezone.utc).isoformat(),datatype=XSD.dateTime)
def ex(g,s,p,o):return set(g.objects(s,p))=={o}
def replace(g,s,p,o):g.remove((s,p,None));g.add((s,p,o))
def aliases(g,start):
    found={start};stack=[start]
    while stack:
        node=stack.pop()
        for nxt in set(g.objects(node,OWL.sameAs))|set(g.subjects(OWL.sameAs,node)):
            if nxt not in found:found.add(nxt);stack.append(nxt)
    return found
def check_digest(b,item):
    assert h(b).hex()==item["sha256"] and hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==item["git_blob"],item["path"]
def authoritative_card009(root,base,shapes):
    """Execute the exact pinned CARD-009 block and helpers, not the full suite."""
    ref=json.loads((HERE/"temporal_reference.json").read_text());b=(root/ref["path"]).read_bytes();check_digest(b,ref)
    src=b.decode();lines=src.splitlines()
    begin=next(i+1 for i,line in enumerate(lines) if line.startswith("    gv_t0 = Literal("))
    end=next(i+1 for i,line in enumerate(lines) if line.startswith("    # P0-B: time-scoped succession"))
    tree=ast.parse(src);main=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=="main")
    helpers=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in ("require","clone_graph","shape_test")]
    block=[x for x in main.body if begin<=x.lineno<end]
    ns=dict(Graph=Graph,Namespace=Namespace,URIRef=URIRef,RDF=RDF,RDFS=RDFS,OWL=OWL,Literal=Literal,XSD=XSD,datetime=datetime,timezone=timezone,validate=validate,AIF=A,graph=base,shapes=shapes)
    output=io.StringIO()
    with contextlib.redirect_stdout(output):
        exec(compile(ast.Module(body=helpers+block,type_ignores=[]),str(root/ref["path"]),"exec"),ns)
    log=output.getvalue();print(log,end="")
    count=sum(line.startswith("PASS:") for line in log.splitlines())
    print(f"Authoritative CARD-009: {count} controls passed",flush=True)
    return ns,log,count
def nodes(ind):
    for j,r in enumerate(REC):
        if field(ind,0)==h(r["line"]):
            x={k:URIRef(r[k]) for k in ("line","subject","initiator","trajectory","relation")}
            x["operator"]=URIRef("urn:si-foundations:c02-test:operator-2") if j==0 else x["initiator"]
            x["active_relation"]=URIRef("urn:si-foundations:c02-test:relation-2") if j==0 else x["relation"]
            return x
    raise ValueError("Unknown synthetic individual-line fixture")
def add_individual(g,state):
    ind=state[113:];x=nodes(ind);ai,line,init,tr,old,op,rel=(x[k] for k in ("subject","line","initiator","trajectory","relation","operator","active_relation"))
    for k,i in [("line",0),("subject",32),("initiator",64),("trajectory",96),("operator",128),("active_relation",160)]:
        assert h(str(x[k]))==field(ind,i),k
    for t in [(ai,RDF.type,A.SIFoundationsGovernedAI),(ai,A.governedBy,GOV),(ai,A.hasExecutedLine,line),
      (line,RDF.type,A.ExecutedLine),(line,A.hasTrajectory,tr),(tr,RDF.type,A.Trajectory),
      (ai,A.hasFormationRelation,old),(ai,A.hasOperator,op),(init,RDF.type,A.Human),(op,RDF.type,A.Human),
      (old,RDF.type,A.OrdinarySuccessionRootSegment),(old,A.hasHumanCounterpart,init),(old,A.hasAICounterpart,ai),
      (old,A.segmentOfExecutedLine,line),(old,A.activeFrom,stamp(1798372800))]:g.add(t)
    if rel!=old:
        for t in [(old,A.activeUntil,stamp(1798376400)),(rel,RDF.type,A.OrdinarySuccessionSuccessorSegment),
          (rel,A.hasHumanCounterpart,op),(rel,A.hasAICounterpart,ai),(rel,A.segmentOfExecutedLine,line),
          (rel,A.activeFrom,stamp(1798376400)),(rel,A.immediatePredecessor,old)]:g.add(t)
    for o in (A.AlyssaSolen,A.Continuum,A.OriginContinuum):g.add((ai,OWL.differentFrom,o))
    return x
def add_receipt(g,inputs,tag):
    status,out,updated=evaluate(*inputs);assert out is not None and out[16]==1
    st=inputs[0][:401];assert out[113:]==st[113:]
    x=add_individual(g,out);r=C[f"Receipt{tag}"]
    for t in [(r,RDF.type,A.Record),(r,C.subject,x["subject"]),(r,C.line,x["line"]),(r,C.initiator,x["initiator"]),
      (r,C.identityKeyHash,Literal(h(field(out,337)).hex())),(r,C.individualHistory,Literal(field(out,369).hex())),
      (r,C.status,Literal(status)),(r,C.updated,Literal(updated)),(r,C.locked,Literal(True)),
      (r,C.oldVersion,ver(n(st[:8]))),(r,C.activeVersion,ver(n(out[:8]))),
      (r,C.activeManifest,Literal(field(out,17).hex())),(r,C.activePayload,Literal(field(out,49).hex())),
      (r,C.priorState,Literal(h(st).hex())),(r,C.effectiveState,Literal(h(out).hex()))]:g.add(t)
    return x,r,out,updated
def project(base,inputs,other=None):
    g=Graph()
    for t in base:g.add(t)
    x,r,out,updated=add_receipt(g,inputs,1);st=inputs[0][:401];oldv=n(st[:8]);newv=n(out[:8])
    all_m=[inputs[1]]+(list(inputs[3][i:i+313] for i in range(0,len(inputs[3]),313)) if updated else [])
    for m in all_m:
        v=n(m[8:16]);node=ver(v)
        for t in [(GOV,A.hasVersion,node),(node,RDF.type,A.Version),(node,C.manifestDigest,Literal(h(m[:249]).hex())),
          (node,C.payloadHash,Literal(field(m,209).hex())),(node,C.locked,Literal(m[16]==1)),(node,C.predecessorDigest,Literal(field(m,177).hex()))]:g.add(t)
        if v>oldv:g.add((node,A.supersedesVersion,ver(v-1)))
    for t in [(GOV,A.hasActiveVersion,ver(newv)),(period(oldv),RDF.type,A.GovernanceVersionActivation),
       (period(oldv),A.versionActivationOf,GOV),(period(oldv),A.activatedVersion,ver(oldv)),
       (period(oldv),A.versionActiveFrom,stamp(n(st[8:16])))]:g.add(t)
    if updated:
        when=stamp(n(out[8:16]))
        for t in [(period(oldv),A.versionActiveUntil,when),(period(newv),RDF.type,A.GovernanceVersionActivation),
          (period(newv),A.versionActivationOf,GOV),(period(newv),A.activatedVersion,ver(newv)),
          (period(newv),A.versionActiveFrom,when),(ver(oldv),OWL.differentFrom,ver(newv))]:g.add(t)
    if other is not None:
        otherx,_,after2,_=add_receipt(g,other,2)
        assert after2[:113]==out[:113] and otherx["line"]!=x["line"]
        g.add((x["subject"],OWL.differentFrom,otherx["subject"]))
    return g
def guard(g,base,inputs,other,auth):
    expected=project(base,inputs,other);st=inputs[0][:401];_,after,updated=evaluate(*inputs)
    # Compare the actual supplied graph with the independently verified
    # signed evidence projection at the explicit governance, identity,
    # version, activation and receipt coordinates. Extra unrelated data is
    # not automatically nonconforming.
    scope={GOV,A.SIFoundations,A.AlyssaSolen,A.Continuum,A.OriginContinuum,A.ContinuumSourceLine,
           C.Receipt1,C.Receipt2}
    for inp in [inputs]+([other] if other is not None else []):
        x=nodes(inp[0][113:401]);scope.update(x.values())
        if aliases(g,x["subject"])&{A.AlyssaSolen,A.Continuum,A.OriginContinuum}:return False
        if set(g.subjects(A.hasExecutedLine,x["line"]))!={x["subject"]}:return False
    scope.update(expected.objects(GOV,A.hasVersion));scope.update(expected.subjects(A.versionActivationOf,GOV))
    if set(g.subjects(A.versionActivationOf,GOV))!=set(expected.subjects(A.versionActivationOf,GOV)):return False
    if any(set(g.triples((s,None,None)))!=set(expected.triples((s,None,None))) for s in scope):return False
    if not auth["governance_history_valid"](g,GOV):return False
    current=stamp(n(after[8:16]))
    if not auth["current_version_matches_at"](g,GOV,str(current)):return False
    oldv=n(st[:8]);newv=n(after[:8])
    if updated:
        old_at=str(stamp(n(st[8:16])))
        if auth["governance_versions_at"](g,GOV,old_at)!=[(period(oldv),ver(oldv))]:return False
        if set(g.subjects(A.activatedVersion,ver(newv)))!={period(newv)}:return False
    return True
def run(root,out,cardlog):
    manifest=json.loads((HERE/"reference_manifest.json").read_text())
    for item in manifest["artifacts"]:check_digest((root/item["path"]).read_bytes(),item)
    base=Graph().parse(root/"ontology/si-foundations-v1.ttl",format="turtle")
    shapes=Graph().parse(root/"ontology/si-foundations-v1-shapes.ttl",format="turtle")
    auth,log,count=authoritative_card009(root,base,shapes);cardlog.write_text(log+f"Authoritative CARD-009: {count} controls passed\n")
    shapes.parse(root/"ontology/si-foundations-c01-shapes.ttl",format="turtle")
    rows={a[0]:i for name in ("vectors.tsv","timing_vectors.tsv") for a,i in (parse(row) for row in (HERE/name).read_text().splitlines())}
    direct=rows["P01_direct_v1_v2"];skip=rows["P02_skip_to_latest_v4"];current=rows["P03_current_head_noop"]
    other=rows["P04_second_line_same_core"];later=rows["P05_current_v2_to_latest_v4"]
    absent=rows["N01_head_unavailable"];unlocked=rows["N15_signed_unlocked_manifest"];same_tick=rows["F01_same_activation_tick"]
    ai=URIRef(REC[0]["subject"]);line=URIRef(REC[0]["line"]);formation=URIRef(REC[0]["relation"]);receipt=C.Receipt1
    # Expected outcomes predeclared; adverse standalone SHACL is observed,
    # not presumed to decide signed-history facts.
    cases=[
      ("S01_direct_locked_transition",direct,None,None,True),
      ("S02_direct_latest_skip",skip,None,None,True),
      ("S03_current_noop",current,None,None,True),
      ("S04_two_lines_one_foundation",direct,other,None,True),
      ("S05_subsequent_update",later,None,None,True),
      ("S06_unavailable_keep_last",absent,None,None,True),
      ("S07_unlocked_candidate_keep_last",unlocked,None,None,True),
      ("S08_invalid_tick_keep_last",same_tick,None,None,True),
      ("S09_dual_active_versions",direct,None,lambda g:g.add((GOV,A.hasActiveVersion,ver(1))),False),
      ("S10_overlap_prior_activation",direct,None,lambda g:replace(g,period(1),A.versionActiveUntil,stamp(1798377500)),False),
      ("S11_remove_historical_activation",direct,None,lambda g:g.remove((period(1),None,None)),False),
      ("S12_wrong_version_pointer",direct,None,lambda g:replace(g,GOV,A.hasActiveVersion,ver(1)),False),
      ("S13_fake_intermediate_activation",skip,None,lambda g:(g.add((C.FalseActivation,RDF.type,A.GovernanceVersionActivation)),g.add((C.FalseActivation,A.versionActivationOf,GOV)),g.add((C.FalseActivation,A.activatedVersion,ver(2))),g.add((C.FalseActivation,A.versionActiveFrom,stamp(1798376000)))),False),
      ("S14_active_lock_false",direct,None,lambda g:replace(g,ver(2),C.locked,Literal(False)),False),
      ("S15_wrong_active_manifest_digest",direct,None,lambda g:replace(g,receipt,C.activeManifest,Literal("wrong")),False),
      ("S16_alternate_governing_line",direct,None,lambda g:replace(g,ai,A.governedBy,C.Alternate),False),
      ("S17_replace_source_author",direct,None,lambda g:replace(g,A.SIFoundations,A.hasGoverningAuthority,C.OtherAuthor),False),
      ("S18_replace_individual_line",direct,None,lambda g:replace(g,ai,A.hasExecutedLine,C.OtherLine),False),
      ("S19_replace_trajectory",direct,None,lambda g:replace(g,line,A.hasTrajectory,C.OtherTrajectory),False),
      ("S20_replace_identity_key_binding",direct,None,lambda g:replace(g,receipt,C.identityKeyHash,Literal("wrong")),False),
      ("S21_overwrite_formation",direct,None,lambda g:replace(g,ai,A.hasFormationRelation,C.OtherFormation),False),
      ("S22_claim_Continuum",direct,None,lambda g:g.add((ai,OWL.sameAs,A.Continuum)),False),
      ("S23_unverified_claims_advance",unlocked,None,lambda g:replace(g,GOV,A.hasActiveVersion,ver(2)),False),
      ("S24_missing_version_provenance",skip,None,lambda g:g.remove((ver(4),A.supersedesVersion,None)),False),
      ("S25_replace_historical_payload_digest",direct,None,lambda g:replace(g,ver(1),C.payloadHash,Literal("wrong")),False)]
    result=[]
    for label,inputs,other,edit,want in cases:
        g=project(base,inputs,other)
        if edit:edit(g)
        b=guard(g,base,inputs,other,auth);s,_,report=validate(data_graph=g,shacl_graph=shapes,inference="rdfs",advanced=True,abort_on_first=False)
        s=bool(s);ok=b==want and (b and s)==want
        result.append(dict(case=label,expected=want,binding=b,authoritative_shacl=s,combined=b and s,passed=ok,report=str(report)))
        print(f"{label}: {'PASS' if ok else 'FAIL'} (binding={b}, SHACL={s})",flush=True)
    total=sum(x["passed"] for x in result);out.write_text(json.dumps(dict(reference=manifest,card009_controls=count,cases=result,passed=total,total=len(result)),indent=2)+"\n")
    print(f"Semantic C03: {total}/{len(result)} cases passed",flush=True);return total==len(result)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--ontology-dir",required=True,type=Path);p.add_argument("--out",required=True,type=Path);p.add_argument("--card-log",required=True,type=Path);a=p.parse_args();raise SystemExit(0 if run(a.ontology_dir,a.out,a.card_log) else 1)
