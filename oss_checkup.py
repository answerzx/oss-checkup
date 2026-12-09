#!/usr/bin/env python3
"""oss-checkup: score how welcoming a GitHub repository is to new contributors.

Usage:
    python oss_checkup.py owner/repo [--json]
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request

API = "https://api.github.com"

# (key, label, weight, tip)
CHECKS = [
    ("readme", "README", 20, "Add a README that explains what the project does and how to run it."),
    ("license", "License", 20, "Pick an open source license (choosealicense.com) and add a LICENSE file."),
    ("contributing", "Contributing guide", 15, "Add CONTRIBUTING.md describing how to open issues and pull requests."),
    ("code_of_conduct", "Code of conduct", 10, "Add CODE_OF_CONDUCT.md (Contributor Covenant is a common choice)."),
    ("description", "Repo description", 10, "Write a one-line description in the repo's About section."),
    ("topics", "Topics", 5, "Add a few topics so people can discover the repo."),
    ("good_first_issues", "Good first issues", 10, "Label a few easy issues 'good first issue' for newcomers."),
    ("recent_activity", "Active in last 90 days", 10, "Push a commit or reply to issues to show the project is alive."),
]


def fetch(path, token=None):
    req = urllib.request.Request(API + path, headers={"Accept": "application/vnd.github+json",
                                                      "User-Agent": "oss-checkup"})
    if token:
        req.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.load(resp)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise


def gather(repo, token=None, fetcher=fetch):
    """Collect the raw facts about a repo. Returns a dict of booleans."""
    info = fetcher(f"/repos/{repo}", token)
    if info is None:
        raise SystemExit(f"Repository '{repo}' not found.")
    profile = fetcher(f"/repos/{repo}/community/profile", token) or {}
    files = profile.get("files") or {}
    issues = fetcher(f"/repos/{repo}/issues?labels=good%20first%20issue&state=open&per_page=1", token) or []
    return {
        "readme": bool(files.get("readme")),
        "license": bool(info.get("license")),
        "contributing": bool(files.get("contributing")),
        "code_of_conduct": bool(files.get("code_of_conduct")),
        "description": bool((info.get("description") or "").strip()),
        "topics": bool(info.get("topics")),
        "good_first_issues": len(issues) > 0,
        "recent_activity": is_recent(info.get("pushed_at")),
        "_stars": info.get("stargazers_count", 0),
        "_name": info.get("full_name", repo),
    }


def is_recent(timestamp, days=90, now=None):
    from datetime import datetime, timezone, timedelta
    if not timestamp:
        return False
    pushed = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    now = now or datetime.now(timezone.utc)
    return now - pushed <= timedelta(days=days)


def score(facts):
    total, results = 0, []
    for key, label, weight, tip in CHECKS:
        ok = bool(facts.get(key))
        total += weight if ok else 0
        results.append({"check": label, "passed": ok, "points": weight if ok else 0, "tip": None if ok else tip})
    return total, results


def grade(points):
    for cutoff, letter in ((90, "A"), (75, "B"), (60, "C"), (40, "D")):
        if points >= cutoff:
            return letter
    return "F"


def render(name, points, results):
    lines = [f"oss-checkup report for {name}", "=" * 40]
    for r in results:
        mark = "PASS" if r["passed"] else "MISS"
        lines.append(f"[{mark}] {r['check']:<24} {r['points']:>3} pts")
    lines.append("-" * 40)
    lines.append(f"Score: {points}/100  Grade: {grade(points)}")
    tips = [r["tip"] for r in results if r["tip"]]
    if tips:
        lines.append("\nNext steps:")
        lines += [f"  {i}. {t}" for i, t in enumerate(tips, 1)]
    else:
        lines.append("\nThis repo is ready for new contributors!")
    return "\n".join(lines)


def main(argv=None):
    p = argparse.ArgumentParser(description="Score a GitHub repo's newcomer-friendliness.")
    p.add_argument("repo", help="owner/repo, e.g. octocat/Hello-World")
    p.add_argument("--json", action="store_true", help="print JSON instead of a report")
    args = p.parse_args(argv)
    if args.repo.count("/") != 1:
        p.error("repo must look like owner/repo")
    facts = gather(args.repo, os.environ.get("GITHUB_TOKEN"))
    points, results = score(facts)
    if args.json:
        print(json.dumps({"repo": facts["_name"], "score": points, "grade": grade(points),
                          "checks": results}, indent=2))
    else:
        print(render(facts["_name"], points, results))
    return 0


if __name__ == "__main__":
    sys.exit(main())
