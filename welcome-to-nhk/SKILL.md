---
name: welcome-to-nhk
description: Route NHK work when dependency readiness, instruction topology, foundation state, or lifecycle stage is unresolved.
---

# Welcome To NHK

Use this skill as the first-stop router. It selects `nhk-bootstrap`, `nhk-upkeep`, or `nhk-archive`; it does not perform those workflows itself.

## 1. Identify The Canonical Instruction Source

A valid thin import is a line whose trimmed content is exactly `@AGENTS.md` or `@./AGENTS.md`, outside fenced code, Markdown blockquotes, and comments. Mentions in prose, examples, quoted text, code fences, or comments do not count.

Claude `@` imports of any companion doc are not topology signals and are not valid NHK routing. Companion docs must be named by literal path and loaded only when the task requires them.

Apply this order:

1. Only `AGENTS.md` exists: it is canonical.
2. Only an ordinary `CLAUDE.md` exists: it is the standalone canonical source.
3. Both exist and `CLAUDE.md` contains a valid thin import: `AGENTS.md` is canonical and `CLAUDE.md` is its thin adapter. Do not ask which is active.
4. Only `CLAUDE.md` exists and it contains a valid thin import: this is a broken adapter. Ask whether to restore `AGENTS.md` or convert `CLAUDE.md` to standalone.
5. Both exist without a valid thin import: this is real ambiguity. Ask which source should be canonical and do not modify either file.
6. Neither exists: use environment and workspace signals only now. If they do not identify one format clearly, ask the user.

## 2. Identify The Workspace Default And Workstream Owner

Read the canonical instruction and `documentation-governance.md`. Under Document Roles, one active line trimmed to `Workflow: Matt` or `Workflow: Superpowers` selects the default for new work. Ignore fences, blockquotes and comments. Honor explicit changes for new work only.

- **Existing work.** Resolve ownership from the actual records. Match “continue A” to A’s goal, progress and acceptance evidence in the Matt tracker (including untracked tickets or remote IDs) or Superpowers plan and ledger. Only one workflow owns implementation and task tracking. Directory names, installed plugins and shared tools are clues only. A glossary by itself does not identify the workflow.
- Follow relevant links first, including the archive index for moved records. If records genuinely conflict, show the difference and ask which governs. If missing, seek the original location. Pause only dependent actions. Never start a replacement under the default.
- Resume the original execution method at the next unblocked, unaccepted item. Carry over dependencies, approvals, task and gap counts, diagnosis, clarification, recovery and stop state. Migration requires a separate explicit decision.
- For a missing, duplicate or malformed marker, reuse a confirmed choice or an unambiguous established workflow. Ask once only if needed for this operation, recommending Matt for new projects. Bootstrap or upkeep records the resolved default.

## 3. Check The Foundation And Select The Lifecycle Route

Check the five stable companions:

- `coding-agent-guide.md`
- `implementation-planning.md`
- `worker-policy.md`
- `execution-recovery.md`
- `documentation-governance.md`

For a Superpowers workspace default, also require `archive/` and `archive/README.md` as the legacy archive foundation. With a Matt default, an absent archive directory or index is normal until the first explicitly approved archive. Record any existing archive surfaces in the handoff.

For an archive readiness or verification question, select `nhk-archive` using the workflow identified from the records, even if its marker is missing or stale. Keep that choice in the handoff. If a missing prerequisite prevents the assessment, report it and stop. Leave bootstrap, upkeep and all writes for a separate request.

For other requests, select a route in this order:

1. Route to `nhk-bootstrap` when the canonical instruction or a required foundation surface is missing or needs the approved topology repair. Complete bootstrap and reroute any outstanding intent.
2. Route to `nhk-upkeep` to record a newly resolved or changed workspace default or repair its marker in otherwise complete governance. Preserve any explicit archive approval for the named workstream and reroute that intent after the marker is recorded.
3. Route to `nhk-archive` when the user approves archiving a named workstream or asks to retry that transition.
4. Route to `nhk-upkeep` when the user requests upkeep, after an NHK update needs workspace reconciliation, when current NHK work requires repository setup for Matt in an otherwise complete workspace, or when workspace descriptions or existing archive links may have drifted.
5. Otherwise, select `ready`, report the foundation status and return the request to the owning workflow for execution.

## 4. Check Capability Readiness

Check only capabilities required by the selected route and workstream. Use the owner's actual skills for workflow actions. Check `planning-with-files` only for tracking needs the authoritative records cannot meet. Document maintenance and archive retrieval need no unrelated execution skills. Archive requires tracker access only to retrieve missing completion or identity evidence. If both and the canonical URL are confirmed, report any remote access limit during verification.

- Verify the session entrypoint. Use callable skills directly. If an installed skill requires user selection, explain the effect and name the exact entrypoint. Reuse an explicit selection for this work or request it once. Never reinstall for this reason.
- A cached file alone proves no access. For an unavailable capability, use `../references/dependency-setup.md` for install, enable, or explicit current-run adoption. Pause only affected actions.
- Adoption permits manual conventions for this NHK run only. Carry the adopted state in the handoff and have the delivering skill report it as manual use of a missing dependency. Record the workspace workflow separately from capability readiness. Never persist adoption or treat it as installation.

## Router Handoff

After every decision above is resolved, return one compact handoff with exactly these fields:

- **Workflow** — the workspace default and the current workstream owner if different
- **Dependencies** — required capabilities callable directly, explicitly selected, enabled or adopted for this run
- **Instruction** — the canonical source and standalone/thin topology
- **Foundation** — required surfaces present or missing and the state of the archive surfaces
- **Route** — `bootstrap`, `upkeep`, `archive`, or `ready`

The handoff exists only in conversation for the current workspace and current NHK run. Do not write it to a file or reuse it after its workflow selection, capability state, instruction topology, foundation state, lifecycle intent, or workspace changes. If a human choice remains unresolved, withhold that handoff. Continue independent authorized work separately.

Hand off only after all five fields are accurate. Do not implement another NHK skill inside this router.

When maintaining or evaluating NHK itself, read `../references/validation-scenarios.md`. Do not load that maintainer reference during ordinary workspace routing.
