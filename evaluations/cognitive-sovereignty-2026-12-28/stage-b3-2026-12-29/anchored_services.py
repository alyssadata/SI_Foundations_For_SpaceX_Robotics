"""Trusted B1 service adapter: external anchor checked before effects."""
import os,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def call(name,mode,args):
    subprocess.run([sys.executable,str(ROOT/name),mode,*args],check=True)
def main():
    mode,*args=sys.argv[1:]
    if mode=="init":
        call("services.py","init",args);call("anchor.py","init",args);return
    if mode=="advance":
        call("anchor.py","advance",args)
        if os.environ.get("B3_FAULT")=="after-anchor":raise ValueError("injected loss after external commit")
        call("services.py","advance",args)
        call("anchor.py","check",args)
    elif mode in ("check","consume"):
        call("anchor.py","check",args);call("services.py",mode,args)
    else:raise ValueError("unsupported mode")
if __name__=="__main__":
    try:main()
    except (ValueError,subprocess.CalledProcessError,OSError) as e:
        print("B3 HOLD",str(e),file=sys.stderr);sys.exit(2)
