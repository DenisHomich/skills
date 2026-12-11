---
name: coordinate-feature
description: "Build a GitHub parent issue's sub-issues as a reviewed stack of pull requests."
disable-model-invocation: true
---

Take one parent issue number or URL. Deliver its feature as a **stack**: one reviewed implementation layer per actionable sub-issue, in dependency order. Existing user limits, including plan-only or stop-after-next-PR, bound the run.

The coordinator owns the **queue**, durable **checkpoints**, and publication. Ticket owners own implementation and review. Wake for a result or changed prerequisite, not to ask whether anything happened.

## 1. Freeze the scope

Read repo instructions and its issue-tracker guidance. Resolve the parent, repository, integration branch, and any existing feature stack from the request and repo policy. Read [GitHub collection and publication](references/github.md) before using `gh`.

Fetch the parent, its sub-issues, decision-bearing comments, and blocking edges once. Follow nested groups to actionable tickets; account for each group's acceptance criteria. Prefer native relationships; reconcile explicit links when the issue uses a checklist. A linked reference is not automatically work to implement. Keep cross-repository work as an external prerequisite unless the user includes that repository.

Create an ignored, durable `.coordination/GH-<parent>/` workspace with issue/spec snapshots and `state.json`. Use [the checkpoint contract](references/checkpoints.md). Verify already-implemented tickets against commits and acceptance evidence; a closed issue alone proves neither implementation nor a deployed API. Reuse matching PRs rather than duplicating them.

Run `python3 <skill-dir>/scripts/feature_queue.py <state-path>`. Resolve cycles, ambiguous scope, and unrecorded blockers before dispatch. Reuse approved test seams and model/effort choices; ask once only for a missing decision that actually gates work. With no actionable children, report evidenced completion or ask for the intended child scope; a single unsplit issue belongs with `/implement`.

**Done:** every child is assigned to implementation, an evidenced existing result, a grouping requirement, or an explicit blocker; the queue validates and the trunk/tip is pinned.

## 2. Start the next layer

Use the queue's `next` ticket. With `next: null`, resume a paused owner, wait for a running owner, or publish a reviewed checkpoint before dispatching. Default to one implementation owner at a time: every new layer starts from the **reviewed stack tip**. Dependencies decide order; the stack adds a linear review order without rewriting issue dependencies.

Create a durable worktree and branch at the recorded parent SHA. Have the owner verify that SHA before edits. Give it only [the ticket brief](references/owner-brief.md), relevant snapshots/paths, approved seams, and predecessor interface notes. Keep one persistent owner per ticket. Plan capacity for the two review axes and any separate review coordinator; checkpoint and park the owner if that topology needs its slot. Use the user's model/effort assignments when supplied, otherwise preserve harness defaults.

Independent read-only preparation may overlap useful work when it cannot consume review slots. Shared identifiers and interfaces are pinned before competing edits. Parallel implementation is an explicit adaptation: serialize integration and revalidate after changing a parent.

**Done:** the owner/session, worktree, branch, parent SHA, and active command or task are recorded; no second owner writes that ticket.

## 3. Wait on events

While the owner works, do independent coordinator work or wait through the harness's completion channel. For CLI workers, use a runner that waits and emits completion/blocker events outside the model. Keep full logs on disk; return a checkpoint or failures plus counts.

Inspect status when a worker reports a blocker, a prerequisite completes, a tool actually times out, or the user asks. A lack of new text is not a stalled process. Verify the owner and active command before recovery; quota exhaustion waits for availability, and permission failures use the harness's permission path.

On interruption, preserve the checkpoint and resume the same owner. Read its delta, not its whole transcript. Replace an owner only after its process has ended and its recoverable state is recorded. If the harness cannot wait in the background, save a resumable handoff and report that limitation instead of issuing repeated model-driven sleeps or status calls.

**Done:** a completed result, actionable blocker, or explicit resumable stop arrives. Waiting does not generate repeated unchanged status reads.

## 4. Accept the reviewed checkpoint

The owner follows its brief's behavior-sized TDD, two-axis review, and validation contract. Accept a layer only when acceptance criteria are accounted for, all review findings are fixed or accepted in writing, and required checks cover the final tree. Record visual/live-integration gaps explicitly; they keep the PR draft when acceptance requires them.

Inspect the small handoff and commit/diff summary. Read source only to resolve a specific discrepancy. Reuse check evidence for an unchanged tree. If a check was skipped or unavailable, record that fact instead of calling the layer fully verified.

**Done:** a ticket-only commit range based on the pinned predecessor, final-tree validation evidence, review dispositions, and a clean released worktree are available for publication.

## 5. Publish and advance

Serialize all `gh stack` mutations through the coordinator's publishing worktree. Publish the accepted layer, following the GitHub reference, then verify its PR, predecessor, and stack membership. Apply an in-PR label only when repo policy or the user requests it. Leave issue closure to the repo's merge workflow.

Write the PR URL, final SHA, parent, review/check evidence, remaining gaps, and owner session into the checkpoint **before** advancing. Update the queue only from observed results. Return to step 2 for the next ready ticket; when nothing is ready, report the specific unsatisfied prerequisites and retain completed PRs.

**Done:** publication is verified and persisted, or the layer remains marked reviewed with a concrete publication failure for retry. No layer is reported published from an unverified command result.

## 6. Close the feature run

Reconcile every original child and parent acceptance criterion against the checkpoint and published stack. Reuse final-tip checks if its tree is unchanged; otherwise run the required integration checks on that tree. Verify the stack is ordered, each PR contains only its layer, and readiness reflects the recorded evidence.

Return the stack link and a compact ticket table: PR, status, validated SHA, remaining blocker or acceptance gap. Keep worktrees and checkpoints for resume; cleanup and merging are separate work unless requested. Preserve owner/session log pointers so a retrospective can inspect the implementation evidence too.

**Done:** every required ticket has a published or evidenced existing result, every feature criterion is accounted for, and remaining external acceptance is named. If any ticket is blocked or unpublished, report a partial stack and its exact next action, not feature completion.
