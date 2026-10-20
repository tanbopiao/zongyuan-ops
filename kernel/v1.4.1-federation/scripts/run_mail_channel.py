#!/usr/bin/env python3
"""邮件通道守护脚本 — 自检 / 心跳 / 监听远程指令 / 守护模式

用法:
    python3 scripts/run_mail_channel.py --selftest      # 仅自检
    python3 scripts/run_mail_channel.py --heartbeat     # 发送一次心跳
    python3 scripts/run_mail_channel.py --watch         # 监听远程指令
    python3 scripts/run_mail_channel.py --daemon        # 心跳 + 监听（前台）
"""
import argparse
import json
import os
import sys
import threading
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "operators"))
from mail_channel import (  # noqa: E402
    check_auth,
    run_selftest,
    send_alert,
    send_audit_log,
    send_heartbeat,
    watch_commands,
)


def heartbeat_once():
    status = {
        "kernel": "zongyuan-ops",
        "status": "alive",
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "pid": os.getpid(),
    }
    r = send_heartbeat(json.dumps(status, indent=2, ensure_ascii=False))
    ok = r.get("ok", False)
    print(f"[heartbeat] {'OK' if ok else 'FAIL: ' + str(r.get('error', ''))}")
    return ok


def heartbeat_loop(interval=21600):
    while True:
        heartbeat_once()
        time.sleep(interval)


def command_handler(command, args, msg):
    sender = msg.get("data", {}).get("from", "unknown")
    print(f"[cmd] {command} {args} from {sender}")
    send_audit_log(f"remote_cmd:{command}", f"args: {args}\nfrom: {sender}")

    if command == "selftest":
        results = run_selftest()
        all_ok = all(ok for _, ok, _ in results)
        body = "\n".join(f"[{'PASS' if ok else 'FAIL'}] {n}" for n, ok, _ in results)
        send_alert("INFO" if all_ok else "WARNING", f"remote selftest: {'PASS' if all_ok else 'FAIL'}", body)
        return {"ok": all_ok}

    elif command == "status":
        status = f"Kernel: zongyuan-ops\nPID: {os.getpid()}\nTime: {time.strftime('%Y-%m-%dT%H:%M:%S%z')}"
        send_alert("INFO", "status report", status)
        return {"ok": True}

    elif command == "heartbeat":
        heartbeat_once()
        return {"ok": True}

    elif command == "halt":
        send_alert("WARNING", "halt requested", "Remote halt command received")
        return {"ok": True, "halt": True}

    else:
        send_alert("WARNING", f"unknown command: {command}", f"args: {args}")
        return {"ok": False, "error": "unknown command"}


def main():
    parser = argparse.ArgumentParser(description="邮件通道守护脚本")
    parser.add_argument("--selftest", action="store_true", help="仅运行自检")
    parser.add_argument("--heartbeat", action="store_true", help="发送一次心跳")
    parser.add_argument("--watch", action="store_true", help="监听远程指令")
    parser.add_argument("--daemon", action="store_true", help="心跳 + 监听（前台）")
    parser.add_argument("--interval", type=int, default=21600, help="心跳间隔秒数（默认 21600=6h）")
    args = parser.parse_args()

    if args.heartbeat:
        sys.exit(0 if heartbeat_once() else 1)

    if args.selftest or not any([args.watch, args.daemon]):
        print("=== Mail Channel Self-Test ===")
        results = run_selftest()
        for name, ok, desc in results:
            print(f"  [{'PASS' if ok else 'FAIL'}] {name} — {desc}")
        all_ok = all(ok for _, ok, _ in results)
        print(f"\n  Result: {'PASS' if all_ok else 'FAIL'}")
        sys.exit(0 if all_ok else 1)

    if args.watch or args.daemon:
        print("=== Mail Channel ===")
        results = run_selftest()
        if not all(ok for _, ok, _ in results):
            print("  Self-test FAILED, exiting.")
            sys.exit(1)
        print("  Self-test PASS")

        if args.daemon:
            hb = threading.Thread(target=heartbeat_loop, args=(args.interval,), daemon=True)
            hb.start()
            print(f"  Heartbeat started (interval={args.interval}s)")
            heartbeat_once()

        print("  Watching for CMD: directives...")
        print("  Supported: selftest, status, heartbeat, halt")
        print("  Press Ctrl+C to stop.\n")
        r = watch_commands(command_handler)
        print(f"\n[watch] ended: {r}")
        sys.exit(0 if r.get("ok") else 1)


if __name__ == "__main__":
    main()
