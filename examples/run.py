"""Minimal example: call the job-boards-mcp-server MCP server over plain HTTP and print the jobs.

No MCP SDK needed, just `requests` and the MCP JSON-RPC handshake: initialize, then tools/call.
Usage: APIFY_TOKEN=... python run.py   (pip install requests)
"""
import json
import os
import sys

import requests

token = os.environ.get("APIFY_TOKEN")
if not token:
    sys.exit("Set the APIFY_TOKEN environment variable first.")

MCP_URL = "https://bibian--job-boards-mcp-server.apify.actor/mcp"
session_id = None


def rpc(method, params, request_id=None):
    """One JSON-RPC 2.0 call. Pass request_id for a request, leave it None for a notification."""
    global session_id
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
    }
    if session_id:
        headers["mcp-session-id"] = session_id

    body = {"jsonrpc": "2.0", "method": method, "params": params}
    if request_id is not None:
        body["id"] = request_id

    response = requests.post(MCP_URL, headers=headers, json=body, timeout=60)
    session_id = response.headers.get("mcp-session-id", session_id)
    if request_id is None:
        return None  # notification, no response body to parse

    text = response.text
    # The server may answer as plain JSON or as a one-event SSE stream ("data: {...}").
    line = text
    for raw_line in text.splitlines():
        if raw_line.startswith("data:"):
            line = raw_line[len("data:"):]
    payload = json.loads(line)
    if "error" in payload:
        raise RuntimeError(json.dumps(payload["error"]))
    return payload["result"]


# MCP handshake: initialize, then tell the server the client is ready.
rpc(
    "initialize",
    {
        "protocolVersion": "2025-06-18",
        "capabilities": {},
        "clientInfo": {"name": "job-boards-example", "version": "1.0"},
    },
    request_id=1,
)
rpc("notifications/initialized", {})

# Call the paid tool: search_jobs.
result = rpc(
    "tools/call",
    {
        "name": "search_jobs",
        "arguments": {
            "country": "DE",
            "keywords": "Pflege",
            "maxResults": 2,
            "sources": ["arbeitsagentur"],
        },
    },
    request_id=2,
)

answer = json.loads(result["content"][0]["text"])
print(f"{answer['returned']} job(s) found")
for job in answer["jobs"]:
    print(f"{job['title']} | {job['company']} | {job['location']} | {job['url']}")
