"""Release intent is separate from internal fictional study access. Fail closed."""
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FLAGS = {"allow_mirror", "allow_compass", "allow_live_market", "allow_real_storage"}
EVIDENCE = {"mirror_G08", "compass_G08", "market_G04_G07_G08", "G09", "G06"}

class GateBlocked(ValueError):
    pass

def _read(path):
    def pairs(items):
        d = dict(items)
        if len(d) != len(items):
            raise GateBlocked("duplicate key")
        return d
    try:
        return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=pairs,
                          parse_constant=lambda _: (_ for _ in ()).throw(GateBlocked("invalid JSON")))
    except (OSError, ValueError, UnicodeError) as exc:
        raise GateBlocked("invalid gate configuration") from exc

def validate_lock(lock, digest):
    if (type(lock) is not dict or set(lock) != {"status","sha256","review_gate","approved_by","review_id"}
            or lock["review_gate"] != "G08" or lock["sha256"] != digest
            or not re.fullmatch(r"[a-f0-9]{64}", digest)):
        raise GateBlocked("copy integrity")
    if lock["status"] == "DRAFT":
        if lock["review_id"] is not None or lock["approved_by"] is not None:
            raise GateBlocked("draft is not approval")
    elif lock["status"] == "APPROVED_G08":
        if not all(isinstance(lock[k], str) and lock[k].strip() for k in ("review_id","approved_by")):
            raise GateBlocked("review reference required")
    else:
        raise GateBlocked("unknown copy status")

def load_gate(root=ROOT, *, mirror_only=False):
    root = Path(root)
    g = _read(root/"gates.json")
    lock = _read(root/"web/copy-lock.json")
    try:
        digest = hashlib.sha256((root/"web/copy.fa.json").read_bytes()).hexdigest()
    except OSError as exc:
        raise GateBlocked("copy unavailable") from exc
    validate_lock(lock, digest)
    if (type(g) is not dict or set(g) != {"schema_version","runtime","release","evidence","expected_copy_sha256"}
        or g["schema_version"] != "1.0.0" or g["runtime"] != "SYNTHETIC_ONLY"
        or g["expected_copy_sha256"] != digest or type(g["release"]) is not dict
        or set(g["release"]) != FLAGS or any(type(v) is not bool for v in g["release"].values())
        or type(g["evidence"]) is not dict or set(g["evidence"]) != EVIDENCE):
        raise GateBlocked("invalid release contract")
    # This branch is incapable of real release, even if a local JSON flag is flipped.
    if any(g["release"].values()):
        raise GateBlocked("real release implementation and external acceptance required")
    if any(v is not None and (not isinstance(v,str) or not v.strip()) for v in g["evidence"].values()):
        raise GateBlocked("invalid evidence reference")
    return {"mode":"SYNTHETIC_ONLY","study_mirror":True,"study_compass":not mirror_only,
            "live_market":False,"real_storage":False,"release":dict(g["release"]),
            "copy_sha256":digest,"copy_status":lock["status"]}

def enforce_profile(data, gate):
    if not gate["study_compass"] and data.get("profile") != {"tolerance":"","fomo":"","capacity":""}:
        raise GateBlocked("compass disabled in this study slice")
