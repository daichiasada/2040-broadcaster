#!/usr/bin/env python3
"""Check that issue, solution, and architecture documents are consistent.

Checks
  1. The issues document defines issue IDs in table rows ("| A-1 | ...").
  2. The solutions document defines solutions as headings ("### SOL-01 ...").
  3. Every solution section cites at least one issue ID.
  4. Every issue ID appears in a mapping-table row of the solutions document that names
     at least one solution ID or says the issue is out of scope (対象外).
  5. Every referenced solution / issue ID exists (catches typos).
  6. The architecture document embeds images that exist and are PNG files, and mentions
     every solution ID.
  7. Relative markdown links in the given documents point to existing files.

Exit code 0 = PASS, 1 = FAIL. Use --json to write a machine-readable result, e.g. for a
Kiro workflow gate ({"verdict": "PASS" | "FAIL", ...}).

Example
  python3 check_traceability.py --issues docs/02_issues.md --solutions docs/03_aws-solutions.md \
      --architecture docs/04_architecture.md --extra-docs docs/01_mcp-powers-research.md README.md
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def ascii_bounded(pattern: str) -> str:
    """Wrap an ID pattern so it does not match inside longer ASCII tokens (CJK text is fine)."""
    return rf"(?<![A-Za-z0-9])({pattern})(?![0-9])"


def section_map(text: str, heading_re: re.Pattern) -> dict[str, str]:
    """Return {solution_id: section_text} for headings matched by heading_re."""
    lines = text.splitlines()
    sections: dict[str, str] = {}
    current_id, current_level, buf = None, 0, []
    for line in lines:
        m = re.match(r"^(#{1,6})\s+(.*)$", line)
        if m:
            level = len(m.group(1))
            hm = heading_re.search(m.group(2))
            if current_id and level <= current_level:
                sections[current_id] = "\n".join(buf)
                current_id, buf = None, []
            if hm and m.group(2).lstrip().startswith(hm.group(1)):
                current_id, current_level, buf = hm.group(1), level, []
                continue
        if current_id:
            buf.append(line)
    if current_id:
        sections[current_id] = "\n".join(buf)
    return sections


def check_links(doc: Path, errors: list[str]) -> int:
    count = 0
    text = doc.read_text(encoding="utf-8")
    for target in re.findall(r"\]\(([^)\s]+)\)", text):
        if re.match(r"^(https?:|mailto:|#)", target):
            continue
        path_part = target.split("#", 1)[0]
        if not path_part:
            continue
        count += 1
        if not (doc.parent / path_part).exists():
            errors.append(f"{doc}: broken relative link -> {target}")
    return count


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--issues", required=True, type=Path)
    ap.add_argument("--solutions", required=True, type=Path)
    ap.add_argument("--architecture", type=Path)
    ap.add_argument("--extra-docs", nargs="*", type=Path, default=[], help="other docs to link-check")
    ap.add_argument("--issue-id", default=r"[A-W]-\d+", help="regex for in-scope issue IDs")
    ap.add_argument("--excluded-id", default=r"X-\d+", help="regex for out-of-scope issue IDs")
    ap.add_argument("--solution-id", default=r"SOL-\d{2}", help="regex for solution IDs")
    ap.add_argument("--out-of-scope-word", default="対象外")
    ap.add_argument("--json", type=Path, help="write the result as JSON to this path")
    args = ap.parse_args()

    errors: list[str] = []
    warnings: list[str] = []

    for p in [args.issues, args.solutions] + ([args.architecture] if args.architecture else []):
        if not p.exists():
            errors.append(f"missing file: {p}")
    if errors:
        return finish(args, errors, warnings, {})

    issue_re = re.compile(ascii_bounded(args.issue_id))
    excl_re = re.compile(ascii_bounded(args.excluded_id))
    sol_re = re.compile(ascii_bounded(args.solution_id))

    issues_text = args.issues.read_text(encoding="utf-8")
    issue_ids = sorted(set(re.findall(rf"^\|\s*({args.issue_id})\s*\|", issues_text, re.M)), key=natural)
    excluded_ids = sorted(set(re.findall(rf"^\|\s*({args.excluded_id})\s*\|", issues_text, re.M)), key=natural)
    if not issue_ids:
        errors.append(f"{args.issues}: no issue IDs found in table rows (pattern {args.issue_id})")

    sol_text = args.solutions.read_text(encoding="utf-8")
    sections = section_map(sol_text, sol_re)
    solution_ids = sorted(sections, key=natural)
    if not solution_ids:
        errors.append(f"{args.solutions}: no solution headings found (pattern {args.solution_id})")

    # 3. each solution cites at least one issue
    for sid in solution_ids:
        cited = set(issue_re.findall(sections[sid]))
        if not cited:
            errors.append(f"{sid}: section cites no issue IDs")

    # 4. mapping table coverage
    mapped: dict[str, set[str]] = {}
    out_of_scope_rows: set[str] = set()
    for line in sol_text.splitlines():
        m = re.match(rf"^\|\s*({args.issue_id})(?![0-9])", line)
        if not m:
            continue
        iid = m.group(1)
        rest = line[m.end():]
        sols = set(sol_re.findall(rest))
        if sols:
            mapped.setdefault(iid, set()).update(sols)
        elif args.out_of_scope_word in rest:
            out_of_scope_rows.add(iid)
    for iid in issue_ids:
        if iid not in mapped and iid not in out_of_scope_rows:
            errors.append(f"{iid}: not mapped to any solution in {args.solutions} (add a mapping-table row)")

    # 5. unknown references
    referenced_sols = set(sol_re.findall(sol_text))
    arch_text = args.architecture.read_text(encoding="utf-8") if args.architecture else ""
    referenced_sols |= set(sol_re.findall(arch_text))
    for sid in sorted(referenced_sols - set(solution_ids), key=natural):
        errors.append(f"{sid}: referenced but not defined as a heading in {args.solutions}")
    referenced_issues = set(issue_re.findall(sol_text)) | set(issue_re.findall(arch_text))
    for iid in sorted(referenced_issues - set(issue_ids), key=natural):
        errors.append(f"{iid}: referenced but not defined in {args.issues}")
    referenced_excluded = set(excl_re.findall(sol_text))
    for iid in sorted(referenced_excluded - set(excluded_ids), key=natural):
        warnings.append(f"{iid}: out-of-scope ID referenced but not listed in {args.issues}")

    # 6. architecture images and coverage
    images = []
    if args.architecture:
        for target in re.findall(r"!\[[^\]]*\]\(([^)\s]+)\)", arch_text):
            images.append(target)
            path = args.architecture.parent / target
            if not path.exists():
                errors.append(f"{args.architecture}: image not found -> {target}")
                continue
            with path.open("rb") as fh:
                if path.suffix.lower() == ".png" and fh.read(8) != PNG_MAGIC:
                    errors.append(f"{target}: not a valid PNG file")
            if path.stat().st_size == 0:
                errors.append(f"{target}: empty file")
        if not images:
            errors.append(f"{args.architecture}: no embedded images")
        arch_sols = set(sol_re.findall(arch_text))
        for sid in solution_ids:
            if sid not in arch_sols:
                errors.append(f"{sid}: not shown or mentioned in {args.architecture}")

    # 7. relative links
    link_count = 0
    for doc in [args.issues, args.solutions] + ([args.architecture] if args.architecture else []) + args.extra_docs:
        if doc.exists():
            link_count += check_links(doc, errors)
        else:
            warnings.append(f"extra doc not found: {doc}")

    stats = {
        "issues": len(issue_ids),
        "out_of_scope_issues": len(excluded_ids),
        "solutions": len(solution_ids),
        "mapped_issues": len(mapped),
        "images": len(images),
        "relative_links_checked": link_count,
    }
    return finish(args, errors, warnings, stats)


def natural(value: str):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", value)]


def finish(args, errors, warnings, stats) -> int:
    verdict = "PASS" if not errors else "FAIL"
    result = {"verdict": verdict, "stats": stats, "errors": errors, "warnings": warnings}
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"verdict: {verdict}")
    for key, value in stats.items():
        print(f"  {key}: {value}")
    for e in errors:
        print(f"ERROR   {e}")
    for w in warnings:
        print(f"WARNING {w}")
    return 0 if verdict == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
