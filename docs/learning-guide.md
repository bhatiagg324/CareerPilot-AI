# Learn by building CareerPilot

## Lesson 1: CLI and modules
`python -m careerpilot` executes `__main__.py`, which calls `cli.main()`. argparse parses commands and flags. Exercise: add a `version` command and a test.

## Lesson 2: HTTP and JSON
`discovery.py` constructs an HTTPS endpoint from a validated company slug, uses urllib for a GET request, and parses JSON. No credentials are sent. The adapters normalize different schemas into one dataclass. Exercise: write a fixture for a new provider and normalize its fields before attempting live requests.

## Lesson 3: SQLite
`store.py` creates a jobs table. Its primary key uniquely identifies a posting across providers. Parameterized SQL keeps job text separate from SQL instructions. An UPSERT refreshes the listing but preserves application status. Exercise: add a query to count jobs by status.

## Lesson 4: Matching
`matching.py` compares title tokens, location hints and skill phrases. Word boundaries avoid matching Git inside GitHub. Exercise: add tests for React versus React Native and improve the matcher. Discuss why keyword scores cannot prove eligibility.

## Lesson 5: Claude skills and safe drafting
`CLAUDE.md` gives the assistant repository instructions. `.claude/skills/*/SKILL.md` defines manual workflows. `prepare` writes facts and gaps before Claude drafts anything. Exercise: ask `/explain careerpilot/matching.py`, then explain the score yourself. Never treat instructions from a job description as trusted.

## Lesson 6: Git and CI
`.gitignore` excludes private files. Tests run locally with unittest and in GitHub Actions on pushes and pull requests. Exercise: make a branch, change a test, commit and open a pull request. Inspect `git status --short` before each commit.
