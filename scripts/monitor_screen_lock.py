import logging
import os
import re
import subprocess
import time
from pathlib import Path
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, ConfigDict, Field
from starlette.middleware.trustedhost import TrustedHostMiddleware
from typing import Annotated, Literal

from mattermost_notifications import NotificationState

# python3 -m pip install -U fastapi==0.121.0 email-validator>2.0
app = FastAPI(title="Screen Lock Monitor", version="1.0.0")
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "[::1]"])
notifications = NotificationState()

"""
A FastAPI application to monitor the active Light Locker or XScreenSaver.

cp -rv ./install/* ~/.config/
systemctl --user daemon-reload

systemctl --user enable monitor_screen_locked.service

systemctl --user start monitor_screen_locked.service

journalctl --user -u monitor_screen_locked.service -f
"""


class ScreenStatus(BaseModel):
    status: Literal["locked", "blank", "unlocked"]
    raw_output: str


def screen_query(command, deadline):
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise TimeoutError("Screen query deadline exceeded")
    result = subprocess.run(command, capture_output=True, text=True, check=True,
                            timeout=remaining, env={**os.environ, "LC_ALL": "C"})
    return result.stdout.strip()


def find_light_locker(deadline):
    """Identify the running session-bus provider, rather than an installed executable."""
    bus = ["gdbus", "call", "--session", "--dest", "org.freedesktop.DBus",
           "--object-path", "/org/freedesktop/DBus", "--method"]
    try:
        value = screen_query([*bus, "org.freedesktop.DBus.GetNameOwner", "org.freedesktop.ScreenSaver"], deadline)
    except FileNotFoundError:
        return None  # XScreenSaver can run without the optional D-Bus client.
    except subprocess.CalledProcessError as error:
        if "org.freedesktop.DBus.Error.NameHasNoOwner" in (error.stderr or ""):
            return None
        raise
    match = re.fullmatch(r"\('(:[0-9]+\.[0-9]+)',\)", value)
    if not match:
        raise ValueError("Invalid screensaver bus owner")
    owner = match[1]
    value = screen_query([*bus, "org.freedesktop.DBus.GetConnectionUnixProcessID", owner], deadline)
    match = re.fullmatch(r"\(uint32 ([1-9][0-9]*),\)", value)
    if not match:
        raise ValueError("Invalid screensaver process identity")
    pid = match[1]
    process = Path("/proc") / pid
    if process.stat().st_uid != os.getuid():
        raise ValueError("Screensaver belongs to another user")
    if (process / "exe").resolve(strict=True).name == "light-locker":
        return owner, pid
    return None


def query_light_locker(owner, pid, deadline):
    # Pin the unique bus owner: a disappearing daemon must not activate a replacement.
    value = screen_query(["gdbus", "call", "--session", "--dest", owner,
        "--object-path", "/org/freedesktop/ScreenSaver", "--method",
        "org.freedesktop.ScreenSaver.GetActive"], deadline)
    if value not in {"(true,)", "(false,)"}:
        raise ValueError("Invalid Light Locker active state")
    active = value == "(true,)"
    session = screen_query(["loginctl", "show-user", str(os.getuid()), "--property=Display", "--value",
                            "--no-ask-password"], deadline)
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", session):
        raise ValueError("No graphical login session")

    # The monitor can start before the desktop exports DISPLAY to the user manager.
    logind = ["gdbus", "call", "--system", "--dest", "org.freedesktop.login1", "--object-path"]
    value = screen_query([*logind, "/org/freedesktop/login1", "--method",
                          "org.freedesktop.login1.Manager.GetSessionByPID", pid], deadline)
    match = re.fullmatch(r"\(objectpath '(/org/freedesktop/login1/session/[a-zA-Z0-9_]+)',\)", value)
    if not match:
        raise ValueError("Invalid Light Locker login session")
    value = screen_query([*logind, match[1], "--method", "org.freedesktop.DBus.Properties.Get",
                          "org.freedesktop.login1.Session", "Id"], deadline)
    if value != f"(<'{session}'>,)":
        raise ValueError("Light Locker does not belong to the graphical login session")

    fields = ("User", "Type", "Class", "Remote", "Display", "LockedHint")
    value = screen_query(["loginctl", "show-session", session, "--no-pager", "--no-ask-password",
                          *["--property=" + field for field in fields]], deadline)
    rows = [line.split("=", 1) for line in value.splitlines() if "=" in line]
    properties = dict(rows)
    if (len(rows) != len(fields) or set(properties) != set(fields)
            or properties["User"] != str(os.getuid()) or properties["Type"] != "x11"
            or properties["Class"] != "user" or properties["Remote"] != "no"
            or not properties["Display"]
            or properties["LockedHint"] not in {"yes", "no"}):
        raise ValueError("Graphical session lock state unavailable or mismatched")
    locked = properties["LockedHint"] == "yes"
    status = "locked" if locked else "blank" if active else "unlocked"
    return ScreenStatus(status=status,
                        raw_output=f"light-locker: active={str(active).lower()}, locked={str(locked).lower()}")


def query_xscreensaver(deadline):
    output = screen_query(["xscreensaver-command", "-time"], deadline).lower()
    states = re.findall(r"^(?:xscreensaver-command:\s*)?screen (non-blanked|blanked|locked) since [^\r\n]+$",
                        output, re.MULTILINE)
    if len(states) != 1:
        raise ValueError("Unrecognized XScreenSaver response")
    return ScreenStatus(status={"non-blanked": "unlocked", "blanked": "blank", "locked": "locked"}[states[0]],
                        raw_output=output)


class NotificationReport(BaseModel):
    model_config = ConfigDict(extra="forbid")
    source: str = Field(min_length=1, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$")
    sequence: int = Field(strict=True, ge=0, le=9007199254740991)
    state: Literal["idle", "unread", "mention", "unknown"]


@app.get("/mattermost-tray.user.js", include_in_schema=False)
async def userscript():
    path = Path(__file__).resolve().parent / "tampermonkey" / "mattermost-auto-status-based-on-screen-lock.user.js"
    return FileResponse(path, media_type="application/javascript", headers={"Cache-Control": "no-store"})


@app.post("/mattermost/notifications")
async def report_notifications(
    report: NotificationReport,
    x_mattermost_tray: Annotated[Literal["1"], Header()],
):
    # A custom header plus JSON prevents writes through ordinary cross-site forms.
    # No CORS permissions are granted; Tampermonkey uses GM_xmlhttpRequest.
    try:
        accepted = notifications.report(report.source, report.sequence, report.state)
    except ValueError as error:
        raise HTTPException(status_code=429, detail=str(error)) from error
    return {"accepted": accepted, **notifications.snapshot()}


@app.get("/mattermost/notifications")
async def get_notifications():
    return notifications.snapshot()


@app.get("/screen-status", response_model=ScreenStatus)
def get_screen_status():
    """Read the active supported locker; failed observations never imply an unlocked screen."""
    try:
        deadline = time.monotonic() + 1.5
        try:
            locker = find_light_locker(deadline)
        except (OSError, ValueError, subprocess.SubprocessError):
            # A positive native reply can establish XScreenSaver without a working session bus.
            # Keep both exceptions in the journal if neither provider can answer.
            return query_xscreensaver(deadline)
        if locker:
            owner, pid = locker
            return query_light_locker(owner, pid, deadline)
        return query_xscreensaver(deadline)
    except (OSError, ValueError, TimeoutError, subprocess.SubprocessError) as error:
        diagnostic = (getattr(error, "stderr", "") or "").strip()[:1000]
        logging.getLogger(__name__).warning("Screen query unavailable: %s; %s", error, diagnostic, exc_info=True)
        raise HTTPException(status_code=503, detail="Screen status unavailable; inspect the screen monitor journal.") from error


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Screen Lock Monitor API",
        "endpoints": {
            "/screen-status": "GET - Check current screen lock status",
            "/mattermost/notifications": "GET - Tray state; POST - Browser report",
            "/docs": "GET - Interactive API documentation"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app,
        # host="0.0.0.0",
        host="127.0.0.1",
        port=8000,
        log_level="warning",
        access_log=False,
        ws="none",
    )
