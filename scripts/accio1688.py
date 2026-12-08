#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
accio1688.py — 免手填登录态的 Accio 1688 商家数据命令行封装

原理：Accio Desktop 启动后会在本机起一个本地网关 (localhost:4097)，并把本机进程令牌写进
     ~/.accio/accounts/<账号>/.accio/runtime/gateway-cli.json 的 password 字段。
     本脚本自动读取本机已授权账号的本地运行时配置，设置环境变量后调用官方 accio-mcp-cli。

用法：
    python accio1688.py search 流量
    python accio1688.py call get_traffic_trend '{"query_date":"2026-12-07","days":7}'
    python accio1688.py traffic-trend 7
    python accio1688.py traffic-overview
    python accio1688.py top-offer uv
    python accio1688.py inquiry 20261207
    python accio1688.py inquiry-range 7 --out inquiries.json
    python accio1688.py raw <tool> '<json>'

前提：Accio Desktop 必须在运行，且 1688 店铺已在本机授权连接。
"""
import argparse
import ast
import base64
import datetime
import glob
import json
import os
import re
import subprocess
import sys

ACCIO_ROOT = os.path.expanduser(r"~\.accio\accounts")


def find_cli():
    """自动定位本机最新版本的 accio-mcp.mjs。"""
    env_cli = os.environ.get("ACCIO_MCP_CLI")
    if env_cli and os.path.exists(env_cli):
        return env_cli

    patterns = [
        r"C:\Program Files\Accio\versions\*\resources\accio-mcp-cli\accio-mcp.mjs",
        os.path.expandvars(r"%LOCALAPPDATA%\Programs\Accio\versions\*\resources\accio-mcp-cli\accio-mcp.mjs"),
        os.path.expandvars(r"%APPDATA%\Accio\pre-install\*\accio-mcp-cli\accio-mcp.mjs"),
    ]
    candidates = []
    for pat in patterns:
        candidates.extend(glob.glob(pat))
    if not candidates:
        sys.exit("未找到 accio-mcp.mjs，请确认已安装 Accio Desktop 或设置 ACCIO_MCP_CLI 环境变量。")
    candidates.sort(key=os.path.getmtime, reverse=True)
    return candidates[0]


def find_gateway():
    """返回 (token, store_ref)。自动取本机已授权账号。"""
    cfg_paths = glob.glob(os.path.join(ACCIO_ROOT, "*", ".accio", "runtime", "gateway-cli.json"))
    if not cfg_paths:
        sys.exit("找不到 gateway-cli.json：Accio Desktop 未启动，或从未登录过。")
    cfg_paths.sort(key=os.path.getmtime, reverse=True)

    for cfg_path in cfg_paths:
        try:
            with open(cfg_path, encoding="utf-8") as f:
                cfg = json.load(f)
        except Exception:
            continue
        token = cfg.get("password")
        if not token:
            continue

        account_root = os.path.dirname(os.path.dirname(os.path.dirname(cfg_path)))
        store_ref = os.environ.get("ACCIO_MCP_STORE_REF")
        if not store_ref:
            state = os.path.join(account_root, "connectors", "data", "ali1688", "state.json")
            if os.path.exists(state):
                try:
                    with open(state, encoding="utf-8") as f:
                        d = json.load(f)
                    for acc in d.get("accounts") or []:
                        if acc.get("status") == "connected" and acc.get("accountId"):
                            store_ref = "ali1688:" + acc["accountId"]
                            break
                except Exception:
                    pass
        return token, store_ref
    sys.exit("gateway-cli.json 中缺少 password 字段，请确认 Accio Desktop 处于运行状态。")


def run(argv):
    cli = find_cli()
    token, store_ref = find_gateway()
    env = dict(os.environ)
    env["ACCIO_GATEWAY_TOKEN"] = token
    if store_ref:
        env["ACCIO_MCP_STORE_REF"] = store_ref
    env["PYTHONIOENCODING"] = "utf-8"

    cmd = ["node", cli] + argv
    p = subprocess.run(cmd, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = (p.stdout or "").strip()
    err = (p.stderr or "").strip()
    if err:
        print(err, file=sys.stderr)
    return out


def yesterday_iso():
    return (datetime.date.today() - datetime.timedelta(days=1)).isoformat()


def yesterday_compact():
    return (datetime.date.today() - datetime.timedelta(days=1)).strftime("%Y%m%d")


def decode_buyer(raw_name):
    if not raw_name:
        return ""
    m = re.match(r"^LOGINID_(.+)_LOGINID$", raw_name)
    if not m:
        return raw_name
    try:
        return base64.b64decode(m.group(1)).decode("utf-8", errors="replace")
    except Exception:
        return raw_name


def fetch_inquiry_day(ds):
    cursor = None
    items = []
    while True:
        payload = {"ds": ds, "pageSize": "50"}
        if cursor:
            payload["cursor"] = cursor
        out = run(["call", "inquiry_data_batch_query", "--json", json.dumps(payload), "--raw"])
        lines = [ln for ln in out.splitlines() if ln.strip().startswith("{")]
        if not lines:
            break
        j = json.loads(lines[-1])
        inner = json.loads(j["content"][0]["text"])
        data_wrap = inner.get("response", {}).get("data", {})
        if not data_wrap.get("success"):
            break
        d = data_wrap.get("data", {})
        items.extend(d.get("inquiries") or [])
        if not d.get("hasMore"):
            break
        nxt = d.get("nextCursor")
        if not nxt or nxt == cursor:
            break
        cursor = nxt

    by_idx = {}
    for it in items:
        idx = str(it.get("idx", ""))
        offset = int(it.get("dialogueOffset", 0) or 0)
        try:
            parsed = ast.literal_eval(it.get("inquiry_data", ""))
        except Exception:
            parsed = {}
        if idx not in by_idx:
            by_idx[idx] = {
                "ds": ds,
                "idx": idx,
                "buyer_raw": parsed.get("买家名", ""),
                "buyer_name": decode_buyer(parsed.get("买家名", "")),
                "cs_last": parsed.get("当前对话最后接待的客服名"),
                "parts": [(offset, parsed.get("对话", ""))],
            }
        else:
            by_idx[idx]["parts"].append((offset, parsed.get("对话", "")))

    records = []
    for idx, rec in sorted(by_idx.items(), key=lambda x: int(x[0]) if x[0].isdigit() else 0):
        rec["parts"].sort(key=lambda t: t[0])
        records.append({
            "ds": rec["ds"],
            "idx": rec["idx"],
            "buyer_raw": rec["buyer_raw"],
            "buyer_name": rec["buyer_name"],
            "cs_last": rec["cs_last"],
            "dialogue": "\n".join(p[1] for p in rec["parts"] if p[1]),
        })
    return records


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return

    cmd, rest = args[0], args[1:]

    if cmd == "raw":
        print(run(rest))
        return

    if cmd == "search":
        print(run(["search", " ".join(rest)]))
        return

    if cmd == "call":
        tool, payload = rest[0], (rest[1] if len(rest) > 1 else "{}")
        print(run(["call", tool, "--json", payload, "--raw"]))
        return

    if cmd == "traffic-trend":
        days = int(rest[0]) if rest else 7
        print(run(["call", "get_traffic_trend", "--json",
                   json.dumps({"query_date": yesterday_iso(), "days": days}), "--raw"]))
        return

    if cmd == "traffic-overview":
        day = rest[0] if rest else yesterday_iso()
        print(run(["call", "get_traffic_overview", "--json",
                   json.dumps({"query_date": day}), "--raw"]))
        return

    if cmd == "top-offer":
        by = rest[0] if rest else "uv"
        print(run(["call", "seller_top_offer", "--json", json.dumps({
            "rangeType": "RECENT_7", "orderBy": by, "pageSize": "20",
            "page": "1", "device": "ALL", "order": "desc"}), "--raw"]))
        return

    if cmd == "inquiry":
        ds = rest[0] if rest else yesterday_compact()
        print(run(["call", "inquiry_data_batch_query", "--json",
                   json.dumps({"ds": ds, "pageSize": "50"}), "--raw"]))
        return

    if cmd == "inquiry-range":
        parser = argparse.ArgumentParser(prog="accio1688.py inquiry-range")
        parser.add_argument("days", type=int, nargs="?", default=7)
        parser.add_argument("--out", default="inquiries.json")
        ns = parser.parse_args(rest)
        all_recs = []
        today_dt = datetime.date.today()
        for i in range(ns.days):
            ds = (today_dt - datetime.timedelta(days=i)).strftime("%Y%m%d")
            recs = fetch_inquiry_day(ds)
            all_recs.extend(recs)
            print(f"{ds}: {len(recs)} inquiries", file=sys.stderr)
        with open(ns.out, "w", encoding="utf-8") as f:
            json.dump(all_recs, f, ensure_ascii=False, indent=2)
        print(f"Saved {len(all_recs)} inquiries to {ns.out}")
        return

    print(f"未知子命令：{cmd}\n")
    print(__doc__)


if __name__ == "__main__":
    main()
