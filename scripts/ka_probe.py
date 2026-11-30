#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ka_probe.py -- keepalive control-socket prober (sandbox-keepalive skill).

WHAT IT DOES
  1. Prints environment diagnosis as JSON INFO lines (root? cgroup v2? freeze
     state? candidate desktop cgroups? systemd/journalctl present?).
  2. Discovers candidate Unix control sockets under /run (and /var/run).
  3. Sends ONE probe request per socket (default: keep_awake, ttl_s=900).
  4. Classifies each response into PASS / FAIL / UNKNOWN with a deterministic
     "next" action. Emits a final "summary" JSON object.

SAFETY
  Read-only, except one probe line per socket. The probe payload is a valid
  keep_awake/presence request (harmless). Use --discover-only to touch nothing.

USAGE
  python3 ka_probe.py                                  # auto-discover + diagnose
  python3 ka_probe.py --socket /run/x/keep-awake.sock  # probe one socket
  python3 ka_probe.py --all                            # probe EVERY socket in /run
  python3 ka_probe.py --op presence --ttl 60           # probe the presence op
  python3 ka_probe.py --discover-only                  # list candidates only

OUTPUT CONTRACT (one JSON object per line, UTF-8)
  {"type":"env",    ...}                      environment facts
  {"type":"probe",  "socket":..., "verdict":"PASS|FAIL|UNKNOWN", "next":"..."}
  {"type":"summary","verdict_overall":"...", "next":"..."}

EXIT CODES
  0 = at least one socket PASS
  1 = no PASS (see summary.next for the deterministic next step)
  2 = usage / environment error
"""

import argparse
import glob
import json
import os
import re
import shutil
import socket
import sys

# ---------------------------------------------------------------- rules ----
# Deterministic mapping: response pattern -> verdict + next action.
# Order matters: first match wins. Keep in sync with SKILL.md section 4.3.
RESPONSE_RULES = [
    (r'"ok"\s*:\s*true', "PASS", "protocol accepted",
     "socket reachable AND identity OK -> deploy the daemon (SKILL.md 4.5)"),
    (r'not_a_desktop', "FAIL", "peer identity rejected by the operator",
     "process is NOT in the desktop cgroup -> join it first (SKILL.md 4.4)"),
    (r'bad_request', "FAIL", "unknown field / wrong op name / wrong JSON type",
     "fix request shape: op + ttl_s as JSON NUMBER (SKILL.md 5.1); "
     "if you guessed the field names, re-extract them with strings (SKILL.md 4.1)"),
    (r'ttl_out_of_range', "FAIL", "ttl_s outside the accepted range",
     "set ttl_s to an integer inside 1..900 (SKILL.md 5.1)"),
    (r'line too long', "FAIL", "request line exceeded the byte limit (1024)",
     "drop junk fields; keep the request minimal (SKILL.md 5.1)"),
    (r'"ok"\s*:\s*false', "FAIL", "rejected with an unclassified error",
     "read the error string, then grep it in the operator binary "
     "(SKILL.md 4.1) -- the error string names the failing check"),
    (r'<html|404 page not found', "UNKNOWN", "looks like an HTTP server, not the control socket",
     "wrong socket; keep discovering (SKILL.md 4.2)"),
]

NAME_HINTS = re.compile(r'sock|idle|awake|keep|control|presence|desktop|coordinator',
                        re.IGNORECASE)


def emit(obj):
    """Print one JSON object per line (machine-readable contract)."""
    sys.stdout.write(json.dumps(obj, ensure_ascii=False) + "\n")
    sys.stdout.flush()


# ------------------------------------------------------------ diagnosis ----
def read_file(path):
    try:
        with open(path, "r") as fh:
            return fh.read().strip()
    except OSError:
        return None


def env_diagnosis():
    is_root = (os.geteuid() == 0)
    cg_v2 = os.path.exists("/sys/fs/cgroup/cgroup.controllers")
    self_cg = ""
    for line in read_file("/proc/self/cgroup", ).splitlines() if read_file("/proc/self/cgroup") else []:
        if line.startswith("0::"):
            self_cg = line[3:]
    freeze = None
    events = None
    if cg_v2 and self_cg:
        base = "/sys/fs/cgroup" + self_cg
        freeze = read_file(os.path.join(base, "cgroup.freeze"))
        ev = read_file(os.path.join(base, "cgroup.events")) or ""
        for ln in ev.splitlines():
            if ln.startswith("frozen"):
                events = ln.split()[-1]
    # candidate "desktop" cgroups: *.service under slices, or top-level services
    candidates = []
    for pat in ("/sys/fs/cgroup/*.slice/*.service",
                "/sys/fs/cgroup/*/*.service",
                "/sys/fs/cgroup/*.service"):
        for d in sorted(glob.glob(pat))[:40]:
            f = read_file(os.path.join(d, "cgroup.freeze"))
            if f is not None:
                candidates.append({"cgroup": d, "cgroup.freeze": f})
        if candidates:
            break
    emit({
        "type": "env",
        "euid": os.geteuid(),
        "is_root": is_root,
        "cgroup_v2": cg_v2,
        "self_cgroup": self_cg or None,
        "self_cgroup_freeze": freeze,
        "self_cgroup_frozen_event": events,
        "systemd_pid1": os.path.exists("/run/systemd/system"),
        "journalctl": shutil.which("journalctl") is not None,
        "strings": shutil.which("strings") is not None,
        "candidate_cgroups": candidates[:20],
        "note": "candidate_cgroups lists cgroups with a writable cgroup.freeze file; "
                "the keepalive peer cgroup is usually one of these",
    })
    if not is_root:
        emit({"type": "env", "warning":
              "not root: writing cgroup.procs / cgroup.freeze will fail; "
              "re-run with sudo before SKILL.md 4.4"})


# ------------------------------------------------------------ discovery ----
def discover_sockets(include_all):
    found = []
    pats = ["/run/*.sock", "/run/*/*.sock", "/run/*/*/*.sock",
            "/var/run/*.sock", "/var/run/*/*.sock"]
    seen_real = set()
    for pat in pats:
        for p in sorted(glob.glob(pat)):
            if not os.path.exists(p):
                continue
            rp = os.path.realpath(p)
            if rp in seen_real:
                continue
            seen_real.add(rp)
            if include_all or NAME_HINTS.search(p):
                found.append(p)
    return found


# --------------------------------------------------------------- probe -----
def probe_socket(sock_path, op, ttl, timeout):
    request = json.dumps({"op": op, "ttl_s": ttl}) + "\n"
    result = {"type": "probe", "socket": sock_path, "op": op, "ttl_s": ttl,
              "request": request.strip()}
    try:
        s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        s.settimeout(timeout)
        s.connect(sock_path)
        s.sendall(request.encode("utf-8"))
        chunks = []
        while True:
            try:
                b = s.recv(4096)
            except socket.timeout:
                break
            if not b:
                break
            chunks.append(b)
            if b"\n" in b:
                break
        s.close()
        raw = b"".join(chunks).decode("utf-8", "replace").strip()
        if not raw:
            result.update(verdict="UNKNOWN",
                          meaning="connected but no response (silent socket)",
                          next="socket speaks a different protocol or needs a "
                               "different framing; try other op names via "
                               "--op, or strings the server binary (SKILL.md 4.1)")
            return result
        result["response"] = raw
        for pattern, verdict, meaning, nxt in RESPONSE_RULES:
            if re.search(pattern, raw):
                result.update(verdict=verdict, meaning=meaning, next=nxt)
                return result
        result.update(verdict="UNKNOWN", meaning="unrecognized response",
                      next="grep the response text in the operator binary with "
                           "strings (SKILL.md 4.1) to find the check that produced it")
        return result
    except (ConnectionRefusedError, FileNotFoundError) as exc:
        result.update(verdict="UNKNOWN", meaning="cannot connect: %s" % exc,
                      next="socket path stale or permission denied; keep discovering "
                           "(SKILL.md 4.2)")
        return result
    except Exception as exc:  # noqa: BLE001 - prober must never crash the loop
        result.update(verdict="UNKNOWN",
                      meaning="%s: %s" % (type(exc).__name__, exc),
                      next="timeout or protocol error; retry with --timeout 5, "
                           "then strings the server binary (SKILL.md 4.1)")
        return result


# ---------------------------------------------------------------- main -----
def main():
    ap = argparse.ArgumentParser(description="keepalive control-socket prober")
    ap.add_argument("--socket", action="append", default=[],
                    help="explicit socket path (repeatable)")
    ap.add_argument("--op", default="keep_awake",
                    help="op to probe (default: keep_awake)")
    ap.add_argument("--ttl", type=int, default=900,
                    help="ttl_s to probe (default: 900)")
    ap.add_argument("--timeout", type=float, default=3.0,
                    help="per-socket timeout seconds (default: 3)")
    ap.add_argument("--all", action="store_true",
                    help="probe every socket found under /run, not just "
                         "name-matching ones")
    ap.add_argument("--discover-only", action="store_true",
                    help="list candidate sockets and exit (sends nothing)")
    args = ap.parse_args()

    # NOTE: deliberately NOT a hard error. Sending an out-of-range ttl on
    # purpose is part of the convergence strategy (watch the error code
    # change); the server's own validation is what we are probing.
    if args.ttl < 1 or args.ttl > 900:
        emit({"type": "env", "warning":
              "ttl=%d is outside the case-study range 1..900; the platform "
              "will most likely answer ttl_out_of_range -- that is expected "
              "and is itself a useful convergence signal" % args.ttl})

    env_diagnosis()

    sockets = list(args.socket)
    if not sockets:
        sockets = discover_sockets(include_all=args.all)
        emit({"type": "env", "discovered_sockets": sockets,
              "hint": "no explicit --socket given; probed name-matching sockets "
                      "(use --all for every socket under /run)"})

    if args.discover_only:
        emit({"type": "summary", "verdict_overall": "DISCOVER_ONLY",
              "next": "pick a socket from discovered_sockets and re-run with "
                      "--socket <path>"})
        return 0

    if not sockets:
        emit({"type": "summary", "verdict_overall": "NO_SOCKET",
              "next": "no candidate control socket found. Run the binary recon "
                      "(SKILL.md 4.1: strings on the operator) to find the "
                      "socket path, then re-run with --socket"})
        return 1

    verdicts = []
    for sp in sockets:
        r = probe_socket(sp, args.op, args.ttl, args.timeout)
        emit(r)
        verdicts.append(r)

    n_pass = sum(1 for r in verdicts if r.get("verdict") == "PASS")
    n_fail = sum(1 for r in verdicts if r.get("verdict") == "FAIL")
    if n_pass:
        emit({"type": "summary", "verdict_overall": "PASS",
              "passing_sockets": [r["socket"] for r in verdicts
                                  if r.get("verdict") == "PASS"],
              "next": "protocol confirmed -> deploy the self-healing daemon "
                      "(SKILL.md 4.5) and verify (SKILL.md 4.6)"})
        return 0
    # no PASS: the single most useful deterministic next step
    identity_fails = [r for r in verdicts
                      if r.get("verdict") == "FAIL"
                      and "not_a_desktop" in (r.get("response") or "")]
    if identity_fails:
        nxt = ("socket IS reachable but rejects peer identity -> the ONLY "
               "remaining blocker is the cgroup join. Do SKILL.md 4.4 "
               "(thaw first!), then re-run this prober as root from inside "
               "the desktop cgroup")
        overall = "IDENTITY_BLOCKED"
    elif n_fail:
        nxt = ("socket reachable, request rejected -> converge on the request "
               "shape using the per-probe 'next' fields (SKILL.md 4.3 / 5.1)")
        overall = "REQUEST_REJECTED"
    else:
        nxt = ("no socket answered recognizably -> binary recon first "
               "(SKILL.md 4.1), then re-discover (SKILL.md 4.2)")
        overall = "NO_SIGNAL"
    emit({"type": "summary", "verdict_overall": overall,
          "sockets_probed": len(verdicts), "next": nxt})
    return 1


if __name__ == "__main__":
    sys.exit(main())
