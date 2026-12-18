#!/usr/bin/env python3
"""Review an offline inventory against a staff roster. Never connects to accounts."""
import argparse
import json
from pathlib import Path
import sys

RULES = {
    "REMOVE": "Confirm departure, transfer ownership if needed, then revoke and verify.",
    "CHECK": "Identify the account holder and confirm their access is still needed.",
    "REPLACE": "Set up named access where supported, then retire the shared login.",
    "ASSIGN": "Name someone to own the account and verify the change.",
}
STATUSES = {"active", "left"}


def review(data):
    if not isinstance(data, dict) or not all(isinstance(data.get(k), list)
                                              for k in ("staff", "accounts")):
        raise ValueError("Expected an object with staff and accounts lists.")

    def fields(row, keys, label):
        if not isinstance(row, dict):
            raise ValueError(f"{label}: expected an object.")
        values = []
        for key in keys:
            val = row.get(key)
            if not isinstance(val, str) or not val.strip():
                raise ValueError(f"{label}: {key} must be non-empty text.")
            val = val.strip()
            if not val.isprintable():
                raise ValueError(f"{label}: {key} contains control characters.")
            values.append(val)
        return values

    staff = {}
    for i, row in enumerate(data["staff"], 1):
        person, status = fields(row, ("id", "status"), f"Staff row {i}")
        if person in staff or status not in STATUSES:
            raise ValueError(f"Staff row {i}: duplicate ID or invalid status.")
        staff[person] = status

    results = []
    seen = set()
    for i, row in enumerate(data["accounts"], 1):
        service, login, kind = fields(row, ("service", "login", "kind"), f"Account row {i}")
        owner = row.get("owner")
        if owner is not None:
            owner, = fields(row, ("owner",), f"Account row {i}")
        identity = (service.casefold(), login.casefold())
        if identity in seen or kind not in {"named", "shared"}:
            raise ValueError(f"Account row {i}: duplicate account or invalid kind.")
        seen.add(identity)
        status = staff.get(owner)
        if kind == "named" and status == "left":
            results.append(("REMOVE", service, login))
        elif kind == "named" and status != "active":
            results.append(("CHECK", service, login))
        elif kind == "shared":
            results.append(("REPLACE", service, login))
            if status != "active":
                results.append(("ASSIGN", service, login))
    return sorted(results, key=lambda x: (list(RULES).index(x[0]), x[1].casefold(), x[2].casefold()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path, help="Local JSON inventory; never include passwords.")
    args = parser.parse_args()
    try:
        data = json.loads(args.inventory.read_text(encoding="utf-8"))
        results = review(data)
    except (OSError, ValueError) as exc:
        print(f"Cannot review inventory: {exc}", file=sys.stderr)
        return 2
    print("SHOP ACCESS REVIEW")
    print(f"{len(data['accounts'])} listed accounts | {len(results)} actions")
    for action, service, login in results:
        print(f"[{action}] {service} / {login}: {RULES[action]}")
    if not results:
        print("No actions flagged by these rules. This does not verify live access.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
