# B2 first-run setup failure — 2026-12-28 America/New_York

Frozen input commit: 98ad5bb876764a4cb78ba054eb27687f864f3995. Toolchain and checksum/build succeeded (FIRST_BUILD.log). Observed UTC 2026-12-29T03:30:20Z. Full evaluation aborted before any scored kernel or API probe, while creating the first B1 fixture template. Exit code 1.
```
Traceback (most recent call last):
  File ".../cs_gateway_b2/evaluate.py", line 142, in <module>
    if __name__=="__main__":sys.exit(main())
  File ".../cs_gateway_b2/evaluate.py", line 117, in main
    s=root/lang;gate_init(e,s);templates[lang]=s
  File ".../cs_gateway_b2/evaluate.py", line 20, in gate_init
    r=run_gate(exe,state,[M(),G(),V(),S(),L()],ROOT,"setup")
  File ".../cs_gateway_b2/broker.py", line 9, in run_gate
    script=state/"trusted-"+tag+".txt"
TypeError: unsupported operand type(s) for +: 'PosixPath' and 'str'
```
Correct parentheses to `state/("trusted-"+tag+".txt")`. This is an engineering harness setup defect, not a gateway/isolation score. Freeze corrected broker and recomputed source checksum before retry. No change to fixtures, expected outcomes, native logic, sandbox filter, or trusted broker authorization predicate. Retain original SHA and this record; no claim of passing first execution.
