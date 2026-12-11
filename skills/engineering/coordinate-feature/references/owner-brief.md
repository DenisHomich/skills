# Ticket owner brief

The coordinator sends the fields below once, plus this reference's path. Use a fresh context without the coordinator's full conversation. This is delegated work inside `coordinate-feature`, not an implicit invocation of the user-only `implement` skill.

```text
Ticket: <canonical issue reference and cached snapshot path>
Scope: <acceptance/spec section pointers and any resolved decisions>
Worktree / branch: <absolute path> / <branch>
Reviewed predecessor: <branch and exact SHA>
Shared interfaces: <predecessor handoff path, only relevant sections>
Approved seams: <existing approval and scope, or required unresolved decision>
Model / effort: <existing user choices or harness defaults>
Required checks: <repo command/config pointers and relevant test entry points>
Evidence directory: <durable ticket handoff/log path>
Coordinator owns: state.json, stack commands, pushes, PRs, and labels
Return: reviewed checkpoint, blocker, or preserved stop; concise summary plus paths
```

## Owner work

1. Verify branch, predecessor ancestry, and worktree state before editing. A wrong base is a blocker to resolve with the coordinator, not a reason to reset someone else's work. Read only relevant instructions, spec/ADRs, shared interfaces, and issue decisions. Reuse approved seams; escalate a genuinely new boundary before testing it.

2. Call the Skill tool with `tdd` for behavior changes at those seams. If the harness lacks that tool, read the installed model-invoked skill once and follow it. One cycle covers one behavior: red assertion, minimum implementation across its files, then the relevant checks. An infrastructure failure is not the intended red. Rerun a passing test when its covered behavior or input changed, not merely because another file was edited. Use the repo's existing tooling rather than adding a type system or test framework to satisfy a generic instruction. Pure docs/operational changes use their relevant checks.

3. Preserve completed behavior in a recoverable local checkpoint. Return a short interface note only when a successor needs it. Send events for a completed ticket, blocker, new approval need, or explicit stop; normal test progress remains in logs. End an exhausted/quota-blocked worker cleanly with its checkpoint.

4. Prepare a ticket-only candidate commit, including new files, so `git diff <parent-sha>...HEAD` is meaningful. Call the Skill tool with `code-review` against that pinned parent, passing the issue/spec pointer. Reserve the two review slots through the coordinator. If user-assigned review model/effort differs, dispatch review through a coordinator at that assignment and verify both axes use it. Fix findings or accept nonblocking judgments in writing, preserving Standards and Spec separately. Recheck materially changed behavior; substantive review fixes need the relevant reviewer to confirm closure.

   Confirmation targets the findings and changed behavior. Repeated failures with the same evidence need a new diagnosis or a blocker handoff before another attempt; an unchanged broad review is not progress.

5. Run required final checks on the actual final tree. Reuse a full-suite pass only when that tree and relevant environment/inputs are unchanged. Save full logs; summarize failures and counts, including cancellations or unavailable checks. Check changed UI where required. Represent synthetic checks, actual device results, and live integration evidence accurately. Acceptance gaps keep the layer draft.

6. Return the durable handoff defined in `checkpoints.md`: exact final commit/tree, predecessor, acceptance accounting, checks, review dispositions, remaining gaps, and log/session pointers. Stage only ticket files and keep a clean final worktree. Detach it at the final commit to release the branch for the coordinator's publishing worktree. Wait for a further assignment; let the coordinator mutate stack metadata and remote PRs.

**Reviewed checkpoint:** all ticket acceptance is implemented or explicitly marked externally unverified, required available checks pass on the final tree, and every review finding is fixed or accepted with rationale. A failed required check or unresolved behavioral finding is a blocker, not a reviewed result.
