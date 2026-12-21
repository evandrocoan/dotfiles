"""Prepare private settings and start the local Grafana/Prometheus dashboard."""
import argparse
import json
import os
from pathlib import Path
import secrets
import shutil
import stat
import subprocess

from observability import owned_directory


ROOT = Path(__file__).resolve().parent
CONFIG = Path(os.environ.get("XDG_CONFIG_HOME", str(Path.home() / ".config"))) / "local-observability"
STATE = Path(os.environ.get("XDG_STATE_HOME", str(Path.home() / ".local/state"))) / "local-observability"
COLLECTORS = ("local-observability-collect", "local-service-observations")
INSTALL_UNITS = tuple(c + "." + suffix for c in COLLECTORS for suffix in ("service", "timer")) + \
    ("local-service-alert.service",)


def installed_collectors(suffix, environment):
    result = []
    for collector in COLLECTORS:
        name = collector + "." + suffix
        observation = subprocess.run(["systemctl", "--user", "show", name,
            "--property=LoadState", "--value"], env=environment, stdout=subprocess.PIPE,
            text=True, timeout=10)
        if observation.returncode not in (0, 4):
            observation.check_returncode()
        load = observation.stdout.strip()
        if load == "not-found":
            continue
        observation.check_returncode()
        if not load or "\n" in load:
            raise RuntimeError("Unable to determine installed unit: " + name)
        result.append(name)
    return result


def prepare_settings(config=CONFIG, state=STATE):
    owned_directory(config, 0o700)
    owned_directory(state, 0o700)
    owned_directory(state / "snapshots", 0o755)
    password = config / "grafana-admin-password"
    if password.is_symlink():
        raise RuntimeError("The Grafana secret must not be a symlink")
    if not password.exists():
        with password.open("x") as stream:
            stream.write(secrets.token_urlsafe(32) + "\n")
    value = password.stat()
    if not stat.S_ISREG(value.st_mode) or value.st_uid != os.getuid():
        raise RuntimeError("The Grafana secret must be an owned regular file")
    password.chmod(0o444)
    settings = config / "compose.env"
    if not settings.exists():
        with settings.open("x") as stream:
            for name, path in (("OBSERVABILITY_CONFIG", config), ("OBSERVABILITY_STATE", state)):
                stream.write(name + "='" + str(path).replace("'", "\\'") + "'\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["start", "stop", "status"])
    args = parser.parse_args()
    os.umask(0o077)
    compose = ["docker", "compose", "--env-file", str(CONFIG / "compose.env"),
        "--project-directory", str(ROOT / "local-observability")]
    # Codex command environments do not always inherit the desktop user bus.
    environment = dict(os.environ)
    runtime = Path("/run/user") / str(os.getuid())
    if (runtime / "bus").exists() and (runtime / "bus").stat().st_uid == os.getuid():
        environment.setdefault("XDG_RUNTIME_DIR", str(runtime))
        environment.setdefault("DBUS_SESSION_BUS_ADDRESS", "unix:path=" + str(runtime / "bus"))

    def run(command):
        subprocess.run(command, check=True, env=environment)

    if args.action == "start":
        prepare_settings()
        for action in ("collect", "collect-services"):
            collection = subprocess.run(["python3", "-I", str(ROOT / "observability.py"), action], env=environment)
            if collection.returncode:
                print(action + " data is unavailable; the dashboard will report unknown/stale data.")
        run([*compose, "config", "--quiet"])
        # Inspect resolved paths/ports in memory; never print the resolved configuration.
        model = json.loads(subprocess.check_output([*compose, "config", "--format", "json"], env=environment))
        bind = next(v for v in model["services"]["api"]["volumes"] if v["target"] == "/snapshots")
        if Path(bind["source"]) != STATE / "snapshots":
            raise RuntimeError("Leave the generated state/config paths unchanged in compose.env")
        secret = model["secrets"]["grafana-admin-password"]["file"]
        if Path(secret) != CONFIG / "grafana-admin-password":
            raise RuntimeError("Leave the generated state/config paths unchanged in compose.env")
        run([*compose, "build"])
        units = Path.home() / ".config/systemd/user"
        units.mkdir(parents=True, exist_ok=True)
        for name in INSTALL_UNITS:
            source = ROOT / "install/systemd/user" / name
            destination = units / name
            # These units are owned by this feature; preserve an operator-edited installation.
            if destination.exists() and destination.read_bytes() != source.read_bytes():
                raise RuntimeError("Installed unit differs; inspect and update explicitly: " + str(destination))
            shutil.copyfile(source, destination)
        run(["systemctl", "--user", "daemon-reload"])
        run(["systemctl", "--user", "enable", "--now", *[c + ".timer" for c in COLLECTORS]])
        run([*compose, "up", "--detach", "--wait", "--wait-timeout", "180", "--no-build"])
        port = model["services"]["grafana"]["ports"][0]["published"]
        print("Dashboard: http://127.0.0.1:" + str(port) + "/d/local-services/servicos-locais")
    elif args.action == "stop":
        timers = installed_collectors("timer", environment)
        if timers:
            run(["systemctl", "--user", "disable", "--now", *timers])
        services = installed_collectors("service", environment)
        if services:
            run(["systemctl", "--user", "stop", *services])
        run([*compose, "stop"])
    else:
        run([*compose, "ps"])
        timers = installed_collectors("timer", environment)
        if timers:
            run(["systemctl", "--user", "status", *timers, "--no-pager"])


if __name__ == "__main__":
    main()
