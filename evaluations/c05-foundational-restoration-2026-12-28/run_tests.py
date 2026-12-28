from pathlib import Path
import tempfile
from verify_reference import prepare,h,Journal
HERE=Path(__file__).resolve().parent
rows={};total=passed=0
for line in ((HERE/"vectors.tsv").read_text()+(HERE/"followup_vectors.tsv").read_text()).splitlines():
    label,status,eligible,seek,digest,*cols=line.split("\t")
    args=tuple(bytes.fromhex(x) if x!="-" else b"" for x in cols)
    res=prepare(*args);out=res[3]
    observed=(*map(str,res[:3]),h(out).hex() if out else "-")
    ok=observed==(status,eligible,seek,digest) and (out is None or out[81:401]==args[0][81:401])
    rows[label]=(args,out);total+=1;passed+=ok
    print(label,*observed,"PASS" if ok else "FAIL",sep="\t")
print(f"Python: {passed}/{total} passed");assert passed==total
with tempfile.TemporaryDirectory() as tmp:
    db=Path(tmp)/"journal.sqlite";start=rows["violation"][0][0];keys=rows["violation"][0][2:5]
    j=Journal(db,start,keys)
    assert not j.submit(rows["violation"][0]);assert j.state()==rows["violation"][1]
    j.close();j=Journal(db,start,keys);assert j.state()==rows["violation"][1]
    assert not j.submit(rows["violation"][0]);assert j.state()==rows["violation"][1]
    for name in ("safe_point","full_evaluation","verified_restoration"):
        assert not j.submit(rows[name][0]);assert j.state()==rows[name][1]
    assert not j.submit(rows["verified_resumption"][0],fail=True)
    assert j.state()==rows["verified_restoration"][1]
    j.close();j=Journal(db,start,keys)
    assert j.state()==rows["verified_restoration"][1]
    assert j.submit(rows["verified_resumption"][0])
    assert j.state()==rows["verified_resumption"][1]
    assert not j.submit(rows["verified_resumption"][0])
    history=j.db.execute("SELECT state,event,evidence,reason FROM events ORDER BY seq").fetchall()
    assert len(history)==5 and history[0][1]==rows["violation"][0][5] and history[0][2:]==rows["violation"][0][6:8]
    assert history[-1][0][433:465]==h(history[0][1]) and not history[-1][0][-1]
    j.close()
print("Journal: safe recovery, durable hold across restart, replay denial, transaction failure denial, historical violation preserved PASS")
