## What it does

`coordinate-feature` takes one GitHub parent issue and builds its sub-issues into a reviewed stack of pull requests. Each new layer starts from the exact reviewed commit below it, and each actionable child gets its own PR.

The coordinating [agent](https://www.aihero.dev/ai-coding-dictionary/agent) keeps the queue and publishes the stack. A persistent [subagent](https://www.aihero.dev/ai-coding-dictionary/subagent) owns each ticket's implementation and review. Completion events advance the queue; durable checkpoints carry the work across interruptions.

## When to reach for it

You invoke this by typing `/coordinate-feature` with a parent issue number or URL. The agent won't reach for it on its own.

| Your situation | Reach for |
| --- | --- |
| A GitHub parent issue whose children should become separate, stacked PRs | `/coordinate-feature` |
| A whole task graph that should land on one integration branch | [implement-spec](https://aihero.dev/skills-implement-spec) |
| One unsplit issue, or a ticket you want to drive yourself | [implement](https://aihero.dev/skills-implement) |
| A feature that still needs a spec and child tickets | [to-spec](https://aihero.dev/skills-to-spec), then [to-tickets](https://aihero.dev/skills-to-tickets) |

## Prerequisites

Use it inside the feature's repository, with GitHub authentication and an installed `gh` that supports `gh stack`. The parent needs actionable children and enough acceptance detail to implement them. Existing issue-tracker configuration and repo instructions determine branch, testing, and publication conventions.

The [harness](https://www.aihero.dev/ai-coding-dictionary/harness) needs workers and a completion channel, or an external runner that emits completion events. Without background waiting, the skill leaves a resumable handoff at that boundary. It writes ignored checkpoints and durable worktrees inside the repository.

## The reviewed stack

The **queue** follows blocking edges, including prerequisites outside the feature. A small local script validates the graph and selects the next ticket. Its decisions come from cached issue facts and observed implementation results, so a predecessor's open issue does not hold up code already available in the stack.

Each owner builds with [tdd](https://aihero.dev/skills-tdd), then gets the layer reviewed with [code-review](https://aihero.dev/skills-code-review) against its pinned predecessor. The coordinator publishes that reviewed layer before starting the next. Publication leaves issues open for the repository's merge workflow, and acceptance gaps remain visible in draft PRs.

Idle time happens in the completion channel. Detailed test output stays in logs, unchanged checks retain their evidence, and each owner receives relevant file pointers and predecessor interface notes. These choices reduce repeated work; actual time and token savings still need measurement.

## Common questions

**Why start from the PR below it instead of the main branch?**

That PR may contain the dependency the child needs. The coordinator pins the reviewed stack tip and has the owner verify its exact SHA before editing. An existing feature stack is reused when it matches the requested work.

**A worker is quiet. Is the coordinator stuck?**

Quiet output alone says little. The coordinator waits for completion or a blocker and inspects an active command when a timeout, interruption, or status request warrants it. You can ask for status without making repeated status checks part of the normal loop.

**Does delegated implementation still use TDD and review?**

Yes. The owner brief explicitly invokes both disciplines, preserves Standards and Spec findings separately, and requires evidence for the final tree. Skipped fixture, database, or device checks appear as gaps rather than passing results.

**What happens after an interruption or publication failure?**

The checkpoint retains the owner, worktree, predecessor, commit, review evidence, and PR URL. Resume uses those records to continue the same ticket. A reviewed but unpublished layer retries publication before another layer starts.

## It's working if

- Every child has a PR, an evidenced existing result, or a named blocker in the final report.
- Each PR's diff contains its own ticket, and its predecessor matches the reviewed layer below it.
- Waiting produces completion events rather than a stream of unchanged status reads.
- A resumed run keeps completed work and logs without duplicating PRs.
- Required checks and review findings have evidence; remaining acceptance gaps are visible.

## Where it fits

`coordinate-feature` is a build step after [to-tickets](https://aihero.dev/skills-to-tickets), when GitHub children should become a PR stack. [implement-spec](https://aihero.dev/skills-implement-spec) is the sibling for a shared integration branch; [retro](https://aihero.dev/skills-retro) can use the retained owner and log pointers after the run. [ask-matt](https://aihero.dev/skills-ask-matt) maps the whole set.
