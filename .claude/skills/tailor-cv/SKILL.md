---
name: tailor-cv
description: Draft a truthful job-specific CV and explain each change
disable-model-invocation: true
---

Use $ARGUMENTS as the job ID. Run `python3 -m careerpilot prepare` with that ID safely quoted. Read the resulting job.json, match.json and cv_facts.md plus the verified local profile. If evidence is incomplete, ask for missing facts. Create tailored_resume.md, cover_letter.md and cv_changes.md in that output folder. For each claim cite its source profile field in cv_changes.md. Preserve facts; do not invent metrics or add unverified skills. Request review. Explain the drafting decisions.
