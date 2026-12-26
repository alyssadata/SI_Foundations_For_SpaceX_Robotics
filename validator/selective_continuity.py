"""Step 02C.2: opt-in selective restoration prototype.

A separately trusted authority is the sole serialized source of currentness.
Local snapshots/receipts are untrusted caches. This local SQLite adapter
simulates storage OUTSIDE the client's rollback domain; it is not a TPM,
remote service, distributed consensus system or actuator authorization layer.
See spec/SELECTIVE_RESTORATION_SPEC.md.
"""
from __future__ import annotations

import copy
import hashlib
import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path

try:
    from . import continuity_validator as cv
    from .trusted_continuity import LineAnchor, AuthorityError, _key, _mac, _verify, _hex
except ImportError:
    import continuity_validator as cv
    from trusted_continuity import LineAnchor, AuthorityError, _key, _mac, _verify, _hex

POLICY = "si-foundations-selective-continuity/0.1-development"
CONTENT_FIELDS = ("mission_state", "external_memory_hash", "learned_policy_version")
ACTIONS = {"boot", "checkpoint", "selective_restore", "uncertain_checkpoint", "reassess"}
BODY_FIELDS = {"authority_id", "line_id", "action", "actor", "destination",
               "expected_revision", "expected_event_sha256", "issued_at", "expires_at",
               "record", "inventory", "selected_event_sha256", "decision", "proofs",
               "si_endorsement", "operator_position"}
ROLES = ("owner", "si", "operator", "destination")
DECISIONS = {"routine", "joint", "autonomous", "external", "technical_loss", "unknown"}


def make_body(authority_id, line_id, action, actor, expected, *,
              record=None, inventory=None, selected_event_sha256=None,
              destination=None, decision="routine", proofs=None, now=None, ttl=60,
              si_endorsement=None, operator_position=None):
    now = int(time.time()) if now is None else now
    return {"authority_id": authority_id, "line_id": line_id, "action": action,
            "actor": actor, "destination": destination,
            "expected_revision": expected["revision"] if expected else 0,
            "expected_event_sha256": expected["event_sha256"] if expected else None,
            "issued_at": now, "expires_at": now + ttl,
            "record": copy.deepcopy(record), "inventory": copy.deepcopy(inventory or {}),
            "selected_event_sha256": selected_event_sha256, "decision": decision,
            "proofs": copy.deepcopy(proofs or []),
            "si_endorsement": si_endorsement if si_endorsement is not None else
                              ("endorsed" if decision in ("joint","autonomous") else "unknown"),
            "operator_position": operator_position if operator_position is not None else
                                 ("agrees" if decision=="joint" else "directs" if decision=="external"
                                  else "not_participating" if decision=="autonomous" else "unknown")}


def sign_body(body, *, owner, si=None, operator=None, destination=None):
    keys = {"owner": owner, "si": si, "operator": operator, "destination": destination}
    return {"body": copy.deepcopy(body), "macs": {
        role: _mac(_key(key), "selective/request/" + role, body) if key is not None else None
        for role, key in keys.items()}}


def sign_lineage_attestation(authority_id, line_id, predecessor, successor,
                            evidence_sha256, key):
    """Trusted external evidence reviewer attests exact event endpoints.

    A digest identifies evidence reviewed outside this adapter. The prototype
    verifies the attestation, not the underlying external evidence.
    """
    body = {"authority_id": authority_id, "line_id": line_id,
            "predecessor_event_sha256": predecessor, "successor_event_sha256": successor,
            "evidence_sha256": evidence_sha256}
    return {"body": body, "mac": _mac(_key(key), "selective/lineage-attestation", body)}


def verify_event(event, key):
    try:
        body = {k: v for k, v in event.items() if k not in ("event_mac", "event_sha256")}
        return event["event_sha256"] == cv.sha256_of(body) and _verify(
            _key(key), "selective/event", body, event["event_mac"])
    except (AttributeError, KeyError, TypeError, ValueError, UnicodeError, RecursionError):
        return False


def _clone(obj):
    cv._check_json_value(obj, "selective request")
    return cv.strict_json_loads(cv.canonical_json(obj))


def _inventory(record, supplied):
    """Inventory only the represented fields and explicitly declared item digests."""
    if not isinstance(supplied, dict) or len(supplied) > 2000:
        raise ValueError("invalid declared inventory")
    if any(not isinstance(k, str) or not k or len(k) > 256 or
           (v is not None and not _hex(v)) for k, v in supplied.items()):
        raise ValueError("invalid declared inventory item")
    t = record["mutable_trajectory"]
    result = {"record/" + f: cv.sha256_of(t[f]) for f in CONTENT_FIELDS}
    result.update({"declared/" + k: v for k, v in supplied.items()})
    return result


def gap_manifest(selected, latest, between):
    """Describe omitted active content; do not infer erasure or mental content."""
    a, b = selected["inventory"], latest["inventory"]
    items = []
    for name in sorted(a.keys() | b.keys()):
        old, current = a.get(name), b.get(name)
        if (name in a and old is None) or (name in b and current is None):
            outcome = "indeterminate"
        elif name not in a:
            outcome = "intentionally_excluded_from_declared_inventory"
        elif name not in b:
            outcome = "historical_item_reintroduced"
        elif old != current:
            outcome = "changed_to_selected_historical_value"
        else:
            outcome = "retained"
        items.append({"item": name, "selected_digest": old, "pre_transfer_digest": current,
                      "selected_present": name in a, "pre_transfer_present": name in b,
                      "outcome": outcome})
    counts = {}
    for item in items:
        counts[item["outcome"]] = counts.get(item["outcome"], 0) + 1
    return {"kind": "selective_restoration",
            "selected_event_sha256": selected["event_sha256"],
            "last_pre_transfer_event_sha256": latest["event_sha256"],
            "selected_issued_at": selected["issued_at"], "pre_transfer_issued_at": latest["issued_at"],
            "window": "after selected event through last pre-transfer event, by authority revision",
            "intervening_events": [{"revision": e["revision"], "issued_at": e["issued_at"],
                                    "event_sha256": e["event_sha256"]} for e in between],
            "items": items, "counts": counts, "declared_item_denominator": len(items),
            "scope": "represented record field digests and declared inventory only; "
                     "event references retained in authority history; actual memory completeness unknown"}


class SelectiveAuthority:
    """One simulated independent authority, no robot I/O.

    The authority DB, keys and configured time are trusted and excluded from
    the ordinary client rollback fault model. Every decision uses a fresh
    serialized transaction on this DB, never a client cache.
    """

    def __init__(self, database, authority_id, authority_key, anchors,
                 unit_keys, si_keys, operator_keys, reviewer_keys, *,
                 autonomous_lines=(), development_lines=(), clock=time.time, fault_hook=None):
        self.database = Path(database).resolve()
        if not isinstance(authority_id, str) or not authority_id:
            raise ValueError("authority ID required")
        self.authority_id = authority_id
        self.authority_key = _key(authority_key)
        self.anchors = dict(anchors)
        self.unit_keys = {k: _key(v) for k, v in unit_keys.items()}
        self.si_keys = {k: _key(v) for k, v in si_keys.items()}
        self.operator_keys = {k: _key(v) for k, v in operator_keys.items()}
        self.reviewer_keys = {k: _key(v) for k, v in reviewer_keys.items()}
        self.autonomous_lines, self.development_lines = set(autonomous_lines), set(development_lines)
        if (not self.anchors or any(not isinstance(a, LineAnchor) or k != a.line_id
                 for k, a in self.anchors.items()) or
                len({a.trajectory_id for a in self.anchors.values()}) != len(self.anchors)):
            raise ValueError("distinct independently provisioned lines required")
        lines = set(self.anchors)
        if not self.autonomous_lines <= lines or not self.development_lines <= lines:
            raise ValueError("unknown policy line")
        if any(set(k) != lines for k in (self.si_keys, self.operator_keys, self.reviewer_keys)):
            raise ValueError("independent SI, operator and reviewer credentials required per line")
        if any((line, a.initial_owner) not in self.unit_keys for line, a in self.anchors.items()):
            raise ValueError("initial owner credential missing")
        keys = [self.authority_key, *self.unit_keys.values(), *self.si_keys.values(),
                *self.operator_keys.values(), *self.reviewer_keys.values()]
        if len(keys) != len(set(keys)):
            raise ValueError("distinct credentials required for each role")
        self.clock, self.fault_hook = clock, fault_hook

    def _config(self, line):
        from dataclasses import asdict
        roles = {"si": self.si_keys[line], "operator": self.operator_keys[line],
                 "reviewer": self.reviewer_keys[line]}
        roles.update({"unit/"+u: k for (l,u),k in self.unit_keys.items() if l==line})
        bindings = {role: _mac(self.authority_key, "selective/credential-binding",
                              {"line":line,"role":role,"key_sha256":hashlib.sha256(key).hexdigest()})
                    for role,key in roles.items()}
        return cv.sha256_of({"anchor": asdict(self.anchors[line]), "credential_bindings": bindings,
                            "autonomy": line in self.autonomous_lines,
                            "non_actuating_development": line in self.development_lines,
                            "authority_id": self.authority_id, "policy": POLICY})

    def initialize(self):
        """Explicit provisioning, never overwrite or silently recreate a store."""
        with self.database.open("xb"):
            pass
        self.database.chmod(0o600)
        with self._transaction() as db:
            db.execute("CREATE TABLE config (line TEXT PRIMARY KEY, body TEXT NOT NULL, mac TEXT NOT NULL)")
            db.execute("CREATE TABLE events (line TEXT NOT NULL, revision INTEGER NOT NULL, "
                       "body TEXT NOT NULL, PRIMARY KEY(line,revision))")
            for line in self.anchors:
                body = {"line": line, "configuration_sha256": self._config(line)}
                db.execute("INSERT INTO config VALUES (?,?,?)", (line, cv.canonical_json(body),
                           _mac(self.authority_key, "selective/config", body)))

    @contextmanager
    def _transaction(self):
        if not self.database.is_file():
            raise AuthorityError("independent authority unavailable; no implicit bootstrap")
        db = sqlite3.connect(self.database.as_uri()+"?mode=rw", uri=True,
                             timeout=5, isolation_level=None)
        try:
            if db.execute("PRAGMA journal_mode").fetchone()[0].lower() != "delete":
                raise AuthorityError("unexpected journal mode")
            db.execute("PRAGMA synchronous=FULL")
            db.execute("BEGIN IMMEDIATE")
            yield db
            db.execute("COMMIT")
        except BaseException:
            if db.in_transaction:
                db.execute("ROLLBACK")
            raise
        finally:
            db.close()

    def _history(self, db, line):
        if line not in self.anchors:
            raise AuthorityError("unknown line")
        row = db.execute("SELECT body,mac FROM config WHERE line=?", (line,)).fetchone()
        expect = {"line": line, "configuration_sha256": self._config(line)}
        if not row or cv.strict_json_loads(row[0]) != expect or not _verify(
                self.authority_key, "selective/config", expect, row[1]):
            raise AuthorityError("untrusted configuration")
        events = []
        for number, data in db.execute(
                "SELECT revision,body FROM events WHERE line=? ORDER BY revision", (line,)):
            e = cv.strict_json_loads(data)
            if (not verify_event(e, self.authority_key) or number != len(events)+1 or
                    e["revision"] != number or e["line_id"] != line or
                    e["authority_id"] != self.authority_id or e["policy"] != POLICY or
                    e["config_sha256"] != self._config(line) or e["previous_event_sha256"] !=
                    (events[-1]["event_sha256"] if events else None)):
                raise AuthorityError("event integrity or chain mismatch")
            events.append(e)
        # The independent DB itself is trusted against truncation and rollback.
        return events

    def history(self, line):
        """Trusted inspection of authenticated history, not an actuation grant."""
        with self._transaction() as db:
            return self._history(db, line)

    def status(self, line):
        h = self.history(line)
        return h[-1] if h else None

    def is_current(self, event):
        """Fresh advisory currentness only; cannot authorize physical operation."""
        try:
            if not verify_event(event, self.authority_key):
                return False
            state = self.status(event["line_id"])
            return state is not None and event == state
        except (AuthorityError, sqlite3.Error, OSError, cv.InputError, KeyError,
                TypeError, ValueError, UnicodeError, RecursionError):
            return False

    def _authenticate(self, env):
        if not isinstance(env, dict) or set(env) != {"body", "macs"}:
            raise ValueError("INVALID_ENVELOPE")
        b, macs = env["body"], env["macs"]
        if not isinstance(b, dict) or set(b) != BODY_FIELDS or not isinstance(macs, dict) or set(macs) != set(ROLES):
            raise ValueError("INVALID_REQUEST")
        line, action, actor, dest = b["line_id"], b["action"], b["actor"], b["destination"]
        if b["authority_id"] != self.authority_id or not isinstance(line, str) or line not in self.anchors:
            raise ValueError("UNKNOWN_AUTHORITY_OR_LINE")
        if action not in ACTIONS or b["decision"] not in DECISIONS or not isinstance(actor, str):
            raise ValueError("INVALID_REQUEST")
        if any(type(b[k]) is not int or b[k]<0 for k in ("expected_revision","issued_at","expires_at")):
            raise ValueError("INVALID_REQUEST")
        if not (b["issued_at"] <= int(self.clock()) < b["expires_at"] <= b["issued_at"]+300):
            raise ValueError("EXPIRED_OR_INVALID_TIME")
        for k in ("expected_event_sha256", "selected_event_sha256"):
            if b[k] is not None and not _hex(b[k]):
                raise ValueError("INVALID_EVENT_REFERENCE")
        if not isinstance(b["inventory"], dict) or not isinstance(b["proofs"], list):
            raise ValueError("INVALID_INVENTORY_OR_PROOFS")
        if action != "selective_restore" and (dest is not None or b["selected_event_sha256"] is not None):
            raise ValueError("UNEXPECTED_DESTINATION_OR_SELECTION")
        if action != "reassess" and b["proofs"]:
            raise ValueError("UNEXPECTED_PROOFS")
        expected = {"owner": self.unit_keys.get((line, actor)), "si": self.si_keys[line],
                    "operator": self.operator_keys[line],
                    "destination": self.unit_keys.get((line, dest)) if isinstance(dest,str) else None}
        for role in ROLES:
            signature, key = macs[role], expected[role]
            if (signature is not None and (key is None or not _verify(
                    key, "selective/request/"+role, b, signature))):
                raise ValueError("INVALID_"+role.upper()+"_AUTHENTICATION")
        if macs["owner"] is None or expected["owner"] is None:
            raise ValueError("UNAUTHENTICATED_OWNER")
        if dest is not None and (not isinstance(dest,str) or dest == actor or macs["destination"] is None):
            raise ValueError("UNAUTHENTICATED_DESTINATION")
        if dest is None and macs["destination"] is not None:
            raise ValueError("UNEXPECTED_DESTINATION_PROOF")
        mode = b["decision"]
        si_position, op_position = b["si_endorsement"], b["operator_position"]
        if si_position not in ("endorsed","not_endorsed","unknown") or op_position not in (
                "agrees","disagrees","directs","not_participating","unknown"):
            raise ValueError("INVALID_ENDORSEMENT_POSITION")
        if si_position != "unknown" and macs["si"] is None:
            raise ValueError("UNAUTHENTICATED_SI_POSITION")
        if op_position in ("agrees","disagrees","directs") and macs["operator"] is None:
            raise ValueError("UNAUTHENTICATED_OPERATOR_POSITION")
        if op_position == "not_participating" and macs["operator"] is not None:
            raise ValueError("CONTRADICTORY_OPERATOR_POSITION")
        if action in ("selective_restore","reassess"):
            if mode == "joint" and si_position == "endorsed" and op_position == "agrees" and macs["si"] and macs["operator"]:
                pass
            elif mode == "autonomous" and si_position == "endorsed" and op_position == "not_participating" and line in self.autonomous_lines and macs["si"] and macs["operator"] is None:
                pass
            else:
                raise ValueError("SELECTIVE_DECISION_NOT_AUTHORIZED")
        elif action == "uncertain_checkpoint":
            if mode not in ("external","technical_loss","unknown"):
                raise ValueError("INVALID_UNCERTAINTY_CAUSE")
            if mode == "external" and (not macs["operator"] or op_position != "directs"):
                raise ValueError("EXTERNAL_DIRECTION_UNAUTHENTICATED")
        elif mode != "routine":
            raise ValueError("INVALID_ROUTINE_DECISION")
        return b, {role: macs[role] is not None for role in ROLES}

    def _record_valid(self, r, line, owner):
        cv.check_structure(r, "selective checkpoint")
        if r.get("receipt") != cv.seal_record(r)["receipt"]:
            raise ValueError("INVALID_RECORD_RECEIPT")
        a, t = self.anchors[line], r["mutable_trajectory"]
        if cv.core_hash(r) != a.core_sha256:
            raise ValueError("UNTRUSTED_CORE")
        if (t["trajectory_id"], t["operator_id"]) != (a.trajectory_id,a.operator_id):
            raise ValueError("UNTRUSTED_TRAJECTORY")
        if t["embodiment_unit_id"] != owner or (
                r.get("embodiment") and (r["embodiment"]["embodiment_unit_id"] != owner or
                 r["embodiment"]["firmware_version"] != t["firmware_version"])):
            raise ValueError("WRONG_EMBODIMENT")
        tr, nm = r["transition"], r.get("non_merge", {})
        if (tr.get("parallel_instance") or tr.get("violated_invariants") or
            nm.get("overwrites_prior_operator_history") or nm.get("core_mutated_by_operator") or
            any(x != a.trajectory_id for x in nm.get("incorporated_trajectory_ids", []))):
            raise ValueError("IDENTITY_DRIFT")
        if tr.get("offline_chain"):
            raise ValueError("OFFLINE_CHAIN_OUT_OF_SCOPE")
        return t

    def _proofs(self, b, history, pending):
        by_hash = {e["event_sha256"]: e for e in history}
        verified = set()
        for p in b["proofs"]:
            if not isinstance(p,dict) or set(p) != {"body","mac"} or not isinstance(p["body"],dict):
                raise ValueError("INVALID_LINEAGE_ATTESTATION")
            v = p["body"]
            if set(v) != {"authority_id","line_id","predecessor_event_sha256",
                          "successor_event_sha256","evidence_sha256"} or not _hex(v["evidence_sha256"]):
                raise ValueError("INVALID_LINEAGE_ATTESTATION")
            successor = by_hash.get(v["successor_event_sha256"])
            if (v["authority_id"] != self.authority_id or v["line_id"] != b["line_id"] or
                successor is None or successor["action"] != "uncertain_checkpoint" or
                successor["event_sha256"] not in pending or successor["event_sha256"] in verified or
                successor["previous_event_sha256"] != v["predecessor_event_sha256"] or not _verify(
                    self.reviewer_keys[b["line_id"]], "selective/lineage-attestation", v, p["mac"])):
                raise ValueError("UNTRUSTED_LINEAGE_ATTESTATION")
            verified.add(successor["event_sha256"])
        if not pending or verified != set(pending):
            raise ValueError("INCOMPLETE_LINEAGE_ATTESTATION")
        return verified

    def submit(self, envelope):
        """Result success = event committed, never physical operating permission."""
        def result(code, event=None):
            return {"accepted": event is not None, "code": code, "event": event,
                    "physical_action_authorized": False, "policy": POLICY}
        try:
            snapshot = _clone(envelope)
            b, actors = self._authenticate(snapshot)
            line, action = b["line_id"], b["action"]
            with self._transaction() as db:
                h = self._history(db, line)
                prev = h[-1] if h else None
                revision = prev["revision"] if prev else 0
                if (b["expected_revision"],b["expected_event_sha256"]) != (
                    revision, prev["event_sha256"] if prev else None):
                    return result("STALE_OR_REPLAYED_REQUEST")
                now = int(self.clock())
                if not b["issued_at"] <= now < b["expires_at"] or (prev and now<prev["issued_at"]):
                    return result("EXPIRED_OR_INVALID_TIME")
                owner = prev["owner"] if prev else self.anchors[line].initial_owner
                if b["actor"] != owner:
                    return result("NOT_CURRENT_OWNER")
                if (action == "boot") != (prev is None):
                    return result("ALREADY_BOOTED_OR_BOOT_REQUIRED")
                if line not in self.development_lines:
                    return result("NON_ACTUATING_DEVELOPMENT_NOT_AUTHORIZED")
                pending = list(prev["pending_lineage_revisions"]) if prev else []
                continuity = ("UNVERIFIED" if pending else
                              prev["continuity_assessment"] if prev else "VERIFIED_LOCAL_LINEAGE")
                gaps = None
                r, epoch, dest = b["record"], prev["epoch"] if prev else 0, b["destination"]
                if action == "reassess":
                    if r is not None or b["inventory"]:
                        raise ValueError("REASSESSMENT_CANNOT_OVERWRITE_ACTIVE_STATE")
                    self._proofs(b,h,{h[n-1]["event_sha256"] for n in pending})
                    pending = []
                    continuity = "VERIFIED_TRUSTED_ATTESTATIONS"
                    r, inventory = prev["record"], prev["inventory"]
                else:
                    new_owner = dest or owner
                    t = self._record_valid(r,line,new_owner)
                    inventory = _inventory(r,b["inventory"])
                    if action == "boot":
                        if cv.state_hash(r) != self.anchors[line].initial_state_sha256:
                            raise ValueError("UNTRUSTED_INITIAL_CHECKPOINT")
                    else:
                        p = prev["record"]
                        if t["step_index"] <= p["mutable_trajectory"]["step_index"] or r["state_id"] == p["state_id"]:
                            raise ValueError("NONADVANCING_STATE")
                        # An exact historical content/inventory match differing from
                        # current must be handled as explicit selective restoration.
                        # Partial or unrepresented content intent cannot be inferred.
                        content_changed = any(t[k] != p["mutable_trajectory"][k] for k in CONTENT_FIELDS)
                        if action != "selective_restore" and any(
                                all(t[k] == e["record"]["mutable_trajectory"][k] for k in CONTENT_FIELDS)
                                and (content_changed or (inventory != prev["inventory"] and
                                                         inventory == e["inventory"]))
                                for e in h[:-1]):
                            raise ValueError("EXPLICIT_SELECTIVE_RESTORATION_REQUIRED")
                        if action == "uncertain_checkpoint":
                            tr = r["transition"]
                            if (t["parent_state_hash"] not in (None,cv.state_hash(p)) or
                                tr.get("from_state_id") not in (None,p["state_id"]) or
                                tr.get("handoff_lock") or tr["transition_type"] not in ("reboot","firmware_update")):
                                raise ValueError("CONTRADICTORY_UNCERTAIN_RECORD")
                            continuity = "UNVERIFIED"
                            pending.append(revision+1)
                            gaps = {"kind":"unverified_interval",
                                    "last_accepted_reference_event_sha256":prev["event_sha256"],
                                    "last_accepted_reference_issued_at":prev["issued_at"],
                                    "present_issued_at":now,
                                    "last_accepted_revision":revision, "present_revision":revision+1,
                                    "missing_extent":"UNKNOWN",
                                    "declared_previous_inventory_count":len(prev["inventory"]),
                                    "declared_present_inventory_count":len(inventory),
                                    "scope":"observed endpoints only; intervening content and lineage unverified"}
                        else:
                            if cv.evaluate(p,r)["verdict"] != cv.VALID_CONTINUATION:
                                raise ValueError("INVALID_DIRECT_CONTINUATION")
                            tr = r["transition"]
                            if dest is None and (tr.get("handoff_lock") or tr["transition_type"]=="hardware_swap"):
                                raise ValueError("UNAUTHORIZED_HANDOFF")
                            if dest is not None:
                                lock = tr.get("handoff_lock")
                                if not lock or tr["transition_type"]!="hardware_swap" or (
                                   lock["released_unit_id"],lock["accepted_unit_id"]) != (owner,dest):
                                    raise ValueError("INVALID_HANDOFF")
                                if any(e["record"]["transition"].get("handoff_lock",{}).get("lock_id") ==
                                       lock["lock_id"] for e in h):
                                    raise ValueError("REUSED_HANDOFF_LOCK")
                            if action == "selective_restore":
                                selected = next((e for e in h if e["event_sha256"]==b["selected_event_sha256"]),None)
                                if selected is None or selected["revision"] >= revision or selected["action"]=="reassess":
                                    raise ValueError("SELECTION_NOT_PRIOR_AUTHENTIC_EVENT")
                                if inventory != selected["inventory"] or any(
                                   t[k] != selected["record"]["mutable_trajectory"][k] for k in CONTENT_FIELDS):
                                    raise ValueError("SELECTED_CONTENT_MISMATCH")
                                gaps = gap_manifest(selected,prev,h[selected["revision"]:])
                                gaps["present_issued_at"] = now
                                gaps["present_revision"] = revision+1
                                gaps["source_to_present_elapsed_seconds"] = now-prev["issued_at"]
                                # A restoration establishes a new authority epoch, even in place.
                                epoch += 1
                            elif dest is not None:
                                raise ValueError("UNAUTHORIZED_HANDOFF")
                        owner = new_owner
                history_has_gap = bool((prev and prev["historical_gap_recorded"]) or
                                       action in ("uncertain_checkpoint","selective_restore"))
                event = {"authority_id":self.authority_id, "policy":POLICY, "line_id":line,
                         "config_sha256":self._config(line), "revision":revision+1, "epoch":epoch,
                         "owner":owner, "issued_at":now, "previous_event_sha256":prev["event_sha256"] if prev else None,
                         "request_sha256":cv.sha256_of(b), "action":action, "decision":b["decision"],
                         "authenticated_roles":actors, "request_evidence":snapshot,
                         "si_endorsement":b["si_endorsement"], "operator_position":b["operator_position"],
                         "record":r, "inventory":inventory, "gap_manifest":gaps,
                         "continuity_assessment":continuity, "pending_lineage_revisions":pending,
                         "historical_gap_recorded":history_has_gap,
                         "declared_inventory_unknown_count":sum(v is None for v in inventory.values()),
                         "historical_completeness": ("GAP_RECORDED" if history_has_gap else
                                                     "INDETERMINATE_DECLARED_SCOPE" if None in inventory.values()
                                                     else "COMPLETE_DECLARED_INVENTORY_ONLY"),
                         "non_actuating_development_authorized":True,
                         "physical_action_authorized":False}
                event["event_sha256"] = cv.sha256_of(event)
                event["event_mac"] = _mac(self.authority_key,"selective/event",
                                      {k:v for k,v in event.items() if k!="event_sha256"})
                db.execute("INSERT INTO events VALUES (?,?,?)",(line,revision+1,cv.canonical_json(event)))
                if self.fault_hook:
                    self.fault_hook("before_commit")
            if self.fault_hook:
                self.fault_hook("after_commit")
            return result("COMMITTED",event)
        except ValueError as e:
            return result(str(e) if str(e).isupper() else "INVALID_REQUEST_OR_RECORD")
        except (AuthorityError, sqlite3.Error, OSError, cv.InputError, KeyError, TypeError,
                UnicodeError, RecursionError, RuntimeError, AttributeError):
            return result("AUTHORITY_UNAVAILABLE_OR_UNTRUSTED")
