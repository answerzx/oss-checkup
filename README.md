# oss-checkup

A small command-line tool that scores how welcoming a GitHub repository is to new open source contributors, and tells you exactly what to fix.

Built for MLH Global Hack Week: Open Source Week with the help of an AI coding assistant.

## What it checks

| Check | Points |
|---|---|
| README | 20 |
| License | 20 |
| Contributing guide | 15 |
| Code of conduct | 10 |
| Repo description | 10 |
| Topics | 5 |
| Open "good first issue" | 10 |
| Pushed in the last 90 days | 10 |

It uses the public GitHub REST API (repo info, community profile, issues). No dependencies beyond Python 3.9+.

## Usage

```bash
python oss_checkup.py octocat/Hello-World
python oss_checkup.py octocat/Hello-World --json
```

Optional: set `GITHUB_TOKEN` to raise the API rate limit.

Example output:

```
oss-checkup report for answerzx/ghw-adventure
========================================
[PASS] README                    20 pts
[PASS] License                   20 pts
[MISS] Contributing guide         0 pts
...
Score: 50/100  Grade: D

Next steps:
  1. Add CONTRIBUTING.md describing how to open issues and pull requests.
```

## Tests

```bash
python -m unittest -v
```

The tests use a fake API, so they run offline.

## License

MIT
