#!/usr/bin/env python3
"""Command-line client for the AWS Knowledge MCP Server (remote, no authentication).

Use it when the MCP server is not configured in the agent client, or for bulk checks
that are awkward to do one tool call at a time. Python standard library only.

Examples:
  python3 aws_knowledge.py tools
  python3 aws_knowledge.py search "MediaConnect router supported Regions"
  python3 aws_knowledge.py search "AWS Service Availability Updates" --topic current_awareness
  python3 aws_knowledge.py read https://docs.aws.amazon.com/mediaconnect/latest/ug/what-is-regions.html
  python3 aws_knowledge.py availability ap-northeast-1 ap-northeast-3 \
      --product "AWS Elemental MediaLive" --product "AWS Clean Rooms"
  python3 aws_knowledge.py catalog ap-northeast-1 > tokyo-products.tsv
  python3 aws_knowledge.py skill aws-media-services [--file references/workflow-linear-channel.md]

`availability` checks one product per request, so a wrong name only fails that row.
Product names must match the AWS catalog exactly; use `catalog` and grep to find them.
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request

ENDPOINT = "https://knowledge-mcp.global.api.aws"
HEADERS = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
TOPICS = [
    "general", "reference_documentation", "current_awareness", "troubleshooting", "agent_skills",
    "cdk_docs", "cdk_constructs", "cloudformation", "amplify_docs", "amplify_gen2_docs", "strands_docs",
]


class McpError(RuntimeError):
    pass


def _post(payload: dict, session_id: str | None = None) -> tuple[dict, str | None]:
    headers = dict(HEADERS)
    if session_id:
        headers["Mcp-Session-Id"] = session_id
    req = urllib.request.Request(
        ENDPOINT, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            sid = resp.headers.get("mcp-session-id", session_id)
            ctype = resp.headers.get("content-type", "")
            body = resp.read().decode("utf-8")
    except urllib.error.URLError as exc:  # network errors, HTTP errors
        raise McpError(f"request failed: {exc}") from exc
    if "text/event-stream" in ctype:
        data_lines = [line[5:].strip() for line in body.splitlines() if line.startswith("data:")]
        body = data_lines[-1] if data_lines else ""
    return (json.loads(body) if body.strip() else {}), sid


def _session() -> str | None:
    _, sid = _post({
        "jsonrpc": "2.0", "id": 1, "method": "initialize",
        "params": {"protocolVersion": "2025-03-26", "capabilities": {},
                   "clientInfo": {"name": "aws-knowledge-cli", "version": "1.0"}},
    })
    _post({"jsonrpc": "2.0", "method": "notifications/initialized"}, sid)
    return sid


def call_tool(name: str, arguments: dict) -> str:
    """Call one tool and return the concatenated text content."""
    sid = _session()
    res, _ = _post({"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                    "params": {"name": name, "arguments": arguments}}, sid)
    if "error" in res:
        raise McpError(json.dumps(res["error"], ensure_ascii=False))
    result = res.get("result", {})
    texts = [c.get("text", "") for c in result.get("content", []) if c.get("type") == "text"]
    return "\n".join(texts)


def _json_or_text(text: str):
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return text


def cmd_tools(_args) -> int:
    sid = _session()
    res, _ = _post({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}, sid)
    for tool in res.get("result", {}).get("tools", []):
        print(f"## {tool['name']}\n{tool.get('description', '')[:500]}\n")
    return 0


def cmd_search(args) -> int:
    text = call_tool("aws___search_documentation",
                     {"search_phrase": args.query, "topics": [args.topic], "limit": args.limit})
    data = _json_or_text(text)
    items = data.get("content", {}).get("result", []) if isinstance(data, dict) else []
    if not items:
        print(text)
        return 0
    for item in items:
        title = item.get("title")
        url = item.get("url") or ""
        skill = item.get("skill_name")
        print(f"- {title} | {url or 'skill: ' + str(skill)}")
        context = (item.get("context") or item.get("skill_description") or "").replace("\n", " ")
        print(f"  {context[: args.chars]}")
    return 0


def cmd_read(args) -> int:
    text = call_tool("aws___read_documentation",
                     {"requests": [{"url": args.url, "max_length": args.max, "start_index": args.start}]})
    data = _json_or_text(text)
    try:
        for res in data["content"]["result"]:
            print(res.get("content", ""))
            if res.get("truncated"):
                print(f"\n[truncated: continue with --start {res.get('end_index')}]")
    except (KeyError, TypeError):
        print(text)
    return 0


def _availability_one(regions: list[str], product: str, resource_type: str) -> dict:
    text = call_tool("aws___get_regional_availability",
                     {"regions": regions, "resource_type": resource_type, "filters": [product]})
    data = _json_or_text(text)
    if isinstance(data, dict) and "errorMessage" in data:
        return {"error": data["errorMessage"]}
    try:
        key = {"product": "products", "api": "service_apis", "cfn": "cfn_resources"}[resource_type]
        entry = data["content"]["result"][key][product]
        return {region: (entry.get(region) or {}).get("status", "?") for region in regions}
    except (KeyError, TypeError):
        return {"error": str(data)[:300]}


def cmd_availability(args) -> int:
    regions = args.regions
    print("\t".join(["name"] + regions))
    status_code = 0
    for product in args.product:
        row = _availability_one(regions, product, args.type)
        if "error" in row:
            print(f"{product}\tERROR: {row['error']}")
            status_code = 1
        else:
            print("\t".join([product] + [row[r] for r in regions]))
    return status_code


def cmd_catalog(args) -> int:
    token = None
    seen: dict[str, str] = {}
    for _ in range(500):
        arguments = {"regions": [args.region], "resource_type": args.type}
        if token:
            arguments["next_token"] = token
        data = _json_or_text(call_tool("aws___get_regional_availability", arguments))
        result = data.get("content", {}).get("result", {}) if isinstance(data, dict) else {}
        key = {"product": "products", "api": "service_apis", "cfn": "cfn_resources"}[args.type]
        for name, value in (result.get(key) or {}).items():
            seen[name] = value.get("status", "?") if isinstance(value, dict) else str(value)
        token = result.get("next_token")
        if not token:
            break
    for name in sorted(seen):
        print(f"{name}\t{seen[name]}")
    print(f"# {len(seen)} entries for {args.region}", file=sys.stderr)
    return 0


def cmd_skill(args) -> int:
    arguments = {"skill_name": args.name}
    if args.file:
        arguments["file"] = args.file
    text = call_tool("aws___retrieve_skill", arguments)
    data = _json_or_text(text)
    content = data.get("content") if isinstance(data, dict) else None
    if isinstance(content, dict):
        strings = [v for v in content.values() if isinstance(v, str)]
        print("\n\n".join(strings) if strings else json.dumps(content, ensure_ascii=False, indent=2))
    else:
        print(text)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("tools", help="list tools exposed by the server").set_defaults(func=cmd_tools)

    p = sub.add_parser("search", help="search AWS documentation, What's New, and agent skills")
    p.add_argument("query")
    p.add_argument("--topic", default="general", choices=TOPICS)
    p.add_argument("--limit", type=int, default=5)
    p.add_argument("--chars", type=int, default=600, help="characters of context to print per result")
    p.set_defaults(func=cmd_search)

    p = sub.add_parser("read", help="read an AWS documentation page as markdown")
    p.add_argument("url")
    p.add_argument("--max", type=int, default=10000)
    p.add_argument("--start", type=int, default=0)
    p.set_defaults(func=cmd_read)

    p = sub.add_parser("availability", help="regional availability, one product per request")
    p.add_argument("regions", nargs="+", help="region codes, e.g. ap-northeast-1 ap-northeast-3 (max 10)")
    p.add_argument("--product", action="append", required=True, help="exact catalog name; repeatable")
    p.add_argument("--type", default="product", choices=["product", "api", "cfn"])
    p.set_defaults(func=cmd_availability)

    p = sub.add_parser("catalog", help="dump the full catalog for one region as TSV")
    p.add_argument("region")
    p.add_argument("--type", default="product", choices=["product", "api", "cfn"])
    p.set_defaults(func=cmd_catalog)

    p = sub.add_parser("skill", help="retrieve an AWS agent skill (find the name with search --topic agent_skills)")
    p.add_argument("name")
    p.add_argument("--file")
    p.set_defaults(func=cmd_skill)

    args = parser.parse_args()
    try:
        return args.func(args)
    except McpError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
