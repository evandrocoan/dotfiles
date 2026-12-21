"""Read-only observations of the workstation services documented in README.md.

The registry is deliberately explicit. HTTP requests never become host commands, and neither
journals, process arguments, notification contents nor protected dump files are exported.
"""
from __future__ import annotations

from datetime import datetime, timezone
from functools import lru_cache
from http.client import HTTPException
import json
import math
import os
from pathlib import Path
import re
import runpy
import shlex
import stat
import time
import urllib.error
import urllib.request


SERVICE = "custom-services"
TITLE = "Serviços personalizados"
GROUPS = {
    "checks": "Checagem SSH", "clock": "Ponto", "desktop": "Mattermost e tela",
    "network": "Rede",
    "storage": "Disco e SMART", "memory": "Memória e swap", "incidents": "Incidentes e retenção",
    "coredumps": "Core dumps", "mcp": "Servidores MCP", "teamviewer": "TeamViewer",
    "maintenance": "Docker e agendamentos", "session": "Sessão e energia",
    "recorders": "Coletores do host", "observability": "Coletores e alertas do painel",
}
# scope, service, group, lifecycle, activators. No service is enabled, repaired or invoked here.
UNITS = (
    ("user", "check_ci.service", "checks", "periodic", ()),
    ("user", "check_clock_punches_playwright.service", "clock", "periodic", ()),
    ("user", "supervise_clock_punches_playwright.service", "clock", "periodic", ()),
    ("user", "hypervisor_clock_punches_playwright.service", "clock", "periodic", ()),
    ("user", "monitor_screen_locked.service", "desktop", "worker", ()),
    ("user", "mattermost-tray.service", "desktop", "worker", ()),
    ("system", "NetworkManager.service", "network", "worker", ()),
    ("system", "avahi-daemon.service", "network", "worker", ("avahi-daemon.socket",)),
    ("user", "netdata-disk-alert.service", "storage", "oneshot", ("netdata-disk-alert.timer",)),
    ("system", "smartmontools.service", "storage", "worker", ()),
    ("user", "netdata-memory-check.service", "memory", "oneshot", ("netdata-memory-check.timer",)),
    ("system", "process-swap-monitor.service", "memory", "worker", ()),
    ("system", "earlyoom.service", "memory", "worker", ()),
    ("system", "performance-incident.service", "incidents", "worker", ()),
    ("system", "performance-log-retention.service", "incidents", "oneshot", ("performance-log-retention.timer",)),
    ("system", "core-dump-publish.service", "coredumps", "oneshot", ("core-dump-publish.timer", "core-dump-publish.path")),
    ("user", "core-dump-alert.service", "coredumps", "oneshot", ("core-dump-alert.timer", "core-dump-alert.path")),
    ("system", "teamviewer-session-watchdog.service", "teamviewer", "worker", ()),
    ("system", "teamviewerd.service", "teamviewer", "worker", ()),
    ("system", "docker-storage-maintenance.service", "maintenance", "oneshot", ("docker-storage-maintenance.timer",)),
    ("system", "docker.service", "maintenance", "worker", ()),
    ("system", "cron.service", "maintenance", "worker", ()),
    ("user", "gnome-keyring-daemon.service", "session", "worker", ("gnome-keyring-daemon.socket",)),
    ("system", "systemd-logind.service", "session", "worker", ()),
    ("system", "upower.service", "session", "worker", ()),
    ("system", "netdata.service", "recorders", "worker", ()),
    ("system", "atop.service", "recorders", "worker", ("atop-rotate.timer",)),
    ("system", "atopacct.service", "recorders", "worker", ()),
    ("system", "netatop-bpf.service", "recorders", "worker", ()),
    ("system", "sysstat.service", "recorders", "oneshot", ()),
    ("system", "sysstat-collect.service", "recorders", "oneshot", ("sysstat-collect.timer",)),
    ("system", "sysstat-summary.service", "recorders", "oneshot", ("sysstat-summary.timer",)),
    ("user", "codex-gitlab-monitor.service", "observability", "oneshot", ("codex-gitlab-monitor.timer",)),
    ("user", "codex-monitor-alert.service", "observability", "oneshot", ("codex-monitor-alert.timer",)),
    ("user", "local-observability-collect.service", "observability", "oneshot", ("local-observability-collect.timer",)),
    ("user", "local-service-observations.service", "observability", "oneshot", ("local-service-observations.timer",)),
)
PROPERTIES = (
    "Id", "LoadState", "ActiveState", "SubState", "UnitFileState", "Result", "Type", "Restart",
    "RestartUSec", "NRestarts", "MainPID", "ControlPID", "ExecMainCode", "ExecMainStatus",
    "ExecMainStartTimestampMonotonic", "ExecMainExitTimestampMonotonic",
    "ExecMainStartTimestamp", "ExecMainExitTimestamp",
    "InactiveEnterTimestampMonotonic", "NextElapseUSecMonotonic", "NextElapseUSecRealtime",
)
UNIT_STATES = {"running", "executing", "waiting", "completed", "failed", "disabled", "stopped", "missing", "unknown"}
PROBE_STATES = {"ok", "warning", "failed", "unknown", "info"}
STATE_LABELS = {
    "running": "Em execução", "executing": "Execução em curso", "waiting": "Aguardando próxima execução",
    "completed": "Última execução concluída", "failed": "Falha de execução", "disabled": "Desativado",
    "stopped": "Parado ou sem agendamento", "missing": "Não instalado", "unknown": "Não verificado",
}
PROBE_LABELS = {"ok": "Consulta válida", "warning": "Atenção", "failed": "Consulta falhou",
                "unknown": "Não verificado", "info": "Informação"}


@lru_cache(maxsize=1)
def command_reader():
    return runpy.run_path(str(Path(__file__).with_name("codex_monitor_alert.py")))["run_bounded"]


def clock():
    return {"boot": Path("/proc/sys/kernel/random/boot_id").read_text().strip(),
            "wall": time.time(), "mono": time.monotonic(),
            "boottime": time.clock_gettime(time.CLOCK_BOOTTIME)}


def read_units(scope, names):
    environment = ["/usr/bin/env", "LC_ALL=C", "TZ=UTC"]
    if scope == "user":
        runtime = Path("/run/user") / str(os.getuid())
        value = (runtime / "bus").lstat()
        if value.st_uid != os.getuid() or not stat.S_ISSOCK(value.st_mode):
            raise ValueError("user service manager unavailable")
        environment += ["XDG_RUNTIME_DIR=" + str(runtime), "DBUS_SESSION_BUS_ADDRESS=unix:path=" + str(runtime / "bus")]
    command = [*environment, "/usr/bin/systemctl", *(["--user"] if scope == "user" else []),
               "--no-ask-password", "show", *names, "--no-pager", "--property=" + ",".join(PROPERTIES)]
    raw = command_reader()(command, timeout=5, limit=256 * 1024, allowed=(0, 4))
    result = {}
    for block in raw.strip().split("\n\n"):
        row = dict(line.split("=", 1) for line in block.splitlines() if "=" in line)
        name = row.get("Id")
        if name not in names or name in result or not {"LoadState", "ActiveState", "SubState"} <= row.keys():
            raise ValueError("invalid service manager identities")
        result[name] = row
    if set(result) != set(names):
        raise ValueError("incomplete service manager response")
    return result


def number(value):
    return type(value) in (int, float) and math.isfinite(value) and value >= 0


def integer(value):
    return int(value) if isinstance(value, str) and value.isascii() and value.isdecimal() else None


def timespan(value):
    if not isinstance(value, str) or value in ("", "infinity"):
        return None
    if value.isascii() and value.isdecimal():
        return int(value) / 1_000_000
    units = {"us": .000001, "µs": .000001, "ms": .001, "s": 1, "min": 60,
             "h": 3600, "d": 86400, "w": 604800}
    pattern = r"([0-9]+(?:\.[0-9]+)?)\s*(us|µs|ms|min|s|h|d|w)"
    matches = list(re.finditer(pattern, value))
    if not matches or re.sub(pattern, "", value).strip():
        return None
    seconds = sum(float(m[1]) * units[m[2]] for m in matches)
    return seconds if number(seconds) else None


def realtime(value):
    for pattern in ("%a %Y-%m-%d %H:%M:%S UTC", "%a %Y-%m-%d %H:%M:%S.%f UTC"):
        try:
            return datetime.strptime(value, pattern).replace(tzinfo=timezone.utc).timestamp()
        except (TypeError, ValueError):
            pass
    return None


def monotonic_stamp(row, key, now):
    value = integer(row.get(key))
    if value is None or value <= 0 or value / 1_000_000 > now["mono"] + 1:
        return None
    return value / 1_000_000


def unit_row(definition, sources, now):
    scope, name, group, lifecycle, activators = definition
    source = sources.get(scope, {}).get(name)
    row = {"scope": scope, "unit": name, "group_id": group, "group": GROUPS[group],
           "state": "unknown", "status": STATE_LABELS["unknown"], "active_state": "", "sub_state": "",
           "enabled": "Não verificado", "result": "Não verificado", "restart_count": None,
           "last_start_ms": None, "last_exit_ms": None, "duration_seconds": None,
           "last_run_success": None, "next_run_ms": None, "schedule": "Não verificado"}
    if source is None:
        return row
    active, sub = source["ActiveState"], source["SubState"]
    # Export only known state tokens; descriptions and command lines are deliberately excluded.
    row["active_state"] = active if active in {"active", "inactive", "failed", "activating", "deactivating", "reloading"} else "unknown"
    row["sub_state"] = sub if re.fullmatch(r"[a-z-]{1,40}", sub) else "unknown"
    enabled = source.get("UnitFileState", "")
    row["enabled"] = enabled if enabled in {"enabled", "enabled-runtime", "disabled", "static", "indirect", "masked", "masked-runtime", "generated", "transient", "alias", "linked", "linked-runtime"} else "Não verificado"
    result = source.get("Result", "")
    row["result"] = result if result in {"success", "exit-code", "signal", "core-dump", "watchdog", "timeout", "start-limit-hit", "resources", "protocol", "oom-kill", "dependency", "condition"} else "Não verificado"
    row["restart_count"] = integer(source.get("NRestarts"))
    start = monotonic_stamp(source, "ExecMainStartTimestampMonotonic", now)
    end = monotonic_stamp(source, "ExecMainExitTimestampMonotonic", now)
    # Native calendar timestamps remain stable across suspend and subsequent samples.
    for field, key, stamp in (("last_start_ms", "ExecMainStartTimestamp", start),
                              ("last_exit_ms", "ExecMainExitTimestamp", end)):
        wall = realtime(source.get(key))
        if stamp is not None and wall is not None and 0 <= wall <= now["wall"] + 5:
            row[field] = wall * 1000
    if start is not None and end is not None and end >= start:
        row["duration_seconds"] = end - start
    if end is not None:
        code, status = integer(source.get("ExecMainCode")), integer(source.get("ExecMainStatus"))
        if code is not None and status is not None:
            row["last_run_success"] = int(code == 1 and status == 0 and result == "success")
    activation = [sources.get(scope, {}).get(a) for a in activators]
    armed = any(a and a["LoadState"] == "loaded" and a["ActiveState"] == "active" for a in activation)
    row["schedule"] = "Ativo" if armed else "Sem ativador ativo" if activators else "Não se aplica"
    next_runs = []
    for item in activation:
        if not item or item["ActiveState"] != "active":
            continue
        mono = timespan(item.get("NextElapseUSecMonotonic"))
        wall = realtime(item.get("NextElapseUSecRealtime"))
        if mono and mono >= now["mono"]:
            next_runs.append(now["wall"] + mono - now["mono"])
        if wall and wall >= now["wall"]:
            next_runs.append(wall)
    if next_runs:
        row["next_run_ms"] = min(next_runs) * 1000
    if source["LoadState"] == "not-found":
        state = "missing"
    elif source["LoadState"] != "loaded":
        state = "disabled" if source["LoadState"] == "masked" else "unknown"
    elif active == "failed" or result not in ("", "success"):
        state = "failed"
    elif sub == "auto-restart" and lifecycle == "periodic" and result == "success":
        state = "waiting"
        delay = timespan(source.get("RestartUSec"))
        ended = monotonic_stamp(source, "InactiveEnterTimestampMonotonic", now)
        if delay is not None and ended is not None:
            row["next_run_ms"] = max(0, now["wall"] + ended + delay - now["mono"]) * 1000
        row["schedule"] = "Reinício programado"
    elif active == "active" and sub == "running":
        state = "running"
    elif active in {"activating", "reloading", "deactivating"}:
        state = "executing"
    elif lifecycle == "oneshot" and armed:
        state = "waiting"
    elif active == "active" and sub == "exited" and row["last_run_success"] == 1:
        state = "completed"
    elif enabled in {"disabled", "masked", "masked-runtime"}:
        state = "disabled"
    elif active == "inactive":
        state = "stopped"
    else:
        state = "unknown"
    row.update(state=state, status=STATE_LABELS[state])
    return row


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, msg, headers, newurl):
        return None


def http_json(url):
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
    try:
        with opener.open(url, timeout=2) as response:
            raw = response.read(2 * 1024 * 1024 + 1)
    except HTTPException as error:
        raise ValueError("invalid local HTTP response") from error
    if len(raw) > 2 * 1024 * 1024:
        raise ValueError("oversize public response")
    value = json.loads(raw)
    if not isinstance(value, dict):
        raise ValueError("invalid public response")
    return value


def probe(key, group, title, state, detail, value=None, unit="", age=None, max_age=180):
    return {"id": key, "group_id": group, "group": GROUPS[group], "title": title,
            "state": state, "status": PROBE_LABELS[state], "detail": detail, "value": value,
            "value_unit": unit, "age_at_collection": age, "max_age_seconds": max_age}


def monitoring_ports(compose_env=None):
    """Read only literal port overrides from the launcher's existing private settings."""
    ports = {"OBSERVABILITY_API_PORT": 3011, "OBSERVABILITY_PROMETHEUS_PORT": 9095,
             "OBSERVABILITY_GRAFANA_PORT": 3005}
    path = compose_env or Path(os.environ.get("XDG_CONFIG_HOME", str(Path.home() / ".config"))) / \
        "local-observability/compose.env"
    try:
        text = Path(path).read_text()
    except FileNotFoundError:
        text = ""
    overrides = {}
    for line in text.splitlines():
        name, separator, value = line.partition("=")
        if separator and name.strip() in ports:
            overrides[name.strip()] = value
    for name in ports:
        value = os.environ.get(name, overrides.get(name, str(ports[name])))
        words = shlex.split(value, comments=True)
        if (len(words) != 1 or not words[0].isascii() or not words[0].isdecimal()
                or not 1 <= int(words[0]) <= 65535):
            raise ValueError("invalid monitoring port override")
        ports[name] = int(words[0])
    return ports


def monitoring_probes(fetch, compose_env=None):
    definitions = (
        ("observability-api", "API de observabilidade", "OBSERVABILITY_API_PORT", "/healthz"),
        ("prometheus", "Prometheus local", "OBSERVABILITY_PROMETHEUS_PORT", "/api/v1/status/runtimeinfo"),
        ("grafana", "Grafana local", "OBSERVABILITY_GRAFANA_PORT", "/api/health"),
    )
    try:
        ports = monitoring_ports(compose_env)
    except (OSError, ValueError):
        return [probe(key, "observability", title, "unknown", "Porta configurada não verificada.")
                for key, title, _, _ in definitions]
    rows = []
    for key, title, variable, path in definitions:
        try:
            value = fetch("http://127.0.0.1:" + str(ports[variable]) + path)
            if key == "observability-api":
                ready = value.get("status") == "ok"
            elif key == "grafana":
                ready = value.get("database") == "ok"
            else:
                ready = (value.get("status") == "success" and isinstance(value.get("data"), dict)
                         and value["data"].get("reloadConfigSuccess") is True)
            if not ready:
                raise ValueError("monitoring endpoint not ready")
            rows.append(probe(key, "observability", title, "ok", "Endpoint de saúde respondeu."))
        except (OSError, ValueError, KeyError, TypeError):
            rows.append(probe(key, "observability", title, "failed",
                              "Endpoint de saúde indisponível ou inválido."))
    return rows


def public_probes(now, fetch=http_json, core_path=None, compose_env=None):
    rows = []
    try:
        value = fetch("http://127.0.0.1:8000/screen-status")
        if value.get("status") not in {"locked", "blank", "unlocked"}:
            raise ValueError("invalid screen query")
        rows.append(probe("screen-api", "desktop", "Consulta do monitor de tela", "ok",
                          "Consulta respondeu; o estado da tela não é publicado."))
    except (OSError, ValueError, KeyError, TypeError):
        rows.append(probe("screen-api", "desktop", "Consulta do monitor de tela", "failed", "Consulta local indisponível."))
    try:
        value = fetch("http://127.0.0.1:8000/mattermost/notifications")
        count = value.get("sources")
        if type(count) is not int or not 0 <= count <= 32 or value.get("state") not in {"idle", "unknown", "unread", "mention"}:
            raise ValueError("invalid browser report")
        available = count > 0 and value["state"] != "unknown"
        rows.append(probe("mattermost-browser", "desktop", "Relatos do navegador", "ok" if available else "unknown",
                          "Há relatos recentes do navegador." if available else "Sem relato recente utilizável do navegador.",
                          count, "fontes"))
    except (OSError, ValueError, KeyError, TypeError):
        rows.append(probe("mattermost-browser", "desktop", "Relatos do navegador", "failed", "Consulta local indisponível."))
    try:
        value = fetch("http://127.0.0.1:3002/health")
        if value.get("status") not in {"ok", "healthy"}:
            raise ValueError("MCP not ready")
        rows.append(probe("gitlab-mcp", "mcp", "Endpoint do GitLab MCP", "ok", "Endpoint de saúde respondeu."))
        sessions = value.get("activeSessions")
        if type(sessions) is int and sessions >= 0:
            rows.append(probe("mcp-sessions", "mcp", "Sessões ativas do GitLab MCP", "info", "Contagem publicada pelo serviço.", sessions, "sessões"))
    except (OSError, ValueError, KeyError, TypeError):
        rows.append(probe("gitlab-mcp", "mcp", "Endpoint do GitLab MCP", "failed", "Endpoint de saúde indisponível ou inválido."))
    try:
        value = fetch("http://127.0.0.1:3003/health")
        if value.get("status") != "healthy" or value.get("service") != "mcp-server-mattermost":
            raise ValueError("Mattermost MCP not ready")
        rows.append(probe("mattermost-mcp", "mcp", "Endpoint do Mattermost MCP", "ok", "Endpoint de saúde respondeu."))
    except (OSError, ValueError, KeyError, TypeError):
        rows.append(probe("mattermost-mcp", "mcp", "Endpoint do Mattermost MCP", "failed", "Endpoint de saúde indisponível ou inválido."))
    try:
        value = fetch("http://127.0.0.1:19999/api/v1/alarms?all")
        if value.get("status") is not True or not isinstance(value.get("alarms"), dict):
            raise ValueError("invalid disk alarms")
        for mount in ("/", "/home", "/myfiles"):
            alarm = value["alarms"].get("disk_space." + mount + ".disk_space_usage", {})
            if not isinstance(alarm, dict):
                raise ValueError("invalid disk alarm")
            percent, stamp = alarm.get("value"), alarm.get("last_updated")
            valid = (alarm.get("chart") == "disk_space." + mount and number(percent) and percent <= 100
                     and number(stamp) and stamp <= now["wall"] + 5 and alarm.get("status") in {"CLEAR", "WARNING", "CRITICAL"})
            age = max(0, now["wall"] - stamp) if valid else None
            if not valid or age > 180 or alarm.get("disabled") or alarm.get("silenced"):
                state, detail, percent = "unknown", "Alarme indisponível, desatualizado, desativado ou silenciado.", None
            else:
                state = "ok" if alarm["status"] == "CLEAR" else "warning"
                detail = "Estado publicado pelo alarme de espaço do Netdata."
            rows.append(probe("disk-" + mount.replace("/", "_").strip("_") if mount != "/" else "disk-root",
                "storage", "Espaço em " + mount, state, detail, percent, "%", age))
    except (OSError, ValueError, KeyError, TypeError):
        rows.append(probe("disk-alarms", "storage", "Alarmes de disco", "failed", "Consulta local do Netdata indisponível."))
    try:
        owner = runpy.run_path(str(Path(__file__).with_name("core_dump_alert.py")))
        path = Path(core_path or owner["SNAPSHOT"])
        descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(descriptor, "rb") as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                raise ValueError("invalid public core summary")
            raw = stream.read(2 * 1024 * 1024 + 1)
        if len(raw) > 2 * 1024 * 1024:
            raise ValueError("oversize core summary")
        value = json.loads(raw)
        if (not isinstance(value, dict) or type(value.get("version")) is not int or value["version"] != 1 or value.get("boot_id") != now["boot"]
                or not number(value.get("sample_time")) or value["sample_time"] > now["boottime"]):
            raise ValueError("invalid public core summary")
        age = now["boottime"] - value["sample_time"]
        count = len(owner["validate_ids"](value.get("files")))
        if age > owner["MAX_SNAPSHOT_AGE"]:
            raise ValueError("stale public core summary")
        rows.append(probe("pending-cores", "coredumps", "Core dumps pendentes", "warning" if count else "ok",
                          "Contagem do resumo público; arquivos de core não são abertos.", count, "arquivos", age,
                          owner["MAX_SNAPSHOT_AGE"]))
    except (OSError, ValueError, KeyError, TypeError):
        rows.append(probe("pending-cores", "coredumps", "Core dumps pendentes", "unknown", "Resumo público indisponível ou desatualizado."))
    return rows + monitoring_probes(fetch, compose_env)


def build_snapshot(now=None, unit_reader=read_units, fetch=http_json, core_path=None, compose_env=None):
    now = now or clock()
    sources, source_rows = {}, []
    for scope in ("user", "system"):
        names = sorted({name for s, name, _, _, _ in UNITS if s == scope} |
                       {a for s, _, _, _, activation in UNITS if s == scope for a in activation})
        try:
            sources[scope] = unit_reader(scope, names)
            state, detail = "ok", "Metadados de execução consultados."
        except (OSError, RuntimeError, ValueError, TimeoutError):
            sources[scope] = {}
            state, detail = "unknown", "Gerenciador de serviços indisponível; estado não inferido."
        source_rows.append({"scope": scope, "state": state, "detail": detail})
    rows = [unit_row(item, sources, now) for item in UNITS]
    return {"version": 1, "service": SERVICE, "title": TITLE, "boot_id": now["boot"],
            "collected_at": now["wall"], "last_success_at": now["wall"], "collection_ok": True,
            "collection_error": "", "stale_after_seconds": 180,
            "tables": {"units": rows, "probes": public_probes(now, fetch, core_path, compose_env), "sources": source_rows}}


def validate_tables(document):
    tables = document["tables"]
    if not isinstance(document.get("boot_id"), str) or not document["boot_id"] or not {"units", "probes", "sources"} <= tables.keys():
        raise ValueError("invalid custom service snapshot")
    identities = set()
    expected = {(s, n): g for s, n, g, _, _ in UNITS}
    for row in tables["units"]:
        key = (row.get("scope"), row.get("unit"))
        if (key in identities or key not in expected or row.get("group_id") != expected[key]
                or row.get("state") not in UNIT_STATES or row.get("group") != GROUPS[expected[key]]
                or row.get("status") != STATE_LABELS[row["state"]]
                or any(not isinstance(row.get(f), str) for f in ("active_state", "sub_state", "enabled", "result", "schedule"))):
            raise ValueError("invalid service identity/state")
        identities.add(key)
        for field in ("last_start_ms", "last_exit_ms", "next_run_ms", "duration_seconds", "restart_count", "last_run_success"):
            if row.get(field) is not None and not number(row[field]):
                raise ValueError("invalid service counters")
        if row["last_run_success"] not in (None, 0, 1):
            raise ValueError("invalid run result")
    if identities != {(s, n) for s, n, _, _, _ in UNITS}:
        raise ValueError("incomplete service inventory")
    probe_ids = set()
    for row in tables["probes"]:
        if (not isinstance(row.get("id"), str) or not re.fullmatch(r"[a-z0-9_-]{1,64}", row["id"])
                or row["id"] in probe_ids or row.get("group_id") not in GROUPS or row.get("state") not in PROBE_STATES
                or not isinstance(row.get("detail"), str) or not isinstance(row.get("title"), str)
                or row.get("group") != GROUPS[row["group_id"]] or row.get("status") != PROBE_LABELS[row["state"]]
                or not isinstance(row.get("value_unit"), str) or not number(row.get("max_age_seconds"))):
            raise ValueError("invalid public probe")
        probe_ids.add(row["id"])
        for field in ("value", "age_at_collection"):
            if row.get(field) is not None and not number(row[field]):
                raise ValueError("invalid public probe values")
    if (len(tables["sources"]) != 2 or {r.get("scope") for r in tables["sources"]} != {"user", "system"}
            or any(r.get("state") not in {"ok", "unknown"} or not isinstance(r.get("detail"), str) for r in tables["sources"])):
        raise ValueError("invalid service manager sources")


def materialize(document, now, fresh):
    elapsed = max(0, now - document["last_success_at"])
    units = [dict(row) for row in document["tables"]["units"]]
    probes = [dict(row) for row in document["tables"]["probes"]]
    for row in units:
        if not fresh:
            row.update(state="unknown", status=STATE_LABELS["unknown"], active_state="", sub_state="",
                       enabled="Não verificado", result="Não verificado", schedule="Não verificado",
                       restart_count=None, last_start_ms=None, last_exit_ms=None, duration_seconds=None,
                       last_run_success=None, next_run_ms=None)
    for row in probes:
        age = row.get("age_at_collection")
        row["age_seconds"] = (age or 0) + elapsed
        if not fresh or (age is not None and age + elapsed > row["max_age_seconds"]):
            row.update(state="unknown", status=PROBE_LABELS["unknown"], value=None,
                       detail="Dados indisponíveis ou desatualizados.")
    groups = []
    for key, title in GROUPS.items():
        members = [r for r in units if r["group_id"] == key]
        checks = [r for r in probes if r["group_id"] == key]
        groups.append({"group_id": key, "group": title, "units": len(members),
            "running": sum(r["state"] in {"running", "executing"} for r in members),
            "waiting": sum(r["state"] in {"waiting", "completed"} for r in members),
            "failed": sum(r["state"] == "failed" for r in members),
            "disabled": sum(r["state"] in {"disabled", "missing"} for r in members),
            "unknown": sum(r["state"] in {"unknown", "stopped"} for r in members),
            "probe_failures": sum(r["state"] == "failed" for r in checks),
            "warnings": sum(r["state"] == "warning" for r in checks),
            "unverified_probes": sum(r["state"] == "unknown" for r in checks)})
    totals = {key: sum(g[key] for g in groups) for key in
              ("units", "running", "waiting", "failed", "disabled", "unknown", "probe_failures", "warnings", "unverified_probes")}
    totals["data_fresh"] = int(fresh)
    sources = [dict(row) if fresh else {**row, "state": "unknown", "detail": "Dados indisponíveis ou desatualizados."}
               for row in document["tables"]["sources"]]
    return {"sources": sources, "units": units, "probes": probes, "groups": groups, "summary": [totals]}


def metric_values(document, now):
    tables = materialize(document, now, True)
    for row in tables["units"]:
        labels = {key: row[key] for key in ("scope", "unit", "group_id")}
        yield "local_custom_unit_observed", int(row["state"] != "unknown"), labels
        for state in sorted(UNIT_STATES):
            yield "local_custom_unit_state", int(row["state"] == state), {**labels, "state": state}
        for field in ("restart_count", "last_run_success"):
            if row[field] is not None:
                yield "local_custom_unit_" + field, row[field], labels
        for field in ("last_start_ms", "last_exit_ms", "next_run_ms"):
            if row[field] is not None:
                yield "local_custom_unit_" + field.removesuffix("_ms") + "_timestamp_seconds", row[field] / 1000, labels
    for row in tables["probes"]:
        labels = {"probe": row["id"], "group_id": row["group_id"]}
        yield "local_custom_probe_known", int(row["state"] != "unknown"), labels
        for state in sorted(PROBE_STATES):
            yield "local_custom_probe_state", int(row["state"] == state), {**labels, "state": state}
        if row["value"] is not None:
            yield "local_custom_probe_value", row["value"], {**labels, "unit": row["value_unit"]}
