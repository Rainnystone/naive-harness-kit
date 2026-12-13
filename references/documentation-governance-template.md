# Documentation Governance Template

## Purpose

Use this template to create `documentation-governance.md`, the workspace contract for the selected workflow, active documentation, loading, and archive transitions. Production routes belong in `coding-agent-guide.md`, task sizing in `implementation-planning.md`, worker rules in `worker-policy.md`, and recovery rules in `execution-recovery.md`.

## Template Contract

- Final file hard limit: 100 lines. There is no minimum.
- Replace examples with real workspace paths and remove all template guidance.
- Keep durable rules and current document surfaces. Active status and archive rows belong in their own records.
- Name this file from canonical instructions with a backticked literal path. Never use a Claude `@` import for it.

## Required Final Shape

Start with `# Documentation Governance`, then use the following second-level headings in order.

### Document Roles

Record exactly one active line, `Workflow: Matt` or `Workflow: Superpowers`, for the workspace default confirmed by routing. Keep workstream ownership in its plan or tracker. A changed default applies to the next workstream. Manual adoption belongs in the current run, outside this file.

Define the canonical instruction source, `coding-agent-guide.md`, `implementation-planning.md`, `worker-policy.md`, `execution-recovery.md`, this governance companion, and configured active and archive surfaces. State that companion paths load on demand. A thin `CLAUDE.md` may import canonical `AGENTS.md`; use literal paths for the companions.

### Active Documentation Surfaces

Map active specs, plans, trackers and recovery records by purpose. Give each workstream a route to its authoritative plan and ledger or tracker, including untracked paths or remote identities. List root tracking only when needed and present.

For configured Matt capabilities, identify relevant `docs/agents/issue-tracker.md`, `docs/agents/domain.md`, and optional `docs/agents/triage-labels.md`. Domain docs and ADRs are created when actual content warrants them. Record a legacy domain file only when its content confirms the role.

### Workspace and Document Map

Map instruction, routing, active documentation, optional tracking, and existing archive paths. State the archive condition for the selected workflow. Keep production modules in the coding route.

### Lifecycle Rules

- Keep all five companions active. To resume, match the goal to the original records and evidence. Continue unaccepted work with the same dependencies, approvals and recovery limits. Ask before migrating.
- Prefer current implementation, tests, and active docs. Start historical retrieval at `archive/README.md` when it exists.
- Upkeep may repair descriptions and links. File moves, removal, archive, and tracking resets belong to authorized transitions.

### Naming and Loading

- Use consistent, searchable names for specs and plans. Include the workstream identity in archive container names and tracking copies when making a copy.
- Load the smallest active context that safely answers the task. Load worker and recovery companions only under the conditions in canonical instructions.

### Archive Transition Invariants

Use `nhk-archive` for read-only checks or, with completion evidence and explicit approval, archiving the named workstream. A workstream keeps its owning workflow when the default changes. Matt indexes originals in place. Superpowers verifies copies and index before any move. Name the index and preserve shared materials.

### Project-Specific Exceptions

Include this optional final section only for a real exception. Name the genuine authorization for the exception.

## Final Check

- The final file meets the line limit, heading order, workflow marker, and applicable archive rules.
- Every documented surface exists or is explicitly conditional. Links and identities remain traceable.
- All five companions remain distinct, active, literal-path surfaces.
- The file contains only the workspace document map and durable governance rules.
