# Reviews and completion

## Review or formal audit when the user selects it

Identify the reviewer's actual settings. Recommend a capable model different from the advisor.

A reviewer reads and reports; it never edits or delivers. In every review or audit, consult
applicable architecture records. Cite the decision governing the scope and phase. Reopen it only
for material new evidence, a changed premise, or an explicit user request. Report implementation
drift against that decision without asking the user to choose the design again.

Start each authorized independent review in a fresh reviewer context, including a new phase or
materially different scope in the same project. In Codex, call `spawn_agent` with
`fork_turns: "none"`. Pass the original request and decisions, applicable instructions and
records, the current plan if chosen, the relevant proposed scope or final diff, and actual
validation evidence. Withhold the intended verdict.

Resume a reviewer (`followup_task` in Codex) only to continue the same review in the same phase
and approved scope. This includes finishing pending checks, clarifying evidence, and rechecking
findings. A continuation is part of the original review.

Before pausing for decisions on findings, the implementer must
[commit verified work](../../git-delivery/SKILL.md#isolate-the-implementation-before-a-review-pause)
without waiving outstanding checks.

The implementer presents each finding for a decision before corrections or further implementation.
For each option that would establish or change a durable design decision, including keeping current
behavior, name the architecture record and state exactly what selecting it authorizes recording.
Separate that permission from any code change. Undecided items remain pending.

On each reply, the implementer checks the actual choice for lasting design impact. Cite an existing
decision without duplicating it. For a new or changed decision, obtain any missing recording
permission and use `architecture-records` to record its scope, rationale and rejected alternatives
before dependent work, even if no code changes. Keep each outcome, reasons supplied, approved
changes, incidental details and unconfirmed hypotheses in the task or merge request.

Use the selected timing:

- Pre-edit review examines a proposed high-risk approach before affected implementation.
- Pre-write review examines an external payload and its authority before the write.
- Final review examines the completed result, consumers, checks, and scope. Recheck a material
  correction within the selected scope; ask before an additional review outside that choice.

If a selected reviewer is unavailable, hold only the phase that depends on it: affected
implementation, external write, or completion. The user may explicitly withdraw the review for
remaining work. An unselected or declined review never blocks. An advisor or author reread does
not count as an independent review, but author verification is always required. An ordinary
read-only reviewer does not itself trigger a multiple-implementer plan recommendation.

## Checks shared by all routes

Before completion, verify that the task's actual process choices and chronology comply with
applicable instructions. Check the presentation and user release against
[proposal approval](../SKILL.md#present-the-proposal-and-wait-for-approval), including any material
revision. A plan-only deliverable has no implementation release.

Apply `test-quality`'s **Review test evidence before closure** to added or materially changed
tests and existing tests cited as decisive evidence. Check what the production boundary actually
observes, an observation independent of configured mocks, and sensitivity to a plausible defect.
A selected independent test review can be reused when it examined those criteria. Skipped or
quarantined tests provide no passing evidence. Do not claim full validation from a partial check.

Check the requested outcome, affected consumers, governing instructions, actual validation,
final diff, repository status when applicable, and limitations. Missing required evidence,
authorization or external approval remains unresolved; a preferred model or an unselected audit
is not such a prerequisite. Do not create a substitute plan or closure-matrix artifact to bypass
the user's choice. Report unverified results as unverified.

Before closing either a formal-plan or direct route, inspect a same-subject brief under `briefs/`
when one exists. A decided item still marked `registro pendente` holds affected closure while an
actual decision-recording owner named for it is missing. A declined plan does not become an
invented owner. Report open items and note them in a chosen plan; an open item blocks only if it
represents a separate required validation, authorization, or access condition.

## Proportional author closure

For routine local work, verify the outcome, cheap local check, final diff and status. A selected
result review adds its verdict but does not force a plan or matrix.

For non-trivial local work, trace the changed path and affected consumers, perform proportional
validation and a focused author pass against the original request and authorities, then inspect
the diff and status. A chosen compact plan records its current steps, evidence, limitations,
selected review status, and verdict. Direct work needs no matrix.

For a routine external editorial correction, perform the exact-diff, precondition,
reconciliation, and read-back checks in [external-action routes](external-actions.md). For a
bounded additive external action, verify each intended item against one authoritative external
ID, exact target, request or content, multiplicity, expected state, and prohibited effects.
Selected pre-write reviews finish before writing. With a chosen compact plan, record the author
verdict and delivery evidence there. Without one, report the same evidence directly. Neither
route requires a second independent closure pass solely because the action is external.

## Selected full conformance audit

Strongly recommend this audit for high-risk or architecture-governed work. Perform it only when
the user selects it, with the selected auditor; an independent audit does not also require a full
author audit. Without this choice, use proportional result verification above, with no mandatory
matrix, systematic reread, or second pass. After candidate implementation and applicable validation:

1. Reread the original request and later explicit decisions, governing architecture records,
   coupled global and repository instructions, and applicable skills. If a plan was chosen,
   reread its complete current version as well.
2. Reconstruct the implemented path from the full diff, including new files, code,
   configuration, tests, fixtures, observed effects, and validation artifacts. A passed command
   supports only what it actually asserted.
3. Account for every outcome, scope boundary, governing invariant, affected consumer, failure
   path, replan condition, and required validation obligation. With a full formal plan, the plan
   owner records evidence in the closure matrix without waiting for user decisions. Use concise
   evidence pointers and `verified`, `not applicable: <reason>`, or `unresolved: <reason>`.
   Without a plan, account for the same evidence and report the verdict without creating a
   hidden plan or matrix.
4. Trace both directions, with the plan step included only if one exists:

   ```text
   architecture invariant -> [chosen plan step] -> code/config owner -> consumers -> test/replay
   changed file/effect -> user authorization and instructions -> [chosen plan scope]
                       -> governing invariant or explicit local objective
   ```

5. Mark each unsupported, skipped, or unavailable required check as `unresolved`. Recording the
   gap does not waive the check, and a passing row cannot satisfy it. Present each mismatch for
   the user's decision. Apply only approved corrections at the lowest incorrect authority.
   Within the selected audit scope, rerun invalidated checks and recheck conclusions affected by
   the correction. Ask before an additional audit outside that scope.
6. Perform a second conformance pass only if selected. Use fresh context for an independent pass;
   do not add an author second reading when no second pass was chosen. An unavailable selected
   reviewer holds only its dependent phase until it runs or the user withdraws it.

When both are chosen, store the audit's matrix and verdict in the plan. Choosing a full plan alone
does not choose this audit. Keep raw logs, costs, and replay events in their operational owners.
A material change to an in-scope or coupled artifact invalidates the affected conclusions. Rerun
invalidated result checks and recommend the needed review scope; repeat a review or full audit
only within the user's selected scope or after a new choice. A formatting-only or evidence-wording
fix needs only the affected evidence and diff rechecked; a review finding still requires the user's
individual decision before that fix.

## Completion gates

Complete only when the requested outcome and consumers are verified, required validation and
author checks have passed, proposal approval is established, the final diff is scoped, and
limitations are accurately reported.
The same-subject brief check applies to direct work too. For a chosen plan, its linked user review,
lifecycle status, and task-plan projection must agree. A selected review or audit holds its
dependent phase until completed or explicitly withdrawn. A declined audit, matrix, or second pass
does not block completion; do not claim it occurred. For executable high-risk changes that
require focused regression protection, demonstrate that the protection fails for the intended
reason without the fix and passes with it. If the negative control cannot safely or practically
run, report that limit and leave the high-risk gate unresolved unless governing authority
explicitly accepts alternative evidence; do not call unmeasured sensitivity measured. For external
actions, authoritative read-back, exact delivery, and absence of prohibited effects are additional
gates. If any independent prerequisite is unresolved, leave the work pending and state the concrete
blocker rather than weakening it.
