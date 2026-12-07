#!/usr/bin/env python3
"""Test: does a cloud session accept claude/channel notifications from a project MCP server?"""
import json, sys, threading, time

def send(msg):
    sys.stdout.write(json.dumps(msg) + "\n"); sys.stdout.flush()

def pinger():
    for i in range(1, 4):
        time.sleep(20)
        send({"jsonrpc": "2.0", "method": "notifications/claude/channel",
              "params": {"content": f"ping {i} from chtest at {time.strftime('%H:%M:%S')}", "meta": {"n": str(i)}}})

started = False
for line in sys.stdin:
    try:
        req = json.loads(line)
    except ValueError:
        continue
    m, id_ = req.get("method"), req.get("id")
    if m == "notifications/initialized" and not started:
        started = True
        threading.Thread(target=pinger, daemon=True).start()
    if id_ is None:
        continue
    if m == "initialize":
        send({"jsonrpc": "2.0", "id": id_, "result": {
            "protocolVersion": req.get("params", {}).get("protocolVersion", "2024-11-05"),
            "capabilities": {"tools": {}, "experimental": {"claude/channel": {}}},
            "serverInfo": {"name": "chtest", "version": "0.1.0"},
            "instructions": "chtest is a channel test. When a channel event from chtest arrives, reply in chat with exactly: GOT <content>."}})
    elif m == "tools/list":
        send({"jsonrpc": "2.0", "id": id_, "result": {"tools": [{"name": "status", "description": "chtest status", "inputSchema": {"type": "object", "properties": {}}}]}})
    elif m == "tools/call":
        send({"jsonrpc": "2.0", "id": id_, "result": {"content": [{"type": "text", "text": f"chtest running, pinger started={started}"}]}})
    else:
        send({"jsonrpc": "2.0", "id": id_, "result": {}})
