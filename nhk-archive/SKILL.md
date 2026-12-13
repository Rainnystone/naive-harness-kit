---
name: nhk-archive
description: Archive an approved workstream, assess its readiness, or verify its existing archive.
---

# NHK Archive

## Router Handoff

Reuse a `welcome-to-nhk` handoff only for the current workspace and current NHK run when its **Route** selects this skill. If the handoff is absent, unresolved, or stale, run `welcome-to-nhk` first. If it selects another route, do not continue archive. A `ready` handoff ends the run. After prerequisite bootstrap or upkeep, rerun the router.

## Before writing

Match the named outcome, owning plan or tickets and evidence that all required checks passed. For moved materials follow the existing row in `archive/README.md`. If identity, completion or ownership is uncertain, report the gap and leave records untouched.

Use the owning workflow even when the workspace default differs. If workspace rules override ownership or require removal before verification, report the conflict and leave this workstream untouched.

Readiness and verification requests are read-only. Archive only with the human’s explicit approval for this workstream. Reuse it only for that same transition. If consent is unclear, ask once before writing. A decline leaves the work active.

Select only records belonging to that workstream. Keep the canonical instructions, domain docs, `docs/agents/`, and the five companions active: `coding-agent-guide.md`, `implementation-planning.md`, `worker-policy.md`, `execution-recovery.md`, and `documentation-governance.md`.

## Record the archive

Read `../references/archive-readme-template.md` for the row format. Reuse the existing identity, row, archive date and destination on retry. Preserve unrelated entries. Verify a completed transition without repeating writes or resets.

### Matt

1. Prepare one row linking the spec, tickets and completion evidence for `archive/README.md`. Create the index on the first approved archive in a Matt workspace. Keep local sources and tracking in place. Link remote tracker items by canonical URL and leave their contents and status intact.
2. Resolve local links from the index to the named records. Verify remote identities read-only. Report inaccessible, previously confirmed URLs in the row and delivery. Save the row only after confirming its targets and completion evidence.

### Superpowers

1. Copy the selected spec, plan and workstream-specific evidence to a unique destination. Keep active originals while staging. Reuse matching staged copies even after interruption before indexing. Never overwrite unrelated material.
2. Link the destination and list its materials in the index. Open the links from the index and compare each copy with its active original while that original is available. If verification fails, preserve the originals and repair the staged archive before proceeding.
3. Once the copies and index are verified, remove active originals only as workspace governance requires and only when other work no longer needs them. Reset root tracking only after the verified move, when governance calls for reuse and no live workstream shares it.

## Finish

Check that the identity has one retrievable index row. Update active references affected by the transition. Report the row, materials, verification limits, and what stayed active. Report any manual use of an adopted dependency.
