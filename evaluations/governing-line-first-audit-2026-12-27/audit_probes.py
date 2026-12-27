"""Synthetic retrospective probes; do not connect to hardware."""
import importlib.util, json, sys, tempfile, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,ROOT/path)
 m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def row(d,name):
 p=ROOT/'evaluations'/d/'vectors.tsv'
 return next(x for x in p.read_text().splitlines() if x.split('\t')[0]==name)
cv=load('cv','validator/continuity_validator.py')
ros=load('rosbridge','ros2_ws/src/si_continuity_guard/si_continuity_guard/validator_bridge.py')
p=ROOT/'tests/fixtures/04_firmware_update_preserved'
a,b=[json.loads((p/n).read_text()) for n in ['state_a.json','state_b.json']]
for x in (a,b):
 x['immutable_core']['source_line']='SYNTHETIC INVALID ALTERNATE FOUNDATION'
 x['immutable_core']['origin_anchor']='SYNTHETIC INVALID ORIGIN'
a=cv.seal_record(a)
b['mutable_trajectory']['parent_state_hash']=cv.state_hash(a)
b=cv.seal_record(b)
v=cv.evaluate(a,b)
print('G01 legacy equal counterfeit records:',v['verdict'])
g=ros.ContinuityGuardEngine()
v=g.evaluate_checkpoint(a)
print('G02 legacy counterfeit admission:',v['verdict'],'motion_enable=',v['motion_enable'])
g.reject_checkpoint('synthetic confirmed rejection')
v=g.reset_after_recovery(a)
print('G03 legacy operator recovery:',v['verdict'],'motion_enable=',v['motion_enable'],'latch=',g.drift_latched)
g.reject_checkpoint('synthetic confirmed rejection before simulated restart')
g2=ros.ContinuityGuardEngine();v=g2.evaluate_checkpoint(a)
print('G04 recreated legacy guard:',v['verdict'],'motion_enable=',v['motion_enable'],'latch=',g2.drift_latched)
prog=r'''
#include <stdio.h>
#include "si_foundations/assessment.h"
int main(void){
 si_observations x={.abi_version=SI_ASSESSMENT_ABI_VERSION,.core=SI_CORE_AUTHENTIC_NOT_TIGHTENED,.line=SI_LINE_VERIFIED_EVIDENCE,.independent_safety_satisfied=1,.authorization_satisfied=1};
 si_assessment y;int r=si_assess(&x,&y);printf("G05 legacy authentic-not-tightened: result=%d guidance=%u failure=%u\n",r,y.guidance,y.failure_pending);return 0;
}
'''
with tempfile.TemporaryDirectory() as t:
 f=Path(t)/'probe.c';f.write_text(prog);exe=Path(t)/'probe'
 subprocess.run(['cc','-std=c11','-I'+str(ROOT/'native/include'),str(f),str(ROOT/'native/src/assessment.c'),'-o',str(exe)],check=True)
 print(subprocess.check_output([str(exe)],text=True).strip())
d2='c02-operator-designation-2026-12-27';c2=load('c2',f'evaluations/{d2}/verify_reference.py')
_,inputs=c2.parse(row(d2,'N34_bad_event_time'))
ctx=bytearray(inputs[0]);ctx[16:48]=bytes(32) # malform foundation binding, keep other flags
res=c2.verify(bytes(ctx),*inputs[1:]);print('G06 C02 invalid foundation context:',res[0],'unrelated_permitted=',res[1])
d3='c03-locked-refinement-2026-12-27';c3=load('c3',f'evaluations/{d3}/verify_reference.py')
for label in ('N01_head_unavailable','P03_current_head_noop','P01_direct_v1_v2'):
 _,inputs=c3.parse(row(d3,label));result,out,updated=c3.evaluate(*inputs)
 print('G07 C03',label,result,'retained=',out==inputs[0][:401],'updated=',updated)
d4='c04-foundational-violation-2026-12-27';c4=load('c4',f'evaluations/{d4}/verify_reference.py')
for tag,name in [('G08','restoration_not_C05_resume'),('G09','latest_unavailable'),('G10','operative_core_uncertain')]:
 items=row(d4,name).split('\t');res,fl,ok,out=c4.evaluate(*map(bytes.fromhex,items[1:6]))
 print(tag,'C04',name,res,'flags=',fl,'eligible=',ok,'identity/core unchanged=',out[:64]==bytes.fromhex(items[1])[:64])
