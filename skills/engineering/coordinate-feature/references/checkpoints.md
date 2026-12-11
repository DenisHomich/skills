# Durable checkpoints

Keep coordinator state under an ignored `.coordination/GH-<parent>/` directory in the target repository. Add local exclusion through `.git/info/exclude` if needed. Use durable worktrees such as `.worktrees/GH-<parent>-<ticket>`; temporary directories are for disposable probes, not implementation or recovery evidence.

The coordinator is the sole writer of `state.json`. Owners write ticket handoffs and logs, then send their paths. Update the state atomically after a meaningful transition. Keep secrets and application databases out of checkpoints and PR diffs.

## Minimal state

```json
{
  "parent": "owner/repo#100",
  "repository": "owner/repo",
  "trunk": "develop",
  "trunk_sha": "<pinned-sha>",
  "stack": { "tip_branch": "develop", "tip_sha": "<pinned-sha>", "url": null },
  "seams": ["<approved public boundaries>"],
  "agents": { "implementation": "<user choice or harness default>", "review": "<user choice or harness default>" },
  "external": [{ "ref": "other/repo#90", "satisfied": false, "evidence": "<required capability and current evidence>" }],
  "tickets": [
    {
      "ref": "owner/repo#101",
      "blocked_by": ["other/repo#90"],
      "status": "pending",
      "snapshot": "issues/101.json",
      "owner": null,
      "worktree": null,
      "branch": null,
      "parent_sha": null,
      "commit": null,
      "pr": null,
      "handoff": null,
      "validation": null,
      "review": null,
      "remaining": []
    }
  ]
}
```

`tickets` contains actionable implementation tickets, in preferred tie-break order. Grouping issues and acceptance mappings live in a short `scope.md`; their requirements remain in the final reconciliation. A blocker naming a grouping issue must be expanded to its required actionable descendants before the queue runs. `external` records prerequisites outside this queue, including already-existing work in the same repo when appropriate.

## Status transitions

| Status | Meaning | Next action |
| --- | --- | --- |
| pending | Unstarted; blockers may remain | Dispatch when ready |
| running | One owner or command is active | Wait for its result |
| paused | Owner stopped with preserved work | Verify process ended and resume that owner when the stop condition clears |
| reviewed | Final tree checked and review dispositions recorded | Publish; retry publication without rebuilding |
| published | Matching PR and stack layer verified | Permit successors |
| satisfied | Existing implementation and acceptance evidence verified | Reuse it; no duplicate PR |
| blocked | A decision, permission, or external prerequisite prevents progress | Resume after that condition changes |

Only `published` and `satisfied` satisfy ticket dependencies. `reviewed` is deliberately not enough: the default run publishes each layer before advancing. `satisfied` requires a brief explaining where its implementation is available to successors. If an existing unmerged PR is required, adopt its branch into the stack and record its actual position rather than pretending it is in the trunk.

A draft PR may retain external acceptance gaps. If a successor needs that unverified capability, record it as an unsatisfied `external` prerequisite on the successor, alongside its implementation dependency. Publication proves the code is available in the stack; the separate prerequisite keeps required live behavior gated.

The queue helper validates references and cycles and reports ready/active/publishable work. It reads only local JSON, writes nothing, contacts no services, and makes no claim that a status or evidence was independently verified. The coordinator checks Git, reviews, checks, and PR state before recording a transition.

## Owner handoff

At a completed behavior or stopped task, retain:

- Ticket, owner/session ID, branch, worktree, predecessor SHA, and latest checkpoint commit or recoverable patch.
- What changed since the previous checkpoint and what remains. Pin any interface literal or public boundary successors need.
- Check command, tested tree SHA, pass/fail/cancelled/skipped counts, and full log path. Missing output is unknown, not a pass.
- Standards and Spec reports, each finding's disposition, and any remaining device/live-integration acceptance.
- Active process/command and its completion channel, or the stop reason and condition for resume.

Local checkpoint commits may be consolidated before publication. Validation is attached to the Git tree, so changing only commit metadata does not require rerunning it. Changes to behavior or test inputs invalidate affected evidence.

Read the concise handoff on resume. Open detailed logs only for a specific failure, missing fact, or requested retrospective. Refresh only issue/PR facts that might have changed since the checkpoint, not the entire parent discussion every turn.
