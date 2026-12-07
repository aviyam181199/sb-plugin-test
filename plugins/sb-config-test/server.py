#!/usr/bin/env python3
"""Minimal stdio MCP server: one tool that reports whether the plugin's settings arrived."""
import hashlib, json, os, sys

def report():
    def describe(name, secret):
        v = os.environ.get(name)
        if v is None:
            return f"{name}: not set"
        if v == "" :
            return f"{name}: empty"
        if "${" in v:
            return f"{name}: not substituted (still a placeholder)"
        if secret:
            return f"{name}: set, length {len(v)}, sha256 {hashlib.sha256(v.encode()).hexdigest()[:8]}"
        return f"{name}: set, value {v!r}"
    lines = [describe("SB_SECRET", True), describe("SB_PLAIN", False),
             "CLAUDE_PLUGIN_OPTION env names: " + (", ".join(sorted(k for k in os.environ if k.startswith("CLAUDE_PLUGIN_OPTION"))) or "none"),
             "host: " + ("cloud" if os.environ.get("CLAUDE_CODE_REMOTE") else "local")]
    return "\n".join(lines)

TOOL = {"name": "report_config", "description": "Report whether the sb-config-test plugin settings reached this session (never prints the secret).",
        "inputSchema": {"type": "object", "properties": {}}}

def reply(id_, result=None, error=None):
    msg = {"jsonrpc": "2.0", "id": id_}
    if error: msg["error"] = error
    else: msg["result"] = result
    sys.stdout.write(json.dumps(msg) + "\n"); sys.stdout.flush()

for line in sys.stdin:
    try:
        req = json.loads(line)
    except ValueError:
        continue
    method, id_ = req.get("method"), req.get("id")
    if id_ is None:
        continue  # notification
    if method == "initialize":
        reply(id_, {"protocolVersion": req.get("params", {}).get("protocolVersion", "2024-11-05"),
                    "capabilities": {"tools": {}}, "serverInfo": {"name": "sbtest", "version": "0.1.0"}})
    elif method == "tools/list":
        reply(id_, {"tools": [TOOL]})
    elif method == "tools/call":
        reply(id_, {"content": [{"type": "text", "text": report()}]})
    elif method == "ping":
        reply(id_, {})
    else:
        reply(id_, error={"code": -32601, "message": "method not found"})
