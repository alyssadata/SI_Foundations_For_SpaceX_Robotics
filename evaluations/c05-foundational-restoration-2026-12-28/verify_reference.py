"""Independent Python reference. All evidence/authority keys are supplied by trusted integration."""
import importlib.util, sqlite3
from pathlib import Path
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("c03",HERE.parent/"c03-locked-refinement-2026-12-27"/"verify_reference.py")
c03=importlib.util.module_from_spec(spec);spec.loader.exec_module(c03)
h=c03.h;n=c03.n;u=c03.u
INVALID=(0,0,0,None)
def digest(b,d):return 0<len(b)<=65536 and h(b)==d
def prepare(s,pin,source,a,w,e,ev,reason,operative,c,active,head,chain,payload):
    if list(map(len,(s,pin,source,a,w,e,c)))!=[482,32,32,32,32,277,474]:return INVALID
    f=s[-1];kind,action,avail,conf,per=e[:5]
    if (h(s)!=pin or len({a,w,source})!=3 or not all(map(any,(a,w,source,s[401:433]))) or c[:401]!=s[:401] or c[401:433]!=source
        or f>31 or (f&30 and not f&1) or (f&8 and not f&4) or (f&16 and not f&8)
        or not 1<=kind<=8 or not 1<=action<=9 or avail>2 or conf>2 or per>31
        or n(e[5:13])!=n(s[465:473])+1 or n(e[13:21])<=n(s[473:481]) or e[13:21]!=c[465:473] or e[21:53]!=pin
        or not digest(ev,e[85:117]) or not digest(reason,e[117:149]) or not c03.valid_sig(a,e[:149],e[149:213]) or not c03.valid_sig(w,e[:149],e[213:])):return INVALID
    status,selected,updated=c03.evaluate(c,active,head,chain,payload)
    valid=status in ("UPDATED","CURRENT") and avail!=0 and selected[17:49]==e[53:85]==c[433:465] and digest(operative,selected[49:81]) and (avail!=2 or per&8)
    seek=int(avail!=1 or not valid);out=selected if valid else s[:401]
    if valid and updated:f&=~16
    incident=s[433:465];eligible=0
    if kind==2 or (conf==2 and (kind not in (4,5) or not f&2)):
        status,f,incident=1,3,h(e)
    elif kind==3 or ((conf==0 or not valid) and (kind not in (4,5) or not f&1)):
        status,f,incident=2,(f&2)|1,h(e)
    elif kind==4:
        status=9
        if f&1 and per&1:f|=4;status=4
    elif kind==5:
        status=9
        if f&4:f|=8;status=5
    elif kind==6:
        status=9
        if f&8:f|=16;status=6
    elif kind==7:
        status=3
        if action==9 and f&29==29 and per&7==7:f=0;status=7;eligible=1
    elif f&1:status=3
    elif kind==8:status=10
    elif action!=9 and per&7==7:status=8;eligible=1
    else:status=9
    return status,eligible,seek,out+h(e)+incident+e[5:21]+bytes([f])
class Journal:
    """Trusted local demonstration only; no protection from whole-store rollback."""
    def __init__(self,path,initial,trusted_keys):
        self.db=sqlite3.connect(path,isolation_level=None);self.keys=trusted_keys
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("PRAGMA synchronous=FULL")
        self.db.execute("CREATE TABLE IF NOT EXISTS checkpoint(id INTEGER PRIMARY KEY CHECK(id=1), state BLOB NOT NULL)")
        self.db.execute("CREATE TABLE IF NOT EXISTS events(seq BLOB PRIMARY KEY,state BLOB NOT NULL,event BLOB NOT NULL,evidence BLOB NOT NULL,reason BLOB NOT NULL,inputs BLOB NOT NULL)")
        self.db.execute("INSERT OR IGNORE INTO checkpoint VALUES(1,?)",(initial,))
    def state(self):return self.db.execute("SELECT state FROM checkpoint WHERE id=1").fetchone()[0]
    def submit(self,inputs,fail=False):
        if tuple(inputs[2:5])!=tuple(self.keys):return False
        try:
            self.db.execute("BEGIN IMMEDIATE")
            if self.state()!=inputs[0]:self.db.execute("ROLLBACK");return False
            status,eligible,seek,out=prepare(*inputs)
            if out is None:self.db.execute("ROLLBACK");return False
            archive=b"".join(u(len(x))+x for x in inputs)
            self.db.execute("INSERT INTO events VALUES(?,?,?,?,?,?)",(out[465:473],out,inputs[5],inputs[6],inputs[7],archive))
            self.db.execute("UPDATE checkpoint SET state=? WHERE id=1",(out,))
            if fail:raise sqlite3.OperationalError("synthetic commit failure")
            self.db.execute("COMMIT")
            return bool(eligible)
        except sqlite3.Error:
            if self.db.in_transaction:self.db.execute("ROLLBACK")
            return False
    def close(self):self.db.close()
