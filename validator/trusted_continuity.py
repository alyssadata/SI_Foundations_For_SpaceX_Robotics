"""Step 02B: local, transactional trusted-continuity research prototype.

Separate from the record-only continuity_validator. The authority authenticates
requests and decisions using domain-separated HMAC-SHA256; this is symmetric
authentication, not public-key signatures. No robot I/O or actuator permission.
See spec/TRUSTED_RUNTIME_SPEC.md for the explicit threat model and limits.
"""
from __future__ import annotations

import copy
import hashlib
import hmac
import re
import secrets
import sqlite3
import time
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Callable, Dict, Mapping, Optional, Tuple

try:
    from . import continuity_validator as cv
except ImportError:
    import continuity_validator as cv

POLICY_ID = "si-foundations-local-trusted-continuity/0.1"
ADMIN = "RECOVERY_ADMIN"
ACTIONS = ("boot", "restore", "checkpoint", "handoff", "recover")
FIELDS = {"authority_id", "line_id", "action", "actor", "destination",
          "expected_revision", "expected_epoch", "expected_state_sha256",
          "nonce", "issued_at", "expires_at", "record"}
HEX = re.compile(r"[0-9a-f]{64}\Z")


class AuthorityError(Exception):
    """Unavailable, inconsistent or untrusted authority storage."""


def _hex(value):
    return isinstance(value, str) and HEX.fullmatch(value) is not None


def _mac(key, domain, body):
    data = (domain + "\0" + cv.canonical_json(body)).encode("utf-8")
    return hmac.new(key, data, hashlib.sha256).hexdigest()


def _verify(key, domain, body, mac):
    return _hex(mac) and hmac.compare_digest(_mac(key, domain, body), mac)


def _key(key):
    if not isinstance(key, bytes) or len(key) < 32:
        raise ValueError("independently provisioned HMAC keys must contain at least 32 bytes")
    return key


@dataclass(frozen=True)
class LineAnchor:
    """Provisioned independently of the boot request, per continuity line."""
    line_id: str
    core_sha256: str
    initial_state_sha256: str
    trajectory_id: str
    operator_id: str
    initial_owner: str

    def __post_init__(self):
        if not all(isinstance(x, str) and x for x in (
                self.line_id, self.trajectory_id, self.operator_id, self.initial_owner)):
            raise ValueError("line, trajectory, operator and owner identifiers must be nonempty")
        if self.initial_owner == ADMIN or not _hex(self.core_sha256) or not _hex(self.initial_state_sha256):
            raise ValueError("invalid independently provisioned anchor")


def make_request(authority_id, line_id, action, actor, expected, record=None,
                 destination=None, now=None, ttl=60, nonce=None):
    """Create a request BODY for signing by externally provisioned participants.

    'expected' is acquired from a verified authority decision or trusted
    provisioning record, never inferred from the new checkpoint.
    """
    now = int(time.time()) if now is None else now
    return {
        "authority_id": authority_id, "line_id": line_id, "action": action,
        "actor": actor, "destination": destination,
        "expected_revision": expected["revision"], "expected_epoch": expected["epoch"],
        "expected_state_sha256": expected["state_sha256"],
        "nonce": nonce or secrets.token_hex(16), "issued_at": now,
        "expires_at": now + ttl, "record": copy.deepcopy(record),
    }


def sign_request(body, actor_key, destination_key=None):
    """Both keys sign the ENTIRE request, including record, epoch and destination."""
    return {"body": copy.deepcopy(body),
            "actor_mac": _mac(_key(actor_key), "request/actor", body),
            "destination_mac": (_mac(_key(destination_key), "request/destination", body)
                                if destination_key is not None else None)}


def verify_receipt(receipt, authority_key):
    """Symmetric receipt verification by a trusted holder of the authority key."""
    try:
        body = {k: v for k, v in receipt.items() if k != "receipt_mac"}
        return _verify(_key(authority_key), "decision", body, receipt.get("receipt_mac"))
    except (AttributeError, TypeError, ValueError, UnicodeError, RecursionError):
        return False


class TrustedAuthority:
    """One simulated local authority; all operations transact on both stores.

    The main store and witness must be independently provisioned, on a trusted
    local filesystem. No implicit database creation on open, no cached grant.
    Credentials remain outside both databases. The optional fault hook is for
    controlled test injection only; it must never be exposed to request input.
    """

    def __init__(self, database, witness, authority_id, authority_key,
                 anchors: Mapping[str, LineAnchor],
                 unit_keys: Mapping[Tuple[str, str], bytes],
                 recovery_keys: Mapping[str, bytes], *,
                 clock: Callable[[], float] = time.time,
                 fault_hook: Optional[Callable[[str], None]] = None):
        self.database = Path(database).resolve()
        self.witness = Path(witness).resolve()
        if self.database == self.witness:
            raise ValueError("main and rollback witness must be distinct files")
        if not isinstance(authority_id, str) or not authority_id:
            raise ValueError("authority_id must be configured")
        self.authority_id = authority_id
        self.authority_key = _key(authority_key)
        self.anchors = dict(anchors)
        self.unit_keys = {k: _key(v) for k, v in unit_keys.items()}
        self.recovery_keys = {k: _key(v) for k, v in recovery_keys.items()}
        if not self.anchors or any(k != a.line_id for k, a in self.anchors.items()):
            raise ValueError("independent line anchors must be configured")
        if len({a.trajectory_id for a in self.anchors.values()}) != len(self.anchors):
            raise ValueError("distinct lines require distinct trajectory IDs")
        if any((line, a.initial_owner) not in self.unit_keys or line not in self.recovery_keys
               for line, a in self.anchors.items()):
            raise ValueError("initial owner and recovery authority must be provisioned per line")
        if any(unit == ADMIN for _, unit in self.unit_keys):
            raise ValueError("reserved recovery actor cannot be a unit")
        keys = [self.authority_key, *self.unit_keys.values(), *self.recovery_keys.values()]
        if len(set(keys)) != len(keys):
            raise ValueError("authority, recovery and per-line unit credentials must be distinct")
        self.clock = clock
        self.fault_hook = fault_hook

    def initialize(self):
        """Explicit trusted provisioning only; refuses to overwrite either store."""
        if self.database.exists() or self.witness.exists():
            raise AuthorityError("refusing to initialize over an existing authority store")
        # Exclusive file creation separates initial provisioning from recovery.
        for path in (self.database, self.witness):
            with path.open("xb"):
                pass
            path.chmod(0o600)
        with self._transaction() as db:
            db.execute("CREATE TABLE main.lines (line TEXT PRIMARY KEY, body TEXT NOT NULL, mac TEXT NOT NULL)")
            db.execute("CREATE TABLE witness.versions (line TEXT PRIMARY KEY, body TEXT NOT NULL, mac TEXT NOT NULL)")
            for line, anchor in self.anchors.items():
                self._save(db, {
                    "authority_id": self.authority_id, "line_id": line,
                    "anchor_sha256": cv.sha256_of(asdict(anchor)), "revision": 0,
                    "epoch": 0, "owner": anchor.initial_owner, "record": None,
                    "latched": False, "used_transfers": [],
                }, insert=True)

    @contextmanager
    def _transaction(self):
        if not self.database.is_file() or not self.witness.is_file():
            raise AuthorityError("authority or rollback witness missing; no implicit bootstrap")
        conn = sqlite3.connect(self.database.as_uri() + "?mode=rw", uri=True,
                               timeout=5, isolation_level=None)
        try:
            conn.execute("ATTACH DATABASE ? AS witness", (self.witness.as_uri() + "?mode=rw",))
            # An attached multi-database transaction uses rollback journals,
            # not WAL. The test scope is a local filesystem with intact files.
            for schema in ("main", "witness"):
                if conn.execute(f"PRAGMA {schema}.journal_mode").fetchone()[0].lower() != "delete":
                    raise AuthorityError("authority requires DELETE rollback-journal mode")
                conn.execute(f"PRAGMA {schema}.synchronous=FULL")
            conn.execute("BEGIN IMMEDIATE")
            yield conn
            conn.execute("COMMIT")
        except BaseException:
            if conn.in_transaction:
                conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def _save(self, db, state, insert=False):
        line = state["line_id"]
        body = cv.canonical_json(state)
        sig = _mac(self.authority_key, "store/main", state)
        witness = {"authority_id": self.authority_id, "line_id": line,
                   "revision": state["revision"], "state_sha256": cv.sha256_of(state)}
        wb = cv.canonical_json(witness)
        ws = _mac(self.authority_key, "store/witness", witness)
        if insert:
            db.execute("INSERT INTO main.lines VALUES (?,?,?)", (line, body, sig))
            db.execute("INSERT INTO witness.versions VALUES (?,?,?)", (line, wb, ws))
        else:
            if db.execute("UPDATE main.lines SET body=?,mac=? WHERE line=?", (body, sig, line)).rowcount != 1:
                raise AuthorityError("missing main state during update")
            if db.execute("UPDATE witness.versions SET body=?,mac=? WHERE line=?", (wb, ws, line)).rowcount != 1:
                raise AuthorityError("missing witness during update")

    def _load(self, db, line):
        anchor = self.anchors.get(line)
        if anchor is None:
            raise AuthorityError("unknown independently provisioned line")
        m = db.execute("SELECT body,mac FROM main.lines WHERE line=?", (line,)).fetchone()
        w = db.execute("SELECT body,mac FROM witness.versions WHERE line=?", (line,)).fetchone()
        if not m or not w:
            raise AuthorityError("missing authority or witness state")
        state, witness = cv.strict_json_loads(m[0]), cv.strict_json_loads(w[0])
        if not _verify(self.authority_key, "store/main", state, m[1]) or not _verify(
                self.authority_key, "store/witness", witness, w[1]):
            raise AuthorityError("authority or witness integrity failed")
        if state["authority_id"] != self.authority_id or state["line_id"] != line or (
                state["anchor_sha256"] != cv.sha256_of(asdict(anchor))):
            raise AuthorityError("store does not match independent authority configuration")
        expected = {"authority_id": self.authority_id, "line_id": line,
                    "revision": state["revision"], "state_sha256": cv.sha256_of(state)}
        if witness != expected:
            raise AuthorityError("authority/witness mismatch: possibly stale or interrupted state")
        return state

    @staticmethod
    def _state_hash(state):
        return cv.state_hash(state["record"]) if state["record"] is not None else None

    def read_status(self, line):
        """Trusted local inspection; does not issue or restore authorization."""
        with self._transaction() as db:
            s = self._load(db, line)
            return {"revision": s["revision"], "epoch": s["epoch"], "owner": s["owner"],
                    "latched": s["latched"], "state_sha256": self._state_hash(s)}

    def _receipt(self, body, state, code, authorized=False, previous=None,
                 evaluation_receipt=None):
        line = body.get("line_id")
        result = {
            "authority_id": self.authority_id, "policy_id": POLICY_ID,
            "line_id": line if isinstance(line, str) else None,
            "action": body.get("action") if isinstance(body.get("action"), str) else None,
            "request_sha256": cv.sha256_of(body) if body else None,
            "authorized": authorized, "code": code,
            "authorized_unit": state["owner"] if authorized and state else None,
            "owner": state["owner"] if state else None,
            "epoch": state["epoch"] if state else None,
            "revision": state["revision"] if state else None,
            "latched": state["latched"] if state else None,
            "state_sha256": self._state_hash(state) if state else None,
            "previous_state_sha256": previous,
            "evaluation_receipt_sha256": evaluation_receipt,
            "issued_at": int(self.clock()),
            "source_line": cv.SOURCE_LINE,
        }
        result["receipt_mac"] = _mac(self.authority_key, "decision", result)
        return result

    def _authenticate(self, envelope):
        if not isinstance(envelope, dict) or set(envelope) != {"body", "actor_mac", "destination_mac"}:
            return None, "INVALID_ENVELOPE"
        b = envelope["body"]
        try:
            cv._check_json_value(b, "request")
            if not isinstance(b, dict) or set(b) != FIELDS:
                return None, "INVALID_REQUEST"
            if b["authority_id"] != self.authority_id:
                return None, "UNKNOWN_AUTHORITY"
            if not isinstance(b["line_id"], str) or b["line_id"] not in self.anchors:
                return None, "UNKNOWN_LINE"
            if b["action"] not in ACTIONS or not isinstance(b["actor"], str):
                return None, "INVALID_REQUEST"
            if any(type(b[k]) is not int or b[k] < 0
                   for k in ("expected_revision", "expected_epoch", "issued_at", "expires_at")):
                return None, "INVALID_REQUEST"
            if b["expected_state_sha256"] is not None and not _hex(b["expected_state_sha256"]):
                return None, "INVALID_REQUEST"
            if not isinstance(b["nonce"], str) or not 16 <= len(b["nonce"]) <= 128:
                return None, "INVALID_REQUEST"
            now = int(self.clock())
            if not (b["issued_at"] <= now < b["expires_at"] <= b["issued_at"] + 300):
                return None, "EXPIRED_OR_INVALID_TIME"
            line, actor, action = b["line_id"], b["actor"], b["action"]
            key = (self.recovery_keys.get(line) if actor == ADMIN and action == "recover"
                   else self.unit_keys.get((line, actor)) if action != "recover" else None)
            if key is None or not _verify(key, "request/actor", b, envelope["actor_mac"]):
                return None, "UNAUTHENTICATED_ACTOR"
            if action in ("handoff", "recover"):
                dest = b["destination"]
                dk = self.unit_keys.get((line, dest)) if isinstance(dest, str) else None
                if dk is None or not _verify(dk, "request/destination", b, envelope["destination_mac"]):
                    return None, "UNAUTHENTICATED_DESTINATION"
            elif b["destination"] is not None or envelope["destination_mac"] is not None:
                return None, "UNEXPECTED_DESTINATION"
        except (cv.InputError, TypeError, ValueError, UnicodeError, RecursionError):
            return None, "INVALID_REQUEST"
        return b, None

    def _validate_record(self, record, anchor):
        """A trusted checkpoint must follow the unchanged record schema and pin."""
        try:
            cv.check_structure(record, "trusted checkpoint")
            if record.get("receipt") != cv.seal_record(record)["receipt"]:
                return "INVALID_RECORD_RECEIPT"
            if cv.core_hash(record) != anchor.core_sha256:
                return "UNTRUSTED_CORE"
            t = record["mutable_trajectory"]
            if (t["trajectory_id"], t["operator_id"]) != (anchor.trajectory_id, anchor.operator_id):
                return "UNTRUSTED_TRAJECTORY"
            tr, nm = record["transition"], record.get("non_merge", {})
            if (tr.get("parallel_instance") or tr.get("violated_invariants") or
                nm.get("overwrites_prior_operator_history") or nm.get("core_mutated_by_operator") or
                any(x != anchor.trajectory_id for x in nm.get("incorporated_trajectory_ids", []))):
                return "IDENTITY_DRIFT"
        except (cv.InputError, TypeError, ValueError, UnicodeError, RecursionError):
            return "INVALID_RECORD"
        return None

    def submit(self, envelope):
        """Authenticate then compare-and-swap; sign grant only AFTER durable commit."""
        # Snapshot caller-owned input before verifying and using it, so mutation
        # after authentication cannot change the transaction's signed body.
        try:
            cv._check_json_value(envelope, "envelope")
            envelope = cv.strict_json_loads(cv.canonical_json(envelope))
        except (cv.InputError, TypeError, ValueError, UnicodeError, RecursionError, RuntimeError):
            return self._receipt({}, None, "INVALID_ENVELOPE")
        body, error = self._authenticate(envelope)
        if error:
            return self._receipt({}, None, error)
        state = None
        previous = None
        try:
            with self._transaction() as db:
                state = self._load(db, body["line_id"])
                previous = self._state_hash(state)
                # Recheck expiration *inside* the serialized transaction.
                if int(self.clock()) >= body["expires_at"]:
                    return self._receipt(body, None, "EXPIRED_OR_INVALID_TIME")
                if (body["expected_revision"], body["expected_epoch"], body["expected_state_sha256"]) != (
                        state["revision"], state["epoch"], previous):
                    return self._receipt(body, state, "STALE_OR_REPLAYED_REQUEST", previous=previous)
                state, code, authorized, changed, ev = self._apply(body, state)
                if changed:
                    state["revision"] += 1
                    self._save(db, state)
                    if self.fault_hook:
                        self.fault_hook("before_commit")
            if changed and self.fault_hook:
                self.fault_hook("after_commit")
            return self._receipt(body, state, code, authorized, previous, ev)
        except (AuthorityError, sqlite3.Error, OSError, cv.InputError, KeyError,
                TypeError, ValueError, UnicodeError, RecursionError, RuntimeError):
            # No possibly stale row or positive authorization escapes failure.
            return self._receipt(body, None, "AUTHORITY_UNAVAILABLE_OR_UNTRUSTED")

    def _apply(self, b, s):
        action, actor, dest, rec = b["action"], b["actor"], b["destination"], b["record"]
        anchor = self.anchors[b["line_id"]]
        def deny(code):
            return s, code, False, False, None
        def latch(code, ev=None):
            s["latched"] = True
            return s, code, False, True, ev
        if action != "recover" and actor != s["owner"]:
            return deny("NOT_CURRENT_OWNER")
        if s["latched"] and action != "recover":
            return deny("DRIFT_LATCHED")
        if action == "boot":
            if s["record"] is not None:
                return deny("ALREADY_BOOTSTRAPPED")
            err = self._validate_record(rec, anchor)
            if err:
                # Invalid first boot must never manufacture an accepted anchor.
                return deny(err)
            if cv.state_hash(rec) != anchor.initial_state_sha256 or (
                    rec["mutable_trajectory"]["embodiment_unit_id"] != s["owner"]):
                return deny("UNTRUSTED_INITIAL_CHECKPOINT")
            s["record"] = rec
            return s, "ANCHORED", True, True, None
        if s["record"] is None:
            return deny("NOT_BOOTSTRAPPED")
        if action in ("restore", "recover"):
            if action == "recover" and (dest != s["owner"] or not s["latched"]):
                return deny("RECOVERY_NOT_AUTHORIZED_FOR_STATE")
            err = self._validate_record(rec, anchor)
            if err or cv.canonical_json(rec) != cv.canonical_json(s["record"]):
                return deny("RECOVERY_OR_RESTORE_CHECKPOINT_MISMATCH")
            if action == "recover":
                s["latched"] = False
                s["epoch"] += 1  # fence pre-recovery approvals
                return s, "RECOVERED", True, True, None
            return s, "RESTORED", True, True, None
        err = self._validate_record(rec, anchor)
        if err:
            return latch(err)
        traj = rec["mutable_trajectory"]
        if action == "checkpoint":
            if cv.canonical_json(rec) == cv.canonical_json(s["record"]):
                return s, "DUPLICATE_CHECKPOINT", True, True, None
            if traj["embodiment_unit_id"] != s["owner"]:
                return latch("HANDOFF_REQUIRED")
            if rec["transition"].get("handoff_lock") or rec["transition"]["transition_type"] == "hardware_swap":
                return latch("HANDOFF_REQUIRED")
        else:  # handoff
            if dest == actor or traj["embodiment_unit_id"] != dest:
                return deny("DESTINATION_MISMATCH")
            lock = rec["transition"].get("handoff_lock")
            if rec["transition"]["transition_type"] != "hardware_swap" or not lock or (
                    lock["released_unit_id"], lock["accepted_unit_id"]) != (actor, dest):
                return deny("INVALID_HANDOFF_RECORD")
            if lock["lock_id"] in s["used_transfers"]:
                return deny("TRANSFER_ID_ALREADY_CONSUMED")
        # No intermediate embodiment change in trusted mode, even across a blackout.
        if rec["transition"]["transition_type"] == "blackout_reconciliation" and any(
                link.get("embodiment_unit_id") != s["owner"]
                for link in rec["transition"].get("offline_chain", [])):
            return latch("UNVERIFIED_OFFLINE_EMBODIMENT")
        ev = cv.evaluate(s["record"], rec)
        digest = ev["receipt_sha256"]
        if ev["verdict"] != cv.VALID_CONTINUATION:
            return latch(ev["verdict"], digest)
        if action == "handoff":
            s["used_transfers"].append(rec["transition"]["handoff_lock"]["lock_id"])
            s["owner"] = dest
            s["epoch"] += 1
        s["record"] = rec
        return s, "AUTHORIZED_HANDOFF" if action == "handoff" else "VALID_CONTINUATION", True, True, digest

    def is_current(self, receipt):
        """Advisory fresh ownership check, not a lease or physical interlock.

        A past successful receipt is historical evidence. No permission is
        cached; downstream fencing/physical actuation is outside this prototype.
        """
        try:
            if not verify_receipt(receipt, self.authority_key) or not receipt["authorized"]:
                return False
            if receipt["authority_id"] != self.authority_id or receipt["policy_id"] != POLICY_ID:
                return False
            with self._transaction() as db:
                state = self._load(db, receipt["line_id"])
                return not state["latched"] and state["record"] is not None and (
                    receipt["revision"], receipt["epoch"], receipt["authorized_unit"], receipt["state_sha256"]
                ) == (state["revision"], state["epoch"], state["owner"], self._state_hash(state))
        except (AuthorityError, sqlite3.Error, OSError, cv.InputError, KeyError,
                TypeError, ValueError, UnicodeError, RecursionError):
            return False
