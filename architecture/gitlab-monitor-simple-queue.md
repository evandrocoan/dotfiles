# GitLab monitor simple queue

**Status:** Implemented. Supersedes [work ownership](gitlab-monitor-work-ownership.md).
The fresh consumer is installed; predecessor state and chats remain untouched and outside its intake.

## Decision and scope

### Per-group history rotation

`history_limit` applies independently to current-generation jobs, MR records, metadata and compact
retired-job identity markers. Count rows, not bytes; protected groups may exceed the limit. Never
remove active work, retry/output obligations, native holds, unread notices, code baselines or
source/session identities still needed by recognized current chats. Replace eligible completed
job details with non-executable identity markers in the same SQLite transaction.

The MR record retains passive native publication provenance. A closed MR is not immediately
forgotten: it may reopen. Retire its eligible group atomically only after a fresh identity-validated
closed/merged response or confirmed project removal, with no remaining work, receipt or question
dependency. Failed/unknown reads retain configured records. Reopening after full retirement starts
fresh admission. Metadata trimming discards only recognized diagnostics. The limit does not shrink
SQLite physically or cap nested values. Expiring an old current-generation session ends monitor
recognition only; ordinary manual GitLab MCP use remains independent.

### Current-only updates and publication ownership

One active generation owns automatic work. Compatible CLI, review skill, reviewer, model and
effort changes keep the selected queue, pending work, native questions, retries and coverage.
A file edit cannot establish storage incompatibility. Requiring a new generation for such edits
would interrupt reconciliation and could repeat public comments. The selector identifies a
database by its unique ID. Preserve any stored fingerprint as opaque identity data. Never
recompute identity from program bytes, prompts or launch preferences. Check the exact stored
identity, current schema, GitLab origin, native home, required tables and epoch before use.
Refuse a missing, empty or incompatible selected store. Never initialize it during ordinary use.
Preflight reports queue and client checks separately. Neither reserves work.

Only initial setup or explicit operator replacement allocates a fresh identity and database.
Keep the stable consumer and work locks, queue directory and health location. Check selection
under ownership and immediately before dispatch. A change of configuration during preparation
cannot authorize a stale launch. Prepare the database before publishing its selector, fsync the
selector file before rename and fsync the parent directory before reporting activation.

Explicit replacement abandons previous native tasks, questions, chats and uncertain publications.
Under the same
locks, activation reads MR checkpoints, latest authenticated inventory observations and genuine
outstanding automatic admissions from the immediately selected current schema, authenticating its
origin, native home and exact generation identity. Preserve observation separately from actual
code credit; neither missing history nor accumulated differences from an older review creates
catchup work. Missing note history on a known MR establishes a quiet baseline. A new MR, changed
head or actual discussion change after an established observation remains eligible.

Project only immutable admission facts into fresh tasks: original source keys, order, kind/head,
before/after discussion changes and explicitly linked coalesced members. Do not copy native
inputs/results, chats, workspace snapshots, question holds or retry stage contracts. Genuine changes
remain eligible when their native attempt failed or held a question without settling the round.
Already settled rounds and operator restart authority are abandoned; later independent automatic
admissions on the same MR remain eligible.
Ordinary enqueue coalesces the preserved events and the worker obtains current authenticated
context before native dispatch. Preparation uses only configured repository identities and
revalidates the complete repository mapping and named-project binding before selector publication.
Historical files and native chats remain evidence outside automatic readers. There are no old
format readers, schema adapters, migrations, native-task resumption or recovery adapters. The operator
must exclude the previous generation's owned execution before replacing runtime files, including
Claude's exit recorder. Authenticate the exact native turn or unit/invocation/cgroup; do not stop
unrelated manual chats or the shared native server. Duplicate comments resulting from abandonment
are accepted. Initial inventory reads existing GitLab concerns and queues uncovered open heads
and discussion changes after the preserved observation without discarding completed code coverage.

Reviewers publish directly through ordinary GitLab HTTP MCP. The monitor owns FIFO admission,
ordered native execution, exact input/result identity, current holds and actual code coverage.
It does not authorize individual sends, judge semantic duplication, journal intentions or impose
an all-reviewer publication barrier. Only native terminal finals supply readable completion or
questions. An uncertain direct send is read back by its reviewer before retrying.

Both reviewers read complete current discussions, including peer findings and closed threads.
Reconfirming the same defect, impact and correction stays in the native summary. Useful new impact,
safe-correction guidance or a necessary author answer remains eligible in an open thread. Different
defects, including on the same line, remain separate. A closed concern, including closure without
explanation, remains resolved or will not fix. Never reopen it, demand justification or recreate it
elsewhere because it still reproduces. Closure alone is not verified code correction. Explain an
actual verified fix or invalid concern before resolving an open discussion; preserve valid remaining
concerns and unanswered questions.

Current head/open-state and whole-thread publication checks are model responsibilities, not
monitor-enforced per-call gates. Per-launch permissions expose reads and the three ordinary review
writes; human followups are native conversations outside automatic serialization.

**Workspace execution:** Reviewers may execute commands, edit files, change
branches and run tests in the configured workspace folders and their necessary shared Git
metadata, without per-command approval. The monitor supplies the same durable workspace snapshot
to every reviewer in a round; the model chooses the repository, checkout and commands. Refresh
the named Codex project's folders only for a new round. Preserve original chat contexts and human
sources across fresh-chat creation when folders or shared instructions change. Monitor observation
remains read-only; direct manual app turns follow the shared semantic instructions and are outside
the consumer's launch serialization. Mutable Codex reviews select the native full-access
profile with no command approval and direct networking. Mutable Claude reviews run Bash with the
operator's host access and no shell sandbox. These trusted processes can reach monitor/native
files and the control socket; Codex file tools also have full local access. Claude file tools
retain workspace rules, which do not constrain Bash. Workspace remains task scope rather than
an OS boundary. Queue and source validators remain application checks, not security guarantees
against these processes. Intake explicitly reselects its read-only sandbox, network proxy and
read-only MCP grants. Manual Codex continuations may inherit the latest native chat permissions;
there is no automatic post-turn restoration. Global defaults, queue capacity and native-source
validation remain unchanged; direct publication has the explicit limits in
[Direct GitLab publication ownership](#direct-gitlab-publication-ownership).

**Review scratch ownership:** New automatic review stages receive a unique scratch
directory allocated and registered by the consumer under `/tmp/codex-monitor`. Models receive the
ready path; the consumer owns cleanup independently of review success, with existing tool
permissions unchanged. The exact registered original directory becomes eligible after authenticated
native termination or proven non-issue. For Codex, settlement binds the terminal turn to the
frozen input and its native source. Missing or inconsistent terminal evidence retains the directory. Cleanup never loads a conversation
or consults its terminal inventory. Claude retains exact process termination and transcript
authentication, including the refusal for a manual continuation outside that execution.

An outstanding question, uncertain execution, directory replacement, incomplete Docker inventory,
or a Docker bind or local mount reference retains the directory. The consumer checks mounts before
deletion and never enumerates unrelated desktop processes. If deletion itself encounters a
permission error, the consumer rechecks the registered identity and mounts. It may then use
existing noninteractive `sudo` for a bounded deletion of that exact directory. The deletion
handler revalidates the owner, directory identities and mount boundaries by descriptor. Traversal
checks the cycle budget between entries and resumes the same directory after a partial deletion.

Cleanup obligations survive restart, archived rounds and history rotation and remain visible
separately from review results. Frozen current inputs retain their original bytes and instructions. Unregistered directories stay outside this lifecycle. This is application-level
cleanup for trusted local execution, not an OS security boundary.

Persist canonical ordered roots, primary directory, native project identity and actual Git
metadata paths before the first launch/input. A restart or later reviewer uses that same snapshot.
An archived round retains its original snapshot; only its successor resolves the live project
again. A same-name replacement project does not inherit authorization. Historical saved folder
lists do not prevent reading the current live list or authenticate a source against changed roots.

Codex selects and verifies the purpose-specific thread-local permissions profile at creation,
resume and turn start; resume explicitly supplies the round's roots. Claude receives the same
primary/additional directories and scoped native Edit/Write rules, without inherited hooks.
Review shells use the trusted host route. Monitor observation performs reads and launches no
assessment process. Preserve intended model/effort and subscription credentials. Select the proven
SSH agent in the monitor unit and forward it through Codex's launch-local shell environment.
The complete saved request is sent directly to the native chat without adding the queue directory
to the workspace. Necessary linked-worktree Git metadata may be outside the configured roots;
that file-tool allowance does not include the main checkout's source directory. Mutable host
access is broader, as specified above, without changing native-source authentication or authorizing extra work.

Register original contexts for Codex sessions within the active generation, retaining their
contexts after folder-driven chat rotation. Source authentication uses that original
context. A cold native read may omit live environments: only an exact notLoaded/null response
uses the native rollout's authenticated session metadata and latest persisted turn
context. The native home must remain private/owned; native rollout file modes are preserved,
with bounded no-symlink reads of an owned regular file. Missing latest turn context is rejected. Changed or malformed latest context never falls back to older matching roots. Loaded
ambiguous context remains rejected; verification never resumes the chat for inspection.
This registry neither adopts predecessor sessions nor updates loaded instructions.
Claude retains its existing native session history. One consumer owns scheduling; native reviewers
own new direct public effects.

## One queue and one consumer

Jobs have three states: pending, running and completed, ordered by one global sequence across
all repositories. Pending jobs can carry a wait reason and retry time. Settle superseded unsent code revisions without model work; preserve independent human requests and scope. Commits arriving during work
remain pending. One dedicated singleton process lock protects the consumer. The consumer lock also excludes operator recovery/cutover; short SQLite transactions protect state
boundaries, while inventory HTTP runs outside SQLite transactions within the bounded cycle. Producers enqueue
transactionally and cannot interrupt the consumer. There is no competing reservation machine.
Selective reviewer retries move the same job's scheduling sequence to the tail, retaining its
original sequence and immutable admission/source. New arrivals follow that position. Repeated
requeue is transactional and idempotent; a pending retry is not enqueued again.

Unstarted automatic code/discussion events for the same authenticated repository and MR share
one pending representative at the oldest FIFO position, targeting the latest admitted head and
current discussions. Preserve every original source/key and admission kind/head. Retain absorbed
event records with an explicit administrative outcome and link to their representative; this is
neither completed review nor publication. Repeated original admission remains idempotent.

Enqueue and reservation coalesce in one write transaction. Flatten all contributing admissions
when selecting the target; only an actual code event for that head can authorize a code checkpoint
after completed review. A discussion at another head cannot fabricate code provenance. Models
receive the chosen real contributing source and the chronological contributing admissions. Freeze
available discussion deltas even when the head changes, and distinguish added, edited, removed and
resolution-changed notes. A missing baseline is explicitly unknown; deltas never replace reading
complete current threads.
Noneligible work and different reviewer policies divide chronological segments of outstanding
same-MR work. Completed current-generation records remain outside those segments.
Normal automatic coalescence cannot absorb prior execution/history, results, waits or held
jobs. Explicit operator MR abandonment is a separate transition. Reservation
freezes membership durably; later arrivals form subsequent work even if the current round retries.
Current-generation pending events consolidate through normal consumer controls.

Each job binds authenticated repository ID, MR IID, mapped chat, immutable source, requested work,
internal epoch and exact native execution attempt. Persist exact automatic input before native
start and prove its acknowledgment or reconcile that exact delivery. Acceptance is not review.
Unknown native execution retains the running slot; elapsed time is not evidence of termination.

Newly prepared stages persist the complete readable task message and its frozen
context together in the existing queue stage before dispatch. Send that message directly to each
native client; do not require the reviewer to read a separate input file. Keep execution identity
and exact native-input authentication. There is one current renderer and validator; retired generations are never opened. Archive prior-round operational diagnostics with their
round instead of presenting them as current work or human-decision requirements. Input validation,
question-continuation authentication and interrupted delivery must use the same saved context.
Claude's finite service receives the saved message through verified UTF-8 standard input, without an argv fallback. A transport artifact is not another
input authority. Proven failure before process execution cannot become unknown native capacity.

New stages use ordinary GitLab read tools and only the three review writes: create a discussion,
reply in a discussion and resolve a discussion. Intake has read tools only. The native tool server
performs these operations directly; no monitor MCP or completion callback is launched.

Only the exact native terminal final supplies the readable review status. Require one unquoted,
unfenced `Estado da revisão: concluída`, `Estado da revisão: aguardando resposta` or
`Estado da revisão: não concluída`. A completed code review includes `Commit revisado:` with its
actual full SHA, optionally formatted as inline code. A question follows its status in readable
text. Incomplete or ambiguous output is a failed reviewer, never completed coverage. Native
termination and input/final identity remain mandatory independently of that status. Ordinary human messages never use an assessment protocol.

For a new automatic question, persist an authenticated current discussion snapshot with the final
before establishing its anchored hold. A failed scope read leaves that exact question pending and
blocks the MR; proven termination lets other MRs proceed. Preserve an existing human grant instead
of enlarging it from the snapshot. Recover this handoff before another reviewer or held-answer observation.

## Ordered reviewer stages

An admitted job snapshots its ordered nonempty unique list of enabled reviewers. Every configured
reviewer runs in the first attempt in that order, including after an earlier success or failure. One reviewer is
valid. There is no fallback mode, quota classifier or success-based skipping. Record each result
or failure honestly and continue to the next reviewer after the preceding execution is terminal.
A failed stage never contributes reviewed coverage. At least one complete valid review of the
exact target head is required before advancing a code checkpoint. Publication during an active
review does not depend on that reviewer or a later reviewer ultimately succeeding.

The MR record also retains reusable code coverage independently for each reviewer. During the
existing atomic settlement, only that reviewer's successful actual code stage at the admitted and
current open head, with a matching target and diff basis, establishes its baseline. The shared
checkpoint does not supply individual coverage. Missing or invalid
basis preserves ordinary settlement without establishing a reusable baseline. Job rotation keeps
coverage in the MR record; validated whole-MR retirement removes it with that record.

Current automatic code tasks freeze the individual baseline, target head and basis with the
input. A reviewer without reusable coverage receives complete scope. For an incremental candidate,
the native reviewer verifies the current target and basis and proves ancestry; uncertain ancestry,
rewritten history or unavailable objects require a complete review. Reviewers inspect necessary
surrounding context, complete discussions and applicable child MRs. An explicit complete restart
retains complete scope through failure-only retries. Held current continuations keep
their original identity; individual credit uses the effective completed stage.

After all reviewers in an attempt terminate, only reviewers whose latest review failed return to
the tail of the same FIFO, eligible after the configured interval. Successful reviewers are not
rerun. A subsequent failed attempt follows the same rule. Keep the same job, exact head, frozen
workspace, all stage IDs/results and public-operation identities. Each attempt records its reviewer
subset and stage boundary. A sufficient-answer or protocol full reset clears those attempt bounds
together with the stages; selective retry never performs that reset.

Authentication, network, credits, invalid output and other terminal failures all follow the same
continuation rule. Preserve partial evidence and confirmed receipts, but do not call a failed
stage a successful review. A failed review remains pending for a later attempt with a visible
reason, even if another reviewer succeeded. Unknown execution is still running rather than a proven failure: reconcile or
interrupt that exact execution and prove termination before starting another, preserving serial
capacity. Human questions retain their sufficient-answer hold; they are not authorization to
publish. Reviewer stages are fields of one job, not another queue or capacity authority.

The consumer also re-admits its previously completed partial-success review jobs once through this
same transition. Administrative, explanation, superseded and closed outcomes do not reopen. Retain
existing checkpoints and completion history. A valid successful review can advance the normal code
checkpoint before requeue; interrupted settlement is recovered through the same completed-job check.
Revalidate repository admission, native human scope, current head and open state before launching
the retry. Original human holds and uncertain sends remain authoritative outside explicit operator
abandonment.

New Claude stages use a finite signed-in CLI process in print stream-JSON mode, owned by a
transient user systemd service. Preserve native session history and an explicit session UUID for
later CLI resume; no Remote Control, browser accompaniment or idle-chat supervisor is required.
The monitor persists launch identity and immutable input before issuing the service. An atomic
service receipt binds the invocation and captured output; terminal unit evidence and an empty
exact execution cgroup, including descendants, establish termination. Receipt appearance alone
cannot release capacity. Retained receipt/cgroup evidence survives successful-unit collection;
unit absence alone never proves non-launch or completion. Reconcile lost acknowledgments without
issuing another execution. A reboot proves interruption of unfinished execution, preserving a
previously recorded valid result. Failure and timeout continue the configured reviewer sequence.

The official output stream identifies the final main message and all its split blocks by native
UUID. Authenticate the original native input and those exact blocks during completion/question collection;
the terminal envelope's text identifies its trailing text block, not the complete split response.
Later human turns cannot replace the captured final. Results and readable questions remain in
native history and monitor status, which supplies a command to resume the original CLI context.
Desktop import is not part of this contract. Historical Codex chats remain outside the consumer.

Only the finite Claude print transport is supported. Native ancestry still binds current held
continuations: matching ancestral tool results may continue input, human/mixed input cuts that
ancestry, and split final blocks belong to one completed native message. Never edit native history
or run an extra model solely for presentation.
When the monitor configuration omits `claude_model`, use `claude-opus-5-5`; an explicit value
takes precedence. Omitted effort retains Claude's own effort settings. No new credential route.

## Publication during ordered reviews

Both reviewers read actual current full discussions and earlier readable summaries. Each can
publish findings, supplement a concern or explain and resolve an evidenced correction. Different
defects on the same line remain separate. Semantic duplication and remaining-concern judgment
belong to the model. A terminal failure cannot undo an already published comment. Direct retries
read GitLab; they do not reuse a monitor receipt or promise exactly-once delivery.

## Human input and questions

Newly prepared review chats handle human followups as normal native conversations. The agent
interprets and executes the actual request there, without assessment JSON, classification calls
or admission of new human/intake jobs. Manual work is outside automatic FIFO serialization.
Question-only input, preferences, explanations and mixed/automatic input grant no new mutable
authority; native agents apply normal authorization and the applicable question-only rule.
Ordinary messages cannot advance code checkpoints. Their real GitLab inventory deltas remain
eligible for ordinary automatic work, including same-account human comments.

The monitor observes only outstanding automatic-review questions. A question has the original
stage/session, exact native final anchor, readable question and bounded scope. After proven
termination the job waits pending; later work for that MR is blocked while other MRs proceed.
Recover an interrupted question/result handoff before another reviewer. Partial output never
creates a question or consent.

For a new-chat held task, the native model judges whether the actual answer is sufficient and
continues that review in the same chat. Only actual continuation/completion of that held task
uses the readable review status. Unrelated replies require no queue signal. Native metadata
proves identity and order, not semantic sufficiency. Require the original native input/final,
unchanged original context, a real nonautomatic unmixed human source and its exact completed
final. Codex requires a completed turn; Claude requires parent ancestry through the held final
and a native completion marker bound to that final branch. A generic, malformed or interrupted
reply leaves the hold intact. Follow further questions in native causal order.

Append immutable native continuation observations under the original held stage, keeping its
captured question/final intact. One effective-stage accessor feeds settlement, failed-reviewer
selection, prior summaries/status and actual code credit. No extra counted stage, automatic
attempt or event is fabricated for manually executed work. A resumed operational failure releases
the answered domain hold, runs remaining reviewers and receives ordinary failure-only retry.
A real newer-head review settles the original work without credit for its admitted head.
Current direct publication uncertainty remains the native reviewer's read-back responsibility.

Only the active generation's native holds are observed. The monitor has no assessment JSON,
repair classifier or completed-chat human producer. Explicit generation replacement abandons its old holds
without manufacturing answers. Native user-channel clients are trusted locally, not proof of
physical typing.

An explicit local operator request through `restart-review JOB --stage STAGE --reason TEXT` may discard one exactly selected pending round
and return that same admitted work to the FIFO tail for a fresh complete review and new chats.
Revalidate job/stage/epoch, original native input/question, exact termination, repository/open MR,
admitted head, current native-answer frontier, absence of pending answers and exact native source identity. Archive the old round, diagnostic, held question and operator reason distinctly from
sufficient answers. Preserve original admission/source, original contexts, public identities and
actual code checkpoint. Reset active stages/attempt/workspace; every configured reviewer runs in
the replacement round. This explicit full restart is separate from failed-reviewer selective retry.
Repetition cannot repeat the transition; no fake automatic event or human answer is created.
Changed native/head context or unknown execution rejects without dispatch. Genuine holds outside the selected round
remain authoritative; models cannot request this administration through their review tools.

Operator restart authenticates both the issued original final and the effective current native
question. The answer frontier covers only that current question surface, excluding accepted
continuations and earlier manual context. Native observation is not atomic with operator retirement;
recheck its source frontier before commit and preserve that identity. A late answer to the retired
question does not restore its hold, advance coverage or become new monitor work. Ordinary manual
conversation remains independent.

### Explicit operator MR abandonment

`restart-mr JOB --reason TEXT` abandons captured pending automatic work for one MR within
the current generation and queues a full review in new chats. Under the stable consumer/work
locks, revalidate the selected jobs and MR record, prove original native executions terminal,
authenticate the configured repository and fresh open MR/head, and reject independent human
answers or changed scope. Do not treat abandonment as an answer, completed review or confirmation
of publication. Preserve native evidence and actual code checkpoints.

One transaction archives captured rounds/questions, retains their admission lineage, and returns
one representative to the FIFO tail. Snapshot current configured reviewers and resolve its live
workspace at first launch. Baseline inventory to the authenticated head/discussions so identical
observations do not fabricate another event. A receipt keyed by original job and reason makes
repetition idempotent without consuming later arrivals. Other MRs and unknown execution remain
untouched. This control neither reads nor revives an abandoned runtime generation.

## Publications and passive observation

Native clients use normal GitLab arguments. Shared instructions require checking the current
open MR, refs and complete discussion immediately before mutation, respecting closed dispositions,
explaining fixes/invalid concerns before resolving an open thread, and preserving remaining concerns.
These are model responsibilities: direct tools no longer enforce the private helper's per-call
head, scope, whole-discussion fingerprint or closed-MR gates. Admission still checks repository,
human source/scope and current open state. Do not describe instructions as those removed guarantees.

Missing diff bodies do not block admission. The model chooses local Git and verifies exact
base/start/head objects, without monitor checkout mappings or a per-file publication proxy.

On each automatic inventory pass, the monitor reads the open MR's head and discussions directly
from GitLab. It compares the head and the versions of non-system notes with the saved observation.
On an established baseline, a changed head admits code work and a discussion change at the same
head admits discussion work. New comments from either reviewer are eligible alongside human
comments and edits. A comment published in one round can therefore trigger a later round for all
configured reviewers. Queue admission and the updated observation are saved atomically. Repeating
the same snapshot creates no new work, and pending events follow the existing FIFO grouping rules.

The passive collector authenticates ordinary GitLab calls and results against the native input,
server, repository/MR and stage. It records proven note creations with an idempotent cursor for
provenance. Admission and pending work follow the GitLab snapshot whether a tool result is complete,
projected with `jmespath`, or missing. Passive observation grants no authority to write or resend.

## Instructions and scheduling

Capture the effective common instructions at first dispatch preparation in a round. Reuse
the current revision when the exact text matches and assign a new identity when it changes.
Both reviewers and selective retries keep the round's snapshot. A deliberate round reset
takes a fresh snapshot. If an existing round has no snapshot, capture it for the next unissued
work without relabeling issued stages or inferring past text from a version. Start a new
Codex chat when the revision differs. Preserve original chat IDs and source bytes for recovery.
Do not update loaded historical chats or depend on
runtime instruction replacement. Verify creation and cold-resume model input with the installed
binary and a local fixture provider. Saved settings alone do not prove instruction inclusion.
No production model turns or artificial public writes are validation evidence.

For monitor-dispatched stages the configured model and effort, including intentionally inherited
client settings, are already the operator's sufficient selection. Shared instructions and exact
stage input carry this delegation; native launch uses that stage's selection. Do not introduce
model-choice holds before admitted work. Current native holds still require their real sufficient
answers. Manual chats and domain-question policy are unchanged. Keep admitted reviewer order.
Use current selection for unprepared stages and retain a prepared stage's saved model and effort.
A compatible update must still validate the original input with the single current renderer.

The sole saved native message and frozen context govern dispatch, native identity, continuation
and recovery within that generation. Explicit operator restart discards selected current rounds
without rewriting native history. Individual reviewer coverage and scratch checks consume that
same current input directly.

Each 15-minute systemd trigger runs one bounded queue cycle and exits, using a oneshot service
without automatic restart or a resident scan helper. The current TOML cadence/window governs
automatic inventory. A singleton cycle lock and durable running job preserve serial capacity between
processes. Ready native reconciliation, timeout handling and reviewer progression
precede bounded inventory. Observe only held questions with a bounded share of each cycle.
New held Codex observations retain page and causal turn progress across cycles; earlier generic
replies cannot starve a later sufficient response. Current answer observation retains exact source/order proof; ordinary completed chats are not scanned. HTTP has a wall-clock deadline for the entire operation,
backed by a finite unit timeout.
Normal budget exhaustion saves progress without recording reviewer failure or discarding confirmed publications.
Native reviewers outlive the bounded cycle. Claude print services independently own their
execution and runtime limit; the monitor unit retains its process-only stop policy for existing
issued reviewers. Deadline expiry alone never proves termination. Completion and human-answer observation occur on subsequent triggers,
including outside inventory hours. Immediate progression means within a ready
bounded cycle rather than continuous polling. Queue identity, holds and reviewed checkpoints remain unchanged. Cadence, window and compatible runtime or selection changes retain current work. Idle coordination uses no model.

Current configuration removal denies new observation, enqueue, reservation, operation intent and
native start, including from stale cached config. Already-issued sends retain bounded receipt/
settlement access without new sends. Removal cannot erase human sources, holds or public IDs.

Operational health is an observational output of the
bounded consumer. An independent bounded desktop checker reads that output and user-manager
evidence to warn about actual failures or absent cycles. It never reserves work, writes queue or
native state, answers human questions, changes retry order, confirms publications, or restarts
execution. Matching successful observations are required for recovery notices; a successful
service exit or an unrelated operation cannot clear an operational failure. Notification delivery
and reminder timing have their own private state and cannot block review progress. An ongoing
confirmed failure repeats at the checker's reminder interval from its last accepted delivery.
The consumer exports overdue registered scratch obligations, including those for completed
reviews, as an alert independent of review success. Active executions and human holds are
excluded.
The consumer also detects consecutive failed native executions of the same work and reviewer.
Only distinct accepted native execution identities count, scoped to unchanged dispatched context
and instruction version. Dispatch bookkeeping cannot create a new context. Accepted results end
the streak; new context retires the previous suspicion without claiming a successful review.
Suspected repetition is observational and cannot change retry order or release native capacity.
A successful lock-busy invocation without an export is unknown until the freshness bound, not a
failed cycle. Running exports are attributed to a stopped service only by exact invocation
identity. MR alert retirement uses validated closed/removal evidence and the existing obligation
checks independently of history retention; retained history alone does not keep an obsolete
incident active.

## Shared native server lifecycle

One authenticated native server per configured Codex
home must have a lifetime independent of the GUI and CLI clients. A single lifecycle authority
serializes startup and validates an adopted server's actual identity, configuration and protocol;
a socket or saved receipt alone is insufficient. Explicit launcher attach and fresh main-GUI
admission use the same guarded registration rule. A different generation requires a valid old
registration and proven termination of its native owner, followed by new peer/executable/bootstrap
and effective-protocol verification under the per-home coordinator. Recheck the registration,
coordinator and new native identity before publication. Reject malformed or same-process conflicting
registrations and preserve live previous owners. A GUI reconnect cannot create a missing native
registration, start or stop a server, or retry a request already sent on an older connection.
Ordinary monitor RPCs retain their original generation checks. Bound the whole admission probe;
uncorrelated notifications cannot extend its deadline. Registration alone grants no GUI readiness
or credit for interrupted work. The main GUI relay forwards initialization and
owns exactly one native `initialized` notification after correlated native success. It serializes
that write before releasing the initialization response, accepts subsequent GUI RPCs without
waiting for output-drain return or final readiness, and consumes a redundant valid GUI
notification. Preserve initialization-time server requests and replies, capabilities, helpers,
backpressure and ownership revalidation. GUI readiness additionally requires a real GUI RPC, its
successful native response and delivery to the GUI; generated traffic cannot replace that proof
or functional host/tool validation. Closing a client revokes only its transport/readiness. Native
stop remains an explicit operator operation. It requires native ownership and active-use checks
independent of app-tool readiness. Startup never abandons uncertain execution.
Preserve current-generation queue/source identities, holds, checkpoints and native publication ownership.
The lifecycle backend also owns a stable private app-tool address, inherited by a newly started
native server. Bind it only to an authenticated actual GUI host by pinning its socket inode with a
same-filesystem hard link in a protected directory. Authenticate through the private temporary link
before atomic publication; public-path unlink/reuse cannot redirect it. Reject unsafe ancestry,
unsupported links or identity changes without a symlink, broker or restart fallback. Bind cleanup
to exact generation/inode identity; abnormal exits grant no readiness or successor authority.
GUI-bound calls may become explicitly unavailable while no GUI exists, without replaying uncertain
calls or interrupting unrelated native work. Restore tools in retained threads after a verified GUI
reopens. Native MCP refresh must preserve in-flight unrelated native and non-app MCP work. Preserve
actual caller metadata, bootstrap/runtime and verification identities rather than fabricating them.
Before a cold start, the same lifecycle backend may automatically persist only the static booleans
required by Desktop app tools: `features.code_mode_host` and bundled app-tool MCP enablement.
Preserve all unrelated user configuration, comments and formatting; require owned safe regular
paths, serialized preparation, a private exact backup, atomic publication and refusal of observed
concurrent changes. No-op preparation changes nothing.
The launcher never changes global permission defaults, legacy sandbox settings, named permission
profiles or approval policy. A separately authorized operator migration owns replacement of legacy
defaults with a named permission profile, outside ordinary launching and only after a validated
quiescent handoff. Validate the intended filesystem, network and approval behavior with installed
clients; a matching profile name or config parse is insufficient. Verify applicable configuration
layers before publication and refuse unknown/conflicting policy or observed concurrent changes.
Preserve existing named profiles, unrelated configuration/comments and granular approval policy.
Preserve purpose-specific reviewer selection and existing manual scopes; a new global default
does not prove that an existing chat adopted it. The migration never clears queue/native state,
abandons unknown execution or interrupts work to obtain quiescence. This narrow authority never
writes changing GUI pipe paths, verification identities or credentials. Do not edit startup config
while an existing server is being used; authenticate its actual compatibility or report
incompatibility without interruption or automatic restart.
Persisted settings do not establish process compatibility: verify effective configuration and
the actual native/GUI/tool boundaries after start. A parent-bound legacy server cannot be adopted as independent in place.
Launcher diagnostics are observational. Report present server reuse separately from additional
cold-recovery blockers, retain unreadable evidence as unknown, and label past GUI/tool validation
as such. Status and preflight never create locks, publish registrations or health, initialize a
queue, refresh tools, change configuration or stop processes. Their samples reserve no startup
authority; startup still performs its own coordinated validation.

## Transition and traceability

The active generation exclusively owns automatic scheduling. Explicit replacement transfers only current
MR checkpoints, inventory observations and eligible canonical pending admissions from its selected
current-schema database, never historical schemas or native execution contracts, and never edits
native history. Before replacement, exclude exact
owned native executions and their recorder; keeping the timer or consumer inactive alone is
insufficient. Preserve raw previous files as evidence outside runtime readers. Public GitLab
threads remain review input, including closed dispositions. The first inventory retains proven
code coverage and admits changes after the preserved observation. Reverting compatible settings
keeps the active queue. Never reselect an archived database.

One normalized configuration reader selects the active identity. Codex chats are created lazily
per MR; folder changes within the generation also use fresh chats without rewriting old ones.
Shared native server lifetime is independent of queue activation.

| Invariant | Owner | Required evidence |
| --- | --- | --- |
| Durable FIFO and capacity | Jobs, consumer, locks | Competing processes, restart, immediate progression |
| Automatic event grouping | `MonitorQueue` enqueue/reserve coalescing and original admissions | `test_codex_gitlab_coalescing.py`: FIFO, frozen work, barriers, repeat/restart, concurrent transactions; sanitized pending-event artifact replay |
| Operation recovery | Native collectors, cold context normalization, consumer retry/status | `test_codex_gitlab_recovery.py`: sanitized native artifacts, retry/restart without relaunch, two-failure tick progress, current direct-source/context denials and CLI resume commands |
| Selective reviewer retry | `MonitorQueue` attempt bounds, transactional tail move and worker settlement | `test_codex_gitlab_retries.py`: both orders, interval/FIFO/restart, partial-success backfill, native questions, reset interruption, old-call denial, receipt reuse and checkpoint guards |
| Individual incremental coverage | `MonitorQueue.finish`, MR JSON, `mq_review_scope` and current native input | `test_codex_gitlab_incremental.py`: independent credit, partial failures, saved inputs, continuation, complete fallback/restart, coalescing and retention; current immutable-input and installed-client local-provider probes; no recorded production session or model-quality claim |
| Finite Claude execution | Transient service, receipt and stream collector | `test_codex_gitlab_print.py` and installed-client fixtures: native identities, split finals, lost acknowledgment, live descendants, timeout and resume |
| Consumer-owned review scratch | `mq_allocate_scratch`, frozen current input, `mq_cleanup_scratch` and `codex_monitor_scratch_remove.py` | `test_codex_gitlab_print.py`: exact Codex settlement, frozen source mismatch, manual Claude frontier, holds, registered inode, Docker binds and aliases, same-device mount denial, scoped elevation and partial deletion; `test_codex_gitlab_workspace_native.py`: installed Codex proves the exact terminal turn with a fixture background command still running |
| Exact native/result identity | Original native source, versioned input and terminal result collector | `test_codex_gitlab_direct_native.py`: installed clients, real HTTP MCP and local model fixtures, scoped positive/negative permissions and exact output provenance |
| Native human conversations and held reviews | Targeted `mq_intake`, original native collectors and `mq_effective_stage` | `test_codex_gitlab_direct.py`: no general producer/classifier, causal continuations, original finals, failures/retries, checkpoints, source denials and transaction recovery; installed-client cold-resume probes |
| Automatic GitLab review trigger | `mq_context` and `mq_inventory`, with separate passive provenance | `test_codex_gitlab_direct.py`: reviewer comments with early, late, projected or missing tool results, repeated snapshots, same-account edits and a changed head. `test_codex_gitlab_passive_outputs.py`: proof recorded without retiring pending work. |
| Scheduling and removal | Bounded tick, worker inventory and current config gates | Successive cycles, native oneshot lifetime/restart, slow HTTP/history vs sufficient answers, removal after send |
| Shared native lifetime and GUI tools | `scripts/codex_monitor_launcher.py`, lazy standalone CLI entry points and desktop launcher | `test_codex_monitor_launcher.py`, `test_codex_monitor_bootstrap.py`, `test_codex_monitor_handshake.py`, `test_codex_monitor_app_tools.py`; isolated installed native/GUI/CLI proofs with retained threads and in-flight native/non-app MCP work |
| Replacement admission and observational diagnostics | Guarded launcher publication and `scripts/codex_monitor_diagnostics.py`; ordinary RPCs remain generation-bound | `test_codex_monitor_launcher.py`: real Unix peer/protocol replacement, registration denials, lock contention, bounded notification stream, issued-request loss without replay and read-only diagnostics; sanitized `codex-monitor-recovery.json` is an artifact replay, not a complete session replay; app-tool tests protect relay handoff and generation cleanup |
| Independent operational alerts | Bounded health export, `scripts/codex_monitor_alert.py`, separate user timer and private delivery state | `scripts/tests/test_codex_monitor_alert.py`: caught failures, busy and incomplete cycles, scoped recovery, terminal retries, validated MR retirement and holds, startup/suspend, stale evidence, bounded delivery and reminders across restarts |
| Static desktop bootstrap preparation | Shared lifecycle backend before cold native start; existing-server validation remains read-only | Actual preparation-helper protection for app-tool options only, TOML/comment preservation, private backup, no-op and failure/concurrency/path denials; installed absent/false-config cold start and effective native/GUI/tool verification; no permission-default edit at launch |
| Operator permission-profile migration | Separately authorized external applicator reusing the lifecycle cold-start authority; explicit reviewer policies and manual defaults stay with their existing owners | Fresh layer/requirement and GUI/CLI/automatic-work quiescence evidence before publication, sealed source/artifact identities, private exact backup/read-back/guarded recovery, installed default filesystem/network/approval behavior without selection overrides, historical scope continuity and explicit concurrent role selection; `scripts/codex_permission_migration.py` and its focused cold/reader/operator regression tests |
| Compatible updates and readiness | `mq_generation`, `mq_open_queue`, `mq_admit`, `mq_preflight` and both dispatchers | `test_codex_gitlab_direct.py` and `test_codex_gitlab_print.py` cover continuity, invalid stores, client diagnostics, instruction rotation and original revision recovery with simulated providers |
| Fresh tasks and actual pending changes | `mq_activation_state`, ordinary enqueue, `MonitorQueue.finish` and `mq_inventory` | `test_codex_gitlab_direct.py`: quiet missing history, explicit replacement without native contracts, pending code/coalesced discussion before-images, independent peer coverage, later changes after holds/retries/operator restart, post-launch comments and source/config identity rejection |
| Visible native requests  | Current stage input, native dispatch, validation and continuation | Exact message/context, old-format rejection, large Claude stdin, pre-exec failure and installed-client delivery checks |
| Explicit full-round restart  | Operator control, original native question, existing queue and intake | Native-answer frontier/races, late replies, exact target, fresh complete review/chat, FIFO/history preservation and rejection controls |
| Explicit MR abandonment | `mq_restart_mr`, durable operator authority and native termination | `test_codex_gitlab_restart_mr.py`: multi-job/head reset, unknown delivery, native denials, rollback, concurrency, idempotence, inventory and real worker progression |
| Shared editable workspace | Round snapshot and native launch policy | Same roots across reviewers/restart, linked Git metadata, read-only observation, current held-chat answers |

The standalone CLI owns `MonitorQueue`, the ordered worker and one shared instruction producer.

`mq_workspace` owns round snapshots; `mq_codex_permissions`, `mq_native_selection`,
`mq_permission_profile` and `mq_claude_arguments` supply
native execution policies. `mq_codex_context` retains original source contexts. Workspace adapter
and installed-client probes are in `scripts/tests/test_codex_gitlab_workspace.py` and
`scripts/tests/test_codex_gitlab_workspace_native.py`, covering shared roots, restart, linked
metadata, actual editing/command behavior, native read-only tool permissions and current held-chat answers.
Installed-client probes cover Docker, authenticated SSH, dependency HTTPS, local binding and
cold-resumed purpose transitions. `test_codex_gitlab_direct_native.py` exercises initial CI reads
and tool filtering with forbidden pipeline mutations present in the initial fixture catalog.
The default fresh store is `~/.local/state/codex-session-stats-queue/queue-<activation-id>.sqlite3`, outside the
predecessor writable directory and native state. The active selector, stable locks, health and execution evidence share its parent directory.
`scripts/tests/test_codex_gitlab_queue.py` exercises real SQLite/worker/CLI/locks with fixture native
transports and local HTTP. `scripts/tests/test_codex_gitlab_coalescing.py` also consumes a sanitized
captured automatic-event sequence through enqueue/reservation; this is a partial artifact replay, not a recorded native
session or end-to-end replay.
The relay suite retains process/Unix peer/cancellation protection;
project tests cover normalized list identity and removal. Installed native-binary local-provider probes establish fresh Codex creation/cold-resume
instructions and current Claude print source/final identity.
Fixtures do not prove production model quality or Desktop rendering. Subscription/account/project
preflight is read-only. Public effects and production model turns were excluded from validation.
Explicit inspection/recovery remains for delivery ambiguity.
