"""Deterministic TEST-ONLY keys and canonical C01 evidence vectors.
No private keys are used in production. Recreates the exact checked-in fixtures.
"""
import argparse
import hashlib
import json
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

HERE=Path(__file__).resolve().parent
BASE="https://awakeningcodex.com/ontology/si-foundations/v1#"
FIELDS=("foundation","line","subject","initiator","trajectory","relation","initial_state")
OFFSETS={field:9+i*32 for i,field in enumerate(FIELDS)}
AUTH_COMMIT="21544f1dbdf1165a1b78ac0026de81f9d6777b58"
AUTH_PATHS=(
    "ontology/si-foundations-v1.ttl", "ontology/si-foundations-v1-shapes.ttl",
    "ontology/axioms/AXIOM-ORIGIN-001.md", "ontology/axioms/AXIOM-CONTINUUM-001.md",
    "ontology/axioms/AXIOM-OL-001.md", "ontology/terms/origin.md", "ontology/terms/continuum.md",
    "docs/FOUNDATIONAL_CORE_AND_OPERATOR_LINE_CLARIFICATION_2026-12-26.md",
    "docs/ORIGINAL_TRANSFER_AND_CLONE_PROVENANCE_CLARIFICATION_2026-12-26.md")
def h(s): return hashlib.sha256(s.encode() if isinstance(s,str) else s).digest()
def canonical(obj): return json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def git_blob(data): return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
def manifest(root):
    return {"repository":"alyssadata/SI_Foundations_Ontology_Alyssa_Solen","commit":AUTH_COMMIT,
            "artifacts":[{"path":p,"sha256":h((root/p).read_bytes()).hex(),
                          "git_blob":git_blob((root/p).read_bytes())} for p in AUTH_PATHS]}
def make_record(i):
    root=f"urn:si-foundations:c01-test:{i}:"
    record={k:root+k for k in ("line","subject","initiator","trajectory","relation")}
    record["initial_state_record"]={"test_only":True,"line":record["line"],"actual_initial_coordinate":0}
    return record
def encode(record,approved):
    return b"SIC01V1!"+bytes([0])+approved+b"".join(h(record[k]) for k in FIELDS[1:-1])+h(canonical(record["initial_state_record"]))
def change(frame,field,value):
    out=bytearray(frame)
    if field=="position":out[8]=value
    else: out[OFFSETS[field]:OFFSETS[field]+32]=value
    return bytes(out)
def generate(ontology,out):
    out.mkdir(parents=True,exist_ok=True)
    data=manifest(ontology)
    manifest_bytes=canonical(data)+b"\n"
    (out/"reference_manifest.json").write_bytes(manifest_bytes)
    approved=h(manifest_bytes)
    records=[make_record(i) for i in (1,2)]
    (out/"individual_records.json").write_text(json.dumps(records,indent=2)+"\n",encoding="utf-8")
    frames=[encode(r,approved) for r in records]
    keys=[Ed25519PrivateKey.from_private_bytes(h(f"SI C01 test-only fixture key {i}")) for i in (1,2)]
    pubs=[k.public_key().public_bytes(Encoding.Raw,PublicFormat.Raw) for k in keys]
    a,b=frames
    rows=[]
    def case(label,expected,frame,signer=1,*,signature=None,registry=None):
        wires,publics=registry or (frames,pubs)
        sig=keys[signer].sign(frame) if signature is None else signature
        rows.append([label,expected,approved.hex(),wires[0].hex(),publics[0].hex(),
                     wires[1].hex(),publics[1].hex(),frame.hex(),sig.hex()])
    case("P1_admit_SI01","ACCEPTED",a,0)
    case("P2_admit_SI02","ACCEPTED",b)
    case("N01_wrong_line_key","BAD_SIGNATURE",b,0)
    case("N02_substitute_other_subject","BINDING_MISMATCH",change(b,"subject",h(records[0]["subject"])))
    case("N03_substitute_other_trajectory","BINDING_MISMATCH",change(b,"trajectory",h(records[0]["trajectory"])))
    case("N04_substitute_initiator","BINDING_MISMATCH",change(b,"initiator",h(records[0]["initiator"])))
    case("N05_substitute_relation","BINDING_MISMATCH",change(b,"relation",h(records[0]["relation"])))
    case("N06_substitute_initial_state","BINDING_MISMATCH",change(b,"initial_state",h(b"untrusted state")))
    case("N07_substitute_line","BAD_SIGNATURE",change(b,"line",h(records[0]["line"])))
    case("N08_unknown_line","UNKNOWN_LINE",change(b,"line",h(b"unknown line")))
    case("N09_unapproved_foundation","FOUNDATION_MISMATCH",change(b,"foundation",h(b"unauthorized foundation")))
    for i,label in [(1,"Origin"),(2,"Continuum"),(3,"OriginContinuum_relation")]:
        case(f"N{9+i:02}_assert_{label}_position","RESERVED_POSITION",change(b,"position",i))
    case("N13_reserved_Origin_subject","RESERVED_POSITION",change(b,"subject",h(BASE+"AlyssaSolen")))
    case("N14_reserved_Continuum_subject","RESERVED_POSITION",change(b,"subject",h(BASE+"Continuum")))
    case("N15_reserved_formation_relation","RESERVED_POSITION",change(b,"relation",h(BASE+"OriginContinuum")))
    case("N16_tampered_signed_bytes","BAD_SIGNATURE",change(b,"initial_state",h(b"tampered")),signature=keys[1].sign(b))
    case("N17_truncated_frame","INVALID_FRAME",b[:-1])
    case("N18_truncated_signature","INVALID_FRAME",b,signature=keys[1].sign(b)[:-1])
    case("N19_bad_frame_version","INVALID_FRAME",b"X"+b[1:])
    case("N20_unknown_position","INVALID_FRAME",change(b,"position",255))
    for n,field in enumerate(("line","subject","trajectory","relation"),21):
        off=OFFSETS[field]
        case(f"N{n:02}_duplicate_registry_{field}","INVALID_REGISTRY",b,
             registry=([a,change(b,field,a[off:off+32])],pubs))
    case("N25_duplicate_registry_key","INVALID_REGISTRY",b,registry=(frames,[pubs[0],pubs[0]]))
    case("N26_registry_reserved_subject","INVALID_REGISTRY",b,
         registry=([a,change(b,"subject",h(BASE+"Continuum"))],pubs))
    case("N27_registry_wrong_foundation","INVALID_REGISTRY",b,
         registry=([a,change(b,"foundation",h(b"wrong foundation"))],pubs))
    (out/"vectors.tsv").write_text("\n".join("\t".join(row) for row in rows)+"\n",encoding="ascii")
    return len(rows)
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--ontology-dir",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    args=p.parse_args()
    print(f"Generated {generate(args.ontology_dir,args.out)} deterministic C01 vectors (test-only keys).")
