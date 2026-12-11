# GitHub collection and stack publication

Use the installed `gh` CLI and repo issue-tracker guidance. Check authentication and the target repository once. Inspect `gh stack --help` and only relevant subcommand help once; command syntax and stack representation can change. If stack tooling or repository support is unavailable, report that prerequisite instead of producing unrelated PRs and calling them a stack.

## Collect once

Resolve a bare issue number through the current repository. A URL pins its repository. Keep full API results in the durable snapshot directory; send only refs, title, state, and dependency summaries to the coordinator context.

Relevant read surfaces:

```text
gh issue view <parent> --repo <owner/repo> --json number,title,body,comments,state,url
gh api repos/<owner>/<repo>/issues/<number>/sub_issues --paginate --slurp
gh api repos/<owner>/<repo>/issues/<number>/dependencies/blocked_by --paginate --slurp
gh pr list --repo <owner/repo> --state all --search <ticket-or-branch> --json number,state,headRefName,baseRefName,url
```

Pagination is required before concluding the child set or blockers are complete. Native sub-issues can be nested; deduplicate canonical repository/issue references. Where native relationships are absent, reconcile explicit sub-issue and blocked-by sections from cached issue bodies. An inaccessible endpoint is not an empty result. Keep parent requirements in the scope mapping even if it is only a grouping issue.

Dependencies specify what implementation needs. Hierarchy specifies feature scope. A closed dependency needs evidence appropriate to its use: a commit available to this branch, a reviewed contract, or a working API in the required environment. Snapshot shared contracts at a SHA; owner handoffs point to that snapshot rather than repeatedly scanning backend branches.

Primary references: [sub-issues API](https://docs.github.com/en/rest/issues/sub-issues), [dependencies API](https://docs.github.com/en/rest/issues/issue-dependencies).

## Branch from the correct tip

Use the repo's integration branch, such as `develop`, as trunk. A user-specified existing stack means start on its reviewed tip, not on the repo default branch. Pin the starting SHA; require every new branch to descend from the previous layer's accepted SHA.

The coordinator owns a clean publishing worktree. Ticket owners each have a durable implementation worktree. Git stack metadata is shared across these worktrees: serialize its mutations. Before publication, the owner has committed and detached its clean worktree so the publishing worktree can select its branch. Before returning a branch to an owner, release it from the publishing worktree too.

The current CLI can initialize a stack with a chosen trunk and adopt existing branches:

```text
gh stack init --base <trunk> <first-branch>
gh stack add <next-branch>
gh stack view --json
gh stack submit --auto --remote <verified-remote>
```

Create/register the layer with stack tooling before its owner starts, or adopt its completed branch using the installed CLI's supported operation. Verify that adopting it preserves the pinned parent. Do not silently rebase accepted commits or use broad staging flags to manufacture a layer. On resume, reconcile existing stack metadata before initializing anything.

`submit --auto` currently creates drafts. Shape each concrete PR body by calling the Skill tool with `pr`, then pass the saved Markdown through `gh pr edit --body-file`. Record the ticket reference, resulting behavior, validation, remaining acceptance, and predecessor. Use repo conventions for closing keywords; do not manually close an issue on PR creation. Mark ready only when its acceptance evidence allows it. Honor a user request to keep the entire stack draft.

An invocation requesting a feature and PR stack authorizes normal publication within that scope. A plan-only invocation does not. Follow actual harness approval requirements when a command needs elevated execution; preserve a reviewed checkpoint if publication is denied or unavailable.

## Verify once per publication

Inspect `gh stack view --json` and the new PR's remote head, base, state, and stack metadata. Compare its commit range with the recorded predecessor so later layers do not repeat earlier changes. Verify the native stack's trunk and ordering, rather than assuming that current GitHub base-ref fields always model adjacent branches the same way. For a one-ticket feature, report a single PR layer; do not invent another issue to force a multi-PR stack.

If publishing fails, check once whether the remote mutation actually succeeded, then retry only the missing operation. `submit` can partly succeed before returning an error. Reuse matching PRs and stack membership; do not duplicate commits or PRs. Polling unchanged CI or remote state is not coordinator work. Use its completion channel when available and distinguish pending, failed, and absent checks.

If a lower layer changes after successors exist, pause affected owners, preserve their checkpoints, repair that layer, then use the installed stack rebase/sync workflow. Changed trees need renewed relevant checks and review. `gh stack sync` can rebase and push; run it for a concrete synchronization need, not as a read-only heartbeat. Finish by verifying parent ancestry, stack membership, and final-tip evidence again.

Primary reference: [GitHub's stack CLI](https://github.com/github/gh-stack). Source verification for this skill used installed CLI help; execution should resolve changed syntax from its own help.
