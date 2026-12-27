"""Separately preregistered chronology follow-up, without changing initial case expectations."""
import sys
from pathlib import Path
from generate_vectors import case, rows, head, md, r1, r2m, p2
rows.clear()
case("F01_same_activation_tick","RETAIN_TIME",clock=1798375000,headwire=head(2,md(r2m),t=1798374000))
case("F02_future_current_head","RETAIN_TIME",target=r1,chain=[],pay=b"",headwire=head(1,md(r1),t=1798378000))
case("F03_current_head_before_manifest","RETAIN_TIME",target=r1,chain=[],pay=b"",headwire=head(1,md(r1),t=1798369900))
case("F04_next_valid_activation_tick","UPDATED",clock=1798375001,headwire=head(2,md(r2m),t=1798374000))
if __name__=="__main__":
 p=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("timing_vectors.tsv")
 p.write_text("\n".join("\t".join(r) for r in rows)+"\n")
 print(f"Predeclared {len(rows)} C03 timing vectors")
