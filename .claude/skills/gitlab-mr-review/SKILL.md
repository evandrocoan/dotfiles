---
name: gitlab-mr-review
description: Review GitLab merge requests and decide which findings warrant publication or must be addressed before merge.
---

# GitLab merge request review

## Load applicable skills

- Read `~/.claude/skills/git-delivery/SKILL.md` for every GitLab MR review.
- Read `~/.claude/skills/test-quality/SKILL.md` before evaluating, creating or running tests.
- Read `~/.claude/skills/gitlab-ci/SKILL.md` when investigating GitLab pipelines, jobs or CI configuration.
- Read `~/.claude/skills/docker/SKILL.md` before choosing or running container-based checks.

Open the actual files before the corresponding work so their instructions are available in context.

## Decide what deserves a comment

Consult applicable architecture records. Cite the governing decision when assessing deviations.
Reconsider the design only for material new evidence, a changed premise or an explicit user
request. This never reopens a closed discussion or authorizes editing the record.

Publish findings that help the author decide or act. State what fails or can improve, under which
conditions it matters, what evidence supports it, and the smallest useful correction or next step.
Prioritize observed consequences, affected users or workflows, regression risk and confidence in
the diagnosis. Keep cosmetic preferences and speculation without actionable evidence out of the MR.

Read complete current discussions, including the other reviewer's findings and closed threads.
Compare the defect, its impact and the necessary correction before publishing. Reproducing or
rephrasing an already reported problem with the same impact and correction does not justify
another public comment; keep that confirmation in the native summary. In an open discussion,
reply when new evidence changes the impact, safe correction or review decision, when a necessary
author answer is missing, or to explain a verified fix or invalid concern. Keep useful supplements;
separate defects may warrant separate discussions even on the same line.

A closed discussion stays closed, including when it was closed without any explanation. Treat
that concern as resolved or will not fix. Do not reopen it, demand justification, or recreate the
same concern elsewhere even if the original problem still reproduces. Closure alone is not proof
that the code was fixed. A genuinely different defect remains eligible; changing the wording or
adding another reproduction does not make it different.

When verified on the MR base, say in the opening sentence that the problem already existed before this MR
and cite the evidence. Explain any new exposure or impact caused by the changes. State when the
origin is uncertain. Classify a pre-existing problem as requiring action before merge only when
the MR introduces or materially worsens its impact, or when it prevents meeting an identified,
applicable requirement of this MR. Name that impact or requirement in the comment. Use
`git-delivery` for claims about whether GitLab itself prevents the merge.

## Label automated review comments

Start each published automatic-review finding and substantive reply with exactly one of these
Markdown prefixes. Keep both brackets inside the bold formatting, as shown.

**[Corrigir antes do merge]** A demonstrated problem or unmet requirement needs action in this MR.

**[Corrigir em outra entrega]** A demonstrated problem warrants follow-up. Explain why this MR can proceed.

**[Sugestão opcional]** An improvement has a concrete benefit and remains the author's choice.

**[Preciso de uma resposta para avaliar]** Ask for the specific missing information and say which
review decision depends on it. Report other unverified concerns as gaps in the final summary.

Support findings with evidence from code, a test, or a reproduction. If new evidence changes the
priority, use the new label in the same discussion and explain what changed the assessment.
