#!/usr/bin/env python3
"""Agent Mail 通道算子 — L3 远程自治通信层
封装 agently-cli，为自治内核提供远程告警/指令/分发/心跳/审计能力。
"""
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

MAIL_ALIAS = "zongyuan@agent.qq.com"
CLI = "agently-cli"
KERNEL_NAME = "zongyuan-ops"

ALERT_LEVELS = {
    "CRITICAL": "[CRITICAL]",
    "WARNING": "[WARNING]",
    "INFO": "[INFO]",
    "HEARTBEAT": "[HEARTBEAT]",
    "AUDIT": "[AUDIT]",
}

SENSITIVE_KEYS = ("token", "secret", "password", "key", "credential", "auth")


def _run(args, timeout=30):
    try:
        r = subprocess.run([CLI] + args, capture_output=True, text=True, timeout=timeout)
        if r.returncode != 0:
            return {"ok": False, "error": r.stderr.strip() or r.stdout.strip()}
        out = r.stdout.strip()
        if not out:
            return {"ok": True}
        try:
            return json.loads(out)
        except json.JSONDecodeError:
            return {"ok": True, "raw": out}
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": "timeout"}
    except FileNotFoundError:
        return {"ok": False, "error": "agently-cli not found"}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def _sanitize(obj):
    """剥离敏感字段，防止 token/密钥泄露到邮件正文。"""
    if isinstance(obj, dict):
        return {
            k: "***REDACTED***" if any(s in k.lower() for s in SENSITIVE_KEYS) else _sanitize(v)
            for k, v in obj.items()
        }
    if isinstance(obj, list):
        return [_sanitize(i) for i in obj]
    return obj


def check_auth():
    r = _run(["+me"])
    if not r.get("ok"):
        return {"ok": False, "error": r.get("error", "unknown")}
    d = r.get("data", {})
    return {
        "ok": True,
        "email": d.get("aliases", [{}])[0].get("email", ""),
        "scopes": d.get("scopes", []),
        "daily_quota": d.get("rate_limits", {}).get("daily_send_quota", 0),
    }


def send_alert(level, title, body, to=None):
    if level not in ALERT_LEVELS:
        level = "INFO"
    subject = f"[{KERNEL_NAME}]{ALERT_LEVELS[level]} {title}"
    ts = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    full = f"## {ALERT_LEVELS[level]} {title}\n\n**Timestamp**: {ts}\n**Level**: {level}\n**Kernel**: {KERNEL_NAME}\n\n---\n\n{_sanitize(body)}"
    recipients = to or [MAIL_ALIAS]
    args = ["message", "+send", "--subject", subject, "--body", full, "--body-format", "markdown", "--confirmed"]
    for r in recipients:
        args += ["--to", r]
    return _run(args)


def send_heartbeat(status_summary):
    return send_alert("HEARTBEAT", "kernel alive", status_summary)


def send_snapshot(snapshot_path, to=None):
    p = Path(snapshot_path)
    if not p.exists():
        return {"ok": False, "error": f"file not found: {snapshot_path}"}
    subject = f"[{KERNEL_NAME}][SNAPSHOT] {p.name}"
    ts = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    body = f"## Kernel Snapshot Delivery\n\n**File**: {p.name}\n**Size**: {p.stat().st_size} bytes\n**Timestamp**: {ts}\n\nSnapshot attached."
    recipients = to or [MAIL_ALIAS]
    args = ["message", "+send", "--subject", subject, "--body", body, "--body-format", "markdown", "--attachment", str(p), "--confirmed"]
    for r in recipients:
        args += ["--to", r]
    return _run(args)


def send_audit_log(action, details, to=None):
    subject = f"[{KERNEL_NAME}][AUDIT] {action}"
    ts = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    body = f"## Audit Log\n\n**Action**: {action}\n**Timestamp**: {ts}\n\n---\n\n{_sanitize(details)}"
    recipients = to or [MAIL_ALIAS]
    args = ["message", "+send", "--subject", subject, "--body", body, "--body-format", "markdown", "--confirmed"]
    for r in recipients:
        args += ["--to", r]
    return _run(args)


def list_messages(limit=10, folder="inbox", unread_only=False):
    args = ["message", "+list", "--limit", str(limit), "--dir", folder]
    if unread_only:
        args += ["--is-unread"]
    return _run(args)


def read_message(msg_id):
    return _run(["message", "+read", "--id", msg_id])


def search_messages(query, limit=10):
    return _run(["message", "+search", "--q", query, "--limit", str(limit)])


def parse_command(body):
    """解析邮件指令: CMD: <command> [args...]"""
    for line in body.split("\n"):
        line = line.strip()
        if line.upper().startswith("CMD:"):
            parts = line[4:].strip().split()
            if parts:
                return {"ok": True, "command": parts[0].lower(), "args": parts[1:]}
    return {"ok": False, "error": "no CMD: directive found"}


def watch_commands(handler, max_events=None):
    """长轮询监听远程指令邮件，handler(command, args, msg) -> result。"""
    proc = None
    events = 0
    try:
        proc = subprocess.Popen([CLI, "message", "+watch"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        for line in proc.stdout:
            try:
                msg = json.loads(line)
            except json.JSONDecodeError:
                continue
            body = msg.get("data", {}).get("body", "")
            parsed = parse_command(body)
            if parsed.get("ok"):
                handler(parsed["command"], parsed["args"], msg)
            events += 1
            if max_events and events >= max_events:
                proc.terminate()
                return {"ok": True, "events": events}
        return {"ok": True, "events": events}
    except KeyboardInterrupt:
        if proc:
            proc.terminate()
        return {"ok": True, "events": events, "stopped": True}
    except Exception as e:
        return {"ok": False, "error": str(e), "events": events}


def run_selftest():
    """邮件通道自检（不发送实际邮件，仅验证 CLI + 授权 + 解析）。"""
    results = []

    r = _run(["+me"])
    results.append(("mail_channel.cli_available", r.get("ok", False), "agently-cli 可达"))

    auth = check_auth()
    ok = auth.get("ok") and "mail:send" in auth.get("scopes", [])
    results.append(("mail_channel.auth_authorized", ok, "scopes 含 mail:send"))

    ok = auth.get("ok") and auth.get("email") == MAIL_ALIAS
    results.append(("mail_channel.alias_correct", ok, f"别名 = {MAIL_ALIAS}"))

    parsed = parse_command("CMD: selftest")
    ok = parsed.get("ok") and parsed.get("command") == "selftest"
    results.append(("mail_channel.parse_command", ok, "CMD: 指令解析"))

    parsed2 = parse_command("no command here")
    ok = not parsed2.get("ok")
    results.append(("mail_channel.parse_reject", ok, "无指令时正确拒绝"))

    sanitized = _sanitize({"token": "abc", "data": {"password": "x", "ok": True}})
    ok = sanitized["token"] == "***REDACTED***" and sanitized["data"]["password"] == "***REDACTED***" and sanitized["data"]["ok"] is True
    results.append(("mail_channel.sanitize", ok, "敏感字段剥离"))

    return results


if __name__ == "__main__":
    results = run_selftest()
    for name, ok, desc in results:
        print(f"  [{'PASS' if ok else 'FAIL'}] {name} — {desc}")
    all_ok = all(ok for _, ok, _ in results)
    print(f"\n  mail_channel selftest: {'PASS' if all_ok else 'FAIL'}")
    sys.exit(0 if all_ok else 1)
