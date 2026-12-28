from generate_vectors import *
rows.clear()
for kind in (4,5):
    case("fresh_stage_violation_"+str(kind),kind=kind,conf=2,expected=1,eligible=0,flags=3)
    case("fresh_stage_doubt_"+str(kind),kind=kind,conf=0,expected=2,eligible=0,flags=1)
doubt=case("doubt_only",kind=3,conf=0,expected=2,eligible=0,flags=1)
for kind in (4,5):
    case("doubt_then_confirmed_violation_"+str(kind),doubt,kind=kind,conf=2,expected=1,eligible=0,flags=3)
case("safe_point_while_core_unverified",doubt,kind=4,avail=0,conf=0,bad="no_head",expected=4,eligible=0,seek=1,flags=5)
(HERE/"followup_vectors.tsv").write_text("\n".join("\t".join(r) for r in rows)+"\n")
print("Preregistered",len(rows),"follow-up vectors.")
