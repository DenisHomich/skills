"""Validate a cached issue graph and select the next serial implementation layer."""

import argparse
import json
from pathlib import Path
import sys


STATUSES = ("pending", "running", "paused", "reviewed", "published", "satisfied", "blocked")
SATISFIED = {"published", "satisfied"}


def issue_ref(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("issue references must be nonempty strings")
    return value


def frontier(state):
    if not isinstance(state, dict):
        raise ValueError("state must be an object")
    tickets = state.get("tickets")
    if not isinstance(tickets, list) or not tickets:
        raise ValueError("tickets must be a nonempty list")
    nodes = {}
    for ticket in tickets:
        if not isinstance(ticket, dict):
            raise ValueError("each ticket must be an object")
        ref = issue_ref(ticket.get("ref"))
        if ref in nodes:
            raise ValueError(f"duplicate ticket: {ref}")
        status = ticket.get("status")
        if not isinstance(status, str) or status not in STATUSES:
            raise ValueError(f"invalid status for {ref}: {status!r}")
        blockers = ticket.get("blocked_by")
        if not isinstance(blockers, list):
            raise ValueError(f"blocked_by must be a list for {ref}")
        blockers = [issue_ref(blocker) for blocker in blockers]
        if len(set(blockers)) != len(blockers):
            raise ValueError(f"duplicate blockers for {ref}")
        nodes[ref] = {"status": status, "blocked_by": blockers}

    external = state.get("external", [])
    if not isinstance(external, list):
        raise ValueError("external must be a list")
    prerequisites = {}
    for item in external:
        if not isinstance(item, dict):
            raise ValueError("each external prerequisite must be an object")
        ref = issue_ref(item.get("ref"))
        if ref in prerequisites or ref in nodes:
            raise ValueError(f"duplicate prerequisite or ticket: {ref}")
        if not isinstance(item.get("satisfied"), bool):
            raise ValueError(f"satisfied must be a boolean for {ref}")
        evidence = item.get("evidence")
        if not isinstance(evidence, str) or not evidence.strip():
            raise ValueError(f"record prerequisite evidence or blocker for {ref}")
        prerequisites[ref] = item["satisfied"]

    for ref, node in nodes.items():
        unknown = [b for b in node["blocked_by"] if b not in nodes and b not in prerequisites]
        if unknown:
            raise ValueError(f"unrecorded blockers for {ref}: {', '.join(unknown)}")

    # Stable topological order follows snapshot order for equally ready tickets.
    remaining = {ref: set(n["blocked_by"]) & nodes.keys() for ref, n in nodes.items()}
    order = []
    while remaining:
        ready = next((ref for ref, blockers in remaining.items() if not blockers), None)
        if ready is None:
            raise ValueError(f"dependency cycle among: {', '.join(remaining)}")
        order.append(ready)
        del remaining[ready]
        for blockers in remaining.values():
            blockers.discard(ready)

    def unmet(ref):
        return [b for b in nodes[ref]["blocked_by"]
                if (nodes[b]["status"] not in SATISFIED if b in nodes else not prerequisites[b])]

    groups = {status: [ref for ref in order if nodes[ref]["status"] == status]
              for status in STATUSES}
    waiting = {ref: unmet(ref) for ref in groups["pending"] if unmet(ref)}
    ready = [ref for ref in groups["pending"] if ref not in waiting]
    occupied = any(groups[status] for status in ("running", "paused", "reviewed"))
    return {
        "total": len(nodes),
        "order": order,
        "next": ready[0] if ready and not occupied else None,
        "ready": ready,
        "waiting_on": waiting,
        "groups": groups,
        "complete": all(node["status"] in SATISFIED for node in nodes.values()),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("state", type=Path)
    args = parser.parse_args()
    try:
        result = frontier(json.loads(args.state.read_text()))
    except (OSError, ValueError) as error:
        print(json.dumps({"error": str(error)}), file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
