"""Read-only service snapshots, a durable observation ledger, and the local dashboard API.

The collector alone reads native monitor state. Containers receive only exported snapshots.
New collectors can publish the same envelope under a different service name.
"""
from __future__ import annotations

import argparse
import collections
import fcntl
from functools import lru_cache
import hashlib
import json
import math
import os
from pathlib import Path
import re
import runpy
import sqlite3
import stat
import sys
import tempfile
import time


SERVICE = "codex-monitor"
STATE = Path(os.environ.get("XDG_STATE_HOME", str(Path.home() / ".local/state"))) / "local-observability"
NAME = re.compile(r"[a-z][a-z0-9-]{0,63}\Z")
MAX_SNAPSHOT = 32 * 1024 * 1024


@lru_cache(maxsize=1)
def custom_services():
    return runpy.run_path(str(Path(__file__).with_name("service_observations.py")))


def owned_directory(path, mode):
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True, mode=mode)
    value = path.lstat()
    if not stat.S_ISDIR(value.st_mode) or value.st_uid != os.getuid():
        raise RuntimeError("Expected an owned directory without symlinks: " + str(path))
    path.chmod(mode)


def load_json(path):
    with Path(path).open("rb") as stream:
        raw = stream.read(MAX_SNAPSHOT + 1)
    if len(raw) > MAX_SNAPSHOT:
        raise ValueError("snapshot exceeds size limit")
    document = json.loads(raw)
    if not isinstance(document, dict):
        raise ValueError("expected a JSON object")
    return document


def atomic_json(path, document):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(dir=path.parent, prefix=".snapshot-")
    try:
        with os.fdopen(descriptor, "w") as stream:
            json.dump(document, stream, ensure_ascii=False, allow_nan=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
            # Only this sanitized export is readable by the unprivileged API container.
            os.fchmod(stream.fileno(), 0o644)
        os.replace(temporary, path)
        directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        Path(temporary).unlink(missing_ok=True)


def read_health(path, identity, clock=None):
    checker = runpy.run_path(str(Path(__file__).with_name("codex_monitor_alert.py")))
    health = checker["validate_snapshot"](checker["read_private"](path))
    clock = clock or checker["now"]()
    if health["queue_id"] != identity:
        raise ValueError("health belongs to another monitor generation")
    if health["boot_id"] != clock["boot"] or health["sampled"] > clock["mono"] + 1:
        raise ValueError("health belongs to another boot or the future")
    health["_cycle_age_seconds"] = max(0, clock["mono"] - health["sampled"])
    return health


def read_monitor(cli, config_path):
    module = runpy.run_path(str(cli), run_name="observability_monitor_reader")
    config = module["mq_config"](Path(config_path), diagnostic=True)
    status = module["mq_status"](config)
    if status.get("initialized") is not True:
        raise RuntimeError("monitor queue unavailable: " + status.get("generation_status", "uninitialized"))
    # Bind health to exactly the same selection as the authoritative consumer.
    identity = module["monitor_digest"]({"queue": config["queue_file"], "origin": config["gitlab_url"],
        "projects": module["mq_repositories"](config), "home": config["codex_home"]})
    health_error = None
    try:
        health = read_health(Path(status["queue_file"]).with_name("health.json"), identity)
    except (OSError, ValueError, KeyError, TypeError) as failure:
        health, health_error = {}, str(failure)
    # Revalidate the generation after both reads; never combine old and new generations.
    fresh = module["mq_config"](Path(config_path), diagnostic=True)
    if fresh["queue_file"] != config["queue_file"] or fresh.get("generation_status") != "current":
        raise RuntimeError("monitor generation changed during collection")
    return status, health, health_error, config["gitlab_url"]


def open_ledger(path):
    database = sqlite3.connect(path, timeout=10)
    database.execute("PRAGMA journal_mode=WAL")
    database.execute("PRAGMA synchronous=FULL")
    database.executescript("""
        CREATE TABLE IF NOT EXISTS review_events (
            generation TEXT NOT NULL, stage TEXT NOT NULL, outcome TEXT NOT NULL,
            origin TEXT NOT NULL, repository INTEGER NOT NULL, mr INTEGER NOT NULL, reviewer TEXT NOT NULL,
            PRIMARY KEY (generation, stage, outcome));
        CREATE TABLE IF NOT EXISTS project_labels (
            origin TEXT NOT NULL, repository INTEGER NOT NULL, path TEXT NOT NULL,
            PRIMARY KEY (origin, repository));
        CREATE TABLE IF NOT EXISTS metadata (key TEXT PRIMARY KEY, value REAL NOT NULL);
    """)
    return database


def message(value):
    if value is None:
        return ""
    if isinstance(value, dict):
        value = value.get("message", json.dumps(value, ensure_ascii=False))
    text = str(value).casefold()
    # Native failures can contain the complete private reviewer final. Export only categories.
    for words, category in (
        (("timeout", "timed out", "deadline"), "Tempo limite excedido"),
        (("authentication", "unauthorized", "login"), "Falha de autenticação"),
        (("permission", "forbidden", "denied"), "Acesso negado"),
        (("quota", "credits", "rate limit"), "Limite do provedor"),
        (("transport", "connection", "network"), "Falha de conexão"),
        (("configuration", "config", "generation", "uninitialized"), "Configuração ou geração indisponível"),
    ):
        if any(word in text for word in words):
            return category + ". Consulte o registro privado ou a conversa original."
    return "Falha reportada. Consulte o registro privado ou a conversa original."


def normalize(status, health, health_error, origin, ledger, now, cycle_seconds=900):
    generation = hashlib.sha256(status["queue_file"].encode()).hexdigest()
    projects = {p["id"]: p["path"] for p in status["projects"]}
    records = {(m["repository_id"], m["iid"]): m for m in status["mrs"]}
    jobs, stages = [], []
    with ledger:
        ledger.execute("INSERT OR IGNORE INTO metadata VALUES ('coverage_started_at', ?)", (now,))
        for repository, path in projects.items():
            ledger.execute("INSERT INTO project_labels VALUES (?,?,?) ON CONFLICT(origin,repository) "
                           "DO UPDATE SET path=excluded.path", (origin, repository, path))
        for job in status["jobs"]:
            project = projects.get(job["repository_id"], str(job["repository_id"]))
            mr = records.get((job["repository_id"], job["iid"]), {})
            # Current stage values already include the monitor's effective native continuations.
            current = job["stages"]
            latest = {s["reviewer"]: s for s in current}
            failed = any(s["state"] == "failed" for s in latest.values())
            jobs.append({"sequence": job["sequence"], "job": job["id"], "project": project,
                "origin": origin, "repository_id": job["repository_id"],
                "mr": job["iid"], "title": mr.get("title", ""), "kind": job["kind"],
                "state": job["state"], "wait_reason": job.get("wait_reason") or "",
                "reviewers": ", ".join(job["reviewers"]),
                "outcome": job.get("outcome") or "", "head": job["head"],
                "retry_at": job.get("retry_at") or 0,
                "error": message(job.get("last_error") or job.get("validation_error")),
                "failed": failed, "held": bool(mr.get("hold")),
                "url": origin + "/" + project + "/-/merge_requests/" + str(job["iid"])
                    if job["repository_id"] in projects else ""})
            seen = set()
            for historical, group in [(False, current), *[(True, r["stages"]) for r in job.get("rounds", [])]]:
                for stage in group:
                    if stage["id"] in seen:
                        continue
                    seen.add(stage["id"])
                    outcome = (stage.get("result") or {}).get("outcome", "")
                    stages.append({"job": job["id"], "project": project, "mr": job["iid"],
                        "origin": origin, "repository_id": job["repository_id"],
                        "reviewer": stage["reviewer"], "stage": stage["id"], "state": stage["state"],
                        "outcome": outcome, "historical": historical,
                        "error": message(stage.get("error")), "session": stage.get("session") or "",
                        "unit": stage.get("unit") or ""})
                    observed = ("complete" if stage["state"] == "succeeded" and outcome == "complete"
                                else "failed" if stage["state"] == "failed" else None)
                    if observed:
                        ledger.execute("INSERT OR IGNORE INTO review_events VALUES (?,?,?,?,?,?,?)",
                            (generation, stage["id"], observed, origin, job["repository_id"], job["iid"], stage["reviewer"]))
    reviews = [{"origin": host, "repository_id": repository, "project": p, "mr": mr,
                "reviewer": reviewer, "completed": complete, "failed_attempts": failed}
        for host, repository, p, mr, reviewer, complete, failed in ledger.execute("""
            SELECT e.origin, e.repository, COALESCE(p.path,CAST(e.repository AS TEXT)), e.mr, e.reviewer,
                   SUM(e.outcome='complete'), SUM(e.outcome='failed')
            FROM review_events e LEFT JOIN project_labels p ON e.origin=p.origin AND e.repository=p.repository
            GROUP BY e.origin,e.repository,e.mr,e.reviewer ORDER BY e.origin,e.repository,e.mr,e.reviewer
        """)]
    states = collections.Counter(j["state"] for j in jobs)
    checks = [{"check": key, "status": value.get("status"), "kind": "Condição do monitor",
        "message": message(value.get("message")) if value.get("status") == "failed" else
            "Condição recuperada." if value.get("status") == "ok" else "Fora do escopo atual.",
        **{k: value.get(k) for k in ("failures", "threshold", "last_seen")}}
        for key, value in health.get("checks", {}).items()]
    if health_error:
        checks.append({"check": "health-source", "status": "unknown", "message": message(health_error)})
    summary = {"pending": states["pending"], "running": states["running"],
        "reviewed_rounds": sum(j["state"] == "completed" and j["outcome"] == "reviewed" for j in jobs),
        "failed_jobs": sum(j["failed"] and j["state"] != "completed" for j in jobs),
        "held_mrs": sum(bool(m.get("hold")) for m in status["mrs"]),
        "completed_reviews": sum(r["completed"] for r in reviews),
        "failed_attempts": sum(r["failed_attempts"] for r in reviews),
        "coverage_started_at": ledger.execute("SELECT value FROM metadata WHERE key='coverage_started_at'").fetchone()[0],
        "monitor_cycle_at": health.get("wall_time", 0),
        "monitor_interval_seconds": cycle_seconds,
        "monitor_cycle_age_at_collection": health.get("_cycle_age_seconds", 0),
        "health_available": bool(health) and not bool(health_error),
        "generation": generation}
    # No native prompts, full MR discussions, credentials or executable resume commands are exported.
    return {"version": 1, "service": SERVICE, "title": "Codex Monitor", "collected_at": now,
        "last_success_at": now, "collection_ok": True, "collection_error": "", "stale_after_seconds": 180,
        "tables": {"summary": [summary], "jobs": jobs, "stages": stages, "reviews": reviews, "health": checks}}


def collect(state=STATE, cli=None, config=None, cycle_seconds=900):
    state = Path(state)
    owned_directory(state, 0o700)
    snapshots = state / "snapshots"
    owned_directory(snapshots, 0o755)
    target = snapshots / (SERVICE + ".json")
    with (state / "collect.lock").open("w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return 0  # The existing collector retains ownership of its result.
        now = time.time()
        try:
            status, health, health_error, origin = read_monitor(
                cli or Path.home() / ".local/bin/codex-session-stats",
                config or Path(os.environ.get("XDG_CONFIG_HOME", str(Path.home() / ".config"))) /
                    "codex-session-stats/gitlab-monitor.json")
            ledger = open_ledger(state / "observations.sqlite3")
            try:
                document = normalize(status, health, health_error, origin, ledger, now, cycle_seconds)
            finally:
                ledger.close()
        except (OSError, RuntimeError, ValueError, KeyError, TypeError, sqlite3.Error) as failure:
            # Keep last known rows available for investigation, explicitly marked unsuccessful.
            try:
                document = load_json(target)
            except (OSError, ValueError):
                document = {"version": 1, "service": SERVICE, "title": "Codex Monitor",
                    "last_success_at": 0, "stale_after_seconds": 180, "tables": {}}
            document.update(collection_ok=False, collection_error=type(failure).__name__ + ": " + message(failure),
                collected_at=now)
            atomic_json(target, document)
            print(document["collection_error"], file=sys.stderr)
            return 1
        atomic_json(target, document)
        return 0


def collect_services(state, builder=None):
    owned_directory(state, 0o700)
    owned_directory(state / "snapshots", 0o755)
    with (state / "services-collect.lock").open("a+") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return 0
        target = state / "snapshots/custom-services.json"
        try:
            document = (builder or custom_services()["build_snapshot"])()
            custom_services()["validate_tables"](document)
        except (OSError, RuntimeError, ValueError, KeyError, TypeError) as failure:
            try:
                document = load_json(target)
            except (OSError, ValueError):
                document = {"version": 1, "service": "custom-services", "title": "Serviços personalizados",
                            "last_success_at": 0, "stale_after_seconds": 180, "tables": {}}
            document.update(collection_ok=False, collection_error="Coleta de serviços indisponível.", collected_at=time.time())
            atomic_json(target, document)
            print("Service collection failed: " + type(failure).__name__, file=sys.stderr)
            return 1
        atomic_json(target, document)
        return 0


def snapshot_status(document, now):
    for key in ("last_success_at", "collected_at", "stale_after_seconds"):
        value = document[key]
        if isinstance(value, bool) or not isinstance(value, (float, int)) or not math.isfinite(value) or value < 0:
            raise ValueError("invalid snapshot timestamp")
    if not isinstance(document["collection_ok"], bool) or not isinstance(document["collection_error"], str):
        raise ValueError("invalid collection status")
    age = max(0, now - document["last_success_at"])
    fresh = bool(document["collection_ok"]) and document["last_success_at"] <= now + 5 and age <= document["stale_after_seconds"]
    if document.get("boot_id") is not None:
        try:
            fresh = fresh and document["boot_id"] == Path("/proc/sys/kernel/random/boot_id").read_text().strip()
        except OSError:
            fresh = False
    return {"service": document["service"], "title": document["title"],
        "collection_ok": bool(document["collection_ok"]),
        "fresh": fresh, "data_fresh": int(fresh),
        "age_seconds": age, "last_success_at": document["last_success_at"],
        "last_success_ms": document["last_success_at"] * 1000,
        "collection_error": document["collection_error"]}


def sample(name, value, **labels):
    suffix = "{" + ",".join(k + "=" + json.dumps(str(v), ensure_ascii=False) for k, v in sorted(labels.items())) + "}" if labels else ""
    return name + suffix + " " + str(float(value)) + "\n"


def metrics(document, now):
    status = snapshot_status(document, now)
    output = sample("local_service_collection_success", int(status["fresh"]), service=document["service"])
    output += sample("local_service_last_success_timestamp_seconds", document["last_success_at"], service=document["service"])
    if not status["fresh"]:
        return output
    if document["service"] == "custom-services":
        return output + "".join(sample(name, value, **labels) for name, value, labels in
                                custom_services()["metric_values"](document, now))
    if document["service"] != SERVICE:
        return output
    summary = document["tables"]["summary"][0]
    for key in ("pending", "running", "failed_jobs", "held_mrs", "reviewed_rounds"):
        output += sample("codex_monitor_" + key, summary[key])
    output += sample("codex_monitor_last_cycle_timestamp_seconds", summary["monitor_cycle_at"])
    for row in document["tables"]["reviews"]:
        labels = {key: row[key] for key in ("origin", "repository_id", "mr", "reviewer")}
        output += sample("codex_monitor_reviews_completed_total", row["completed"], **labels)
        output += sample("codex_monitor_failed_attempts_total", row["failed_attempts"], **labels)
    return output


def validate_monitor_tables(tables):
    required = {"pending", "running", "reviewed_rounds", "failed_jobs", "held_mrs",
                "completed_reviews", "failed_attempts", "coverage_started_at", "monitor_cycle_at",
                "monitor_interval_seconds", "monitor_cycle_age_at_collection"}
    if not {"summary", "jobs", "stages", "reviews", "health"} <= tables.keys() or len(tables["summary"]) != 1:
        raise ValueError("incomplete monitor tables")
    summary = tables["summary"][0]
    for field in required:
        value = summary.get(field)
        if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
            raise ValueError("invalid monitor summary field")
    if type(summary.get("health_available")) is not bool or summary["monitor_interval_seconds"] < 60:
        raise ValueError("invalid monitor health status")
    for row in tables["reviews"]:
        if (not all(isinstance(row.get(k), str) and row[k] for k in ("origin", "project", "reviewer"))
                or any(type(row.get(k)) is not int or row[k] < 0 for k in
                       ("repository_id", "mr", "completed", "failed_attempts"))):
            raise ValueError("invalid review counters")


def create_app(snapshot_dir=None):
    # The host collector and unrelated CLI/help paths need only the standard library.
    from fastapi import FastAPI, HTTPException
    from fastapi.responses import PlainTextResponse

    root = Path(snapshot_dir or os.environ.get("OBSERVABILITY_SNAPSHOTS", "/snapshots"))
    app = FastAPI(title="Local service observations", docs_url=None, redoc_url=None, openapi_url=None)

    def read(service):
        if not NAME.fullmatch(service):
            raise HTTPException(404, "Unknown service")
        path = root / (service + ".json")
        if path.is_symlink():
            raise HTTPException(503, "Snapshot symlinks are not supported")
        try:
            document = load_json(path)
            if type(document["version"]) is not int or document["version"] != 1 or document["service"] != service:
                raise ValueError("snapshot identity mismatch")
            snapshot_status(document, time.time())
            tables = document["tables"]
            if not isinstance(tables, dict) or any(not isinstance(rows, list) or
                    any(not isinstance(row, dict) for row in rows) for rows in tables.values()):
                raise ValueError("invalid tables")
            if service == SERVICE and document["last_success_at"]:
                validate_monitor_tables(tables)
            if service == "custom-services" and document["last_success_at"]:
                custom_services()["validate_tables"](document)
            return document
        except FileNotFoundError:
            raise HTTPException(404, "No snapshot for this service") from None
        except (OSError, ValueError, KeyError, TypeError):
            raise HTTPException(503, "Invalid service snapshot") from None

    @app.get("/healthz")
    def healthz():
        return {"status": "ok"}

    @app.get("/api/v1/services")
    def services():
        result = []
        for path in sorted(root.glob("*.json")):
            if not NAME.fullmatch(path.stem):
                continue
            try:
                result.append(snapshot_status(read(path.stem), time.time()))
            except HTTPException:
                result.append({"service": path.stem, "fresh": False, "collection_ok": False,
                    "collection_error": "Invalid service snapshot"})
        return result

    @app.get("/api/v1/services/{service}/status")
    def service_status(service: str):
        return [snapshot_status(read(service), time.time())]

    @app.get("/api/v1/services/{service}/tables/{table}")
    def table(service: str, table: str, project: str = "", reviewer: str = "", state: str = "", group: str = ""):
        document = read(service)
        tables = document["tables"]
        if service == "custom-services" and document["last_success_at"]:
            tables = custom_services()["materialize"](document, time.time(), snapshot_status(document, time.time())["fresh"])
        if table not in tables:
            raise HTTPException(404, "Unknown table")
        if service == SERVICE and table == "summary":
            summary = dict(document["tables"][table][0])
            status = snapshot_status(document, time.time())
            summary["data_fresh"] = int(status["fresh"])
            summary["collection_age_seconds"] = status["age_seconds"]
            summary["monitor_cycle_age_seconds"] = summary["monitor_cycle_age_at_collection"] + max(0, time.time() - document["last_success_at"])
            summary["monitor_cycle_stale"] = int(not status["fresh"] or not summary["health_available"] or
                summary["monitor_cycle_age_seconds"] > 2 * summary["monitor_interval_seconds"] + 300)
            return [summary]
        rows = tables[table]
        if group and group != "Todos":
            rows = [r for r in rows if group in (r.get("group_id"), r.get("group"))]
        if project:
            rows = [r for r in rows if project.casefold() in str(r.get("project", "")).casefold()]
        if reviewer and reviewer != "Todos":
            rows = [r for r in rows if reviewer == r.get("reviewer") or reviewer in r.get("reviewers", "").split(", ")]
        if state == "active":
            rows = [r for r in rows if r.get("state") != "completed"]
        elif state == "failed":
            rows = [r for r in rows if r.get("state") == "failed"]
        elif state == "reviewed":
            rows = [r for r in rows if r.get("state") == "completed" and r.get("outcome") == "reviewed"]
        return rows

    @app.get("/metrics", response_class=PlainTextResponse)
    def prometheus_metrics():
        output = "".join("# TYPE " + name + " " + kind + "\n" for name, kind in (
            ("local_service_collection_success", "gauge"),
            ("local_service_last_success_timestamp_seconds", "gauge"),
            ("codex_monitor_reviews_completed_total", "counter"),
            ("codex_monitor_failed_attempts_total", "counter")))
        for path in sorted(root.glob("*.json")):
            if not NAME.fullmatch(path.stem):
                continue
            try:
                output += metrics(read(path.stem), time.time())
            except (HTTPException, ValueError, KeyError, TypeError):
                output += sample("local_service_collection_success", 0, service=path.stem)
        return PlainTextResponse(output, media_type="text/plain; version=0.0.4; charset=utf-8")

    return app


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["collect", "collect-services"])
    parser.add_argument("--state", type=Path, default=STATE)
    parser.add_argument("--cli", type=Path)
    parser.add_argument("--config", type=Path)
    parser.add_argument("--cycle-seconds", type=int, default=900,
                        help="expected systemd cycle cadence; independent of inventory interval")
    args = parser.parse_args()
    os.umask(0o077)
    if args.cycle_seconds < 60:
        parser.error("--cycle-seconds must be at least 60")
    return collect_services(args.state) if args.action == "collect-services" else collect(args.state, args.cli, args.config, args.cycle_seconds)


if __name__ == "__main__":
    sys.exit(main())
