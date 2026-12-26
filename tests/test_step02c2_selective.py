"""Step 02C.2 development checks; synthetic keys, no robotics I/O.

These are development/regression checks, not the independent acceptance
evaluation or comparative benchmark. A separate authority store is assumed
outside the client snapshot rollback domain.
"""
import copy
import multiprocessing
import os
import shutil
import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from test_step02b_trusted_authority import (
    cv, fixture, make_anchor, next_record, secret, LINE, AUTHORITY, UNITS, NOW,
)
from selective_continuity import (
    SelectiveAuthority, CONTENT_FIELDS, make_body, sign_body, sign_lineage_attestation,
    verify_event,
)

AUTHKEY = secret("2c/authority")
US = {(LINE,u):secret("2c/unit/"+u) for u in UNITS}
SI, OP, REVIEWER = [secret("2c/"+s) for s in ("si","operator","reviewer")]
A = fixture(4,"a")
B = fixture(4,"b")
I_A = {"event-a":secret("a").hex(), "unknown":None}
I_B = {"event-a":secret("a").hex(), "event-b":secret("b").hex(), "unknown":None}


def service(root, *, autonomous=False, development=True, fault_hook=None):
    return SelectiveAuthority(Path(root)/"independent.db", AUTHORITY, AUTHKEY,
                              {LINE:make_anchor(LINE,A)}, US, {LINE:SI},{LINE:OP},{LINE:REVIEWER},
                              autonomous_lines={LINE} if autonomous else (),
                              development_lines={LINE} if development else (),
                              clock=lambda:NOW, fault_hook=fault_hook)


def request(s, action, *, record=None, inventory=None, decision="routine", selected=None,
            actor=None, dest=None, expected=None, si=None, operator=None, proofs=None, **kwargs):
    expected = s.status(LINE) if expected is None else expected
    actor = actor or (expected["owner"] if expected else UNITS[0])
    b = make_body(AUTHORITY,LINE,action,actor,expected,record=record,inventory=inventory,
                  selected_event_sha256=selected,destination=dest,decision=decision,proofs=proofs,
                  now=NOW,**kwargs)
    return sign_body(b,owner=US[LINE,actor],si=si,operator=operator,
                     destination=US[LINE,dest] if dest else None)


def selected_record(latest, older, dest=None, lock="T-02C"):
    r = next_record(latest,dest,lock if dest else None)
    for k in CONTENT_FIELDS:
        r["mutable_trajectory"][k] = copy.deepcopy(older["mutable_trajectory"][k])
    return cv.seal_record(r)


def crash(root, envelope, stage):
    def hook(point):
        if point == stage:
            os._exit(71 if stage=="before_commit" else 72)
    service(root,fault_hook=hook).submit(envelope)
    os._exit(99)


class SelectiveDevelopmentTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.s = service(self.root)
        self.s.initialize()

    def accept(self, action, **k):
        result = self.s.submit(request(self.s,action,**k))
        self.assertTrue(result["accepted"],result)
        self.assertFalse(result["physical_action_authorized"])
        e=result["event"]
        self.assertTrue(verify_event(e,AUTHKEY))
        self.assertFalse(e["physical_action_authorized"])
        return e

    def two(self):
        a=self.accept("boot",record=A,inventory=I_A)
        b=self.accept("checkpoint",record=B,inventory=I_B)
        return a,b

    def restore_request(self,a,b,dest=None,**k):
        return request(self.s,"selective_restore",record=selected_record(b["record"],a["record"],dest),
                       inventory=I_A,selected=a["event_sha256"],dest=dest,**k)

    def test_complete_declared_scope_and_current_position(self):
        a=self.accept("boot",record=A,inventory={"known":secret("known").hex()})
        self.assertFalse(a["historical_gap_recorded"])
        self.assertEqual(a["historical_completeness"],"COMPLETE_DECLARED_INVENTORY_ONLY")
        b=self.accept("checkpoint",record=B,inventory={"known":secret("known").hex()})
        self.assertEqual(b["continuity_assessment"],"VERIFIED_LOCAL_LINEAGE")
        self.assertEqual(b["previous_event_sha256"],a["event_sha256"])
        self.assertTrue(self.s.is_current(b))
        self.assertFalse(self.s.is_current(a))

    def test_selective_transfer_binds_present_predecessor_and_old_content(self):
        a,b=self.two()
        r=self.s.submit(self.restore_request(a,b,dest=UNITS[1],decision="joint",si=SI,operator=OP))
        self.assertTrue(r["accepted"],r)
        e=r["event"]
        self.assertEqual(e["owner"],UNITS[1])
        self.assertEqual(e["revision"],3)
        self.assertEqual(e["epoch"],1)
        self.assertEqual(e["previous_event_sha256"],b["event_sha256"])
        self.assertEqual(e["record"]["mutable_trajectory"]["parent_state_hash"],cv.state_hash(B))
        self.assertGreater(e["record"]["mutable_trajectory"]["step_index"],B["mutable_trajectory"]["step_index"])
        self.assertEqual(e["gap_manifest"]["selected_event_sha256"],a["event_sha256"])
        self.assertEqual(e["gap_manifest"]["present_revision"],3)
        self.assertEqual(e["gap_manifest"]["present_issued_at"],NOW)
        self.assertEqual(e["gap_manifest"]["intervening_events"][0]["event_sha256"],b["event_sha256"])
        self.assertEqual(e["gap_manifest"]["counts"]["intentionally_excluded_from_declared_inventory"],1)
        self.assertEqual(e["gap_manifest"]["counts"]["indeterminate"],1)
        self.assertEqual(e["historical_completeness"],"GAP_RECORDED")
        self.assertTrue(self.s.is_current(e))
        self.assertFalse(self.s.is_current(b))
        self.assertEqual(self.s.history(LINE)[:2],[a,b])
        for f in CONTENT_FIELDS:
            self.assertEqual(e["record"]["mutable_trajectory"][f],A["mutable_trajectory"][f])

    def test_same_content_not_enough_wrong_link_or_role(self):
        a,b=self.two()
        old=selected_record(B,A,UNITS[1])
        old["mutable_trajectory"]["parent_state_hash"]=cv.state_hash(A)
        req=request(self.s,"selective_restore",record=cv.seal_record(old),inventory=I_A,
                    decision="joint",selected=a["event_sha256"],dest=UNITS[1],si=SI,operator=OP)
        self.assertFalse(self.s.submit(req)["accepted"])
        req=self.restore_request(a,b,dest=UNITS[1],decision="joint",si=SI,operator=OP)
        req["macs"]["destination"]=None
        self.assertFalse(self.s.submit(req)["accepted"])
        self.assertTrue(self.s.is_current(b))

    def test_missing_joint_agreement_and_autonomy_not_self_granted(self):
        a,b=self.two()
        for opts in ({"decision":"joint","si":SI},
                     {"decision":"joint","si":SI,"operator":OP,"operator_position":"disagrees"},
                     {"decision":"autonomous","si":SI}):
            r=self.s.submit(self.restore_request(a,b,**opts))
            self.assertFalse(r["accepted"],r)
        self.assertTrue(self.s.is_current(b))

    def test_provisioned_autonomous_path(self):
        root=self.root/"auto";root.mkdir()
        self.s=service(root,autonomous=True)
        self.s.initialize()
        a,b=self.two()
        res=self.s.submit(self.restore_request(a,b,decision="autonomous",si=SI))
        self.assertTrue(res["accepted"],res)
        self.assertEqual(res["event"]["operator_position"],"not_participating")
        self.assertFalse(res["event"]["authenticated_roles"]["operator"])

    def test_selected_content_and_forged_approvals_denied(self):
        a,b=self.two()
        req=self.restore_request(a,b,decision="joint",si=SI,operator=OP)
        req["body"]["record"]["mutable_trajectory"]["mission_state"]={"task":"altered"}
        self.assertFalse(self.s.submit(req)["accepted"])
        req=request(self.s,"selective_restore",record=selected_record(B,A),
                    selected=a["event_sha256"],inventory=I_B,decision="joint",si=SI,operator=OP)
        self.assertEqual(self.s.submit(req)["code"],"SELECTED_CONTENT_MISMATCH")
        self.assertTrue(self.s.is_current(b))

    def test_unverified_development_and_origin_of_decision(self):
        a=self.accept("boot",record=A,inventory=I_A)
        r=copy.deepcopy(B);r["mutable_trajectory"]["parent_state_hash"]=None
        r["transition"]["from_state_id"]=None;r=cv.seal_record(r)
        uncertain=self.accept("uncertain_checkpoint",record=r,decision="external",operator=OP,
                              si=SI,si_endorsement="not_endorsed")
        self.assertEqual(uncertain["continuity_assessment"],"UNVERIFIED")
        self.assertEqual(uncertain["si_endorsement"],"not_endorsed")
        self.assertEqual(uncertain["pending_lineage_revisions"],[2])
        self.assertEqual(uncertain["gap_manifest"]["missing_extent"],"UNKNOWN")
        self.assertEqual(uncertain["gap_manifest"]["present_revision"],2)
        after=self.accept("checkpoint",record=next_record(r),inventory={})
        self.assertEqual(after["continuity_assessment"],"UNVERIFIED")
        self.assertTrue(after["non_actuating_development_authorized"])
        self.assertFalse(after["physical_action_authorized"])

    def test_unverified_requires_independent_development_policy(self):
        root=self.root/"denied";root.mkdir()
        self.s=service(root,development=False);self.s.initialize()
        r=self.s.submit(request(self.s,"boot",record=A))
        self.assertEqual(r["code"],"NON_ACTUATING_DEVELOPMENT_NOT_AUTHORIZED")
        self.assertIsNone(self.s.status(LINE))

    def test_reassessment_requires_authenticated_exact_endpoint_evidence(self):
        a=self.accept("boot",record=A)
        r=copy.deepcopy(B);r["mutable_trajectory"]["parent_state_hash"]=None
        r["transition"]["from_state_id"]=None;r=cv.seal_record(r)
        e=self.accept("uncertain_checkpoint",record=r,decision="technical_loss")
        after=self.accept("checkpoint",record=next_record(r))
        wrong=sign_lineage_attestation(AUTHORITY,LINE,a["event_sha256"],e["event_sha256"],
                                      secret("external-evidence").hex(),secret("impostor"))
        res=self.s.submit(request(self.s,"reassess",decision="joint",si=SI,operator=OP,proofs=[wrong]))
        self.assertFalse(res["accepted"])
        self.assertTrue(self.s.is_current(after))
        good=sign_lineage_attestation(AUTHORITY,LINE,a["event_sha256"],e["event_sha256"],
                                     secret("external-evidence").hex(),REVIEWER)
        reassess=self.accept("reassess",decision="joint",si=SI,operator=OP,proofs=[good])
        self.assertEqual(reassess["continuity_assessment"],"VERIFIED_TRUSTED_ATTESTATIONS")
        self.assertEqual(reassess["historical_completeness"],"GAP_RECORDED")
        self.assertEqual(reassess["record"],after["record"])
        self.assertEqual(reassess["pending_lineage_revisions"],[])
        self.assertEqual(self.s.history(LINE)[1],e)

    def test_two_local_caches_rolled_back_no_stale_currentness(self):
        a,b=self.two()
        # Both local caches are deliberately reverted to the same earlier,
        # correctly authenticated snapshot. They are never authority inputs.
        import json
        paths=[self.root/"cache1.json",self.root/"cache2.json"]
        for p in paths: p.write_text(json.dumps(b))
        for p in paths: p.write_text(json.dumps(a))
        for p in paths:
            old=json.loads(p.read_text())
            self.assertTrue(verify_event(old,AUTHKEY))
            self.assertFalse(self.s.is_current(old))
        replay=request(self.s,"checkpoint",record=B,inventory=I_B,expected=a)
        self.assertEqual(self.s.submit(replay)["code"],"STALE_OR_REPLAYED_REQUEST")
        self.assertTrue(self.s.is_current(b))
        current=self.s.submit(self.restore_request(a,b,decision="joint",si=SI,operator=OP))
        self.assertTrue(current["accepted"],current)
        self.assertTrue(self.s.is_current(current["event"]))

    def test_ordinary_checkpoint_cannot_silently_restore_detectably_old_content(self):
        a,b=self.two()
        old=selected_record(B,A)
        for action,decision in (("checkpoint","routine"),("uncertain_checkpoint","technical_loss")):
            r=self.s.submit(request(self.s,action,record=old,inventory=I_A,decision=decision))
            self.assertEqual(r["code"],"EXPLICIT_SELECTIVE_RESTORATION_REQUIRED")
        changed_manifest = dict(I_A, extra=secret("extra").hex())
        r=self.s.submit(request(self.s,"checkpoint",record=old,inventory=changed_manifest))
        self.assertEqual(r["code"],"EXPLICIT_SELECTIVE_RESTORATION_REQUIRED")
        self.assertTrue(self.s.is_current(b))

    def test_characterize_authority_store_rollback_outside_fault_model(self):
        # Adverse control: the trusted authority itself is NOT rollback-proof.
        # A whole-authority rollback is outside the declared client fault model.
        first=self.accept("boot",record=A,inventory=I_A)
        saved=self.root/"trusted-old.db";shutil.copyfile(self.s.database,saved)
        latest=self.accept("checkpoint",record=B,inventory=I_B)
        shutil.copyfile(saved,self.s.database)
        self.assertTrue(self.s.is_current(first),"expected adverse result: stale authority appears current")
        self.assertFalse(self.s.is_current(latest))

    def test_unavailable_witness_no_implicit_recreate_or_current_grant(self):
        a,b=self.two()
        req=self.restore_request(a,b,decision="joint",si=SI,operator=OP)
        self.s.database.rename(self.root/"offline.db")
        self.assertFalse(self.s.is_current(b))
        self.assertFalse(self.s.submit(req)["accepted"])
        self.assertFalse(self.s.database.exists())

    def test_two_competing_restores_only_one_commits(self):
        a,b=self.two()
        q=[self.restore_request(a,b,dest=u,decision="joint",si=SI,operator=OP) for u in UNITS[1:]]
        with ThreadPoolExecutor(max_workers=2) as pool:
            decisions=list(pool.map(lambda req:service(self.root).submit(req),q))
        self.assertEqual(sum(r["accepted"] for r in decisions),1,decisions)
        self.assertIn("STALE_OR_REPLAYED_REQUEST",[r["code"] for r in decisions])
        self.assertEqual(self.s.status(LINE)["revision"],3)

    def test_process_exit_boundaries_recover_by_fresh_read(self):
        a,b=self.two()
        q=self.restore_request(a,b,decision="joint",si=SI,operator=OP)
        ctx=multiprocessing.get_context("spawn")
        for stage,exitcode,rev in (("before_commit",71,2),("after_commit",72,3)):
            p=ctx.Process(target=crash,args=(self.root,q,stage));p.start();p.join(10)
            if p.is_alive(): p.kill();p.join();self.fail("crash trial timed out")
            self.assertEqual(p.exitcode,exitcode)
            self.assertEqual(service(self.root).status(LINE)["revision"],rev)
        self.assertEqual(self.s.submit(q)["code"],"STALE_OR_REPLAYED_REQUEST")

    def test_core_mutation_and_authority_record_tampering_are_rejected(self):
        a,b=self.two()
        wrong=selected_record(B,A)
        wrong["immutable_core"]["source_line"]="not the provisioned core"
        r=self.s.submit(request(self.s,"selective_restore",record=cv.seal_record(wrong),
                                selected=a["event_sha256"],inventory=I_A,decision="joint",si=SI,operator=OP))
        self.assertEqual(r["code"],"UNTRUSTED_CORE")
        with sqlite3.connect(self.s.database) as db:
            db.execute("UPDATE events SET body='{}' WHERE revision=2")
        self.assertFalse(self.s.is_current(b))
        self.assertFalse(self.s.submit(request(self.s,"checkpoint",record=B,expected=b))["accepted"])


if __name__=="__main__":
    unittest.main()
