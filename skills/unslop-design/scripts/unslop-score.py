#!/usr/bin/env python3
"""unslop-score.py — combine a slop scan and a web audit into one 0-100 score.

Rewritten for the unslop-perfected skill (original: marcosnovo/unslop-design,
MIT). The original script was not present in the local skill copy, so this
file is a clean rewrite from the SKILL.md contract, not a copy.

Usage:
    python3 scripts/unslop-score.py <paths> [--audit report.json] [options]
    python3 scripts/unslop-score.py --scan scan.json [--audit report.json]

    <paths>           Files/directories to score (runs sibling slop-scan.py)
    --scan FILE       Scan JSON (from `slop-scan.py --json`); skips running
                      the scanner. Also accepts JSON on stdin with `--scan -`.
    --audit FILE      Audit JSON (from `web-audit.mjs --json`); merged in
    --json            Print the machine-readable run as JSON (to stdout)
    --markdown        Print a table for a PR
    --save            Append the run to .unslop/history.json and print the trend
    --baseline FILE   An earlier --json run; adds what got better and worse
    --allow RULES     Comma-separated rule ids the project allows (not scored)
    --scale S         Spacing scale, forwarded to slop-scan.py (e.g. 4,8,12,16)
    --type-scale S    Type scale, forwarded to slop-scan.py
    --min-score N     Exit 1 when the score is below N (for CI)
    --badge           Print a README badge line for the score
    --history FILE    History file to append to with --save
                      (default: .unslop/history.json in the working directory)
    --list-rules      Print the rule table (id, fix, weight, cap) and exit
    --version         Print the version

Scan JSON contract (what slop-scan.py --json emits; also accepted on stdin):
    {"tool": "slop-scan.py", "version": "1.0.0", "paths": [...],
     "hits": [{"rule": "off-scale", "fix": 1, "file": "src/a.css",
               "line": 12, "message": "..."}], "allowed": ["tracked-caps"]}
    The "hits" key may also be named "findings", and a bare JSON list of hit
    objects is accepted. Each hit needs "rule"; "fix", "file", "line" and
    "message" are optional. Hits whose rule id is unknown are still scored
    (weight 1, cap 4, category "other") and listed as unweighted.

Audit JSON contract (what web-audit.mjs --json emits):
    {"tool": "web-audit.mjs", "findings": [
      {"rule": "contrast-text", "fix": [5], "severity": "fail"|"warn",
       "where": "390px", "detail": "...", "count": 3}]}
An audit with "valid": false (errored viewports, or a non-2xx HTTP
status) is REFUSED: the scorer exits 2 and prints the invalidReasons. A
score from an error page or errored viewports is meaningless. Reports
without a "valid" field (older web-audit.mjs versions) are scored as
before.

Scoring model
-------------
Start at 100. Every hit deducts its rule's weight; each rule's total loss
is capped. Score = max(0, 100 - sum of capped losses). Audit findings with
severity "warn" count at half weight (a warning is a smell, not a failure);
severity "fail" counts at full weight. Scan hits count at full weight.

WEIGHTS — JUDGMENT CALLS, NOT MEASUREMENTS. There is no user study behind
these numbers; they encode the skill's priorities (principles 5 and 6 first:
contrast and honesty are blockers, so they cost the most and cannot be
allowed). If you disagree with a weight, change the RULES table below and
say so in the PR; the table is the whole model, there is nothing hidden.

    Rule                 Fix      Weight  Cap   Category   Why this weight
    -------------------  -------  ------  ----  ---------  ----------------
    contrast-text        #5       4       20    contrast   Principle 5:
    contrast-icon        #5       3       9     contrast   unreadable text
    no-focus             #53      3       9     a11y       is a blocker, not
    small-target         #41      2       6     a11y       taste. Cannot be
    unverified-claim     #64      3       9     honesty    allowed, same as
    empty-action         #64      3       6     honesty    contrast.
    pressure             #64      3       6     honesty
    hype-copy            #64      2       8     copy
    card-sameness        #40,#65  3       12    hierarchy  The commonest AI
    multiple-h1          #13      2       4     hierarchy  tell: a row of
    overflow-x           #57      4       12    layout     identical stat
    no-viewport-meta     #57      3       6     layout     cards, and a page
    fixed-width          #57      2       6     layout     that scrolls
    hidden-nav           #57      3       6     layout     that scrolls
    canvas-tabbar        #59      3       6     layout     sideways.
    ai-palette           #19      3       6     color
    glow                 #32      2       8     color      Color is one
    gradient-text        #55      2       6     color      accent, one job.
    gradient             #30,#34  1       4     color      Gradients cost
    raw-color            #3       1       6     system     little because
    off-scale            #1       1       8     system     they are often
    arbitrary-value      #1       1       6     system     one token away
    native-literal       #1       1       6     system     from fixed.
    undefined-token      #1       2       6     system
    elevation-literal    #5,#32   1       4     system
    stock-kit            #6       3       6     system
    title-case           #25      1       5     type
    exclaim              #25      1       5     type
    shouting             #52      1       4     type
    justified-text       #28      2       6     type
    centered-long-text   #28      2       4     type
    line-length          #27      1       4     type
    extreme-tracking     #29      2       4     type
    three-dots           #61      1       3     type
    straight-quotes      #61      1       3     type
    mono-disguise        #69      2       4     type
    type-not-growing     #2       2       6     type
    emoji                #33      2       8     decoration
    icon-circle          #33      2       6     decoration
    tracked-caps         #45,#60  2       6     decoration
    blur-content         #46      2       6     decoration
    side-stripe          #60      2       6     decoration
    section-numbers      #60      1       3     decoration
    hard-shadow          #66      2       6     decoration
    ghost-card           #68      2       8     decoration
    greeting             #26      2       4     copy
    bare-delta           #52      2       6     copy
    plural-hack          #71      1       3     copy
    placeholder-image    #35,#48  2       6     layout
    placeholder-box      #35,#48  2       6     layout
    lorem                #48      3       6     layout
    count-pill           #50      1       4     layout
    no-color-scheme      #62      2       4     layout
    transition-all       #63      1       4     layout
    no-reduced-motion    #63      2       4     layout
    bounce-easing        #67      2       4     layout

Rules that cannot be allowed (SKILL.md): contrast-text, contrast-icon,
unverified-claim, no-focus, small-target. An --allow entry naming one of
these is ignored with a warning on stderr; the rule still scores.

A hit is fixed by changing the value, never by hiding it from the scanner:
a calc() that lands on the same 11px is still 11px. Likewise, --allow is
for written project decisions (a base-6 grid beats #1, a brand face beats
#6), not for silencing the audit.

Exit codes: 0 ok (or score >= --min-score), 1 score below --min-score,
2 usage or input error. Standard library only.
"""

import argparse
import json
import subprocess
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

VERSION = "1.0.0"

# rule -> (fix numbers, weight per hit, cap, category)
# Weights are judgment calls; see the module docstring.
RULES = {
    "contrast-text": ([5], 4, 20, "contrast"),
    "contrast-icon": ([5], 3, 9, "contrast"),
    "no-focus": ([53], 3, 9, "a11y"),
    "small-target": ([41], 2, 6, "a11y"),
    "unverified-claim": ([64], 3, 9, "honesty"),
    "empty-action": ([64], 3, 6, "honesty"),
    "pressure": ([64], 3, 6, "honesty"),
    "hype-copy": ([64], 2, 8, "copy"),
    "card-sameness": ([40, 65], 3, 12, "hierarchy"),
    "multiple-h1": ([13], 2, 4, "hierarchy"),
    "overflow-x": ([57], 4, 12, "layout"),
    "no-viewport-meta": ([57], 3, 6, "layout"),
    "fixed-width": ([57], 2, 6, "layout"),
    "hidden-nav": ([57], 3, 6, "layout"),
    "canvas-tabbar": ([59], 3, 6, "layout"),
    "ai-palette": ([19], 3, 6, "color"),
    "glow": ([32], 2, 8, "color"),
    "gradient-text": ([55], 2, 6, "color"),
    "gradient": ([30, 34], 1, 4, "color"),
    "raw-color": ([3], 1, 6, "system"),
    "off-scale": ([1], 1, 8, "system"),
    "arbitrary-value": ([1], 1, 6, "system"),
    "native-literal": ([1], 1, 6, "system"),
    "undefined-token": ([1], 2, 6, "system"),
    "elevation-literal": ([5, 32], 1, 4, "system"),
    "stock-kit": ([6], 3, 6, "system"),
    "title-case": ([25], 1, 5, "type"),
    "exclaim": ([25], 1, 5, "type"),
    "shouting": ([52], 1, 4, "type"),
    "justified-text": ([28], 2, 6, "type"),
    "centered-long-text": ([28], 2, 4, "type"),
    "line-length": ([27], 1, 4, "type"),
    "extreme-tracking": ([29], 2, 4, "type"),
    "three-dots": ([61], 1, 3, "type"),
    "straight-quotes": ([61], 1, 3, "type"),
    "mono-disguise": ([69], 2, 4, "type"),
    "type-not-growing": ([2], 2, 6, "type"),
    "emoji": ([33], 2, 8, "decoration"),
    "icon-circle": ([33], 2, 6, "decoration"),
    "tracked-caps": ([45, 60], 2, 6, "decoration"),
    "blur-content": ([46], 2, 6, "decoration"),
    "side-stripe": ([60], 2, 6, "decoration"),
    "section-numbers": ([60], 1, 3, "decoration"),
    "hard-shadow": ([66], 2, 6, "decoration"),
    "ghost-card": ([68], 2, 8, "decoration"),
    "greeting": ([26], 2, 4, "copy"),
    "bare-delta": ([52], 2, 6, "copy"),
    "plural-hack": ([71], 1, 3, "copy"),
    "placeholder-image": ([35, 48], 2, 6, "layout"),
    "placeholder-box": ([35, 48], 2, 6, "layout"),
    "lorem": ([48], 3, 6, "layout"),
    "count-pill": ([50], 1, 4, "layout"),
    "no-color-scheme": ([62], 2, 4, "layout"),
    "transition-all": ([63], 1, 4, "layout"),
    "no-reduced-motion": ([63], 2, 4, "layout"),
    "bounce-easing": ([67], 2, 4, "layout"),
}

# Rules that cannot be allowed, per SKILL.md (contrast, unverified claims,
# focus, target size are not taste).
NON_ALLOWABLE = {"contrast-text", "contrast-icon", "unverified-claim", "no-focus", "small-target"}

UNKNOWN_WEIGHT = 1
UNKNOWN_CAP = 4


def rule_info(rule):
    """Return (fix list, weight, cap, category); unknown rules get defaults."""
    if rule in RULES:
        return RULES[rule]
    return ([], UNKNOWN_WEIGHT, UNKNOWN_CAP, "other")


def load_json_file(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def normalize_hits(data):
    """Accept scan JSON in any of the documented shapes; return a hit list.

    Each hit is normalized to a dict with rule, fix, file, line, message,
    severity ("fail" unless stated) and count (default 1).
    """
    if isinstance(data, list):
        raw = data
    elif isinstance(data, dict):
        raw = data.get("hits", data.get("findings", []))
    else:
        raise ValueError("scan/audit JSON must be an object or a list")
    hits = []
    for item in raw:
        if not isinstance(item, dict) or "rule" not in item:
            continue
        fix = item.get("fix", [])
        if isinstance(fix, int):
            fix = [fix]
        hits.append({
            "rule": str(item["rule"]),
            "fix": list(fix),
            "file": item.get("file", ""),
            "line": item.get("line", ""),
            "message": item.get("message", item.get("detail", "")),
            "where": item.get("where", ""),
            "severity": str(item.get("severity", "fail")).lower(),
            "count": int(item.get("count", 1) or 1),
        })
    return hits


def run_scanner(paths, scale, type_scale, allow):
    """Run the sibling slop-scan.py --json on the paths; return its hits."""
    here = Path(__file__).resolve().parent
    scanner = here / "slop-scan.py"
    if not scanner.exists():
        sys.stderr.write(
            "unslop-score: error: slop-scan.py was not found next to this script.\n"
            "  Run the scanner first and pass its output:\n"
            "    python3 scripts/slop-scan.py --json <paths> > scan.json\n"
            "    python3 scripts/unslop-score.py --scan scan.json [--audit report.json]\n"
        )
        sys.exit(2)
    cmd = [sys.executable, str(scanner), "--json", *paths]
    if scale:
        cmd += ["--scale", scale]
    if type_scale:
        cmd += ["--type-scale", type_scale]
    if allow:
        cmd += ["--allow", ",".join(sorted(allow))]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    except subprocess.TimeoutExpired:
        sys.stderr.write("unslop-score: error: slop-scan.py timed out after 300s\n")
        sys.exit(2)
    # The scanner exits 1 when it finds slop (linter convention) and 0 when
    # clean, and prints valid JSON on stdout in both cases. Trust the JSON:
    # only fail when stdout does not parse.
    try:
        return normalize_hits(json.loads(proc.stdout))
    except (json.JSONDecodeError, ValueError) as e:
        sys.stderr.write(
            f"unslop-score: error: slop-scan.py failed (exit {proc.returncode}):\n"
            f"{proc.stderr or proc.stdout}"
            f"  (could not parse its output as JSON: {e})\n"
        )
        sys.exit(2)


def score_hits(hits, allow):
    """Score normalized hits. Returns (score, per-rule rows, allowed rows, unknown rules).

    Audit "warn" findings count at half weight; everything else at full
    weight. Allowed rules are excluded from scoring and listed apart.
    """
    counts = defaultdict(int)
    weighted_counts = defaultdict(float)
    examples = defaultdict(list)
    for hit in hits:
        rule = hit["rule"]
        counts[rule] += hit["count"]
        factor = 0.5 if hit["severity"] == "warn" else 1.0
        weighted_counts[rule] += hit["count"] * factor
        if len(examples[rule]) < 3:
            examples[rule].append(hit)

    rows = []
    allowed_rows = []
    unknown = []
    total_lost = 0.0
    for rule in sorted(counts, key=lambda r: -weighted_counts[r]):
        fix, weight, cap, category = rule_info(rule)
        if rule not in RULES:
            unknown.append(rule)
        if rule in allow:
            would_lose = min(round(weighted_counts[rule] * weight, 1), cap)
            if would_lose == int(would_lose):
                would_lose = int(would_lose)
            allowed_rows.append({
                "rule": rule, "fix": fix, "category": category,
                "hits": counts[rule],
                "would_lose": would_lose,
            })
            continue
        lost = min(round(weighted_counts[rule] * weight, 1), cap)
        if lost == int(lost):
            lost = int(lost)
        total_lost += lost
        rows.append({
            "rule": rule, "fix": fix, "category": category,
            "hits": counts[rule], "weight": weight, "cap": cap,
            "points_lost": lost,
            "examples": [
                {k: e[k] for k in ("file", "line", "message", "where") if e.get(k)}
                for e in examples[rule]
            ],
        })
    score = max(0, round(100 - total_lost))
    return score, rows, allowed_rows, unknown, total_lost


def badge_for(score):
    """A shields.io badge line for the README."""
    if score >= 90:
        color = "brightgreen"
    elif score >= 75:
        color = "green"
    elif score >= 60:
        color = "yellow"
    elif score >= 40:
        color = "orange"
    else:
        color = "red"
    return f"![unslop score](https://img.shields.io/badge/unslop-{score}-{color})"


def load_history(path):
    if not path.exists():
        return []
    try:
        data = load_json_file(path)
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def print_trend(history, current_score):
    if not history:
        return
    print("trend (last runs):")
    prev = None
    for entry in history[-5:]:
        s = entry.get("score")
        at = str(entry.get("at", "?"))[:16].replace("T", " ")
        if prev is None:
            print(f"  {at}  {s}")
        else:
            delta = s - prev
            sign = "+" if delta > 0 else ""
            print(f"  {at}  {s} ({sign}{delta})")
        prev = s
    if prev is not None and current_score != prev:
        delta = current_score - prev
        sign = "+" if delta > 0 else ""
        print(f"  now  {current_score} ({sign}{delta} vs last saved run)")


def diff_baseline(baseline, score, rows):
    """Compare this run with a baseline --json run. Returns (delta, better, worse)."""
    base_score = baseline.get("score")
    base_lost = {r["rule"]: r["points_lost"] for r in baseline.get("rules", [])}
    now_lost = {r["rule"]: r["points_lost"] for r in rows}
    better = []
    worse = []
    for rule in sorted(set(base_lost) | set(now_lost)):
        before = base_lost.get(rule, 0)
        after = now_lost.get(rule, 0)
        if after < before:
            better.append((rule, before, after))
        elif after > before:
            worse.append((rule, before, after))
    delta = None if base_score is None else score - base_score
    return delta, better, worse


def fmt_lost(value):
    """Format a points-lost number: '-3', '-2.5', or '0' (never '-0')."""
    if not value:
        return "0"
    if value == int(value):
        return f"-{int(value)}"
    return f"-{value}"


def print_human(result, baseline_diff=None):
    print(f"unslop score: {result['score']}/100  ({result['total_hits']} hits"
          f"{', ' + str(len(result['allowed'])) + ' allowed' if result['allowed'] else ''}"
          f"{', ' + str(len(result['unknown_rules'])) + ' unknown rule(s)' if result['unknown_rules'] else ''})")
    if result["paths"]:
        print(f"paths: {', '.join(result['paths'])}")
    if baseline_diff:
        delta, better, worse = baseline_diff
        if delta is not None:
            sign = "+" if delta > 0 else ""
            print(f"vs baseline: {sign}{delta} points")
        for rule, before, after in better:
            print(f"  better: {rule}: {fmt_lost(before)} -> {fmt_lost(after)}")
        for rule, before, after in worse:
            print(f"  worse:  {rule}: {fmt_lost(before)} -> {fmt_lost(after)}")
        if not better and not worse:
            print("  no rule changed vs baseline")
    print("top losses:")
    for row in result["rules"][:10]:
        fixes = ", #".join(str(f) for f in row["fix"]) if row["fix"] else "?"
        print(f"  #{fixes:<12} {row['rule']:<20} {row['hits']:>3} hit(s)  {fmt_lost(row['points_lost'])}")
    if result["allowed"]:
        print("allowed (not scored): " + ", ".join(
            f"{r['rule']} ({r['hits']})" for r in result["allowed"]))
    if result["unknown_rules"]:
        print("unknown rule ids (scored at weight 1, cap 4): " + ", ".join(result["unknown_rules"]))


def print_markdown(result, baseline_diff=None):
    print(f"## Unslop score: {result['score']}/100")
    print()
    print("| Rule | Fix | Hits | Points lost |")
    print("| ---- | --- | ---: | ---: |")
    for row in result["rules"]:
        fixes = ", ".join(f"#{f}" for f in row["fix"]) if row["fix"] else "?"
        print(f"| `{row['rule']}` | {fixes} | {row['hits']} | {fmt_lost(row['points_lost'])} |")
    if result["allowed"]:
        print()
        print("Allowed (not scored): " + ", ".join(
            f"`{r['rule']}` ({r['hits']})" for r in result["allowed"]))
    if baseline_diff:
        delta, better, worse = baseline_diff
        print()
        if delta is not None:
            sign = "+" if delta > 0 else ""
            print(f"vs baseline: **{sign}{delta} points**")
        if better:
            print("Better: " + ", ".join(f"`{r}` ({fmt_lost(b)} → {fmt_lost(a)})" for r, b, a in better))
        if worse:
            print("Worse: " + ", ".join(f"`{r}` ({fmt_lost(b)} → {fmt_lost(a)})" for r, b, a in worse))
        if not better and not worse:
            print("No rule changed vs baseline.")


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="unslop-score.py",
        description="Combine a slop scan and a web audit into one 0-100 score.",
    )
    parser.add_argument("paths", nargs="*", help="Files/directories to score (runs sibling slop-scan.py)")
    parser.add_argument("--scan", help="Scan JSON file (from slop-scan.py --json); '-' reads stdin")
    parser.add_argument("--audit", help="Audit JSON file (from web-audit.mjs --json)")
    parser.add_argument("--json", action="store_true", help="Print the machine-readable run as JSON")
    parser.add_argument("--markdown", action="store_true", help="Print a table for a PR")
    parser.add_argument("--save", action="store_true", help="Append the run to .unslop/history.json and print the trend")
    parser.add_argument("--baseline", help="An earlier --json run; adds what got better and worse")
    parser.add_argument("--allow", default="", help="Comma-separated rule ids the project allows (not scored)")
    parser.add_argument("--scale", help="Spacing scale, forwarded to slop-scan.py")
    parser.add_argument("--type-scale", help="Type scale, forwarded to slop-scan.py")
    parser.add_argument("--min-score", type=int, help="Exit 1 when the score is below N (for CI)")
    parser.add_argument("--badge", action="store_true", help="Print a README badge line for the score")
    parser.add_argument("--history", help="History file for --save (default: .unslop/history.json)")
    parser.add_argument("--list-rules", action="store_true", help="Print the rule table and exit")
    parser.add_argument("--version", action="store_true", help="Print the version")
    args = parser.parse_args(argv)

    if args.version:
        print(VERSION)
        return 0
    if args.list_rules:
        print(f"{'rule':<20} {'fix':<10} {'weight':>6} {'cap':>4}  category")
        for rule in sorted(RULES):
            fix, weight, cap, category = RULES[rule]
            fixes = ",".join(f"#{f}" for f in fix)
            print(f"{rule:<20} {fixes:<10} {weight:>6} {cap:>4}  {category}")
        print("unknown rules: weight 1, cap 4, category 'other'")
        return 0

    allow = {r.strip() for r in args.allow.split(",") if r.strip()}
    blocked = allow & NON_ALLOWABLE
    if blocked:
        sys.stderr.write(
            "unslop-score: warning: these rules cannot be allowed and still score: "
            + ", ".join(sorted(blocked)) + "\n"
            "  (SKILL.md: contrast and unverified claims, focus and target size are not taste.)\n"
        )
        allow -= blocked

    hits = []
    if args.scan:
        if args.scan == "-":
            try:
                data = json.load(sys.stdin)
            except json.JSONDecodeError as e:
                sys.stderr.write(f"unslop-score: error: could not parse scan JSON on stdin: {e}\n")
                return 2
        else:
            try:
                data = load_json_file(args.scan)
            except (OSError, json.JSONDecodeError) as e:
                sys.stderr.write(f"unslop-score: error: could not read scan file {args.scan}: {e}\n")
                return 2
        try:
            hits = normalize_hits(data)
        except ValueError as e:
            sys.stderr.write(f"unslop-score: error: {e}\n")
            return 2
        if isinstance(data, dict) and data.get("allowed"):
            allow |= {str(r) for r in data["allowed"]}
    elif args.paths:
        hits = run_scanner(args.paths, args.scale, args.type_scale, allow)
    elif args.audit:
        # Audit-only run: a web page scored from its rendered audit alone
        # (quick mode: the page's markup plus its rendered --audit).
        pass
    else:
        parser.error("give <paths> to scan, or --scan scan.json, or --audit report.json")

    if args.audit:
        try:
            audit_data = load_json_file(args.audit)
        except (OSError, json.JSONDecodeError) as e:
            sys.stderr.write(f"unslop-score: error: could not read audit file {args.audit}: {e}\n")
            return 2
        if isinstance(audit_data, dict) and audit_data.get("valid") is False:
            reasons = audit_data.get("invalidReasons") or ["(no reason recorded)"]
            sys.stderr.write(
                f"unslop-score: error: refusing to score an INVALID audit ({args.audit}):\n"
                + "".join(f"  - {r}\n" for r in reasons)
                + "  A score from errored viewports or an HTTP error page is "
                  "meaningless — re-run the audit on the real page.\n"
            )
            return 2
        try:
            hits += normalize_hits(audit_data)
        except ValueError as e:
            sys.stderr.write(f"unslop-score: error: audit file is not a findings report: {e}\n")
            return 2

    score, rows, allowed_rows, unknown, total_lost = score_hits(hits, allow)
    total_hits = sum(h["count"] for h in hits)
    result = {
        "tool": "unslop-score.py",
        "version": VERSION,
        "score": score,
        "paths": args.paths,
        "total_hits": total_hits,
        "points_lost": total_lost,
        "rules": rows,
        "allowed": allowed_rows,
        "unknown_rules": unknown,
    }

    baseline_diff = None
    if args.baseline:
        try:
            baseline = load_json_file(args.baseline)
        except (OSError, json.JSONDecodeError) as e:
            sys.stderr.write(f"unslop-score: error: could not read baseline file {args.baseline}: {e}\n")
            return 2
        baseline_diff = diff_baseline(baseline, score, rows)

    if args.save:
        history_path = Path(args.history) if args.history else Path(".unslop/history.json")
        history = load_history(history_path)
        history.append({
            "at": datetime.now(timezone.utc).isoformat(),
            "score": score,
            "paths": args.paths,
            "hits": total_hits,
            "rules": {r["rule"]: r["hits"] for r in rows},
        })
        try:
            history_path.parent.mkdir(parents=True, exist_ok=True)
            with open(history_path, "w", encoding="utf-8") as f:
                json.dump(history, f, indent=2)
                f.write("\n")
        except OSError as e:
            sys.stderr.write(f"unslop-score: warning: could not save history to {history_path}: {e}\n")

    if args.json:
        print(json.dumps(result, indent=2))
    elif args.markdown:
        print_markdown(result, baseline_diff)
    else:
        print_human(result, baseline_diff)
    if args.badge:
        print(badge_for(score))
    if args.save:
        history_path = Path(args.history) if args.history else Path(".unslop/history.json")
        print_trend(load_history(history_path), score)

    if args.min_score is not None and score < args.min_score:
        sys.stderr.write(f"unslop-score: score {score} is below --min-score {args.min_score}\n")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
