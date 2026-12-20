"""Move-In One-Page rules engine.

Pure standard-library code: given a household profile and a move-in date, it
returns the dated plan; given a plan it builds an .ics file. No network, no
model. The optional Bedrock explainer in ``explain.py`` sits beside this and
never changes a date.
"""

from __future__ import annotations

import base64
import json
from datetime import date, datetime, timedelta, timezone

from .tasks import BY_ID, TASKS, applies_to

KST = timezone(timedelta(hours=9))

DEFAULT_PROFILE = {
    "tenure": "rent",          # rent | jeonse | own
    "children": "none",        # none | elementary | middle | high
    "vehicle": False,
    "license": False,
    "pet": False,
    "business": False,
}

VALID = {
    "tenure": {"rent", "jeonse", "own"},
    "children": {"none", "elementary", "middle", "high"},
}


def today_kst() -> date:
    return datetime.now(KST).date()


def parse_date(value) -> date:
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    return date.fromisoformat(str(value)[:10])


def normalize_profile(raw: dict | None) -> dict:
    """Coerce an input dict into a valid profile; raise ValueError on bad values."""
    out = dict(DEFAULT_PROFILE)
    raw = raw or {}
    if not isinstance(raw, dict):
        raise ValueError("profile must be an object")
    for key in ("tenure", "children"):
        if key in raw and raw[key] is not None:
            if raw[key] not in VALID[key]:
                raise ValueError(f"invalid {key}: {raw[key]!r}")
            out[key] = raw[key]
    for key in ("vehicle", "license", "pet", "business"):
        if key in raw:
            v = raw[key]
            if isinstance(v, str):
                v = v.strip().lower() in ("1", "true", "yes", "on")
            out[key] = bool(v)
    return out


def _due_date(move_date: date, timing: dict) -> date | None:
    kind = timing.get("kind")
    days = int(timing.get("days") or 0)
    if kind == "before_days":
        return move_date - timedelta(days=days)
    if kind == "on_day":
        return move_date
    if kind == "within_days":
        return move_date + timedelta(days=days)
    return None


def _bucket(due: date | None, today: date) -> str:
    if due is None:
        return "anytime"
    delta = (due - today).days
    if delta < 0:
        return "overdue"
    if delta == 0:
        return "today"
    if delta <= 7:
        return "week"
    if delta <= 30:
        return "month"
    return "later"


def build_plan(profile: dict | None, move_date, today=None) -> dict:
    """Return the dated plan for a household.

    Plan shape::

        {"move_date": "YYYY-MM-DD", "today": "YYYY-MM-DD", "d_day": int,
         "profile": {...}, "counts": {...}, "items": [ {...} ]}
    """
    prof = normalize_profile(profile)
    mv = parse_date(move_date)
    td = parse_date(today) if today else today_kst()

    items = []
    for order, task in enumerate(TASKS):
        if not applies_to(task, prof):
            continue
        due = _due_date(mv, task["timing"])
        bucket = _bucket(due, td)
        days_left = (due - td).days if due else None
        items.append({
            "id": task["id"],
            "phase": task["phase"],
            "order": order,
            "legal": bool(task.get("legal")),
            "title": task["title"],
            "why": task["why"],
            "basis": task["basis"],
            "docs": task["docs"],
            "where": task["where"],
            "link": task.get("link"),
            "timing": task["timing"],
            "due_date": due.isoformat() if due else None,
            "days_left": days_left,
            "bucket": bucket,
        })

    items.sort(key=lambda it: (
        1 if it["due_date"] is None else 0,
        it["due_date"] or "9999-12-31",
        it["order"],
    ))

    counts = {"overdue": 0, "today": 0, "week": 0, "month": 0, "later": 0, "anytime": 0}
    for it in items:
        counts[it["bucket"]] += 1

    return {
        "move_date": mv.isoformat(),
        "today": td.isoformat(),
        "d_day": (mv - td).days,
        "profile": prof,
        "counts": counts,
        "items": items,
    }


# --------------------------------------------------------------------------
# Shareable link state (no server, no accounts): ?p=<base64url(json)>
# --------------------------------------------------------------------------

def encode_state(profile: dict | None, move_date) -> str:
    prof = normalize_profile(profile)
    mv = parse_date(move_date).isoformat()
    payload = json.dumps({"v": 1, "move": mv, **prof}, separators=(",", ":"), sort_keys=True)
    return base64.urlsafe_b64encode(payload.encode("utf-8")).decode("ascii").rstrip("=")


def decode_state(token: str | None) -> dict | None:
    """Decode a share token. Returns {"profile": {...}, "move_date": "YYYY-MM-DD"} or None."""
    if not token or not isinstance(token, str):
        return None
    try:
        pad = "=" * (-len(token) % 4)
        raw = base64.urlsafe_b64decode(token + pad)
        data = json.loads(raw.decode("utf-8"))
        if not isinstance(data, dict) or data.get("v") != 1:
            return None
        move = date.fromisoformat(str(data["move"])[:10])
        prof = normalize_profile({k: data.get(k) for k in DEFAULT_PROFILE})
        return {"profile": prof, "move_date": move.isoformat()}
    except Exception:
        return None


# --------------------------------------------------------------------------
# ICS export: all-day VEVENTs on each due date (floating local dates)
# --------------------------------------------------------------------------

def _ics_escape(text: str) -> str:
    return (text.replace("\\", "\\\\")
                .replace(";", "\\;")
                .replace(",", "\\,")
                .replace("\r\n", "\\n")
                .replace("\n", "\\n"))


def _fold(line: str, limit: int = 75) -> str:
    """RFC 5545 line folding at 75 octets (UTF-8 safe)."""
    raw = line.encode("utf-8")
    if len(raw) <= limit:
        return line
    out, cur, cur_len = [], [], 0
    for ch in line:
        b = len(ch.encode("utf-8"))
        if cur_len + b > limit:
            out.append("".join(cur))
            cur, cur_len = [" "], 1
        cur.append(ch)
        cur_len += b
    if cur:
        out.append("".join(cur))
    return "\r\n".join(out)


def build_ics(plan: dict, profile_label: str = "Move-In One-Page") -> str:
    """One all-day event per dated task (due date), skipping 'anytime' items."""
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Move-In One-Page//movein-onepage//KO",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
    ]
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    for it in plan.get("items", []):
        if not it.get("due_date"):
            continue
        d = parse_date(it["due_date"])
        nxt = d + timedelta(days=1)
        ko = (it.get("title") or {}).get("ko") or it.get("id")
        why = (it.get("why") or {}).get("ko") or ""
        basis = it.get("basis") or {}
        basis_ko = basis.get("ko") if isinstance(basis, dict) else str(basis)
        desc = "\n".join(x for x in [why, f"근거: {basis_ko}" if basis_ko else "", "출처: Move-In One-Page (전입 한 장)"] if x)
        lines += [
            "BEGIN:VEVENT",
            f"UID:{it['id']}-{plan.get('move_date','')}@movein-onepage",
            f"DTSTAMP:{stamp}",
            f"DTSTART;VALUE=DATE:{d.strftime('%Y%m%d')}",
            f"DTEND;VALUE=DATE:{nxt.strftime('%Y%m%d')}",
            f"SUMMARY:{_ics_escape(ko)}",
            f"DESCRIPTION:{_ics_escape(desc)}",
            "END:VEVENT",
        ]
    lines.append("END:VCALENDAR")
    return "\r\n".join(_fold(l) for l in lines) + "\r\n"


def get_task(task_id: str) -> dict | None:
    return BY_ID.get(task_id)
