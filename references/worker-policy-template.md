# Worker Policy Template

## Purpose

Use this template to create `worker-policy.md`, the on-demand dispatch and review contract for Codex and Claude workers.

This companion owns worker configuration and orchestration detail. Canonical startup instructions keep only the conditional route to this file.

## Template Contract

- Final file hard limit: 100 lines. Source-template hard limit: 140 lines. There is no minimum.
- Replace template guidance with the rules below and remove every prompt or placeholder.
- Keep common dispatch, review, and tier rules together; read only those sections and the current platform section for an orchestration run.
- Name this file from canonical instructions with a backticked literal path. Never use a Claude `@` import.
- Preserve explicit human budgets and authorizations. Availability does not expand capability authority.

- Capability Tiers defines ordinary worker permissions. Platform sections own configurations and platform-specific routes.

Legacy tier migration replaces former Codex and Claude Bands and outdated Codex defaults, including retired Terra, GPT-6.1 Sol, GPT-6 Astra and GPT-6.2 Astra. Restore the current tier options and remove Ultra and Persistent permissions. Keep a verified exception only if its role and preset still match an originally approved ordinary tier. Never transfer approval across tiers or presets. Sol approved only for `deep` cannot move to `standard` or authorize Astra.

For missing evidence, expired or ambiguous decisions, retired presets, or other conflicts, retain the evidence and suspend only the affected exception. Report the conflict for a human decision and continue independent work. Leave valid records unchanged on repeat checks.

Legacy routing migration: map `module-implementation` to `task-implementation` and `initial-module-review` to `initial-task-review` only when the record still identifies the same single task, scope, and confirmed approval. Preserve its target, scope, preset, and approval evidence. If a former module splits into several tasks or the mapping is ambiguous, record an unresolved conflict and request a human decision; never copy its authorization across the new tasks. These migrations are generation guidance, not extra runtime routes.

Optional exception illustration (generation guidance, not an actual approval): after confirming an existing decision, replace this synthetic record with its real target, scope, role, preset, and evidence. Omit records when no such decision exists.

```md
- Human routing exception: {"target":"billing-task","scope":"src/billing/","role":"initial-task-review","preset":"GPT-6.2 Sol xhigh","approval":"decisions/billing.md#sol-review"}
```

The record must be one complete JSON object with unique keys and no trailing prose. Use a stable target identifier of up to 80 letters/digits/underscores/hyphens; literal path components may also contain spaces and dots. Unicode names are supported. Keep one record per target/scope/role, reject blanket targets (`all`, `any`, `global`, `default`, `current`, or their prefixed forms; also bare `project`, `workspace`, or `session`), and retain all normal clauses and catalogs.

## Required Final Shape

Start with `# Worker Policy`, then use exactly these second-level headings in order.

### Dispatch Contract

- In SDD, start a fresh implementer context for each atomic task or qualifying mechanical batch; preserve the chosen native workflow when SDD is not selected.
- Low-risk implementation requires clear behavior and interfaces, an established approach, reliable verification, and bounded local impact. Security, data integrity, or hidden cross-task risks require a judgment role even when the code is short.
- Optimize total delivery cost across planning, context handoff, implementation, review, and rework; do not impose model-use quotas.
- Choose capability from the remaining difficulty and impact; architecture labels and fix rounds 4-5 do not automatically select a stronger tier.
- Authorization comes from the allowed tier for the packet, not the main thread's current model or effort. Explicit user budgets still bind.
- Select an explicitly runtime-supported model and effort; never inherit a top preset silently.
- Prefer the original implementer for ordinary fixes and the original independent reviewer for scoped re-review. A lower-cost permission never requires changing worker or model.
- Use a new cheaper worker only when a self-contained repair handoff makes total overhead worthwhile; batch suitable findings into one repair packet.
- Handoff uses the task brief, report, and fixed diff. State objective, scope, read/write authority, acceptance, verification, forbidden actions, expected return, selected configuration, and binding interfaces and constraints.
- Recursive delegation needs separate human authorization for a named packet.
- Keep Superpowers SDD implementers sequential. Parallel read-only work requires independent ownership, state, artifacts, services and verification resources.
- In Matt `implement-spec` only, independent ready tickets may run concurrently if the runtime isolates writes, state, artifacts, services and verification resources. Follow the Matt execution rules in `implementation-planning.md`.
- Check runtime progress and lifecycle. A timeout alone is not a blocker and does not require a nonexistent close tool.
- The main thread owns integration, cross-task verification, recovery decisions, and the final result.
- Verify worker reports against the request, actual changes and test results. Finish omitted work through the selected workflow.
- Count fixes after failed acceptance checks as repair rounds. Initial TDD work uses none. Respect approval gates, recovery limits and user stop requests.

### Review Gates

- In SDD, every atomic task or qualifying mechanical batch gets one independent read-only reviewer with separate spec-compliance and task-quality verdicts. Both must pass; self-review is not a substitute.
- In Superpowers, internal task steps do not dispatch separate reviewers. Its inline execution retains task verification and one independent whole-change final review, without per-task subagent reviews.
- In Superpowers, use the upstream task-reviewer, re-review, and final-review prompts. Do not maintain copied NHK review prompts.
- Pin BASE and HEAD. Resolve invalid revisions or an empty change before dispatch. Give reviewers identical snapshots, binding constraints, the report and test evidence.
- Matt reviews changes from the merge base. For work in progress, include staged and unstaged edits plus in-scope untracked file contents.
- Check claims against the diff and test output. Skipped or unrun checks never pass.
- A scoped re-review checks prior findings and regressions from the fix. The main thread resolves every cannot-verify item before completion.
- A passed SDD task review may satisfy final review only for a single-task non-complex plan covering all requirements, changes, and verification evidence at identical final scope and fixed version.
- Recheck scope, snapshot and evidence before acceptance. If any changed, discard stale approvals, repeat affected checks and reviews, and reassess consolidation.
- All other Superpowers plans, including multi-task and complex plans, retain one whole-change final review. Its final review allows at most one concentrated fix wave and one scoped re-review.
- Superpowers review consolidation never resets or extends task or acceptance-gap repair counts, execution recovery, or final fix-wave bounds.
- Matt’s `code-review` runs independent read-only Standards and Spec reviewers in parallel. Use fresh contexts and separate reports.
- Skip the Spec reviewer only when a standalone review lacks a spec. Then mark Spec unassessed and withhold whole-spec approval.

### Capability Tiers

- Route each ordinary worker packet to one tier: `light`, `standard`, `deep`, or `audit`. Tiers determine permission; the platform section maps them to configurations, and there is no mandatory `light` trial.
- `light`: small mechanical or standard tasks meeting the low-risk implementation condition, plus local fixes and scoped re-reviews whose cause, intended behavior, approach, impact, and verification are clear without design or cross-task judgment. The plan need not supply complete implementation code; `light` never performs an initial task review.
- `standard`: the default for ordinary implementation, local design, integration, debugging, independent investigation, and initial task reviews.
- Before selecting `deep`, check packet size, interfaces, and context; repair these first. Load `implementation-planning.md` if the plan needs material revision.
- `deep`: a concrete reasoning difficulty remaining after those checks, or demonstrated `standard` capability limits. State that difficulty in one sentence in the existing brief; a known hard task may start here without a failed lower-tier trial.
- A review uses `deep` when the review itself meets that difficulty condition; assess review difficulty separately from implementation.
- `audit` is read-only and covers complex whole-change final review and independent diagnosis when the platform routes diagnosis to that tier.
- Other whole-change final reviews use `deep`.
- First classify failures as scope, context, environment, verification, or capability. Escalate one tier only for demonstrated capability limits of a correctly sized packet; failure count alone is not a reason to escalate.
- `deep` is the ordinary ceiling: non-convergence there enters execution recovery; earlier stagnation or the five-round bound also triggers reassessment. Model changes never reset counts.
- Small line count or a review finding alone does not qualify a fix for `light`. Keep judgment and integration with the original task owner or select `standard` or `deep` under the difficulty rules.
- Select post-review fixes and re-reviews by these repair rules. “Most capable upstream” means most capable within the task's authorization.
- Report configuration unavailability as availability; it never authorizes another tier, an older model, or the `audit` configuration as fallback.

### Codex Routing

- Every fresh Codex worker uses `fork_turns: none` and receives a self-contained brief, required files, and binding global constraints.
- Name the role, tier, model and effort. Report missing settings without inheriting or switching presets.
- Worker model IDs are `gpt-6.2-sol` and `gpt-6.3-astra`. UI Extra High maps to `xhigh`.
- `light`: GPT-6.2 Sol xhigh.
- `standard`: GPT-6.3 Astra high; GPT-6.2 Sol xhigh.
- `deep`: GPT-6.3 Astra xhigh.
- `audit`: GPT-6.3 Astra xhigh.
- For `standard`, default to GPT-6.3 Astra high. Choose GPT-6.2 Sol xhigh when the worker is likely to need a large amount of context at once or an explicit cost limit favors Sol.
- Use default context settings. Narrow oversized handoffs first. Keep the required tier. Repository size alone never selects Sol.
- Use GPT-6.3 Astra max (`gpt-6.3-astra`) only for the read-only independent consultation defined in `execution-recovery.md`. Its trigger and existing authorization cover one fresh-context dispatch, shared with recovery diagnosis.
- The independent consultation grants no authority to implement, fix, review, substitute for an unavailable worker, or delegate recursively.
- Never automatically dispatch Ultra or Persistent.
- A qualifying mechanical batch may use runtime-supported Luna only if the human explicitly names Luna for that batch in the current run. Never use Luna for automatic dispatch, review, recovery, or fallback. Keep that permission out of persistent routing records.

- Preserve an existing human routing exception only as an active `Human routing exception:` JSON bullet in Codex Routing with exactly `target`, `scope`, `role`, `preset`, and `approval` string fields.
- The target names one task or qualifying mechanical batch; scope is a non-root repository-relative path without wildcards or traversal. Role is `task-implementation`, `initial-task-review`, `local-fix`, or `scoped-re-review`.
- Choose the task's permitted tier first. Initial reviews exclude the `light` tier. Exceptions apply only to `light`, `standard`, or `deep`.
- Verify the original decision at its Markdown anchor or HTTPS fragment. Apply the preset only if listed for that tier and approved for this target, scope, role, and tier.
- Only the matched preset changes. Preserve worker class, review gates, budgets, read-only `audit`, and recursion limits. Never make an exception a project or session default.

### Claude Routing

- Claude workers run Opus, except that `nhk-light` runs Haiku. When `.claude/agents/nhk-*.md` definitions exist, dispatch through them and omit the per-invocation model so each definition stays authoritative.
- Without those definitions, pass `model: opus` on every dispatch; the worker then runs at session effort, as the human chose when declining them.
- The definitions alone carry model and effort. Map tiers to definitions: `light` uses `nhk-light`, `standard` uses `nhk-standard`, `deep` uses `nhk-deep`, and `audit` uses the read-only `nhk-audit`.
- When delegation is optional, delegate only independent work exceeding a handful of tool calls. Use one worker when one suffices.
- A worker report with open acceptance items and no named blocker is a report, not completion: continue that worker with the open items, at most twice. Continuations are not repair rounds; afterwards classify the failure.
- Dispatch independent diagnosis to a resumable worker: `nhk-audit`, or without definitions a general-purpose agent with `model: opus`; never the one-shot Explore or Plan agents. Record its agent ID with the diagnostic use. After a failed `deep` implementation, this route may be used directly when the diagnosis trigger applies.
- Never continue a diagnostic worker for open items. Its only continuation is the one recovery clarification, sent with SendMessage to the recorded worker; if that worker cannot be resumed, the clarification lapses and no fresh worker replaces it.
- Use Fable only when the human explicitly chooses or approves it for the main thread.
- Built-in agents also receive `model: opus` explicitly, so Fable is never inherited.

## Final Check

- The generated file is at most 100 lines and uses the five required headings in order.
- Common sections and the current platform route are sufficient for every dispatch and review decision.
- Tier permissions, exact presets, workflow-native review gates, the read-only `audit` tier, the Codex consultation, and recursion approval retain their separate meanings.
- Claude Routing names tiers and definitions only; effort values live in the agent definitions built from `claude-agents-template.md`.
- No template prompt, placeholder, project map, active status, or copied upstream review prompt remains.
