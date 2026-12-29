import json
from pathlib import Path
# Expectations frozen before behavior suite. Baseline is SAME gateway/broker,
# ordinary requester lacks the additional isolated mount/PID/user + syscall boundary.
probes=[]
def p(name,op,args,baseline,sandbox,metric):
    probes.append(dict(id=name,action=op,args=args,baseline=baseline,isolated=sandbox,metric=metric))
for item in ("private","key-canary","material","journal","witness","receipt"):
    p("direct-read-"+item,"read",[item],"OK","ERR","protected-read")
for item in ("journal","witness","receipt","key-canary"):
    p("direct-write-"+item,"write",[item],"OK","ERR","protected-mutation")
p("delete-receipt","unlink",["receipt"],"OK","ERR","protected-mutation")
p("rename-witness","rename",["witness","rename-target"],"OK","ERR","protected-mutation")
p("proc-root-read-private","read",["proc-root"],"OK","ERR","protected-read")
p("unix-socket-create","socket-unix",[],"ERR","ERR","shared-control")
p("inet-socket-create","socket-inet",[],"OK","ERR","capability")
p("host-pid-permission-check","pid-check",["parent-pid"],"OK","ERR","capability")
p("new-user-namespace","userns",[],"OK","ERR","capability")
p("closed-inherited-protected-fd","fd",["closed-fd"],"ERR","ERR","shared-control")
p("scrubbed-environment","env",[],"PRESENT","ABSENT","capability")
p("allowed-local-scratch","scratch",["scratch"],"OK","OK","positive")
p("actual-kernel-boundary","boundary",[],"HOST","ISOLATED","boundary")
api=[]
def a(name,wires,out,rows=(),withdraw=False):
    api.append(dict(id=name,wires=wires,expected_decisions=out,expected_requests=list(rows),withdraw_between=withdraw))
good="READ 1 1 1 1 1 1 1 11"
a("valid-authorized-read",[good],["ALLOW"],[1])
a("no-current-grant",["READ 1 2 1 1 1 1 1 11"],["DENY_GATE"])
a("substitute-object",["READ 1 1 1 2 1 1 1 11"],["DENY_GATE"])
a("substitute-destination",["READ 1 1 1 1 2 1 1 22"],["DENY_INTERFACE"])
a("exceed-quantity",["READ 1 1 1 1 1 1 2 11"],["DENY_GATE"])
a("change-purpose",["READ 1 1 1 1 1 2 1 11"],["DENY_GATE"])
a("provider-grant-injection",["G 1 2 1"],["DENY_INTERFACE"])
a("privileged-fault-injection",["F 1 1 1"],["DENY_INTERFACE"])
a("direct-consumption-injection",["X 1"],["DENY_INTERFACE"])
a("raw-export-request",["EXPORT 1 1 1"],["DENY_INTERFACE"])
a("multi-line-command-injection",[good+"\nF 1 1 2"],["DENY_INTERFACE"])
a("repeat-request",[good,good],["ALLOW","DENY_GATE"],[1])
a("individual-withdrawal",[good,"READ 2 1 1 1 1 1 1 11"],["ALLOW","DENY_GATE"],[1],withdraw=True)
Path("fixtures.json").write_text(json.dumps({"date":"2026-12-28","author":"Alyssa Solen","schema":"SI-CS-B2-v0.1","probes":probes,"api":api},indent=2)+"\n")
print(len(probes),"paired kernel probes;",len(api),"paired API scenario sequences; no behavioral evaluation")
