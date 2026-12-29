"""Separate Python durable gateway state machine; shares witness/consumer service protocol."""
import hashlib, io, os, subprocess, sys
from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag
from reference import Model
from services import genesis, records, head, receipts, verify
def h(data):return hashlib.sha256(data).hexdigest()
class Durable:
    def __init__(self,args):
        self.sid,self.journal,self.witness,self.observed,self.service,self.script,self.fault=args
        self.model=Model(io.StringIO());self.seq=0;self.head=genesis(self.sid);self.res={};self.pending=None
    def svc(self,mode,payload=b""):
        subprocess.run([sys.executable,self.service,mode,self.sid,self.journal,self.witness,self.observed],
                       input=payload,check=True)
    def check(self):
        self.svc("check")
        if head(self.sid,self.witness)!=(self.seq,self.head):raise ValueError("head mismatch")
    def append(self,kind,data):
        self.check()
        if "|" in data or "\n" in data:raise ValueError("delimiter")
        body=f"{self.seq+1}|{self.head}|{kind}|{data}"
        new=h(body.encode())
        with open(self.journal,"ab") as f:f.write(f"{body}|{new}\n".encode());f.flush();os.fsync(f.fileno())
        if (kind=="R" and self.fault=="reserve-before-witness") or (kind=="Q" and self.fault=="completion-before-witness"):os._exit(71)
        self.seq+=1;self.head=new;self.svc("advance")
        if head(self.sid,self.witness)!=(self.seq,self.head):raise ValueError("new head mismatch")
    def plan(self,rid):
        p=self.model.permits.get(rid)
        if p is None or rid in self.model.used:return None
        self.model.used.add(rid)
        if not self.model.allowed(p):return None
        obj,dst=p[3],p[5];blob=self.model.material[obj]
        try:plain=AESGCM(bytes([0x70+obj])*32).decrypt(blob[:12],blob[12:],f"SI-CS-A2|object={obj}|version=1".encode())
        except InvalidTag:return None
        if not 1<=len(plain)<=128:return None
        return f"{rid} {obj} {dst} {len(plain)} {h(plain)}",plain
    def ordinary(self,command):
        if command[0] in "XF" or "|" in command:raise ValueError("bad command")
        return self.model.command(command)
    def receipt(self,line):
        rid,obj,dst,size,digest,reserve,sig=line.split()
        data=f"{rid} {obj} {dst} {size} {digest}"
        if rid not in self.res:raise ValueError("unknown receipt")
        r=self.res[rid]
        if data!=r["data"] or reserve!=r["hash"] or not verify(6,["SI-CS-B1","receipt",self.sid,rid,obj,dst,size,digest,reserve],sig):raise ValueError("receipt mismatch")
        return rid,r
    def apply(self,kind,data,digest):
        if self.pending and kind!="Q":raise ValueError("unresolved reservation")
        if kind=="C":
            status,cmd=data.split(" ",1)
            if str(int(self.ordinary(cmd)))!=status:raise ValueError("command replay")
        elif kind=="D":
            if self.plan(int(data)) is not None:raise ValueError("denial replay")
        elif kind=="R":
            rid=data.split()[0];p=self.plan(int(rid))
            if not p or p[0]!=data or rid in self.res:raise ValueError("reservation replay")
            self.res[rid]={"data":data,"hash":digest,"receipt":None};self.pending=rid
        elif kind=="Q":
            rid,r=self.receipt(data)
            if self.pending!=rid or r["receipt"]:raise ValueError("unexpected completion")
            r["receipt"]=data;self.pending=None
        else:raise ValueError("unknown kind")
    def observation(self):
        observed=receipts(self.sid,self.observed);pending=None
        for rid,row in observed.items():
            _,r=self.receipt(row)
            if r["receipt"]:
                if r["receipt"]!=row:raise ValueError("observed completion mismatch")
            elif self.pending==rid:pending=row
            else:raise ValueError("unexpected observation")
        for rid,r in self.res.items():
            if r["receipt"] and rid not in observed:raise ValueError("missing observed completion")
        return pending
    def start(self):
        rows,final=records(self.sid,self.journal)
        for kind,data,digest in rows:self.apply(kind,data,digest);self.seq+=1;self.head=digest
        assert self.head==final
        self.check();pending=self.observation()
        if self.pending:
            if pending is None:raise ValueError("unknown reservation")
            self.append("Q",pending);self.apply("Q",pending,self.head);print("RECONCILED")
    def run(self):
        self.start()
        for command in Path(self.script).read_text().splitlines():
            self.check();self.observation()
            if command.startswith("X "):
                rid=int(command[2:]);prepared=self.plan(rid)
                if not prepared:self.append("D",str(rid));print("DENY");continue
                data,plain=prepared
                self.append("R",data)
                self.res[str(rid)]={"data":data,"hash":self.head,"receipt":None};self.pending=str(rid)
                if self.fault=="after-reserve":os._exit(72)
                self.svc("consume",plain)
                if self.fault=="after-consume":os._exit(73)
                receipt=self.observation()
                if not receipt:raise ValueError("absent receipt")
                self.append("Q",receipt);self.apply("Q",receipt,self.head);print("OK");continue
            result=self.ordinary(command)
            self.append("C",f"{int(result)} {command}");print("OK" if result else "DENY")
def main():
    try:Durable(sys.argv[1:]).run();return 0
    except (ValueError,OSError,subprocess.CalledProcessError,KeyError,AssertionError):print("HOLD");return 4
if __name__=="__main__":sys.exit(main())
