#!/usr/bin/env python3
"""Notify from the host collector's snapshot without querying Docker or collecting again."""
import argparse
import fcntl
from functools import lru_cache
import html
import json
import os
from pathlib import Path
import runpy
import stat
import sys
import time


PROBES = {"gitlab-mcp": "GitLab MCP", "observability-api": "API de observabilidade",
          "prometheus": "Prometheus local", "grafana": "Grafana local"}
REMINDER_SECONDS = 3600


@lru_cache(maxsize=1)
def modules():
    root = Path(__file__).resolve().parent
    return tuple(runpy.run_path(str(root / name)) for name in
                 ("codex_monitor_alert.py", "observability.py", "service_observations.py"))


def observations(path, clock):
    _, exported, services = modules()
    try:
        if path.is_symlink():
            raise ValueError("snapshot symlinks are not supported")
        document = exported["load_json"](path)
        if type(document.get("version")) is not int or document["version"] != 1 or document.get("service") != "custom-services":
            raise ValueError("unexpected collector snapshot")
        services["validate_tables"](document)
        if not exported["snapshot_status"](document, clock["wall"])["fresh"]:
            raise ValueError("collector snapshot unavailable or stale")
        checks = {"collection": (True, "Coleta de serviços", "Coleta recente disponível.")}
        docker = next(row for row in document["tables"]["units"]
                      if row["scope"] == "system" and row["unit"] == "docker.service")
        checks["docker"] = (docker["state"] == "running", "Docker",
            "Estado do Docker não verificado." if docker["state"] == "unknown" else "O Docker não está em execução.")
        probes = {row["id"]: row for row in document["tables"]["probes"]}
        for key, title in PROBES.items():
            row = probes.get(key)
            checks[key] = (row is not None and row["state"] == "ok", title,
                "Endpoint não verificado." if row is None or row["state"] == "unknown"
                else "O endpoint de saúde está indisponível ou inválido.")
        return checks, document["collected_at"]
    except (OSError, RuntimeError, ValueError, KeyError, TypeError, StopIteration):
        # Unknown collection cannot recover an existing service incident.
        return {"collection": (False, "Coleta de serviços", "Coleta indisponível, inválida ou desatualizada.")}, clock["wall"]


def load_state(path, clock):
    common = modules()[0]
    try:
        value = common["read_private"](path)
    except FileNotFoundError:
        value = {"version": 1, "boot": clock["boot"], "incidents": {}}
    if (not isinstance(value.get("boot"), str) or not isinstance(value.get("incidents"), dict)
            or not value["incidents"].keys() <= {"collection", "docker", *PROBES}):
        raise ValueError("invalid service alert state")
    for item in value["incidents"].values():
        if (not isinstance(item, dict) or type(item.get("count")) is not int or item["count"] < 0
                or type(item.get("notified")) is not bool
                or any(not common["number"](item.get(key)) for key in
                       ("first_seen", "sample", "last_notified_at"))):
            raise ValueError("invalid service alert incident")
        if value["boot"] != clock["boot"]:
            item.update(count=0, sample=0)
    value["boot"] = clock["boot"]
    return value


def notify(command, title, body, recovered=False):
    modules()[0]["run_bounded"]([str(command), "--app-name=Serviços locais", "--urgency=normal",
        "--icon=" + ("dialog-information" if recovered else "dialog-warning"), "--expire-time=30000",
        "--", html.escape(title), html.escape(body)], timeout=5, limit=8192)


def deliver(checks, sample, state, path, command, clock, sender):
    common = modules()[0]
    sent, failures = 0, []
    for key, previous in state["incidents"].items():
        if key not in checks:
            previous["count"] = 0
    for key, (healthy, title, message) in checks.items():
        previous = state["incidents"].get(key)
        if healthy:
            if previous is None:
                continue
            if previous["notified"]:
                try:
                    sender(command, "Serviços locais: recuperação de " + title,
                           "Uma nova verificação confirmou a recuperação de " + title + ".", True)
                except (OSError, RuntimeError, ValueError, TimeoutError) as error:
                    failures.append(str(error))
                    continue
                sent += 1
            state["incidents"].pop(key)
        else:
            if previous is None:
                previous = {"count": 0, "sample": 0, "notified": False,
                            "first_seen": clock["wall"], "last_notified_at": 0}
                state["incidents"][key] = previous
            if sample > previous["sample"]:
                if not previous["notified"] and sample - previous["sample"] > 180:
                    previous["count"] = 0
                    previous["first_seen"] = clock["wall"]
                previous["count"] += 1
                previous["sample"] = sample
            if previous["count"] < 2:
                continue
            elapsed = clock["wall"] - previous["last_notified_at"]
            if previous["notified"] and 0 <= elapsed < REMINDER_SECONDS:
                continue
            try:
                first = time.strftime("%d/%m %H:%M", time.localtime(previous["first_seen"]))
                sender(command, "Serviços locais: atenção em " + title,
                       message + "\nObservada desde " + first +
                       "; persistiu em duas verificações. Consulte o painel ou o journal.")
            except (OSError, RuntimeError, ValueError, TimeoutError) as error:
                failures.append(str(error))
            else:
                previous.update(notified=True, last_notified_at=clock["wall"])
                sent += 1
        common["atomic_write"](path, state)
    common["atomic_write"](path, state)
    if failures:
        raise RuntimeError("desktop delivery pending: " + "; ".join(failures))
    return {"status": "checked", "sent": sent,
            "open_incidents": sum(item["notified"] for item in state["incidents"].values())}


def check(args, *, clock=None, sender=notify):
    common = modules()[0]
    common["private_directory"](args.state.parent)
    descriptor = os.open(args.state.with_suffix(".lock"), os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    with os.fdopen(descriptor, "w") as lock:
        metadata = os.fstat(lock.fileno())
        if not stat.S_ISREG(metadata.st_mode) or metadata.st_uid != os.getuid() or metadata.st_mode & 0o077:
            raise ValueError("invalid service alert lock")
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return {"status": "busy", "sent": 0}
        clock = clock or common["now"]()
        state = load_state(args.state, clock)
        checks, sample = observations(args.snapshot, clock)
        return deliver(checks, sample, state, args.state, args.notify_command, clock, sender)


def main(argv=None):
    root = Path(os.environ.get("XDG_STATE_HOME", str(Path.home() / ".local/state")))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, default=root / "local-observability/snapshots/custom-services.json")
    parser.add_argument("--state", type=Path, default=root / "local-service-alert/state.json")
    parser.add_argument("--notify-command", type=Path, default=Path("/usr/bin/notify-send"))
    args = parser.parse_args(argv)
    try:
        print(json.dumps(check(args), ensure_ascii=False))
        return 0
    except (OSError, RuntimeError, ValueError, KeyError, TypeError, TimeoutError) as error:
        print("local-service-alert: " + str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
