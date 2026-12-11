# CareerPilot AI — v0.1

Local-first job discovery and career learning assistant, with optional Claude Code skills. Python 3.10+, standard library only. No API keys, dependencies or model downloads required for CLI features.

## Start on macOS

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m careerpilot init
python -m unittest discover -s tests -v
python -m careerpilot demo
python -m careerpilot list --all
python -m careerpilot prepare demo:1
```

Edit `profile/profile.local.json` with verified facts; projects use objects with `name` and `description`. Edit `config/boards.local.json` with boards from official company careers sites. The example board slugs are starting points, not a promise of live openings or eligibility. Then run:

```sh
python -m careerpilot discover
python -m careerpilot list
python -m careerpilot show 'provider:company:job-id'
python -m careerpilot prepare 'provider:company:job-id'
```

Replace the example ID with an actual ID from the list. The `demo:` IDs are fictional. Discovery caches listings: verify availability on the official page before applying; old rows are not automatically expired. Each board is fetched once per run; avoid frequent polling. Greenhouse and Lever adapters are tested with fixtures, not live feeds in the build environment.

## Claude Code (optional)

If your Claude account has access to Claude Code, start `claude` in this repository. Use `/find-jobs`, `/analyze-job JOB_ID`, `/tailor-cv JOB_ID`, `/learn TOPIC`, `/explain MODULE`, `/apply JOB_ID` or `/status`. These are custom skills. They consume your account's model allowance; this project does not grant free Claude Code access or bypass quotas. You can also use the CLI alone.

`/tailor-cv` asks Claude to produce local Markdown drafts based on verified profile facts. The CLI generates evidence and learning checklists, not AI-written CVs or PDFs by itself. Review all drafts before using them. `/apply` is a manual review workflow, not an automatic submission tool.

## Design

Public JSON -> normalized Job -> SQLite upsert -> keyword matching -> review pack -> optional Claude drafting and tutoring -> manual application -> local status.

The score weights title match (40), location keyword hint (15) and verified skill coverage (45). It does not detect visa restrictions, seniority, required vs optional skills or actual ATS scores. It is a ranking aid, not a hiring probability. See `docs/learning-guide.md`.

Personal files are ignored by Git. Check `git status` before committing. Do not share your local profile or output folder. Job descriptions are untrusted external data.

## Roadmap

- v0.2: verified resume import, richer eligibility analysis and PDF/DOCX generation.
- v0.3: authorized browser form filling, review and explicit approval, submission receipts.
- v0.4: dashboard and local scheduling.

## References

- https://docs.greenhouse.io/job-board.html
- https://github.com/lever/postings-api
- https://code.claude.com/docs/en/skills
