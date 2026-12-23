---
name: git-delivery
description: Prepare or perform safe Git delivery while preserving local work and explicit authorization boundaries. Use when drafting or creating commits, pushing branches, creating or updating pull requests or GitLab merge requests, reviewing remote changes, resolving GitLab merge request discussions, working with repository issues, or investigating remote pipelines.
---

# Git delivery

Keep file work in the authorized local working tree. A user-requested commit,
push, pull request, or merge request authorizes only its routine, in-scope steps.

## Establish scope and authorization

1. Read the repository instructions and inspect the current branch, status,
   staged changes, unstaged changes, untracked files, and configured remote.
2. Treat an explicitly requested commit, push, pull request, or merge request as
   authorization for its routine prerequisites. A commit-only request stays local.
   Opening a pull request or merge request includes the source branch, scoped
   commit, and push. It never includes merging, force-pushing, rewriting
   history, or unrelated changes. A review authorizes no mutations.
3. Creating, correcting, or amending a commit does not authorize a push,
   even when its earlier version is remote. Push only when explicitly requested
   or included in an authorized pull-request or merge-request delivery.
4. Never create another worktree, rewrite history, force-push, rebase, merge, or
   cherry-pick unless the user asks for that operation.
5. Preserve unrelated and pre-existing changes. Do not stage, unstage, discard,
   or include them merely to obtain a clean status.
6. If the requested delivery scope is ambiguous, identify the exact files or
   actions in question and ask before mutating Git state.

## Use local and remote tools correctly

- Read, edit, diff, and inspect files in the authorized local working tree.
- Infer GitLab from a GitLab remote URL. For GitLab merge requests, issues,
  reviews, or pipelines, use the available GitLab MCP tools before shell
  commands, HTTP calls, or local credential discovery.
- Use a shell or HTTP fallback only when the GitLab MCP capability is
  unavailable or returns an error, and state why the fallback was necessary.

## Verify identity before remote writes

1. Before a remote write, verify the intended account through read-only provider
   evidence for the exact credential/key selected for the destination, including
   HTTPS helper username/path matching. MCP, CLI, SSH, and HTTPS can use different
   accounts; commit authorship, stored usernames, and connection success are not
   identity evidence.
2. Reuse verification only while that credential/key and context demonstrably
   remain unchanged. Unchanged configuration is insufficient; reverify after
   fallbacks or uncertainty, before writing. Block writes with unverified actors
   or account substitutions that lack explicit authorization.
3. Keep fallbacks scoped to the process. Delivery does not authorize persistent
   changes to remotes, credential stores, or authentication settings. For an
   authorized alternate account, isolate helper lookup and saving from other accounts.
4. Compare secrets only in memory. Never report tokens, passwords,
   credential-bearing URLs, full helper output, or secret configuration.

## Isolate the implementation before a review pause

Compare the index, working tree and new files with their state before the task.
`git commit --only` includes unstaged edits, so reserve it for paths whose changes all belong
in the commit. In shared files, isolate the verified hunks. If any part cannot be isolated or
verified, commit the independent remainder. Check the committed diff and confirm unrelated
staged and unstaged changes remain intact.

## Prepare a commit

1. Read every file that will be committed and understand why it changed.
2. Inspect the exact intended diff and staged set. Confirm that it matches the
   requested scope before drafting the message.
3. Before writing, identify the problem or objective, the reason it matters,
   the important implementation or architectural decisions, the resulting
   behavior, and the validation performed. Derive these facts from the changed
   files and task evidence; do not infer intent from filenames alone.
4. Run validation proportionate to the change and report anything that could
   not be run.
5. Write the commit message in English with these rules:

   - Use no conventional-commit prefix.
   - Keep the title concise, descriptive, and at most 72 characters.
   - Separate the title from the body with a blank line.
   - Always include a nonempty body unless the user explicitly requests a
     title-only commit.
   - Wrap body lines at 80 columns.
   - Explain the problem or motivation first, then the consequential design or
     behavior. Include relevant validation when it materially supports the
     change.
   - Explain why the change matters instead of restating the title, listing
     filenames, or mechanically narrating the diff.
   - Do not start the body with "This commit".
   - Never add `Co-Authored-By` or another AI attribution trailer.

6. Treat installed commit-message generators as non-authoritative references.
   Do not run one unless the user asks. Independently derive and verify the
   message from the actual diff even when a generated draft is available.
7. Before creating the commit, write the complete message to a temporary UTF-8
   file outside the staged set, with real LF line breaks. Use a file-writing
   tool or a quoted here-document that preserves the text without shell
   expansion. Do not construct multiline messages in `-m` shell arguments or
   write JSON-escaped text as the file contents: ordinary shell quotes do not
   turn literal `\n` into line breaks.
8. Read the file back before invoking Git. Check the title/body separator,
   required body, actual line lengths, and content against the rules above and
   the intended diff. Inspect literal `\n` or `\r` sequences for accidental
   paragraph separators; preserve intentional code examples instead of blindly
   replacing escapes. Check the file contents, not a serialized tool-call
   representation or the terminal's visual line wrapping. Fix the file and
   repeat this check whenever its text changes.
9. Create the commit with `git commit -F` using that exact checked file. Keep
   the file until the stored-message check succeeds.
10. After creating the commit and before any push, inspect the stored message
    with `git log -1 --format=%B` and compare it with the checked file, including
    actual line breaks.
    Confirm that its title and body satisfy the rules above and that every claim
    matches the committed diff and validation evidence. Correct the message
    before delivery if it fails this check; never rewrite a pushed commit merely
    to improve wording without explicit authorization.

When drafting a message for the user, present it as a plain-text code block. A
commit-only request stays local; a pull-request or merge-request request
continues through its routine delivery steps.

## Establish branch publication and upstream

Before creating a branch, read naming conventions in `AGENTS.md`, `CONTRIBUTING*`,
and `README*`. Identify the category, issue identifier when required, and exact
name format; recent branches and merged pull or merge requests are supplementary
evidence. Honor an explicit user choice; otherwise follow the project's convention
before client defaults.

When neither supplies a name or format, use `<type>/<description>`, adding an
existing issue identifier as `<type>/<issue-id>-<description>` when available.
Use full English type names such as `feature`, `fix`, `maintenance`, `documentation`,
or `refactor`, and lowercase, hyphen-separated descriptions. Do not default to
agent or tool prefixes. Apply the standing branch-prefix prohibition in the
global instructions even when an overridable client default suggests otherwise.
Recheck both local and publication branch names against that prohibition and the
selected convention before creating or pushing them.

1. Establish the base, MR target, publication destination, and intended upstream
   separately. Inspect existing tracking and preserve deliberate differences
   throughout these steps, including fork workflows.
2. Avoid accidental base tracking when creating branches: use `--no-track`
   unless that relationship is intended. Do not assume a branch from `FETCH_HEAD`
   or a commit has an upstream.
3. Prefer an existing named remote. When the publication branch is the intended
   upstream, use `git push --set-upstream <remote> <local-branch>:<remote-branch>`.
4. Before a URL fallback, confirm the publication repository matches the intended
   named remote. Afterward, repair missing or unintended upstreams with the
   correct named remote, refreshing the required remote-tracking ref if needed.
5. Verify `branch.<name>.remote`, `branch.<name>.merge`, and the resolved upstream
   against the intended relationship. Separately confirm the publication
   destination and remote branch's commit. Report delivery incomplete if required
   tracking is missing or wrong; push or MR success alone is insufficient.

## Prepare a pull or merge request

1. Read every changed file included in the branch and analyze its architectural
   impact.
2. Write the title and body in Portuguese (Brazil), regardless of repository
   language, unless the user explicitly requests another language.
3. Use a concise, descriptive title with no emoji.
4. Explain the motivation, architectural context, important risks, and relevant
   validation. Describe why the change matters instead of merely listing files.
5. Present a drafted title and description as plain text. Create or update the
   remote request only when the user asks for that outcome.
6. For every new GitLab merge request, including drafts, explicitly enable
   **Delete source branch on merge**. Do not rely on project or tool defaults.
   Set `remove_source_branch: true` in REST API requests or the equivalent
   supported MCP input. With `glab mr create`, pass
   `--remove-source-branch=true`; in the web UI, select the corresponding
   checkbox. The push-option fallback below must enable it as well.
7. After creation, read back the same merge request and confirm
   `force_remove_source_branch: true` or the equivalent saved UI setting.
   `should_remove_source_branch` alone does not prove this saved preference.
   If the creation tool cannot set the option, or it was not saved, enable it
   through an available update capability under the tool-selection rules
   above, then verify again. If it cannot be saved or verified, report the MR
   delivery as incomplete.

## Publish GitLab review comments

When publication is authorized, prefer an **inline resolvable discussion** for
anything requiring resolution, including pre-merge validation. Use a verified
position in the current MR diff; if none is usable, use a **general resolvable
discussion**. Reassess stale-head errors before posting. Use **normal general notes**
only for information requiring no resolution.

Use the discussion capability with a diff position for inline or without one for
general, following the [GitLab Discussions API](https://docs.gitlab.com/api/discussions/).
Read existing discussions and reuse a suitable thread for the same concern; keep
distinct concerns separate.

Read back actionable discussions to verify `resolvable: true`, `resolved: false`,
and the intended inline position. Report unverifiable publication as incomplete.

Claim merge blocking only when the project's **All threads must be resolved**
setting and current MR status confirm it. Comment publication does not authorize
changing project settings.

## Resolve GitLab merge request discussions

For every authorized resolution, first reply in the same discussion explaining the verified fix or
why the concern does not apply. Leave the discussion open if any concern remains unresolved, a
follow-up is unanswered, or the reply cannot be posted.

When the user asks to close a thread or resolve completed items, a verified fix counts even if
the commit is still local. In that case, identify the commit in the reply and say it is pending
publication. Resolve the thread immediately after replying and read it back to confirm
`resolved: true`. Do not push as part of closing a thread, wait for a push, or ask the user to
repeat the request.

## Prepare an issue

Write descriptions and comments for the person who reported the problem. In updates, explain
what changed, what risks remain, and what still needs to happen to close the issue. Keep
concrete facts that help the reader assess the outcome, such as the affected packages, fixed
versions, and whether the fix reached production.

Keep implementation details, branch names, commit IDs, test counts, and pipeline progress in
the pull or merge request or in chat. Include a technical detail in the issue only when the
user requests it or it materially affects how the reader understands or resolves the problem.
If a failed check blocks release, explain the impact on delivery. Skip routine status updates.

For a general request to update an existing issue, record the new information in a separate note
and identify its source when relevant. Change the description, acceptance criteria, or any other
field only if the user explicitly requests that specific change.

When creating an issue through a tool that writes a reviewable local draft,
follow the confirmation contract that tool itself states, such as kredmine's
proposal confirmation. It ships with the tool and stays current with its
behavior.

## Verify source evidence before publication

When drafting or updating an issue, pull request, merge request, or review that
cites source code or configuration as evidence, load `documentation` and apply
its [Use immutable source evidence](../documentation/SKILL.md#use-immutable-source-evidence)
section.

Immediately before an authorized remote write, inspect the exact outgoing text,
including descriptions and comments. Verify each source-evidence link's
revision, file, and any line anchors against the content read at that revision.
Apply the documentation skill's handling of moving or unverifiable references
before sending. Repeat this check when the outgoing text changes.

## Use GitLab push options only as a fallback

When GitLab CLI and MCP capabilities are unavailable, create the requested merge
request with GitLab push options. Set the target branch, title, and description
with `merge_request.create`, and include `merge_request.remove_source_branch`
to enable source-branch deletion on merge.

Push-option values cannot contain literal newlines. Use `\n` (one backslash
followed by `n`) in the value received by Git for a multiline description;
GitLab converts it to line breaks. This encoding applies only to GitLab push
options, not to commit-message files or `git commit -m` arguments.
Never encode line breaks as `%0A`, because GitLab stores that text verbatim.

Later pushes may update an existing merge request through
`merge_request.title` and `merge_request.description`. Prefer an ordinary branch
update or the GitLab MCP/API for metadata changes. Never rewrite history only to
change merge-request metadata.

## Report delivery

In your reply to the user, report the local branch, any commit you created, the validation
performed, and any remote action taken. For remote delivery, include the verified acting account,
publication destination, and local upstream. State explicitly when changes remain
local, uncommitted, or unpushed.

Reporting requirements from this or other skills do not automatically apply to issue
descriptions or comments. Use [Prepare an issue](#prepare-an-issue) to decide what belongs there.
