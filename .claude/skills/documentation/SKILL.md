---
name: documentation
description: >-
  Create, edit, review, reorganize, or synchronize durable Markdown documentation. Use for README
  files, docs, runbooks, CLAUDE.md, AGENTS.md, Copilot instructions, skill and command instructions,
  changelogs, and any task that writes or changes documentation or exposes canonical AGENTS.md
  guidance to Claude, Codex, and Copilot without duplicating it.
---

# Documentation

Apply these rules when creating, editing, reviewing, or reorganizing
documentation. Inspect the target document and its authoritative sources before
changing content.

## Preserve the requested scope

- Treat examples named by the user as the edit targets, not as permission to
  rewrite adjacent content.
- Before removing content as duplication, verify that it has the same audience,
  execution boundary, inputs, outputs, and configuration semantics as its
  proposed replacement. If any of these differ, preserve it.
- Treat commands for host versus container, bridge versus host, interactive
  versus non-interactive use, and configuration that transforms canonical
  defaults for a supported mode as distinct operational workflows. They are
  not duplicates merely because they produce the same result or repeat some
  source values.
- When replacing copied facts with an authoritative pointer, preserve nearby
  procedures unless the user explicitly includes them, they directly
  contradict the requested change, or leaving them unchanged would make the
  edited instructions incorrect.
- When uncertain whether content is reference duplication or an operational
  recipe, preserve it and report the possible duplication instead of deleting
  or consolidating it.
- Report unrelated stale or improvable content separately instead of editing
  it opportunistically.

## Write operational guides for a first-time reader

Place each procedure where the reader decides to use it. When similar situations call for
different actions, describe the choices by their intended outcomes. Use a table when it helps
readers choose. Link to any steps the paths share.

- At each step, say who acts, where to start, what to do and why. Name the file, screen or tool
  the reader needs. Say which changes belong together, in what order to make them and who takes
  over when responsibility changes.
- Introduce fields, UI labels and generated headings where the reader encounters them. Name the
  file, object or screen that contains them. Explain what reads a field or what decision a label
  helps the reader make. Use a verified example when it resolves ambiguity. Link to the named
  section when referring to another step.
- Distinguish what the reader does, what happens automatically and what the reader only verifies.
  Put applicable approval and recovery instructions before the action they govern. If people or
  work already in progress depend on what is changing, identify what must keep working.
- End with how to verify the result from the perspective of the person or system that relies on
  it, including any behavior that must continue. If success can leave no visible change, explain
  how to recognize it. Say where to record evidence when required and what remains unverified
  if the result cannot be observed.

## Format Markdown consistently

- Use normal sentence case for headings; do not use CamelCase titles.
- In Markdown table separator rows, use spaces around the dashes, such as
  `| --- | --- |`.
- Use the Markdown line width explicitly enforced by the repository. When the
  repository defines no width, wrap ordinary prose written or changed by the
  current task at 100 columns. Count list markers, blockquote prefixes, and
  indentation toward the target.
- Treat 100 columns as a soft limit. Tables, code blocks, HTML, URLs, paths,
  link destinations, and indivisible identifiers may exceed it. Never damage
  Markdown syntax or split an indivisible token solely to meet the limit.
- Preserve untouched prose and avoid whole-file line-width normalization unless
  the user explicitly requests it.
- Prefer the repository-approved Markdown formatter when one exists. Do not
  add a formatter or dependency without applying `dependency-decisions` and
  obtaining user approval.

## Keep content durable

Never embed information that will silently become stale as the code evolves:

- Do not hardcode counts such as tool, graph, or entity totals. Omit the number
  or link to the authoritative source instead.
- Do not put current version numbers in prose. Historical statements such as
  "removed in v2.1" are allowed.
- Do not copy reference inventories maintained in code, such as tool names,
  modules, CLI subcommands, environment variables, schema fields, model names,
  proxy aliases, or defaults, when an authoritative pointer gives the reader
  everything needed.
- Preserve complete, copy-ready operational configuration when it is required
  to transform canonical defaults for a documented mode or execution boundary.
  Link to the authoritative base, state why the overlay differs, and verify the
  repeated values against the current source instead of replacing the recipe
  with a pointer.
- Use placeholders for private data, secrets and values readers must supply. If a real value
  makes an example easier to follow, choose one that is safe to share, label it as an example,
  link to its authoritative source and show readers where to find their own value.

Use qualitative language for quantities so documentation remains accurate as
the code evolves. Never reproduce content merely to support another consumer.
Use an import, include, relative symlink, or authoritative pointer instead. Omit the pointer
only if the reader already loads the source whenever the rule applies. If the consumer
supports none of these mechanisms, report the compatibility limitation rather than creating
another manually synchronized source.

Shared skills must work without a global `AGENTS.md` or other personal instructions. Before
removing an essential rule, verify that an equivalent rule remains in the skill itself or
in a bundled reference the skill loads whenever the rule applies.

## Use immutable source evidence

Distinguish navigation links from evidence links. Use relative repository paths
for ordinary navigation to content that should follow the current branch. When a
document cites source code, configuration, or a specific line range as evidence
for a claim, use the provider's permalink bound to the full commit SHA. Never
anchor durable evidence to a moving branch, tag, or default-branch URL.

Resolve the exact revision through the repository provider connector or API and
read the cited content at that revision before writing the link. Verify that the
referenced lines support the surrounding claim, then use the provider-generated
permalink and its stable line anchors. Do not guess a SHA, combine line numbers
from one revision with another revision, or silently move an existing permalink
to a newer commit.

Preserve an existing immutable link when it still supports the claim. If the
exact revision or cited range cannot be verified, mark the reference as
unverified or omit the claim instead of replacing it with a moving link.

## Verify claims and lifecycle

Treat behavior as current only after checking its authoritative code,
configuration, test, or generated source. Label intended behavior as planned
and link to its proposed architecture record; do not describe it as available.
Preserve explicitly historical statements as history. When a claim cannot be
verified, say so or remove it instead of presenting an inference as fact.

When one guide replaces another, follow the links readers use to find the procedure in
indexes and READMEs. Check both the link text and its destination. Send readers performing
the task today to the current guide and label any links kept for historical reference.

## Distinguish README.md from agent instructions

Keep `README.md` user-facing. Cover setup, operational usage, and runbooks,
answering "how do I run this?"

Keep `CLAUDE.md`, `AGENTS.md`, skills, and equivalent agent instructions
AI-facing. Record architectural context, cross-file invariants, non-obvious
constraints, and decisions with their rationale, answering "why is the code
structured this way, and what breaks if I change it?"

## Keep one source of truth for agent instructions

Apply the compatibility topology in this section only to project-wide guidance
at a repository root. Do not create repository compatibility paths inside a
global client configuration directory, a skill package, or a scoped
subdirectory instruction boundary. Global and scoped instructions follow the
layout of their owning client or tool.

At a repository root, treat `AGENTS.md` as the only source of project-wide AI
guidance. Apply the creation, consolidation, replacement, and validation steps
below only when authorized work creates, edits, or sets up project-wide AI
guidance, including the compatibility updates necessary for that work. In that
scope, ensure `AGENTS.md`, `CLAUDE.md`, and `.github/copilot-instructions.md`
exist without copying the canonical content. The presence of an instruction
file alone does not authorize setup during read-only or unrelated work.

Expose `AGENTS.md` through compatibility files:

- keep `CLAUDE.md` as a regular file whose only content is the plain import
  `@AGENTS.md`, followed by a newline;
- keep `.github/copilot-instructions.md` as a relative symbolic link to
  `../AGENTS.md`.

Create `.github/` when needed. Never copy shared instructions into either
compatibility path, and never maintain byte-identical regular-file copies. Put
all project-wide rules in `AGENTS.md`. Use a supported scoped instruction file
only for genuinely consumer-specific rules; do not append them to these
repository-wide compatibility paths.

When existing files differ, inspect every one before changing them. Consolidate
unique, non-conflicting project-wide guidance into `AGENTS.md`, resolve material
conflicts with the user, then replace the compatibility files with the import
and relative symlink above. Never discard unique guidance merely to enforce the
layout.

After every canonical change, verify that `CLAUDE.md` contains exactly
`@AGENTS.md` plus its final newline and that
`.github/copilot-instructions.md` resolves through the relative symlink to the
root `AGENTS.md`. Revalidate all three paths before delivery.

## Maintain tables of contents

When editing a Markdown document that already has a table of contents, first confirm
that the document category permits one. Remove it from an excluded AI-facing or
template artifact. Otherwise keep it synchronized with the final heading tree: add
missing entries, remove stale entries, preserve document order, update renamed
headings, and confirm that every link resolves to the intended heading under the
repository's Markdown renderer.

For long-form user-facing Markdown, create a table of contents when it would
materially improve human navigation. Include substantive sections and relevant
subsections.

Do not add a table of contents to AI-facing instruction or architecture artifacts.
This includes `AGENTS.md`, `CLAUDE.md`, skills, slash commands, Copilot instructions,
architecture plans, ADRs, decision records, and their templates. Clear headings and
the architecture index provide navigation without duplicating tokens or creating a
second heading inventory that can become stale. An `architecture/README.md` index is
not an internal table of contents.

Also omit tables of contents from short documents, templates, changelogs, generated
files, and other documents where they add little navigational value.

## Prefer authoritative pointers

Instead of duplicating evolving information, point to its authoritative source:

| Instead of… | Write… |
| --- | --- |
| Listing entity types or relationships | Link to the schema that defines them |
| Listing configuration constants with defaults | Link to their documented definitions |
| Listing environment variables with values | "see `.env.example`; annotated list" |
| Configuring a mode that differs from `.env.example` | Keep the verified, copy-ready overlay and link to `.env.example` as its base |
| Listing module files | Link to the source directory and its architecture overview |
| Enumerating the passes of an algorithm | Describe the behavior readers rely on and link to the implementation for the sequence |
| Hardcoding model names | Link to the configuration that selects the models |
| Stating concurrency defaults | Point to the definition of the limit and show where to override it, if supported |

## Keep agent instructions concise

Include information that cannot be derived by reading a single file:

- Data flow and why operation order matters.
- Load-bearing constraints with non-local consequences.
- Cross-file coupling and shared state.
- Gotchas that span multiple files.
- Architectural decisions with permanent consequences.

Keep specific values such as concurrency limits, batch sizes, and function
names in code comments. Describe the invariant in agent instructions and point
to the authoritative file instead of duplicating the value. Move reusable procedures or
task-specific reference material to skills so they load only when relevant. Keep a project's
rules for maintaining its own guide in the applicable project instructions.

Use the `architecture-records` skill when documentation changes a durable
cross-component invariant, ownership boundary, stage order, failure meaning, or
recovery rule. Keep the extended rationale in the architecture record and only
the current load-bearing rule in agent instructions. That skill excludes the workflow
rules of shared agent skills, which keep their reasons in the skill itself.

## Validate coupled documentation

Search for duplicate or contradictory descriptions in affected documentation,
agent instructions, skills and their references, architecture records, and
configuration examples. For each changed rule, identify its authoritative owner
and compare the coupled descriptions' audience, scope, triggering conditions,
exceptions, and normative force. Similar wording can describe distinct workflows;
different wording can impose conflicting requirements on the same one.

When correcting a procedure, trace the same decision through the other supported paths where it
occurs. Check the instructions readers encounter on each path against the source for that version.
When clarifying a step, preserve the conditions that determine which action to take. Check incoming
links against the rendered headings and verify that tables, numbered steps and examples read as
intended. For discrepancies outside the edit scope, report where they occur and how they affect the
reader.

Keep the normative rule in its owner. Before removing a copy, follow
[Keep content durable](#keep-content-durable) and verify that each affected consumer loads
the rule when it applies, directly or through a supported reference or import. Update stale
examples and retain distinct enforcement checks and operational recipes. If two owners still
prescribe incompatible behavior, resolve the policy choice before editing instead of choosing
precedence silently.

This is the consistency check for the affected text during ordinary authoring and
review, not an additional full audit or independent-review requirement. Architecture
reviews apply it to coupled records, instructions, and implementation descriptions;
their runtime conformance checks remain in `architecture-records`.

Before handoff, validate affected links, anchors, paths, and symlinks. Exercise
changed commands or executable examples in the repository-approved environment
when practical; otherwise report them as unverified. Run available Markdown and
whitespace checks, inspect untracked files as well as the diff, and report the
validation performed.

## Preserve historical anchors

Treat version anchor paragraphs as records of what was true at a historical
moment. Do not retroactively edit them or apply current-state staleness rules to
them.
