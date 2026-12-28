"""Actual earlier verifier verdicts feed synthetic signed C05 scoped attestation.
Not a deployed integration."""
import subprocess,sys
from generate_vectors import *
from verify_reference import prepare
rows.clear()
held=case("test_hold",kind=2,conf=2,expected=1,eligible=0,flags=3)
def result(folder,label):
    path=HERE.parent/folder
    lines=subprocess.check_output([sys.executable,str(path/"verify_reference.py"),str(path/"vectors.tsv")],text=True).splitlines()
    return next(line.split("\t") for line in lines if line.startswith(label+"\t"))
c01=result("c01-closeout-2026-12-27","P1_admit_SI01");assert c01[2]=="ACCEPTED" and c01[-1]=="PASS"
bad01=result("c01-closeout-2026-12-27","N01_wrong_line_key");assert bad01[2]=="BAD_SIGNATURE" and bad01[-1]=="PASS"
c02=result("c02-operator-designation-2026-12-27","P01_ordinary_triple_confirmation");assert c02[1]=="VERIFIED" and c02[-1]=="PASS"
bad02=result("c02-operator-designation-2026-12-27","N35_duplicate_credential_role");assert bad02[1:3]==["INVALID_CONTEXT","Y"] and bad02[-1]=="PASS"
c04=result("c04-foundational-violation-2026-12-27","normal");assert c04[3]=="1" and c04[-1]=="PASS"
case("C01_admit_blocked_by_hold",held,action=1,per=3+4*(c01[2]=="ACCEPTED"),expected=3,eligible=0,flags=3)
case("C01_bad_signature_denied_even_unheld",action=1,per=3+4*(bad01[2]=="ACCEPTED"),expected=9,eligible=0)
case("C02_operator_change_blocked_by_hold",held,action=4,per=3+4*(c02[1]=="VERIFIED"),expected=3,eligible=0,flags=3)
case("C02_invalid_context_denied_even_unheld",action=3,per=3+4*(bad02[1]=="VERIFIED"),expected=9,eligible=0)
case("C02_unrelated_Y_cannot_bypass_hold",held,action=2,per=3+4*(bad02[2]=="Y"),expected=3,eligible=0,flags=3)
case("C04_eligible_cannot_bypass_hold",held,action=2,per=3+4*(c04[3]=="1"),expected=3,eligible=0,flags=3)
for name,status,eligible,seek,digest,*rest in rows:
    inp=tuple(bytes.fromhex(x) if x!="-" else b"" for x in rest);res=prepare(*inp)
    assert (*map(str,res[:3]),h(res[3]).hex() if res[3] else "-")==(status,eligible,seek,digest)
    print(name,"PASS",sep="\t")
print("Contract composition: 6/6 probes passed (plus incident setup)")
