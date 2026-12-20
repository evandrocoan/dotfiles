# Containerized CI

## Keep CI orchestration thin

Apply [Keep job orchestration readable](../SKILL.md#keep-job-orchestration-readable) to the job
and its scripts. Define each containerized check once in a repository-owned executable contract.
The contract can be a one-shot Compose service, a strict shell wrapper, or both.

When a repository already defines a check or service through Docker Compose,
reuse that definition in CI through the existing wrapper or a direct Compose
invocation. Do not recreate the Compose model in CI YAML or job scripts.
Do not replace a Compose service with a native GitLab CI job that reproduces
its image, environment, dependencies, mounts, or execution commands.
This applies even when the service has no auxiliary dependencies.

Any auxiliary service dependency created for a CI job must be declared and started
through the repository's Compose model. Do not use GitLab `services:`, a direct
`docker run`, a bare server command, or a background helper to supply it.
Service-free wrappers remain valid; wrappers that start service dependencies must
invoke Compose. A client of an already-running external service does not start one.
This requirement for newly created service dependencies does not authorize migrating
an existing direct-start lifecycle during an unrelated job edit. Compare the proposed
route with the repository's approved wrappers and Compose workflow first.

Compose requires an approved Docker daemon already available through runner
infrastructure. Verify this prerequisite before migrating service startup. If it
is unavailable, report the missing runner capability and stop that migration.
Compose cannot bootstrap the daemon it needs to run. Runner or daemon provisioning
changes require their own authorized scope.

- Let GitLab select the pipeline source, exact revision, runner, credentials, dependencies, and retention policy.
- Let the repository wrapper select the lint, unit, integration, documentation, or smoke command.
- Let Compose define services, health checks, profiles, mounts, and container exit behavior.
- Keep a local aggregate command synchronized with the union of mandatory CI jobs. A local `all` mode that omits a
  required CI check is not parity.
- Separate infrastructure-free checks from integration stacks so cheap jobs remain fast and independently schedulable.
- Put test-only services behind Compose profiles so an ordinary runtime start does not launch CI workloads.

## Reuse prepared environments

Use a pinned, prebuilt environment image for ordinary containerized CI checks. Match it to the
relevant dependency inputs, including lockfiles, the runtime, the toolchain, and any required model
revision. Update it through its dedicated build and publication workflow when those inputs change.
Keep `apt-get update/install`, `apk add`, online language dependency resolution, and model downloads
in that workflow. Ordinary test jobs pull the prepared image and execute the checks. If a compatible
image is missing, report the prerequisite instead of installing its dependencies in the test job.

For ordinary checks of the revision GitLab supplies, use the job's checkout as the working tree.
Bind-mount it into services that run that source. When jobs receive independent checkouts, use those
checkouts for virtual environments, readiness markers, debug directories, and build outputs.
Keep prepared dependencies accessible when mounting the checkout, without copying application
source into the image or staging another tree.
Use the pinned published image for a service owned by a different repository. Follow the Docker
skill's [checkout and artifact rules](../../docker/references/dockerfile.md#separate-stages-and-artifacts).
A lightweight build can use a prepared base for necessary configuration or tooling with offline
build steps. Avoid blanket `docker compose up --build` when it triggers dependency acquisition or
source packaging in a regular test job.

Audit mount shadowing before trusting that image. A checkout, project-directory, or home-directory bind mount can hide
an environment, package-manager configuration, or cache created during the build. Place reusable environments and
non-authoritative caches outside mounted paths, or configure their locations through explicit environment variables.

Use one base Compose model plus a focused CI override when CI must remove production-only mounts or ports, change
commands, or move nonessential default services behind profiles. Validate the exact merged file set, including its
[default image references](../../docker/references/compose.md#resolve-service-images-by-default). Do not copy the stack
into a second CI-only model or let an override silently retain an incompatible base field.

## Isolate every Compose stack

Assign every job a unique, bounded `COMPOSE_PROJECT_NAME`, normally derived from trusted pipeline and job identifiers.
This prevents concurrent jobs from sharing container, network, or volume names.

For each job:

1. select the exact Compose files and profiles;
2. validate the merged model with `docker compose config --quiet`;
3. keep registry transfer progress out of ordinary job logs by using `--quiet-pull` on every
   Compose `up` and `run`, and `--quiet` on an explicit Compose `pull`; preserve pull errors and
   do not silence the complete Compose command;
4. wait for dependency health rather than a fixed sleep or an unmanaged background process;
5. propagate the terminal service status with an invocation that matches every selected
   service's lifecycle;
6. clean only that job's project in `after_script` with `docker compose down --remove-orphans`;
7. add `--volumes` only when every named volume in that isolated project is disposable.

Choose the Compose lifecycle from the services that may exit:

- Use `--abort-on-container-exit` with `--exit-code-from <terminal-service>` only when
  that terminal service is the only service expected to exit. A successful setup, seed, or
  migration would otherwise abort the stack before the terminal test finishes.
- Use `--abort-on-container-failure` only when any nonzero service exit must stop an
  attached stack and another explicit condition owns successful completion. It ignores
  successful exits, so it cannot finish a CI test after a terminal service returns `0`.
  Do not add `--exit-code-from` as a workaround because that option implies
  `--abort-on-container-exit`.
- When a terminal test depends on successful setup or migration jobs, use `depends_on` with
  `condition: service_completed_successfully` for those jobs. Export a unique `COMPOSE_PROJECT_NAME` for
  the job and set `TERMINAL_SERVICE` to the name of the test service. Run one instance of that
  service with no automatic restart. Keep its container until both its output and exit code have
  been collected.

```bash
set -euo pipefail
: "${COMPOSE_PROJECT_NAME:?}" "${TERMINAL_SERVICE:?}"

docker compose up -d --quiet-pull "${TERMINAL_SERVICE}"
CONTAINER_ID="$(docker compose ps --all --quiet "${TERMINAL_SERVICE}")"
if [[ -z "${CONTAINER_ID}" || "${CONTAINER_ID}" == *$'\n'* ]]; then
    printf '%s\n' 'Expected exactly one container for the terminal service.' >&2
    exit 1
fi

LOG_STATUS=0
docker container logs --follow "${CONTAINER_ID}" || LOG_STATUS="$?"
TERMINAL_STATUS="$(docker container wait "${CONTAINER_ID}")"
CLEANUP_STATUS=0
docker compose down --remove-orphans || CLEANUP_STATUS="$?"

if [[ "${TERMINAL_STATUS}" != 0 ]]; then
    exit "${TERMINAL_STATUS}"
fi
if [[ "${LOG_STATUS}" != 0 ]]; then
    exit "${LOG_STATUS}"
fi
exit "${CLEANUP_STATUS}"
```

Look up the service with `ps --all` so the same procedure works even when the test finishes
before Compose lists it. Follow the logs of that exact container in the foreground. This
prints live output for a running test and retained output for one that has already stopped.
Use a logging driver that supports reading container logs. `docker container wait` prints the
container's exit code to stdout. Return that number, including on test failure. If the test
succeeds, propagate a log or cleanup failure instead.

Keep the project-scoped `after_script` cleanup for cancellation, failed setup, or an error
looking up or waiting for the container. Use its recorded exit code to determine completion.
Avoid fixed sleeps, log matching, and unbounded polling.

If a dependency requires a custom readiness probe, put it in a Compose healthcheck
or a bounded helper executed inside its Compose service. Refuse to run the payload
after timeout and preserve the readiness exit status. Do not start the helper as
an unmanaged process in the GitLab job.

Do not begin with a broad `down`, delete shared runner directories, or ignore setup and teardown errors as routine
cleanup. Serialize jobs with `resource_group` when they mutate one shared external environment; a unique Compose name
does not isolate a shared database, GitLab project, device, or deployment target. Keep mutating verification jobs
non-interruptible unless their external effects are idempotent and safely resumable.

## Preserve container and workspace boundaries

- When the job starts additional containers that run code from its checkout, bind-mount that
  checkout read-write into those containers, even for check-only commands.
  Write test and build outputs directly to that checkout.
  Verify that the Docker daemon resolves the mount source to the job's actual checkout and that
  files written through the mount are visible to the job. If the mapping is unavailable, report
  the missing runner prerequisite.
- Test the [packaged application](../../docker/references/compose.md#classify-storage-by-intent)
  when validating a candidate image. In Compose, check the merged model for inherited mounts
  that would hide the application or supply missing files from the checkout.
- Treat Docker-in-Docker, a Docker socket, and privileged mode as separate trust decisions. Use an isolated ephemeral
  runner and avoid unrelated secrets when daemon access is unavoidable.
- Keep generated secret files ephemeral, permission-restricted, excluded from artifacts and caches, and removed in
  teardown. Prefer file-type variables or secret providers when supported.
- Authenticate registries through standard input. Never place a password on the command line.
- Pass only explicitly allowlisted, public compile-time values as Docker build arguments. Never construct arguments
  with `eval`, and never use build arguments for secrets.

Load the `docker` skill for Dockerfile, Compose, image-build, runtime, or daemon-access decisions. Load the
`bash-scripts` skill before editing the repository wrapper or a non-trivial CI shell block.

Authoritative references: [Docker-in-Docker with GitLab](https://docs.gitlab.com/ci/docker/docker_in_docker/) and
[resource groups](https://docs.gitlab.com/ci/resource_groups/).
