# Docker Compose design

Use this reference for Compose models, service lifecycle, storage, networks,
resources, and container-backed local or CI workflows.

## Treat the rendered model as authoritative

- Use the Compose v2 command form, `docker compose`, unless the repository
  explicitly supports another interface.
- Inspect every file, include, override, profile, environment source, and CLI
  `-f` selection that contributes to the target scenario.
- Use `docker compose ... config --quiet` to validate the merged model without
  printing interpolated secrets. Render the full model only when its values are
  safe to expose.
- Use includes and overrides to express genuine layering. Use reset semantics
  when merge behavior would retain an invalid inherited value; never depend on a
  surprising implicit merge.
- Centralize repeated structure with extensions or anchors when it improves
  coherence. Do not repeat large service blocks that should evolve together.
- Centralize repeated non-secret configuration with `env_file` and
  interpolation. Use safe defaults for optional values and required-value syntax
  for inputs that must fail before startup; never put usable credentials in
  shared defaults.
- Keep mutually exclusive backends explicit. Validate that an invocation cannot
  accidentally activate incompatible alternatives.

## Resolve service images by default

- Every service in a runnable Compose model must resolve an explicit, usable
  `image:` by default, including buildable, one-shot, test, and profile services.
  A layered model may inherit it from a versioned base file.
- Use a published reference that follows [Pin image identities](../SKILL.md#pin-image-identities)
  or an explicit local tag produced by the service's documented build. A local
  tag must identify the image that the workflow actually builds and uses.
- Keep the usable default in versioned configuration. Optional image overrides
  may select candidates. Do not leave placeholders, build-only services with an
  implicit image name, or mandatory image-selection variables such as
  `${SERVICE_IMAGE:?set an image}`. If a compatible image is missing, supply one
  through the existing image workflow or report the unresolved dependency.
- Validate each supported merged model with caller-supplied image overrides unset.
  Inspect the resolved image for each service and confirm that its default can be
  pulled for the intended platform or produced by the documented local build.
  `config --quiet` checks the model but does not establish image availability.

## Model service lifecycles

- Keep core runtime services enabled by default. Put optional tools, CLI tasks,
  tests, GPU paths, and alternative backends behind capability-oriented profiles.
- Reuse an approved entry point when it covers the task. For authorized new
  Compose entries for migrations, setup, seed, documentation, CLI, and tests,
  use explicit one-shot services. Use `restart: "no"` for work that must not
  repeat automatically. Do not create a service solely to run a check already
  covered by the repository's approved container workflow.
- Make setup operations idempotent and bounded. Prefer a healthcheck or
  protocol-level retry with a deadline over a fixed sleep or an unbounded wait
  loop.
- Set restart policy according to lifecycle. Use a long-lived policy only for
  services that can safely restart; do not restart a task whose repeated side
  effects may corrupt state.
- Set shutdown grace periods from observed application behavior, especially for
  databases and stateful workers.
- Avoid `container_name` for stacks that may run in parallel. Let the Compose
  project name scope containers, networks, and default resource names.

## Express readiness, not creation order

- Give each long-lived dependency a healthcheck that probes the minimum
  capability its consumer needs.
- Bind consumers to `service_healthy` when they require readiness and to
  `service_completed_successfully` when they require a successful one-shot
  prerequisite.
- Do not use `service_started`, fixed sleeps, or shared sentinel files as a
  substitute for application readiness.
- Keep healthchecks fast, bounded, and independent of optional upstream
  services. Ensure required probe binaries are actually present in the image.

## Classify storage by intent

- Mount the active checkout read-write for development, builds from source,
  and ordinary tests, including CI. Use the default bind mount mode without
  `:ro` or `read_only: true` on that mount. Keep it writable for generated
  files, test outputs, and local formatting. In GitLab CI, follow the
  [source validation rules](../../gitlab-ci/SKILL.md#verify-the-submitted-revision).
- When validating a candidate image, run its
  [packaged application](dockerfile.md#separate-stages-and-artifacts). Keep
  checkout mounts and external tests outside the application's paths so they
  cannot supply files missing from the image.
- Mount separately supplied immutable fixtures and configuration read-only.
- Store durable service state in named volumes.
- Use `tmpfs` for scratch data and pair it with a read-only root filesystem when
  the application supports that model.
- Separate shared read-only state from each service's private writable cache.
- Avoid broad mounts such as an entire home directory, `/root`, the Docker data
  root, or host timezone files unless a specific trusted local workflow proves
  the need.
- For trusted local development bind mounts, preserve the checkout's absolute
  host path inside the container by default instead of using a generic target
  such as `/workspace`. When Compose is invoked from the checkout being mounted,
  use:

  ```yaml
  working_dir: $PWD
  volumes:
    - "$PWD:$PWD"
  ```

  This keeps paths emitted by debuggers, test tools, caches, and editor
  integrations valid on both sides. Resolve `$PWD` from the actual Compose
  invocation boundary: when an integrated Compose command runs from a monorepo
  root, mount that root at the same path and set a product service's
  `working_dir` to its subdirectory under `$PWD`. Use a different target only
  for a demonstrated image or portability constraint, and document that
  constraint.
- Use workspace-derived project or volume names for parallel test scenarios.
  Normalize and delimit the value so two workspaces cannot collide.

## Design connectivity deliberately

- Use named bridge networks and service DNS for ordinary service-to-service communication.
- Use an external network only when independently managed stacks must
  interoperate; validate that it exists before starting the scenario.
- Publish only ports that host clients need. Avoid fixed host ports in parallel
  test stacks when an ephemeral mapping or internal-only access suffices.
- Use host networking only for a concrete, documented reachability or
  performance requirement. Treat the reduced isolation and portability as part
  of the decision.
- Use `host.docker.internal` with `host-gateway` only when a container must reach
  a host service and the platform requires the mapping. Do not encode a host IP.

## Bound resources and special hardware

- Set memory, swap, CPU, shared memory, and ulimits from observed workload needs
  and failure behavior. Do not copy a generic resource table into every service.
- Declare GPU access as an explicit device reservation and isolate it behind a
  GPU capability or profile. Provide a clear diagnostic when the runtime lacks
  the device.
- Force a non-native platform only when no native image exists and emulation is
  an accepted tradeoff.
- Configure bounded log rotation for long-lived local or production services so
  the Docker log driver cannot consume storage indefinitely.
- Keep browser-specific seccomp configuration versioned and tested with the
  browser image. Pair it with appropriate init and shared-memory settings; do
  not disable the sandbox as a shortcut.

## Align development and CI

- In CI, use `--quiet-pull` on Compose `up` and `run`, and `--quiet` on an explicit Compose
  `pull`, so registry transfer progress does not consume the job log. Preserve errors and normal
  lifecycle diagnostics; do not redirect or silence the complete Compose command. Keep pull
  progress visible for ordinary local development unless the user asks otherwise.
- For development and ordinary tests, run the application and tests from the
  mounted checkout. If compilation is needed, compile from that checkout with
  the prepared toolchain. Keep the dependency environment outside paths hidden
  by the mount and detect incompatible dependency inputs.
- Run services owned by other repositories from their compatible published images.
  Do not clone or mount another repository to supply a service dependency.
- Use a focused override to switch a development container between host
  networking and the stack bridge. Reset inherited network or port fields that
  do not apply in the selected mode instead of accumulating both models.
- Use a `post_start` hook only for adjustment that truly depends on a runtime
  mount, such as ownership of a newly mounted directory. Prefer compatible UID
  and GID values so the hook is unnecessary.
- Use prepared images for development and test dependencies. Follow the
  [Dockerfile guidance](dockerfile.md#separate-stages-and-artifacts) for disposable
  build outputs, lightweight derived images, and distributable artifacts.
- Treat a host Docker socket mounted into a development container as host-level
  control. Allow it only for a trusted local environment and prefer a restricted
  broker or isolated Docker-in-Docker service when practical.
- Reuse the same one-shot Compose service locally and in CI. Propagate the
  terminal service's exit code and make all required dependencies healthy first.
- Use `pull_policy: never` only when the workflow guarantees the exact local
  image was built before use and validates its identity.
