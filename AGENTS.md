# Dotfiles Repository

This is the user's home directory tracked as a git repository (Linux Mint
XFCE / Ubuntu). Only explicitly allowlisted files are tracked — the
`.gitignore` starts with `*` (ignore everything) and then uses `!` rules to
opt specific files and directories back in.

## Repository structure

```
~/
├── .bashrc / .bash_logout / .inputrc  # shell config
├── .vimrc                             # Vim config
├── .gitconfig                         # global git config
├── .ssh/config                        # SSH host aliases
├── .config/
│   ├── smartgit/22.1/                 # SmartGit preferences & tools
│   ├── copyq/copyq.conf               # CopyQ clipboard manager config
│   ├── terminator/config              # Terminator terminal emulator
│   ├── remmina/remmina.pref           # Remmina RDP/VNC client prefs
│   ├── xfce4/                         # XFCE4 panel, window manager, keybinds
│   ├── Thunar/                        # Thunar file manager config
│   ├── gtk-3.0/                       # GTK3 theme/settings
│   ├── autokey/                       # AutoKey keyboard automation
│   ├── k9s/                           # k9s Kubernetes TUI config
│   └── okularpartrc                   # Okular PDF viewer config
├── .local/
│   ├── bin/                           # custom scripts and wrappers
│   ├── share/applications/            # custom .desktop entries
│   ├── share/nemo/actions/            # Nemo right-click actions
│   ├── share/xfce4/helpers/           # XFCE4 preferred app helpers
│   └── share/themes/border-only/      # custom XFCE4 window theme
└── scripts/                           # automation scripts (see below)
```

## scripts/ directory

Python environment is managed with **Poetry**. The virtualenv lives at
`~/scripts/.venv/` (in-project). Scripts in `~/.local/bin/` that use Python
point their shebang directly to `~/scripts/.venv/bin/python`.

To set up after a fresh clone:
```bash
cd ~/scripts
poetry config virtualenvs.in-project true --local
poetry install
```

Key scripts:

| File | Purpose |
|---|---|
| `check_ci` | Bash: polls a list of IPs on port 22, sends desktop notification on failure |
| `smartgit_create_mr.py` | Python: SmartGit external tool — commits with `oco` (OpenCommit), creates branch, pushes, opens MR on GitLab. Reads `GITLAB_TOKEN`/`GITLAB_PAT` and `GITLAB_URL` from env / `.env` |
| `check_clock_punches_playwright.py` | Python/Playwright: checks clock-punch records |
| `hypervisor_clock_punches_playwright.py` | Python: supervises the playwright clock checker |
| `on_unlock_screen.py` | Triggered on screen unlock events |
| `build_xfce4.sh` | Builds XFCE4 panel and plugins from source into `~/.local/` |
| `restore_xfce_shortcuts.sh` | Restores XFCE4 keyboard shortcuts |
| `create-remmina-desktops.sh` | Generates `.desktop` icons from saved Remmina connections |
| `upload_to_s3_glacier_deep.sh` | Uploads files to S3 Glacier Deep Archive |

### Standalone CLI dependencies

For standalone multi-command scripts such as `.local/bin/codex-session-stats`, import
command-specific optional dependencies only inside the function or subcommand that uses them.
Keep shared startup, unrelated commands and help independent of those packages. A missing
optional package must fail only the operation that needs it, with an actionable diagnostic.
Apply the same isolation to future command-specific dependencies so adding one feature does not
break the rest of the standalone CLI.

### Shared Codex launcher

`codex-monitor` opens the terminal CLI; the desktop shortcut passes `--gui`. Keep one native
managed server per Codex home, independent of client lifetime, with one lifecycle owner in
`scripts/codex_monitor_launcher.py`. Never adopt a legacy GUI-owned child as independent or stop
an unknown/live server during startup. Authenticate the native Unix peer, process birth/executable,
selected home, bootstrap and protocol; a saved receipt alone is insufficient. The relay owns the
native generation it connected to; never replay issued calls after a disconnect. Fresh main-GUI
admission and explicit launcher attach share guarded registration: reauthenticate a replacement
only after proven previous-owner termination, under the per-home coordinator. Passive status and
preflight never change registrations, configuration, health or queue state; unknown evidence stays
unknown. The relay owns the native handshake and requires genuine delivered GUI traffic before
readiness. Pin the actual GUI
tools socket by authenticated private hard link and remove only its own binding generation.
Only cold startup may prepare the static booleans required by the Desktop app tools, preserving
exact backup and unrelated config. Explicit stop authenticates the native owner independently
of app-tool readiness. Permission migration remains a separate operator action. Reopen
a live registered GUI's window only through its Chromium singleton socket after the lock, cookie
and listener peer match that GUI. Never start a second app process for that, because Chromium may
kill an unresponsive lock holder.

### GitLab monitor work ownership

Preserve the [simple queue contract](architecture/gitlab-monitor-simple-queue.md). One durable
FIFO and one consumer own all configured repositories, keyed by authenticated GitLab repository
ID and MR IID. Coalesce unstarted automatic work per MR at its oldest FIFO position, preserving
original event lineage and freezing membership at reservation. Every configured reviewer runs
in order after success or any terminal failure; retry only failed reviewers. There is no quota
classifier, fallback reviewer or extra classification call.

Compatible CLI, skill and model changes retain the selected queue, held questions, retries
and coverage. Validate the store's identity and schema independently of file edits. Never
recreate a missing or empty selected database during use. Freeze effective instructions for
both reviewers and retries in a round. Rotate Codex chats when the instructions change.
Preserve each prepared stage's model and input. Explicit activation creates a fresh identity
and task queue, new chats, current instructions and the configured model. It preserves completed
MR code checkpoints, each reviewer's independent coverage, latest inventory observations and
genuine outstanding automatic change admissions from the selected current schema. Missing note
history establishes a quiet baseline; an update never creates historical catchup work. Coalesced
admissions retain their original before/after changes and FIFO identity in fresh tasks. Native
inputs/results, question holds, retry execution and operator restart authority are abandoned.
Unsettled real change admissions survive those native failures as fresh work; already settled
rounds do not return merely to retry a reviewer. There are no historical
format readers, schema adapters, migration or old native-task resumption. Exclude the previous generation's owned
execution before replacing its runtime, including Claude's exit recorder. Keep unrelated
processes and manual chats untouched. Historical files remain evidence outside active intake;
old native tasks, questions and uncertain publications are abandoned. Duplicate comments from
this transition are accepted. Reverting compatible settings keeps the active queue.
Never reselect an archived queue. Keep the consumer/work locks and health location stable.
Status and launcher diagnostics remain observational across a generation mismatch.

Agents investigate and publish directly through ordinary GitLab MCP. Both read complete current
threads, including closed concerns and their peer's findings. Another reproduction with the same
defect, impact and correction stays in the native summary. Preserve useful new impact or safe-fix
guidance in open threads and genuinely different defects, even on the same line. Closed concerns,
including those closed without explanation, remain resolved or will not fix: no reopening,
demand for justification or recreated complaint. Closure alone proves no code fix. Before
resolving an open thread, explain its verified fix or invalid concern and preserve remaining
concerns. Publication judgment belongs to the model; there is no private review MCP, monitor
send journal or final JSON review report.

Freeze the real round kind, selected contributing source and all contributing admissions,
including available discussion additions, edits, removals and resolution changes. Preserve an
available discussion delta when the head also changes. An unavailable baseline is explicitly
unknown; deltas never replace complete current-thread reading.

Human followups are ordinary native conversations outside automatic serialization. Observe only
held automatic questions in the current generation, preserving exact original native input/final
and context. The native model owns answer sufficiency; identities prove source and order. Append
continuations under the original stage and use the effective result for settlement, retries,
prior summaries and coverage. Generic/interrupted replies retain holds. Only actual completed
code review advances a code checkpoint; newer-head completion gives no old-head credit. Snapshot
question scope before establishing a hold; a failed read blocks that MR without keeping capacity
after proven termination. Never scan completed chats for new human jobs.

Each reviewer's individual code baseline advances only through validated code settlement at the
admitted current open head and matching diff basis. Freeze scope in the current immutable input;
missing coverage/basis or unproven ancestry requires a complete review. Explicit full restarts
remain complete through selective retries. Preserve original inputs and complete-thread duties.

Rotate eligible current-generation history using `history_limit`, retaining active work, retry
obligations, holds, unread notices, publication provenance and native identities still needed by
recognized current chats. A validated closed/merged MR or confirmed project removal may retire
its eligible group atomically. Manual GitLab use is independent of monitor recognition. Explicit
operator review restarts preserve original evidence and actual checkpoints, use fresh chats and
cannot claim a human answer, successful review or confirmed publication.

Each round snapshots the named Codex project's ordered folders and necessary shared Git metadata
once for both reviewers and recovery. The model chooses repositories, branches and tests; the
monitor maintains no checkout mapping or command catalog. Admitted reviews may execute and edit
there without command approvals. Codex reviews use native full access; Claude review shells are
unsandboxed. Monitor observation is read-only and launches no assessment task. These are trusted processes, and
validators are application checks rather than an OS boundary. Manual Codex turns may inherit the
latest permissions. Preserve original contexts within the current generation when folders change.

Operational health is observational output of the bounded consumer. The independent desktop
checker owns only notifications; it never drives reviews, changes queue/native state, answers
holds or restarts execution. Recovery notices require new matching evidence.

The consumer owns registered review scratch directories and cleanup. Models receive only the
path. Codex cleanup requires authenticated terminal-turn evidence and the frozen current input;
Claude requires its original process/transcript evidence. Revalidate registered identities and
Docker/local mounts. Existing noninteractive sudo applies only to that exact directory after an
ordinary removal permission error. Questions and incomplete evidence retain scratch. Cleanup
failure never fails or repeats a review; unregistered directories remain outside this lifecycle.

### Systemd user services

Installed via `cp -rv ~/scripts/install/* ~/.config/` followed by
`systemctl --user daemon-reload`. Services live under
`scripts/install/systemd/user/`:

- `check_ci.service` — runs `check_ci` on a schedule
- `check_clock_punches_playwright.service` — runs playwright clock checker
- `supervise_clock_punches_playwright.service` — supervisor for the above
- `hypervisor_clock_punches_playwright.service` — hypervisor layer
- `monitor_screen_locked.service` — monitors screen lock/unlock events

To view logs: `journalctl --user -u <service-name> -f`

### System services

Host-level units installed under `/etc/systemd/system/` live in
`scripts/systemd/system/`. Keep them outside `scripts/install/`, because that tree is copied to
`~/.config/` and is reserved for per-user configuration. Install system units explicitly as root;
document their copy, enablement, diagnostics, update, and removal commands in `README.md`.

## Documentation placement

`README.md` is the primary user-facing operations guide for this dotfiles repository. When
implementing durable automation or a system integration, update it if the change creates or changes
steps a person needs to install, enable, run, diagnose, recover, update, or remove the feature. Keep
the runbook concise and point to the authoritative source files instead of duplicating their
implementation details.

Do not add one-off investigation notes, internal implementation details, test inventories, or
behavior that is clear from a single source file. A diagnosis or review alone does not authorize a
README change. Keep reusable agent-only constraints in `AGENTS.md`; use a dedicated document only
when an operational procedure would make the main README disproportionately long.

## Investigating slowness or performance incidents

This host has a historical performance-monitoring stack already installed and running
(atop/atopacctd/netatop-bpf, sysstat/sar, Netdata, and a bounded eBPF incident capture). See
[Historical performance monitoring](README.md#historical-performance-monitoring) in `README.md` for
the collectors, their retention, and the query commands.

Before running ad-hoc live diagnostics (`ps`, `top`, `free`, `vmstat`) to investigate a slowness
report about a past time window, reconstruct that window from the historical recorders first —
live tools only show the current instant, not what happened during the reported window. Live
diagnostics remain appropriate for an ongoing, currently-reproducible issue.

## .gitignore strategy

The ignore file uses an allowlist pattern:
1. Line 3 (`*`) ignores everything by default
2. Every tracked file/directory is explicitly added with `!` rules
3. Sensitive paths like `.env*` and SSH keys are excluded even when parent
   dirs are allowed

When adding new files to track, add the full path with `!` in `.gitignore`.
Parent directories must also be explicitly allowed before files within them
can be unignored.

## XFCE4 custom build

The panel (`~/.local/bin/xfce4-panel`) is built from source. After
rebuilding with `build_xfce4.sh`, sync system plugins with the loop in
README.md. Restart the panel with:
```bash
python3 ~/scripts/recover_xfce.py --restart-panel
```

## Claude Code config

`~/.claude/settings.json` — permission allowlist for read-only git commands
(`git *status`, `git *log`, `git *diff`) so they run without prompts.

`~/.claude/CLAUDE.md` (global, not this file) — behavioral instructions for
Claude: commit style, when to commit, etc.

## Shared skill maintenance

Follow [Update the shared skill creator](README.md#update-the-shared-skill-creator) when refreshing
the imported creator package. Its local entrypoint owns shared-client adaptations; the manifest
identifies the imported snapshot. Keep runtime system skills untouched and update imported files
only through that procedure. Policy changes belong in their existing owning skill, with coupled
consumers checked through `documentation` rather than synchronized copies.

## Gitignore allowlist

This home repository uses an allowlist strategy: `*` ignores everything by
default and files are opted in with `!` rules. When asked to commit a file
that is not tracked or is ignored, follow this procedure before staging:

1. Run `git check-ignore -v <file>` to identify the rule excluding it.
2. If the file should be tracked, add specific `!` rules to `.gitignore`.
   Explicitly allow parent directories when needed.
3. Confirm the file is no longer ignored. Also verify that associated secrets
   (for example, the real `.env` file) remain ignored with `git check-ignore
   -v <secret-file>` and `git status --short --ignored <directory>`.
4. Stage the file with ordinary `git add <file>`.
5. Before committing, inspect the staged content with `git diff --cached --
   <file>`.

Never use `git add -f` to bypass `.gitignore`. The only exception requires an
explicit user request confirming that `.gitignore` must remain unchanged.

## Updating the tracked home repository

The work tree is permanently dirty by design. It carries long-lived
uncommitted work, and every path listed by `git ls-files -v | grep '^h '` is
hidden with `assume-unchanged`, so a clean `git status` does not mean the
work tree matches `HEAD`.

Never run `git stash`, `git reset --hard`, `git checkout -- .`, `git clean`,
or `git pull` with this repository root as the work tree. Tracked files here
are live configuration read by running desktop applications, so reverting
them changes application state, and untracked files are real work. An
in-place fast-forward also aborts whenever a locally modified file was also
changed upstream, which is the condition that makes the isolated helper
necessary.

Updating from `origin` goes through `scripts/pull_home_git_repository.sh`, which keeps `.git` in
place and uses explicit `--git-dir` and `--work-tree` arguments to prepare and pull inside a temporary
directory. The original branch and index are shared, so staged changes are refused and other
Git clients must remain idle. All resets and rebase aborts must use that temporary directory;
never recover a pending rebase by running a bare abort in the original work tree. Failed runs
retain their temporary files and print recovery guidance. No `.git` relocation or process-group
supervision is involved.
It mutates Git state, so run it only on explicit user request. Reviewing the
resulting difference and deciding what to keep or revert is the user's manual
step; never decide it for them, and never re-apply a dropped
`assume-unchanged` flag automatically, because that hides the upstream change
still under review.

If the original `.git` is missing, an older isolated run may have left it under
`~/.local/state/isolated-pull`; follow the legacy procedure in
[recover an interrupted isolated pull](README.md#recover-an-interrupted-isolated-pull)
instead of improvising a repair.
