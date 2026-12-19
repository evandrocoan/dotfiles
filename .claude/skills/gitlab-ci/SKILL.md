---
name: gitlab-ci
description: Design, create, edit, review, secure, validate, and troubleshoot GitLab CI/CD pipelines, shared templates, and CI/CD components. Use when an agent works with .gitlab-ci.yml, GitLab CI YAML includes, workflow or job rules, stages, needs or DAGs, artifacts, caches, inputs, variables, runners, downstream or child pipelines, monorepo change scoping, containerized CI, shared image catalogs, image or package promotion, security scanners, merge request reporting, CODEOWNERS gates, deployment gates or verification, or GitLab pipeline failures.
---

# GitLab CI/CD

Treat a pipeline as an executable trust, control-flow, and data-flow graph. Preserve
reproducibility, least privilege, snapshot identity, and an honest distinction between a successful
check, an incomplete check, and a skipped check.

## Follow the core workflow

1. Read the workspace instructions and inspect the repository's current branch and worktree before
   changing pipeline files. Preserve unrelated local changes.
2. Discover `.gitlab-ci.yml`, included YAML, component templates, scripts, Docker or Compose files,
   deployment configuration, and the project instructions that define how validation must run.
3. Build a pipeline-source matrix before editing: determine the intended behavior for merge
   requests, branches, tags, schedules, manual/API runs, and downstream or child pipelines. Include
   protected and fork contexts where relevant.
4. Inspect the fully merged configuration and all included definitions. Treat a moving include,
   inherited variable, or hidden job as executable code, not as documentation.
5. Model control flow from `workflow:rules` to job `rules`, then through `needs`, stages, manual
   gates, environments, and downstream triggers. Model data flow separately through artifacts,
   reports, caches, variables, and inputs.
6. Identify trust boundaries: who can change the pipeline, which runner executes it, which
   untrusted code it runs, which credentials it can receive, and which project or environment it
   can mutate.
7. Make the smallest coherent change across the root configuration, included templates, job
   scripts, and coupled runtime files. Do not duplicate one policy in several layers unless each
   copy has a distinct enforcement role.
8. Validate syntax, merged configuration, graph shape, and representative source scenarios. Do not
   create a pipeline, retry a job, cancel work, or mutate remote GitLab state unless the user
   explicitly authorizes that action.

## Keep job orchestration readable

Before adding or extending a job, compare the closest existing jobs and their resolved templates.
Match both their inheritance and where they keep executable logic. Reusing `extends` or anchors
alone does not preserve the repository's pattern if comparable jobs invoke versioned scripts.

- Keep pipeline configuration and short orchestration calls in YAML. Extract substantial
  procedural logic, such as fixture setup, assertions, parsing, or control flow, into a cohesive
  repository-owned script or existing task entry point. Nested shell strings and heredocs that
  obscure reading, linting, or local execution are extraction signals, even for a single job.
- Reuse the repository's script locations and invocation conventions. Local validation and CI
  should invoke the same implementation with explicit inputs. Moving a long shell block into
  another YAML file, anchor, or hidden job alone does not make it independently executable.
- Keep simple commands inline when extraction adds only indirection. Decide by readability,
  testability, and the surrounding conventions, not a fixed line count. Do not introduce a generic
  framework or new template layer solely to shorten YAML.
- Preserve the execution contract when extracting: interpreter, working directory, inputs,
  failure propagation, cleanup, output paths, and runtime restrictions. Keep existing template
  responsibilities in their owner. For containers, verify how the script reaches the runtime;
  do not add dependencies or package test-only code in a published image merely to relocate it.
- Validate the extracted entry point through its actual invocation, including relevant negative
  cases. Check that the job still runs it, changes to its source select the affected jobs where
  path filters apply, and required checks and publication gates remain intact.

## Route to the relevant reference

- Read [pipeline-design.md](references/pipeline-design.md) before changing `workflow`, `rules`,
  stages, `needs`, manual jobs, deployment gates, retries, or downstream pipeline topology.
- Read [templates-and-data.md](references/templates-and-data.md) before changing includes,
  components, inputs, `extends`, anchors, artifacts, reports, caches, checkout, or submodules.
- Read [security-pipelines.md](references/security-pipelines.md) before adding or reviewing SAST,
  security reports, central security templates, merge request comments, diff-scoped findings,
  CODEOWNERS checks, or approval gates.
- Read [runners-and-secrets.md](references/runners-and-secrets.md) whenever a task touches runners,
  executors, tags, tokens, protected resources, forks, Docker daemon access, privileged execution,
  or cross-project access.
- Read [containerized-ci.md](references/containerized-ci.md) before creating, changing, or
  reviewing containerized jobs. Apply its prepared environment rules even when a job inherits
  its image and the change only touches its script. Use the same reference for prebuilt CI images,
  repository-owned CI wrappers, writable container workspaces, and container lifecycle and cleanup.
- Read [monorepos-and-delivery.md](references/monorepos-and-delivery.md) before changing path-scoped
  monorepo jobs, sharding, build artifacts, image publication, package promotion, or diagnostics
  collected from parallel jobs.
- Read [shared-image-catalogs.md](references/shared-image-catalogs.md) before changing a repository
  that builds, validates, scans, or publishes multiple reusable container images for downstream
  projects.
- Read [deployment-verification.md](references/deployment-verification.md) before adding or
  reviewing post-deployment identity, content, rollout, health, smoke, or drift checks against a
  live environment.
- Read [validation.md](references/validation.md) before declaring a pipeline change valid or a
  failure diagnosed.

## Preserve ownership boundaries

- When application startup, builds, or tests use the revision GitLab checks out for the job,
  run them from that checkout and write ordinary generated files there. Do not clone, copy, or
  archive the source into a second working tree merely to separate build or test output.
- GitLab CI owns pipeline admission, job scheduling, dependencies, data transfer, credentials,
  environments, and remote pipeline state.
- Load the `docker` skill for image selection and pinning, Dockerfiles, image construction,
  BuildKit, Docker Compose, container runtime behavior, Docker socket access, or privileged
  containers. GitLab CI decides when and where the job runs; Docker decides how the containerized
  workload is built and executed.
- Load the `bash-scripts` skill before creating, editing, reviewing, or debugging shell scripts or
  non-trivial shell blocks embedded in CI YAML.
- Load the repository's dependency-decision workflow before adding an image, package, analyzer,
  service, or CLI that is not already authorized by the project.
- Before choosing a new CI test command, image, runner, or service route, compare it with the
  repository's documented local and CI wrappers and Compose workflow. Keep an existing approved
  route when it covers the requested behavior; an open merge request or favorable review does not
  authorize a different route.
- Start every auxiliary service dependency created for a CI job through a
  repository-owned Docker Compose model. Do not declare GitLab `services:` in
  CI YAML or start such dependencies with `docker run`, a bare server command,
  or a shell background process. Apply this rule to included templates and
  repository wrappers as well. Service-free wrappers and Compose log followers
  remain valid. When modifying a job that already starts auxiliary services directly, report that
  lifecycle separately. Migrate it only when the requested change includes that lifecycle or the
  requested behavior cannot be achieved within the existing approved route, after verifying
  approved daemon access.
  An unrelated job edit does not authorize runner or daemon provisioning.
- Use GitLab repository and pipeline tools before shell, generic HTTP, or credential-based
  fallbacks for remote GitLab state. Infer GitLab from the remote URL. Keep read-only inspection
  separate from remote mutation.

## Verify the submitted revision

During validation, formatters and hooks must use check-only mode. Fail the job if files need
formatting, the tool edits the files being checked, or it cannot check without applying fixes.
Never run a formatter in write mode just to inspect or discard the diff.

Only a job explicitly designed to commit formatting fixes may run a formatter in write mode,
directly or through a hook. After successful formatting, the job must commit any resulting fixes.
Checks on the corrected files cannot establish that the original revision passed.

If a formatter or hook edits files, show the resulting diff in the job log without exposing
secrets. Preserve the edits for diagnosis and propagate any tool failure.

When a job verifies the submitted source, check for changes after each tool that can rewrite it.
Compare both the index and the working tree with the job's original revision. Include untracked
files that can affect the check. On any unexpected change, fail the job before dependent tests
or builds run, even if the tool returned success.

Allow expected outputs such as build artifacts, coverage reports, diagnostics, and generated code
in the writable checkout. If the job checks that a tracked generated file is up to date, fail
the job when regenerating it changes the file.

## Enforce non-negotiable rules

- Do not print the environment, enable shell tracing around secrets, embed credentials in YAML, or
  pass masked secrets to an untrusted downstream project. Masking is a log defense, not an
  authorization boundary.
- Prefer narrowly scoped, short-lived job tokens where the required endpoint supports them.
  Constrain cross-project access with an explicit allowlist. Use a project or service token only
  when its additional permissions are required.
- Version reusable templates and components under
  [templates-and-data.md](references/templates-and-data.md#treat-shared-configuration-as-versioned-executable-code).
  For all image references, load and apply `docker`'s **Pin image identities** policy.
  CI inputs require immutable identity even for disposable jobs; Docker's disposable-environment
  exception does not relax this pipeline requirement.
- Never interpret a missing, malformed, expired, or inaccessible security report as an empty
  report. Fail or expose an incomplete result according to the project's explicit policy.
- Bind cross-job and cross-project results to the intended pipeline, commit, and merge request
  snapshot. A branch name alone is not sufficient identity for an artifact or inline diff position.
- Do not rely on runner tags alone as a security boundary. Protect and isolate sensitive runners,
  environments, caches, and credentials from untrusted branch or fork pipelines.
- Reject broad workspace deletion, unbounded retry loops, system-wide network changes, and custom
  clone logic as generic CI repair techniques. Use GitLab Runner checkout and submodule controls
  unless evidence proves they cannot satisfy the repository contract.
- Do not bypass required tests merely to publish or deploy an artifact. Independent packaging may
  proceed when the project intends it, but promotion and deployment must retain their required
  gates.
- Use `needs: []` only for genuinely independent work. A manual, release, publication, or
  deployment job must still depend on every gate and exact producer whose success authorizes the
  mutation.
- Do not use `allow_failure`, manual jobs, or skipped rules to make a mandatory security or quality
  gate appear green. State optionality explicitly and verify the merge policy sees the intended
  status.

## Diagnose the earliest failing boundary

Classify a failure before editing:

1. **Creation:** invalid YAML, include resolution, inputs, workflow, permissions, or pipeline-source
   mismatch.
2. **Scheduling:** missing runner, incompatible tags, protected-runner restrictions, resource
   groups, or unmet needs.
3. **Preparation:** image pull, checkout, submodules, cache restore, artifact download, or secret
   injection.
4. **Execution:** script, dependency, scanner, test, build, timeout, signal, or service failure.
5. **Collection:** missing artifact, malformed report, expiration, access policy, or incorrect
   dependency selection.
6. **Downstream:** trigger permissions, forwarded inputs or variables, status strategy, or
   cross-project access.
7. **Publication:** stale merge request snapshot, API permissions, pagination, duplicate comments,
   or invalid diff coordinates.
8. **Enforcement:** job status, approval rule, protected branch, environment gate, or merge policy
   disagrees with the intended result.

Fix the source of the earliest failure. Do not layer retries, manual clone loops, or permissive
rules over an earlier configuration or trust-boundary error.
