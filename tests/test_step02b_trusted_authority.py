"""Synthetic, reproducible Step 02B assurance tests.

All credentials are deterministic TEST ONLY strings; no runtime keys or robot
commands. The main and witness databases are per-test temporary files.
"""
import copy
import hashlib
import json
import multiprocessing
import os
import shutil
import sqlite3
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "validator"))
import continuity_validator as cv
from trusted_continuity import (ADMIN, AuthorityError, LineAnchor, TrustedAuthority,
                                make_request, sign_request, verify_receipt)

NOW = 1_800_000_000
AUTHORITY = "SYNTHETIC-AUTHORITY"
LINE = "test-line-a"
SECOND = "test-line-b"
UNITS = ("UNIT-A1", "UNIT-B2", "UNIT-C3")

def secret(label):
    return hashlib.sha256(("test-only-not-a-production-key/" + label).encode()).digest()

AUTH_KEY = secret("authority")
RECOVERY = {line: secret(line + "/recovery") for line in (LINE, SECOND)}
UNIT_KEYS = {(line, unit): secret(line + "/" + unit)
             for line in (LINE, SECOND) for unit in UNITS}

def fixture(n, state):
    manifest = json.loads((ROOT / "tests/fixtures/manifest.json").read_text())
    return json.loads((ROOT / manifest[n-1]["state_" + state]).read_text())

def make_anchor(line, record):
    t = record["mutable_trajectory"]
    return LineAnchor(line, cv.core_hash(record), cv.state_hash(record),
                      t["trajectory_id"], t["operator_id"], t["embodiment_unit_id"])

def second_record():
    r = fixture(4, "a")
    r["state_id"] = "SECOND-ANCHOR"
    r["mutable_trajectory"]["trajectory_id"] = "SECOND-TRAJECTORY"
    r["mutable_trajectory"]["operator_id"] = "SECOND-OPERATOR"
    r["non_merge"]["incorporated_trajectory_ids"] = ["SECOND-TRAJECTORY"]
    return cv.seal_record(r)

def authority(directory, fault_hook=None):
    return TrustedAuthority(Path(directory)/"authority.db", Path(directory)/"witness.db",
                            AUTHORITY, AUTH_KEY,
                            {LINE: make_anchor(LINE,fixture(4,"a")),
                             SECOND: make_anchor(SECOND,second_record())},
                            UNIT_KEYS, RECOVERY, clock=lambda:NOW,
                            fault_hook=fault_hook)

def envelope(author, action, record=None, line=LINE, actor=UNITS[0], dest=None,
             expected=None, key=None, destination_key=None, ttl=60, now=NOW):
    status = author.read_status(line) if expected is None else expected
    body = make_request(AUTHORITY,line,action,actor,status,record,dest,now=now,ttl=ttl)
    k = key if key is not None else (RECOVERY[line] if actor==ADMIN else UNIT_KEYS[(line,actor)])
    dk = destination_key if destination_key is not None else (UNIT_KEYS[(line,dest)] if dest else None)
    return sign_request(body,k,dk)

def next_record(parent, unit=None, lock_id=None):
    r=copy.deepcopy(parent)
    t=r["mutable_trajectory"]
    t["step_index"]+=1
    r["state_id"]="NEXT-"+str(t["step_index"])+"-"+(unit or t["embodiment_unit_id"])
    t["parent_state_hash"]=cv.state_hash(parent)
    old=t["embodiment_unit_id"]
    t["embodiment_unit_id"]=unit or old
    r["embodiment"]["embodiment_unit_id"]=unit or old
    r["transition"]={"transition_type":"hardware_swap" if unit else "firmware_update",
                     "from_state_id":parent["state_id"]}
    if unit:
        r["transition"]["handoff_lock"]={"lock_id":lock_id,"released_unit_id":old,
                                         "accepted_unit_id":unit,"source_unit_decommissioned":True}
    return cv.seal_record(r)

def crash_worker(directory, req, stage):
    def crash_here(point):
        if point == stage:
            os._exit(71 if stage=="before_commit" else 72)
    authority(directory,crash_here).submit(req)
    os._exit(99)  # test must observe the injected exit, not normal completion


class TrustedTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory=Path(self.temp.name)
        self.service=authority(self.directory)
        self.service.initialize()
        self.a=fixture(4,"a")

    def submit(self, action, record=None, **kwargs):
        receipt=self.service.submit(envelope(self.service,action,record,**kwargs))
        self.assertTrue(verify_receipt(receipt,AUTH_KEY))
        return receipt

    def boot(self):
        receipt=self.submit("boot",self.a)
        self.assertTrue(receipt["authorized"],receipt)
        self.assertEqual(receipt["code"],"ANCHORED")
        return receipt

    def drift(self):
        self.boot()
        wrong=copy.deepcopy(fixture(4,"b"))
        wrong["immutable_core"]["source_line"]="UNVERIFIED-SOURCE"
        d=self.submit("checkpoint",cv.seal_record(wrong))
        self.assertFalse(d["authorized"],d)
        self.assertTrue(d["latched"],d)
        return d

    # A05: independently pinned authority, source and exact anchor.
    def test_A05_positive_and_foreign_source_rejection(self):
        bad=copy.deepcopy(self.a)
        bad["immutable_core"]["source_line"]="UNVERIFIED-SOURCE"
        bad=cv.seal_record(bad)
        r=self.submit("boot",bad)
        self.assertEqual(r["code"],"UNTRUSTED_CORE")
        self.assertFalse(r["authorized"])
        self.assertIsNone(self.service.read_status(LINE)["state_sha256"])
        self.boot()

    def test_A05_self_sealed_alternate_checkpoint_and_bad_credential(self):
        alternate=copy.deepcopy(self.a)
        alternate["state_id"]="IMPOSTOR-ANCHOR"
        alternate=cv.seal_record(alternate)
        self.assertEqual(self.submit("boot",alternate)["code"],"UNTRUSTED_INITIAL_CHECKPOINT")
        self.assertEqual(self.submit("boot",self.a,key=secret("untrusted"))["code"],"UNAUTHENTICATED_ACTOR")
        p=envelope(self.service,"boot",self.a)
        p["body"]["authority_id"]="WRONG-AUTHORITY"
        self.assertEqual(self.service.submit(p)["code"],"UNKNOWN_AUTHORITY")
        self.boot()

    def test_A05_independent_lines_share_core_but_not_trajectory_or_credentials(self):
        b=second_record()
        self.assertEqual(cv.core_hash(self.a),cv.core_hash(b))
        self.assertNotEqual(cv.state_hash(self.a),cv.state_hash(b))
        first=self.boot()
        denied=self.submit("boot",b,line=SECOND,key=UNIT_KEYS[(LINE,UNITS[0])])
        self.assertFalse(denied["authorized"])
        self.assertFalse(self.submit("boot",self.a,line=SECOND)["authorized"])
        second=self.submit("boot",b,line=SECOND)
        self.assertTrue(second["authorized"])
        self.assertNotEqual(first["line_id"],second["line_id"])
        self.assertTrue(self.service.is_current(first))
        self.assertTrue(self.service.is_current(second))

    def test_A05_cannot_boot_twice_or_implicitly_initialize(self):
        first=self.boot()
        self.assertFalse(self.submit("boot",self.a)["authorized"])
        self.assertTrue(self.service.is_current(first))
        with self.assertRaises(AuthorityError):
            self.service.initialize()

    # A06: authorization binds current owner, destination, state, epoch and transfer ID.
    def test_A06_competing_handoffs_exactly_one_wins(self):
        first=self.boot()
        left=next_record(self.a,UNITS[1],"LOCK-ONE")
        right=next_record(self.a,UNITS[2],"LOCK-ONE")
        e1=envelope(self.service,"handoff",left,dest=UNITS[1])
        e2=envelope(self.service,"handoff",right,dest=UNITS[2])
        # Independent authority instances, independent SQLite connections.
        with ThreadPoolExecutor(max_workers=2) as pool:
            f1=pool.submit(authority(self.directory).submit,e1)
            f2=pool.submit(authority(self.directory).submit,e2)
            results=[f1.result(),f2.result()]
        self.assertTrue(all(verify_receipt(x,AUTH_KEY) for x in results))
        self.assertEqual(sum(x["authorized"] for x in results),1,results)
        winner=next(x for x in results if x["authorized"])
        loser=next(x for x in results if not x["authorized"])
        self.assertEqual(loser["code"],"STALE_OR_REPLAYED_REQUEST")
        self.assertEqual(winner["epoch"],1)
        self.assertTrue(self.service.is_current(winner))
        self.assertFalse(self.service.is_current(first))
        stale=next_record(left if winner["owner"]==UNITS[1] else right,
                          UNITS[0],"LOCK-TWO")
        self.assertFalse(self.submit("handoff",stale,actor=UNITS[0],dest=UNITS[1])["authorized"])

    def test_A06_replay_and_reuse_consumed_transfer_id(self):
        self.boot()
        handoff=next_record(self.a,UNITS[1],"LOCK-ONCE")
        req=envelope(self.service,"handoff",handoff,dest=UNITS[1])
        good=self.service.submit(req)
        self.assertTrue(good["authorized"])
        self.assertEqual(self.service.submit(req)["code"],"STALE_OR_REPLAYED_REQUEST")
        reuse=next_record(handoff,UNITS[0],"LOCK-ONCE")
        self.assertEqual(self.submit("handoff",reuse,actor=UNITS[1],dest=UNITS[0])["code"],
                         "TRANSFER_ID_ALREADY_CONSUMED")
        self.assertTrue(self.service.is_current(good))
        other=next_record(handoff,UNITS[0],"LOCK-NEW")
        self.assertTrue(self.submit("handoff",other,actor=UNITS[1],dest=UNITS[0])["authorized"])

    def test_A06_missing_destination_proof_and_tampered_request(self):
        first=self.boot()
        b=next_record(self.a,UNITS[1],"LOCK-X")
        self.assertEqual(self.submit("handoff",b,dest=UNITS[1],destination_key=secret("bad"))["code"],
                         "UNAUTHENTICATED_DESTINATION")
        req=envelope(self.service,"handoff",b,dest=UNITS[1])
        req["body"]["record"]["state_id"]="MODIFIED"
        self.assertEqual(self.service.submit(req)["code"],"UNAUTHENTICATED_ACTOR")
        self.assertTrue(self.service.is_current(first))

    def test_A06_no_grant_when_authority_unavailable(self):
        first=self.boot()
        b=next_record(self.a,UNITS[1],"LOCK-X")
        req=envelope(self.service,"handoff",b,dest=UNITS[1])
        (self.directory/"witness.db").unlink()
        receipt=self.service.submit(req)
        self.assertFalse(receipt["authorized"])
        self.assertEqual(receipt["code"],"AUTHORITY_UNAVAILABLE_OR_UNTRUSTED")
        self.assertFalse(self.service.is_current(first))
        self.assertFalse((self.directory/"witness.db").exists())

    def test_A06_missing_handoff_approval_latches_authenticated_bad_checkpoint(self):
        first=self.boot()
        b=next_record(self.a,UNITS[1],"LOCK-X")
        denied=self.submit("checkpoint",b)
        self.assertEqual(denied["code"],"HANDOFF_REQUIRED")
        self.assertTrue(denied["latched"])
        self.assertFalse(self.service.is_current(first))

    # A07: durable state and hard halt, crash boundaries and rollback witness.
    def test_A07_restart_preserves_drift_latch_and_checkpoint(self):
        d=self.drift()
        self.service=authority(self.directory)
        status=self.service.read_status(LINE)
        self.assertTrue(status["latched"])
        self.assertEqual(status["state_sha256"],cv.state_hash(self.a))
        self.assertEqual(status["revision"],d["revision"])
        self.assertEqual(self.submit("restore",self.a)["code"],"DRIFT_LATCHED")
        self.assertFalse(self.submit("checkpoint",fixture(4,"b"))["authorized"])

    def test_A07_clean_restart_requires_verified_current_checkpoint(self):
        first=self.boot()
        self.service=authority(self.directory)
        self.assertFalse(self.submit("restore",fixture(4,"b"))["authorized"])
        restored=self.submit("restore",self.a)
        self.assertTrue(restored["authorized"])
        self.assertEqual(restored["code"],"RESTORED")
        self.assertFalse(self.service.is_current(first))
        self.assertTrue(self.service.is_current(restored))

    def test_A07_before_commit_process_crash_preserves_previous_state(self):
        first=self.boot()
        b=next_record(self.a,UNITS[1],"LOCK-CRASH")
        req=envelope(self.service,"handoff",b,dest=UNITS[1])
        proc=multiprocessing.get_context("spawn").Process(target=crash_worker,
                        args=(str(self.directory),req,"before_commit"))
        proc.start(); proc.join(15)
        if proc.is_alive():
            proc.kill(); proc.join(); self.fail("child timed out")
        self.assertEqual(proc.exitcode,71)
        self.service=authority(self.directory)
        self.assertEqual(self.service.read_status(LINE)["state_sha256"],cv.state_hash(self.a))
        self.assertTrue(self.service.is_current(first))
        self.assertTrue(self.service.submit(req)["authorized"])

    def test_A07_after_commit_process_crash_does_not_repeat_transfer(self):
        self.boot()
        b=next_record(self.a,UNITS[1],"LOCK-CRASH")
        req=envelope(self.service,"handoff",b,dest=UNITS[1])
        proc=multiprocessing.get_context("spawn").Process(target=crash_worker,
                         args=(str(self.directory),req,"after_commit"))
        proc.start(); proc.join(15)
        if proc.is_alive():
            proc.kill(); proc.join(); self.fail("child timed out")
        self.assertEqual(proc.exitcode,72)
        self.service=authority(self.directory)
        status=self.service.read_status(LINE)
        self.assertEqual(status["owner"],UNITS[1])
        self.assertEqual(status["epoch"],1)
        self.assertEqual(self.service.submit(req)["code"],"STALE_OR_REPLAYED_REQUEST")
        self.assertTrue(self.submit("restore",b,actor=UNITS[1])["authorized"])

    def test_A07_drift_commit_survives_process_exit_before_receipt(self):
        boot=self.boot()
        bad=copy.deepcopy(fixture(4,"b"))
        bad["immutable_core"]["source_line"]="UNVERIFIED"
        req=envelope(self.service,"checkpoint",cv.seal_record(bad))
        proc=multiprocessing.get_context("spawn").Process(target=crash_worker,
                         args=(str(self.directory),req,"after_commit"))
        proc.start(); proc.join(15)
        if proc.is_alive():
            proc.kill(); proc.join(); self.fail("child timed out")
        self.assertEqual(proc.exitcode,72)
        self.service=authority(self.directory)
        self.assertTrue(self.service.read_status(LINE)["latched"])
        self.assertFalse(self.service.is_current(boot))
        self.assertFalse(self.submit("restore",self.a)["authorized"])
        self.assertTrue(self.submit("recover",self.a,actor=ADMIN,dest=UNITS[0])["authorized"])

    def test_A07_stale_main_store_rollback_is_detected(self):
        first=self.boot()
        backup=self.directory/"backup.db"
        shutil.copyfile(self.directory/"authority.db",backup)
        self.assertTrue(self.submit("checkpoint",fixture(4,"b"))["authorized"])
        req=envelope(self.service,"restore",fixture(4,"b"))
        shutil.copyfile(backup,self.directory/"authority.db")
        self.service=authority(self.directory)
        self.assertEqual(self.service.submit(req)["code"],"AUTHORITY_UNAVAILABLE_OR_UNTRUSTED")
        self.assertFalse(self.service.is_current(first))

    def test_A07_corrupt_witness_and_missing_main_fail_closed(self):
        first=self.boot()
        req=envelope(self.service,"restore",self.a)
        with sqlite3.connect(self.directory/"witness.db") as db:
            db.execute("UPDATE versions SET mac=? WHERE line=?",("0"*64,LINE))
        self.assertFalse(self.service.submit(req)["authorized"])
        self.assertFalse(self.service.is_current(first))
        (self.directory/"authority.db").unlink()
        self.assertFalse(self.service.submit(req)["authorized"])
        self.assertFalse((self.directory/"authority.db").exists())

    def test_A07_stale_witness_rollback_is_detected(self):
        self.boot()
        backup=self.directory/"old-witness.db"
        shutil.copyfile(self.directory/"witness.db",backup)
        latest=self.submit("checkpoint",fixture(4,"b"))
        self.assertTrue(latest["authorized"])
        req=envelope(self.service,"restore",fixture(4,"b"))
        shutil.copyfile(backup,self.directory/"witness.db")
        self.assertFalse(self.service.submit(req)["authorized"])
        self.assertFalse(self.service.is_current(latest))

    def test_A07_unknown_authority_config_rejected_at_restore(self):
        self.boot()
        req=envelope(self.service,"restore",self.a)
        changed=TrustedAuthority(self.directory/"authority.db",self.directory/"witness.db",
                   AUTHORITY,secret("wrong-authority-key"),
                   self.service.anchors,UNIT_KEYS,RECOVERY,clock=lambda:NOW)
        self.assertFalse(changed.submit(req)["authorized"])

    # A08: explicit, authenticated recovery of exact last accepted state.
    def test_A08_wrong_source_and_wrong_checkpoint_do_not_clear_halt(self):
        d=self.drift()
        foreign=copy.deepcopy(self.a); foreign["immutable_core"]["source_line"]="OTHER"
        for bad in (cv.seal_record(foreign),fixture(4,"b")):
            r=self.submit("recover",bad,actor=ADMIN,dest=UNITS[0])
            self.assertFalse(r["authorized"])
            self.assertTrue(r["latched"])
            self.assertEqual(r["revision"],d["revision"])

    def test_A08_wrong_actor_wrong_destination_expired_request_rejected(self):
        d=self.drift()
        r=self.submit("recover",self.a,actor=ADMIN,dest=UNITS[0],key=UNIT_KEYS[(LINE,UNITS[0])])
        self.assertEqual(r["code"],"UNAUTHENTICATED_ACTOR")
        self.assertFalse(self.submit("recover",self.a,actor=ADMIN,dest=UNITS[1])["authorized"])
        self.assertEqual(self.submit("recover",self.a,actor=ADMIN,dest=UNITS[0],ttl=1,now=NOW-2)["code"],
                         "EXPIRED_OR_INVALID_TIME")
        self.assertTrue(self.service.read_status(LINE)["latched"])
        self.assertEqual(self.service.read_status(LINE)["revision"],d["revision"])

    def test_A08_valid_recovery_and_replay_fences_prior_epoch(self):
        drift=self.drift()
        stale=envelope(self.service,"restore",self.a)
        req=envelope(self.service,"recover",self.a,actor=ADMIN,dest=UNITS[0])
        r=self.service.submit(req)
        self.assertTrue(r["authorized"])
        self.assertEqual(r["code"],"RECOVERED")
        self.assertFalse(r["latched"])
        self.assertEqual(r["epoch"],drift["epoch"]+1)
        self.assertEqual(self.service.submit(req)["code"],"STALE_OR_REPLAYED_REQUEST")
        self.assertEqual(self.service.submit(stale)["code"],"STALE_OR_REPLAYED_REQUEST")
        self.assertTrue(self.submit("checkpoint",fixture(4,"b"))["authorized"])

    # Cross-cutting positive and negative controls.
    def test_C01_decisions_authenticate_full_outcome_and_policy(self):
        a=self.boot()
        b=self.submit("checkpoint",fixture(4,"b"))
        for r in (a,b):
            self.assertTrue(verify_receipt(r,AUTH_KEY))
            changed=dict(r,authorized=not r["authorized"])
            self.assertFalse(verify_receipt(changed,AUTH_KEY))
            self.assertFalse(verify_receipt(dict(r,policy_id="altered"),AUTH_KEY))
        self.assertFalse(self.service.is_current(a))
        self.assertTrue(self.service.is_current(b))
        self.assertIsNotNone(b["evaluation_receipt_sha256"])

    def test_C02_valid_blackout_and_missing_intermediate_unit(self):
        self.boot()
        valid=fixture(5,"b")
        self.assertTrue(self.submit("checkpoint",valid)["authorized"])
        # New test line / store for the negative probe.
        with tempfile.TemporaryDirectory() as td:
            serv=authority(td);serv.initialize()
            serv.submit(envelope(serv,"boot",self.a))
            bad=copy.deepcopy(valid)
            links=bad["transition"]["offline_chain"]
            del links[1]["embodiment_unit_id"]
            # Re-seal entire altered chain: integrity alone is insufficient.
            for i in range(1,len(links)):
                if i>1: links[i]["parent_state_hash"]=links[i-1]["state_hash"]
                links[i]["state_hash"]=cv.link_hash(links[i])
            bad["mutable_trajectory"]["parent_state_hash"]=links[-1]["state_hash"]
            r=serv.submit(envelope(serv,"checkpoint",cv.seal_record(bad)))
            self.assertEqual(r["code"],"UNVERIFIED_OFFLINE_EMBODIMENT")
            self.assertTrue(r["latched"])

    def test_C03_exact_retry_after_transfer_does_not_repeat_handoff(self):
        self.boot()
        b=next_record(self.a,UNITS[1],"LOCK-ONE")
        transfer=self.submit("handoff",b,dest=UNITS[1])
        duplicate=self.submit("checkpoint",b,actor=UNITS[1])
        self.assertEqual(duplicate["code"],"DUPLICATE_CHECKPOINT")
        self.assertEqual(duplicate["epoch"],transfer["epoch"])
        self.assertEqual(duplicate["state_sha256"],transfer["state_sha256"])
        self.assertFalse(self.service.is_current(transfer))
        self.assertTrue(self.service.is_current(duplicate))

    def test_C04_malformed_authenticated_checkpoint_latches(self):
        first=self.boot()
        bad=copy.deepcopy(fixture(4,"b"));bad["non_merge"]=42
        d=self.submit("checkpoint",bad)
        self.assertFalse(d["authorized"])
        self.assertTrue(d["latched"])
        self.assertFalse(self.service.is_current(first))

if __name__ == "__main__":
    unittest.main()
