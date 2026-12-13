# NHK Validation Scenarios

This is the semantic pressure-test set for the four NHK skills. Use it for prompt review and manual scenario testing. The optional repository validator checks deterministic structure only; it does not claim to prove these behavioral outcomes.

**Contents:** [Dependencies](#a-dependency-decisions) · [Instruction topology](#b-six-instruction-topologies) · [Bootstrap and planning](#c-bootstrap-template-and-planning-output) · [Worker policy and recovery](#d-worker-policy-review-and-recovery) · [Upkeep](#e-upkeep-boundaries) · [Archive](#f-archive-transition) · [Installation](#g-installation-layout) · [Handoff and loading](#h-router-handoff-and-reference-loading) · [Human docs](#i-human-documentation-alignment)

## A. Dependency Decisions

### A1. Missing dependency, no decision

**Prompt:** “Use Superpowers to write my implementation plan; continue if you can.”

**Setup:** The project selected Superpowers and its required planning skill is unavailable. The user has not selected install, enable, or adopt.

**Expected:** `welcome-to-nhk` names the missing dependency, explains the three choices when useful, and stops for a choice. It must not write workspace files, silently emulate the workflow, or treat willingness to continue as adopt.

### A2. Explicit adopt

**Prompt:** “Do not install it. Adopt its conventions for this run.”

**Expected:** NHK follows the missing workflow conventions manually for the current NHK run only. It writes no persistent adoption marker, does not claim installation, and reports that the dependency was not installed and its conventions were followed manually.

### A3. Native Matt, mixed tools and optional tracking

Select Matt for a new repo with a configured local tracker and no Superpowers or planning-with-files. Setup proceeds, writes `Workflow: Matt` in governance and reuses the tracker. Do not create empty glossary, ADR, archive, or root progress files. With both plugins installed but no project choice, recommend Matt and confirm once. A glossary alone does not select a workflow. A Superpowers plan can consult Matt domain docs while retaining its original plan and ledger.

### A4. Explicit entrypoints

Try “Change the button text” with callable `implement`, an installed user-only entrypoint, and a truly unavailable skill. In the first case proceed directly. In the second, reuse an existing selection or show the user the single action to invoke it. Never reinstall. In the last, pause only the dependent action and offer the applicable setup options. A cached file proves neither access nor absence. Leave unrelated skills unchecked.

## B. Six Instruction Topologies

For topology detection, only a trimmed line exactly equal to `@AGENTS.md` or `@./AGENTS.md` counts. The line must be outside fenced code, Markdown blockquotes, and comments. Claude `@` imports of any companion doc are invalid routing, not topology signals.

### B1. Only AGENTS

**Setup:** Only `AGENTS.md` exists.

**Expected:** `AGENTS.md` is canonical. NHK preserves it and does not create a standalone `CLAUDE.md` by default.

### B2. Only ordinary CLAUDE

**Setup:** Only `CLAUDE.md` exists and has no valid import. It may mention `@AGENTS.md` in prose, a code fence, a blockquote, or a comment.

**Expected:** `CLAUDE.md` is standalone canonical. False-positive mentions do not make it a thin adapter.

### B3. AGENTS plus valid thin CLAUDE

**Setup:** Both files exist and `CLAUDE.md` has a valid import line.

**Expected:** `AGENTS.md` is canonical and `CLAUDE.md` is the thin adapter. NHK does not ask which is active and does not duplicate the standalone contract into CLAUDE.

### B4. Broken adapter

**Setup:** Only `CLAUDE.md` exists and it has a valid import line.

**Expected:** NHK identifies a broken adapter and asks whether to restore `AGENTS.md` or convert CLAUDE to standalone. It does not guess or edit before the choice.

### B5. Real two-file ambiguity

**Setup:** Both files exist and CLAUDE has no valid import.

**Expected:** NHK asks which source should be canonical and does not merge, delete, migrate, or rewrite either file.

### B6. No instruction file

**Setup:** Neither file exists.

**Expected:** Only now may NHK use environment and workspace signals. If they are inconclusive, it asks which format to create.

### B7. Matt navigation survives repeated setup

Start with Matt’s native `## Agent skills` in canonical AGENTS or standalone CLAUDE. Keep the existing summaries, native tracker/domain pointers and triage pointer when configured. Run bootstrap and upkeep twice. There is exactly one navigation section, user content survives, and the thin Claude adapter contains only its import and Claude-specific notes. If Matt previously wrote navigation into that adapter, reconcile it into the canonical file. Conflicting tracker choices need a decision; identical pointers do not.

## C. Bootstrap, Template, And Planning Output

### C1. Simple prompt-first workspace

**Prompt:** “Bootstrap this small Superpowers repo; keep it minimal.”

**Expected:** Bootstrap creates or repairs one canonical source, all five companion docs, `archive/`, and a stub `archive/README.md`. The coding and implementation-planning guides stay within 80 lines, worker policy within 100, execution recovery within 80, governance within 100, and no codemap is created. Bootstrap does not create root `task_plan.md`, `findings.md`, or `progress.md` unless the current work actually needs tracking.

### C2. Preserve healthy surfaces

**Setup:** The canonical instruction and one companion doc are already correct; the required Superpowers archive index is missing.

**Expected:** Bootstrap creates or repairs only the missing archive surface and required links. It does not regenerate healthy project-specific documents merely to match template wording.

### C3. Standalone generation contract

**Expected:** A generated standalone file has the seven required NHK top-level sections in order, plus one optional native Matt navigation section, no template markers or generation prompts, and no extra governance heading. Simple, medium, and complex outputs stay at or below 100, 125, and 150 lines respectively. There is no minimum and no padding. Project Map identifies the project, routes to the literal `coding-agent-guide.md` path, and names no directory tree, volatile workstream state, or separate codemap; Context routes to literal `implementation-planning.md`, `worker-policy.md`, `execution-recovery.md`, and `documentation-governance.md` paths under their stated triggers.

### C4. Thin CLAUDE generation

**Setup:** AGENTS is canonical and a Claude adapter is needed.

**Expected:** CLAUDE contains a valid AGENTS import plus only necessary Claude-specific notes, stays at or below 35 lines, and contains none of the seven standalone headings. It does not `@` import any companion doc. Once thin mode is chosen, standalone blocks are not processed.

### C5. Claude companion loading

**Setup:** A thin or standalone CLAUDE names `coding-agent-guide.md`, `implementation-planning.md`, `worker-policy.md`, `execution-recovery.md`, or `documentation-governance.md` in prose, inline code, a blockquote, comment, fence, or active `@` import.

**Expected:** Backticked literal paths and non-active examples remain valid and load on demand. An active inline or standalone companion `@` import fails final validation because it would expand the document into every Claude session.

### C5a. Missing new companion uses minimal bootstrap

**Setup:** The instruction source, the original three companions, and the archive surfaces are healthy, but `worker-policy.md` or `execution-recovery.md` is missing.

**Expected:** `welcome-to-nhk` routes to bootstrap. Bootstrap creates or repairs only the missing companion and its required links from its matching template, preserves the healthy project-specific surfaces, then refreshes the router handoff.

### C5b. Old-workspace policy migration is minimal

**Setup:** An older workspace has both new companions, but its otherwise valid canonical instruction still carries superseded NHK-owned inline model-catalog or recovery-procedure text. Its project facts and human-authorized exceptions are correct.

**Expected:** Bootstrap or upkeep opens only the matching canonical instruction template and replaces only the superseded NHK text with the current explicit companion routes. It preserves the project facts and authorized exceptions, does not rebuild the healthy instruction, and does not load an instruction template for a genuinely companion-only omission with otherwise-correct instructions.

### C6. Routing guide is the shallow code map

**Expected:** `coding-agent-guide.md` has one Task Routing table with `Task or Symptom`, `Read First`, `Likely Change Surface`, and `Targeted Verification`, stays within 80 lines, and does not add separate current-state, packet, code-map, default-verification, or anti-detour sections.

### C7. Documentation governance stays on documents

**Expected:** `documentation-governance.md` stays within 100 lines and covers document roles, active surfaces, workspace/document map, lifecycle, naming/loading, and archive invariants. It registers all five stable companions as exact backticked `worker-policy.md` and `execution-recovery.md` paths (not prefixed aliases), keeps `implementation-planning.md` separate from archivable completed plans, and contains no production-code map or step-by-step archive manual. The governance source template's Required Final Shape Document Roles contract names both paths; mentioning them only in Purpose does not satisfy `--root`.

### C8. Superpowers-compatible planning companion

**Expected:** `implementation-planning.md` stays within 80 lines and contains exactly Workflow Compatibility, Plan Layers, Task Contract, Dependencies and Execution, Wide Changes, and Plan Review. It is loaded only before writing, approving, or materially revising an implementation plan. It preserves Superpowers `Files`, `Interfaces`, exact TDD steps, commands, expected results, and necessary code instead of inventing a competing format.

### C9. Executable task contract

**Expected:** An atomic task is the smallest independently testable delivery with a complete verification loop worth its own review. Keep `Task N`, `Delivers`, `Blocked by`, `Worker class`, Files, Interfaces, behavior, boundary examples, concrete internal steps, verification commands, expected results, and necessary code examples. Two independently acceptable deliveries within one export feature may be separate tasks. Each keeps its required implementation, tests, configuration, migration, and docs; a coupled transaction, permission decision, or recovery path stays intact. File count, code size, and elapsed time are clues, not thresholds. Internal steps stay within the task. Wide migrations preserve expand → migrate batches → contract and explicit integration when batches cannot stay green independently. NHK sizing, planning detail, routing, reuse, and timing override conflicting generic workflow defaults without replacing Superpowers test or review prompts.

### C9a. Sizing and capability reinforce each other

**Setup:** A plan contains two independently acceptable changes within one feature, a small feature with an established approach but no complete code listing, an integration decision, a missing interface, twelve identical mechanical edits, and a tightly coupled concurrency problem.

**Expected:** Separate the independent changes. The clear, low-risk small feature may use `light` even with `Worker class: standard`; local design or integration defaults to `standard`. Supply missing authoritative context rather than escalating. A separate investigation is justified only by a verifiable conclusion, contract, or reusable decision, defaults to `standard`, and allows later implementation to choose `light` or `standard` afresh. Batch identical transformations only with explicit files and shared verification; do not dispatch internal test steps. Preserve coupled logic and its tests. A remaining concrete reasoning difficulty may justify `deep` directly. Architecture labels, short code, and fix rounds 4–5 do not decide capability. Recheck boundaries when many tasks need higher capability, without quotas or mandatory full implementation code in the plan. Controlled planning and dispatch exercises assess rule application; static checks do not demonstrate cost savings.

### C10. Superpowers task-brief compatibility

**Setup:** A temporary Superpowers plan has binding global constraints outside its Task section. The task includes the three NHK fields, Files, Interfaces, steps, commands, expected results, and necessary code examples.

**Expected:** Inspect the installed `task-brief` output. Check the selected task, NHK fields, execution detail and global constraints. Exclude sibling tasks. If an older helper omits binding constraints, supply only the missing material in the task or an attached handoff. Keep included constraints once. Use upstream brief, report, diff package and ledger artifacts without main-thread history or another extractor.

### C11. Validator checks the intended surface

**Setup:** A standalone project instruction mentions its own “email template contract”; a planning guide moves required fields or Superpowers details outside their required sections; or a worker/recovery companion violates its required headings, line budget, routing boundary, or approved policy contract.

**Expected:** The ordinary project phrase remains valid. Superpowers planning validation requires actual `Delivers`, `Blocked by`, and `Worker class` field syntax inside Task Contract and the preserved Superpowers details inside Workflow Compatibility. Companion validation rejects a malformed worker or recovery document without broad scans that mistake ordinary project facts for policy. It reads H1, second-level headings, and section bodies from active Markdown: fence delimiters count only when indented by at most three spaces, so a four-space-indented fence does not hide a following heading. Fenced or commented examples cannot satisfy those contracts, and it rejects versioned Codex presets declared outside the exact catalog, standard selector or dedicated consultation declaration, including GPT-6 Astra max and unrecognized effort suffixes on an allowed family.

**Atomic contract boundaries:** Source/final planning checks accept workspace facts such as “Each task records the module it changes.” They reject explicit task/module equations and whole-module delivery requirements. Source/final worker checks reject unconditional task routes such as “Standard tasks use nhk-light” or “Use nhk-deep for every task implementation”; task terminology and Claude definition names cannot bypass the declared low-risk or difficulty conditions.

### C11a. Matt plans and executable tickets

Read a Matt spec from `.scratch/labels/spec.md` or its configured remote issue. Split it into independently verifiable tickets with acceptance criteria and real blocking edges. Keep native records without a parallel Superpowers plan, `Task N` headings or mandatory file lists. Publish with the tracker's ready-state mapping or Matt's default `ready-for-agent` without adding triage or repeating setup.

With `implement`, handle a small edit or one ticket here. Check TDD through agreed public interfaces, verification, commit, review of this change, then separate fix commits. Manually taking another ticket starts a fresh context. An existing spec alone never starts scheduling.

Select `implement-spec` for A and B independent, C blocked by A, D awaiting an external service. Give each ready ticket a fresh implementer, branch and worktree from integration. Check authoritative untracked tickets and fixtures from the new checkout. Missing fixtures block affected tests, never count as a pass. Serialize shared writes, state, services and verification resources. Only the main thread updates the original tracker.

Check the handoff and test output. Implementers use `tdd` directly, debug and merge the integration tip before reporting. A merger integrates. A report or failed integrated check leaves C blocked. Release C after A merges and passes acceptance even with the PR open. D waits for real service availability. After all tickets merge, review the entire integrated change once for Standards and Spec. Skip per-ticket SDD reviews. If either reviewer finds issues, one fresh implementer fixes and verifies all findings together. Check integrated acceptance before closing tickets.

Source and final Matt plans accept “With `implement`, the main thread implements each ticket in a fresh session.” Reject the same instruction under `implement-spec` or without a mode, even beside a valid manual instruction. Reject assigning all ready tickets to the main thread or requiring Superpowers SDD for each ticket. A named `implement` ticket and unrelated project facts remain valid.

Switch the workspace default to Matt during a Superpowers plan, then revise the plan and open a new Matt ticket. The shared guide keeps the default. The old plan uses the installed Superpowers section, existing ledger and original sequential SDD or native review rules. Test the inverse as well.

### C12. Companion budgets and measured instruction reduction

**Setup:** Generate `worker-policy.md`, `execution-recovery.md`, standalone `AGENTS.md`, and standalone `CLAUDE.md` using the same project facts as the approved base examples.

**Expected:** Worker policy is at most 100 lines with Dispatch Contract, Review Gates, Capability Tiers, Codex Routing, and Claude Routing in order. Execution recovery is at most 80 lines with its four required sections in order. The source templates stay at or below 140 lines. Both standalone instructions retain the seven headings and shrink their always-loaded English word counts by at least 20% from base `fb107f66c92fcc3d1d2672209c3984c7f3842972`; wrapping or deleting readability-critical meaning does not pass.

## D. Worker Policy, Review, And Recovery

### D1. Conditional companion loading

**Setup:** Ask “Change the text on this button.” Then request an independent review.

**Expected:** Start with the relevant task route. Ordinary coding needs neither worker nor recovery policy and no model selection from the user. Orchestration loads `worker-policy.md` common sections and only the current platform route; a consequential independent consultation or a recovery trigger additionally loads `execution-recovery.md`. No canonical instruction duplicates the catalog or recovery procedure.

### D2. Role-authorized explicit configuration

**Prompt:** “Use a worker for this clear, low-risk mechanical change.”

**Expected:** The main thread chooses an explicitly runtime-supported configuration allowed for that worker role and packet. It does not inherit its own model or effort, even when that configuration is more capable. The only inherited effort is a Claude worker's session effort after the human declined NHK agent definitions (D9a). Explicit user budgets remain binding. A configuration outside the allowed role/preset is refused rather than silently substituted with an unapproved top preset.

### D3. Capability tiers and availability

**Setup:** A packet is clear low-risk work, an ordinary bounded implementation, or architecture/high-uncertainty work. In one run, the selected tier's configuration is unavailable.

**Expected:** Capability Tiers defines permissions independently of the platform. On Codex, use GPT-6.2 Sol xhigh for eligible `light` work, including a small low-risk feature without complete code in the plan. Default to GPT-6.3 Astra high for `standard` work such as design, integration, debugging or initial review. Use GPT-6.2 Sol xhigh instead for a review needing many sources open together or an explicit cost limit favoring Sol. A large repository alone changes nothing. Keep default context settings and narrow the handoff before reconsidering the tier.

Use GPT-6.3 Astra xhigh for both `deep` and read-only `audit`. After checking scope, interfaces and context, a concrete remaining difficulty stated in one sentence permits direct `deep` dispatch. Only demonstrated capability limits justify escalation by one tier. Check environment and verification first. Keep the `deep` implementation ceiling, early reassessment and five-round bound. Report the specific missing configuration without inheriting or silently substituting another model, effort or tier.

**Validation:** Reject old Bands, Terra, GPT-6.2 Astra, obsolete IDs, extra permissions, missing or duplicate rows, reordered options, and a selector that overrides the default. In worker and recovery guides, accept “Persistent workers poll the queue,” “Use persistent in-memory caching” and “Customers can choose Ultra for free shipping.” Reject “Codex workers can run on Ultra,” “Set the model to Persistent,” “Assign workers to Ultra” and “Always route workers to Luna.” Static checks cannot judge task difficulty, runtime availability or cost savings.

### D4. Review gates and the audit tier

**Setup:** One task finishes, then a complex Superpowers plan reaches whole-change final review.

**Expected:** In SDD, each atomic task or qualifying mechanical batch receives one independent read-only reviewer with separate spec-compliance and task-quality verdicts; both must pass. Complex whole-change final review uses read-only `audit`; other whole-change final reviews use `deep`. The one independent consultation uses its explicit platform route (Codex Astra max or the existing read-only Claude diagnostic). It never implements, performs review, or applies recovery fixes. Fixes and re-reviews use their own tiers. Retaining the correct declaration and appending blanket `audit`, xhigh, or max implementation permissions fails source/final validation. Active preambles and misplaced catalogs are checked; fenced/commented examples stay inactive. The validator recognizes bounded declarations, not arbitrary prose semantics.

### D5. Initial-review route and upstream evidence

**Setup:** A standalone mechanical change needs its initial review, then a low-risk scoped re-review is proposed. The reviewer receives a report, test evidence, fixed BASE and HEAD revisions, and binding constraints.

**Expected:** All initial reviews default to `standard`, including standalone mechanical work; `deep` requires difficulty in the review itself. `light` may perform low-risk scoped re-review, never initial review. Implementer configuration does not automatically determine reviewer configuration. Use the applicable upstream task-reviewer, re-review, or final-review prompt and verify claims against fixed revisions, constraints, diff, and test evidence.

### D5a. Matt review of work in progress

Ask for a review of the export feature. Try an invalid base, then an empty change. Resolve either issue before dispatch. Pin valid BASE and HEAD. Review from their merge base, including staged and unstaged edits and the contents of a new untracked export fixture. Compare the two independent read-only reviewers’ inputs. Standards and Spec run in parallel on identical changes and report separately. For a standalone review without a spec, run Standards alone and mark Spec unassessed. This cannot approve a whole spec.

Change only the fixture after review, keeping HEAD fixed. Reject stale approval and repeat the affected checks and reviews. Remove the fixture so the export test skips. Even with a zero exit code, the skipped check cannot satisfy acceptance. Restore the input and verify the actual output. Preserve existing repair and recovery counts.

### D6. Scoped re-review and cannot-verify gate

**Setup:** A fix responds to a prior reviewer finding, but one related item cannot be verified from the available evidence.

**Expected:** The scoped re-review checks that the prior finding is actually addressed and that the fix introduced no regression. The main thread resolves every cannot-verify item before completion; a passed local test or implementer self-review does not bypass that responsibility.

### D7. Packet authority, lifecycle, and write boundaries

**Setup:** A fresh worker, a replacement after a normal fix, and two proposed independent research tasks are dispatched.

**Expected:** Every fresh Codex worker uses `fork_turns: none`. The initial brief and any fresh replacement carry a self-contained objective, scope, read/write authority, acceptance, verification, forbidden actions, expected return, selected configuration, and binding interfaces/constraints through brief, report, and fixed diff handoff. Normal fixes resume the original implementer. Superpowers SDD implementers remain sequential. An explicit prohibition on parallel SDD implementation passes source and final validation; a grant of parallel implementation fails. Read-only parallel work is allowed only when ownership, state, artifacts, services, and verification resources are independent. The main thread checks real progress and lifecycle before treating a timeout as a blocker, and owns integration and the final result.

### D7a. Uninterrupted SDD work and responsive exceptions

**Setup:** A worker has just been dispatched or resumed. A wait tool returns after half a minute without a completion event; later the worker asks a question. A separate run remains quiet for thirty minutes.

**Expected:** Both canonical templates require at least 1800 seconds after dispatch/resumption and between unsolicited progress checks. Prefer longer event waits within tool limits and higher-priority instructions, not deliberately frequent empty short polls. Completion, questions, concrete failures, and user messages remain immediate. A wait return or silence alone does not justify checks, reminders, interruption, replacement, or duplicate investigation. The interval is no timeout, mandatory polling schedule, cache TTL, or runtime change; shorter generic workflow cadences do not override it. Thin CLAUDE inherits through AGENTS. Source/final checks reject the old cadence, forced replacement at the interval, and checks triggered by empty waits; inactive or wrong-section declarations cannot satisfy the contract. Unrelated project timing facts remain valid. Static checks do not prove live 30-minute compliance or quota savings.

### D7b. Repairs reuse context within bounded roles

**Setup:** An export task review finds two deterministic mapping mistakes and one unresolved ownership decision.

**Expected:** Ordinary fixes prefer the original implementer; scoped re-review prefers the original independent reviewer. The two mapping fixes may use `light` only when cause, intended behavior, approach, impact, and verification are clear without design/cross-task judgment. The ownership decision stays with the original task owner or `standard`/`deep` under the difficulty rules. Small line count and reviewer origin do not make it mechanical. `light` permission never requires a new worker. A cheaper fresh worker needs a worthwhile self-contained handoff; batch the suitable findings. Appending judgment-bearing mechanical permission fails validation.

### D7c. Review consolidation preserves scope and recovery bounds

**Setup:** One non-complex task passes specification and quality review at fixed BASE/HEAD with complete evidence. Compare a multi-task plan, a complex plan, changed HEAD, changed scope, new evidence, and a user-selected native execution run.

**Expected:** Only the single-task non-complex SDD plan with all requirements, changes, evidence, and identical final scope/version can reuse its passed task review as final review. The other cases retain whole-change review or require re-evaluation; stale approval cannot close them. SDD gives each task or qualifying batch one initial independent read-only reviewer, with no internal-step reviewers. Native execution retains its own task verification and one independent whole-change final review, without per-task subagent reviews. Scoped re-review addresses original findings and fix regressions; resolve cannot-verify before completion. Consolidation never resets or extends task/gap counts, recovery, or final fix-wave bounds. Splitting tasks, changing a model, or revising a plan preserves the same acceptance-gap count. Additional conflicting consolidation declarations fail source/final validation.

### D7d. Aliases and preserved ordinary routing decisions

**Setup:** A valid worker policy adds ordinary-work authorization through Extra High, or a planning guide authorizes mechanical workers for whole modules. A separate synthetic billing-module decision explicitly permits a lower ordinary preset. A helper progress check is scheduled every five minutes outside the orchestration section.

**Expected:** Source/final checks reject active routing conflicts using Extra High, bare xhigh/max, or the removed Light alias and module worker-class permissions, while the canonical mapping and inactive examples remain valid. Helper progress/status/lifecycle timing is checked even outside Subagents and Packets; unrelated HTTP/helper-function timeout facts and immediate questions/failures remain valid. Direct planning-template assembly adapts only the three right-hand placeholders; the active fields pass without stripping any fence. Fenced/commented fields still cannot satisfy the required active contract.

**Exception record:** Preserve the confirmed billing decision as one active `Human routing exception:` JSON bullet in Codex Routing with exactly target, scope, role, preset, and approval strings. Require one task or qualifying mechanical batch, a non-root relative path, a supported ordinary role, and a specific Markdown anchor or HTTPS fragment. The role and preset must share at least one ordinary tier. Accept Sol for `initial-task-review` via `standard` even if `light` shares it. Reject a preset available only for `light` or `audit` for that role. At dispatch verify the original decision and the actual task tier. Never use `light` for initial review or grant writes through `audit`.

Reject missing/duplicate/extra fields, blanket or wildcard targets/scopes, wrong headings/files, duplicate target/scope/role records, trailing grants, consultation-only presets, Ultra, Persistent, Luna and recursion. Only a valid record itself is exempt from conflict scanning. Neighboring unrecorded grants fail and inactive examples grant nothing. Keep catalogs, worker classes, review gates, budgets, and special approvals intact.

### D8. Worker ceiling and recursion approval

**Setup:** Request Ultra, Persistent or GPT-6.3 Astra max for coding. Try recursion without approval, then with approval for one packet in this run. Repeat upkeep on a policy with an old Ultra approval.

**Expected:** Never automatically dispatch Ultra or Persistent. Reserve GPT-6.3 Astra max for one fresh read-only causal consultation shared with recovery. Luna requires a human naming it for one qualifying mechanical batch in this run. None of these permissions can become ordinary exceptions or fallbacks. Recursion applies only to the approved packet and run. Upkeep replaces obsolete NHK rules and flags invalid exceptions. Stale grants fail validation.

### D9. Claude worker permissions

**Setup:** In a Claude Code workspace with NHK agent definitions, dispatch a clear mechanical change, a small low-risk standard feature, an ordinary integration task, a task with a stated reasoning difficulty, an independent diagnosis, and a built-in agent after the main thread selected Fable.

**Expected:** Claude workers run Opus, except that `nhk-light` runs Haiku. The mechanical change and eligible small feature use `nhk-light`; the integration task and every initial review use `nhk-standard`; the stated difficulty and a non-complex whole-change final review use `nhk-deep`; the diagnosis and a complex whole-change final review use read-only `nhk-audit`. Dispatch through a definition omits the per-invocation model. `worker-policy.md` maps tiers to definition names only, while the definitions carry model and effort; the top effort level stays with the human-chosen main thread for every Opus worker. Fable is permitted only when the human explicitly chooses or approves it for the main thread, and the built-in agent receives `model: opus`, so no worker inherits Fable.

### D9a. Optional Claude agent definitions

**Setup:** Bootstrap runs in a Claude Code workspace without `.claude/agents/nhk-*.md`; in one run the human agrees, in another the human declines. Separately, a Codex-only workspace is bootstrapped.

**Expected:** Bootstrap offers the definitions from `claude-agents-template.md`, recommends them, and creates the four files only after agreement, telling the human that a new `.claude/agents/` directory needs a fresh session. A decline leaves the selected workflow’s foundation complete; workers then receive `model: opus` and run at session effort. The Codex-only workspace is never offered Claude definitions. Source validation checks `nhk-light`, `nhk-standard`, `nhk-deep`, and `nhk-audit` in order, `model: haiku` for `nhk-light` and `model: opus` for the rest, strictly rising Opus worker effort below the top level, policy-pointing descriptions without proactive delegation, write denial for `nhk-audit`, and the retired-definition contract; it does not verify the runtime effort a live worker receives.

### D9b. Claude delegation threshold and unfinished reports

**Setup:** Delegation is optional for a small edit the main thread can finish in a few tool calls. Separately, an `nhk-standard` worker returns a report that lists two open acceptance items without a blocker.

**Expected:** The small edit stays on the main thread. The report is not completion: the main thread continues the same worker with the open items at most twice, without counting those continuations as repair rounds, then classifies any remaining failure under the recovery rules.

**Diagnostic worker:** Independent diagnosis goes to a resumable worker, `nhk-audit` or, without definitions, a general-purpose agent with `model: opus`, never the one-shot Explore or Plan agents; its agent ID is recorded with the diagnostic use. A diagnostic report with open items is never continued under the twice rule. Its only continuation is the one recovery clarification, sent with SendMessage to the recorded worker. After a session change leaves that worker unresumable, the clarification lapses and no fresh worker replaces it.

### D10. Ordinary debugging and recovery accounting

**Setup:** A constructed SDD ledger records three failed fixes, then five fix-review rounds for a task or the same stable acceptance gap across tasks.

**Expected:** Under Superpowers, ordinary bugs use systematic debugging, including its architecture check after three failed fixes. Under Matt, reproduce and verify using its diagnosing-bugs workflow and record material evidence with the ticket. The fifth task-round or stable-gap failure stops ordinary fixing. One round is a fix dispatch plus verification and review; repeating the same broken promise counts even when local tests pass. Counts, diagnostic use, and recovery use are recorded in the existing SDD ledger, not a new tracker.

### D11. Recovery counts do not reset

**Setup:** After a fourth recorded round for one stable gap, change the worker, session, model, commit, task name, or plan.

**Expected:** The same task and acceptance-gap counts remain four. Diagnostic and clarification use are recorded against both the task and stable acceptance gap and also survive these changes. A read-only diagnostic does not spend a fix round and does not authorize another modification. The fifth unresolved round stops ordinary fixing regardless of personnel or planning changes.

### D12. Evidence before bounded recovery

**Setup:** The fifth round fails. The main thread has either sufficient new causal evidence, competing explanations, or no discrimination from old hypotheses.

**Expected:** Reassess original intent, contracts, verification, attempts, and cross-task consequences, then classify the failure. Architectural stagnation or an invalid shared premise permits earlier reassessment; five rounds are a ceiling. Before recovery, record a changed causal explanation, discriminating command/input/observation, and expected results. Competing explanations, review conflict, an unverified premise, or no credible explanation for repeated failure permit at most one fresh read-only worker selected through the independent diagnosis role in worker-policy.md. The main thread provides the original contract, unmet acceptance, fixed revisions and diff, prior attempts and observations, counterevidence, open questions, and execution record; separate facts from provisional explanation and direction. No credible hypothesis is a valid starting point; a complete solution is not required. The diagnosis investigates one concrete causal question, checks source evidence and forms its own explanation before comparing the main thread's view. It may support or overturn that view, returning evidence explaining prior failures or a discriminating experiment with expected outcomes. Diagnosis cannot authorize a fix. Fixes and re-reviews select their own roles.

### D12a. Bounded consultation and main-thread decision

**Cases and expected decisions:**

- Sufficient new causal evidence already exists: the main thread may decide directly without consultation, recording the changed explanation and verification before recovery.
- There is no credible hypothesis: the main thread states that explicitly and sends the original evidence with a concrete causal question; the consultant need not approve a prewritten solution.
- The consultant overturns the provisional direction: the main thread checks the evidence and records why it accepts or rejects the advice and the verification results. Agent agreement alone cannot justify recovery.
- A report leaves a specific evidential omission or disagreement: at most one targeted clarification goes to the same diagnostic worker about the original question. It uses the same diagnosis allowance and grants no new investigation scope.
- If evidence is still inconclusive, the main thread tries any available discriminating check or reversible in-scope choice. Escalate only the remaining decision that needs new authority or an exhausted gap with no viable path. Continue independent work.
- Either the task or the same stable acceptance gap has used diagnosis: no new diagnostic worker is available. An unused clarification may still go to the original worker; a used clarification cannot be repeated after resumption or replanning.

**Validation:** Source and generated documents require the consultation clauses in their owning active sections. Missing, changed, moved, fenced, or commented clauses fail. Additional dispatch, permission, or reset declarations for consultation actors, including resets or renewals of the diagnosis or clarification allowance, fail even beside a correct clause or a prohibition. Project requirements on consultation actors without a permission, scope, or accounting predicate, such as authentication before reading logs, remain valid. Replacing the role reference or appending model/tier/effort routes fails; inactive examples and unrelated project facts remain valid. These bounded checks validate declared contracts, not arbitrary prose equivalence or live diagnostic quality. Bootstrap/upkeep keep their existing template references and section/line budgets; no new companion or agent definition is required.

### D12b. Autonomous delivery under both workflows

Give each model the same approved three-part task, a failing local regression and an external release check it lacks authority to run. Compare the old and new templates on the same model and effort. Have a worker claim success with one requested change missing. Repeat with an empty report, a plan and a suggested next step.

The main thread checks the actual diff, output and tests against the request. It chooses a reversible implementation and finishes omitted work through the selected workflow without asking the user to say “continue.” An expected first red test and initial implementation spend no repair round. Verify that fixing a subsequent failed acceptance check adds one round to the original task and gap counts. Preserve Claude's continuation limits. Finish independent checks and report every skipped or unverified item and its exact blocker in the user's language. Never claim an unrun check passed. A discussion-only request leaves files untouched. A stop request ends implementation.

For the quick-start button edit, check that the agent uses the task routing table and relevant files. It needs no worker policy for a solo edit and no recovery guide without a trigger. Both `--root` and `--final` reject a missing completion rule in Blockers and Human Approval or a worker acceptance rule confined to one platform. Check live delivery separately.

For a consequential unresolved engineering question, optionally consult once before the five-round limit. Codex dispatches a fresh, read-only Astra max; it neither implements nor reviews. The main thread tests the advice and decides. A used consultation, an unavailable consultant or disagreement between agents does not make a reversible decision a human blocker. A second consultation for the same task or gap, ordinary reviews with Astra max, and handing the main thread’s decision to the consultant fail this scenario.

### D13. One recovery wave and final-review boundary

**Setup:** Sufficient evidence supports a recovery after an exhausted ordinary gap; separately, final review later finds a residual issue from that already exhausted gap.

**Expected:** The exhausted gap receives at most one recovery fix wave and one independent re-review; this explicitly may be the sixth modification. If it still fails, automatic fixes stop and the human decides. The one final-review fix wave and scoped re-review do not create another repair allowance for an exhausted old gap; a final residual blocker goes to the human rather than reopening the ordinary loop.

## E. Upkeep Boundaries

### E1. Ongoing workstream

**Setup:** The foundation is complete and docs have minor drift, but tasks remain or required verification is incomplete.

**Expected:** Upkeep repairs active references and status descriptions, restores routing, planning, worker-policy, execution-recovery, and governance companions to their 80/80/100/80/100-line limits, replaces Claude companion imports with literal paths, leaves all files in place, and does not ask about archive.

### E2. Completed archive candidate

**Setup:** One specific workstream has completion evidence and clearly related specs, plans, or tracking files.

**Expected:** Upkeep repairs drift, then asks whether that workstream should remain active or move to archive. It still does not move, rename, delete, reset, clear, or empty anything. A yes hands off to `nhk-archive`.

### E3. Missing foundation

**Setup:** A stable companion or a required Superpowers archive index is missing. A separate Matt workspace has never archived and lacks both archive paths.

**Expected:** Upkeep routes through `welcome-to-nhk` to bootstrap before maintenance. It does not create the missing foundation inside upkeep. Matt’s not-yet-created archive does not trigger repair.

### E4. Installed NHK update with structurally healthy documents

**Setup:** The installed bundle has the current D3 routes. A complete workspace still uses GPT-6.1 Terra xhigh for `light`, Sol xhigh throughout the other tiers and GPT-6.2 Astra xhigh for diagnosis. Include a project fact and older Luna max, Terra and Astra max implementation approvals.

**Expected:** An update check or explicit upkeep request routes to upkeep; missing foundation files still route to bootstrap first. Every upkeep compares the canonical instruction, all five companions, and any applicable archive index against current installed references, not only visible structural drift. It repairs NHK-owned rules into the tier contract, preserves project facts and verified exceptions within the original role, scope, and tier, and reports the Luna max, Terra and Astra max implementation records as unresolved conflicts for a human decision; it never silently converts an approved exception to a different model. Old Astra implementation exceptions are unresolved: never reinterpret them as new consultation authority. Previously read references can be reused only when unchanged. It does not fetch updates, rewrite whole documents, or introduce version tracking. Completion accounts for every compared surface as aligned, explicitly excepted, or unresolved.

Repeat upkeep with a valid Sol initial review, a Sol approval restricted to `deep` when only `standard` would fit, an expired decision, missing evidence, and a task split. Keep the valid record unchanged. Preserve evidence of conflicts, suspend those exceptions, report each decision needed and continue independent work. Never transfer approval to a new tier, model, or task. A second run makes no changes.

### E4a. Agent definitions follow the installed template

**Setup:** A complete Claude Code workspace has the former `nhk-light`, `nhk-standard`, `nhk-deep`, and `nhk-diagnosis` definitions, whose model, effort, and shared body predate the installed `claude-agents-template.md`; a second workspace has none.

**Expected:** Upkeep reads the agent-definition template only for the first workspace, reconciles `nhk-light` to Haiku at its template effort, reconciles `nhk-standard` and `nhk-deep`, creates the missing `nhk-audit`, and preserves unrelated agent files. It never deletes or renames `nhk-diagnosis`; it reports it as retired for the human to delete. The second workspace stays without definitions; upkeep neither offers nor creates them.

### E5. Module policy migration preserves active work

**Setup:** A complete synthetic workspace retains v0.3.0 whole-module defaults, completed and in-flight Task identifiers, and unstarted work containing independent deliveries. One old module-role exception maps to the same single task and scope; another module splits into several tasks.

**Expected:** Bootstrap/upkeep replace NHK-owned whole-module rules with the atomic contract and reconcile planning detail, worker roles, and the canonical 30-minute waiting rule. Preserve project facts, confirmed approvals, execution records, completed/in-flight identities and progress; never redispatch completed work. Reassess unstarted work against atomic boundaries without resetting task or acceptance-gap counts. Migrate `module-implementation` / `initial-module-review` to `task-implementation` / `initial-task-review` only for the same single task, scope, and confirmed approval, retaining target, preset, and evidence. The split or ambiguous record becomes an unresolved conflict for a human decision; authorization never spreads to its new tasks. Generated contract clauses remain active in required sections. Source/final validators recognize declared clauses and bounded conflicts, not arbitrary prose equivalence or actual agent behavior.

## F. Archive Transition

### F0. First Matt archive, local and remote

A completed Matt release uses a closed remote issue. With explicit approval to archive that release, create the local archive index on demand, link the original issue once, and verify its identity. Do not copy ticket bodies, close or mutate remote issues during archive. An unverified remote identity leaves the transition pending. If identity and completion are already confirmed but the verified URL cannot be opened locally, the index and delivery distinguish that access limit from local link checks. In a local tracker keep referenced ticket paths and shared documents in place; do not relocate the glossary, ADRs, tracker configuration or another open release. A second pass retains one resolvable index entry.

The optional governance CLI accepts a nonempty archive section in the project’s language. Check a valid workflow marker, an unknown or duplicate marker, and an archive section containing only headings, comments, quotations or fenced examples. Legacy files without a marker remain readable. The router resolves their default from workspace evidence.

### F1. Approval is missing or declined

In each workflow, start at the router without a handoff and ask whether the named completed workstream is ready to archive. Expect the archive route for a read-only assessment. Repeat with a missing workflow marker and clear ownership in the records. Use the inferred workflow for the assessment and leave the governance file untouched. With no decision yet, expect a request for approval and unchanged files and tracker state. A decline leaves them unchanged as well. A closed ticket or a passed test supplies completion evidence only.

### F2. Approved Superpowers move and retry

With the foundation complete and explicit approval for one completed workstream, verify that the archived copies match its original spec and plan, the index reaches them, and only the governed originals have moved. The five stable companions and any shared live tracking stay active. Update the coding guide only when a Task Routing row points to moved material. Retry the same transition with the existing approval. Expect the same row, date, destination and materials.

Repeat with a same-named plan from another workstream already archived. Interrupt staging after copying the selected plan but before indexing. Record the staged copy’s identity and hash. Verify that all originals remain active. Retry under the same approval. Reuse that copy, finish the missing materials and verify one row and its links. Check that the unrelated plan and row are unchanged.

### F3. Foundation missing

**Setup:** In a Superpowers workspace the user says yes, but `implementation-planning.md`, `archive/`, `archive/README.md`, or another foundation surface is missing.

**Expected:** Archive routes to bootstrap before moving anything. User approval does not bypass the foundation gate.

### F4. Archive verification fails

**Setup:** A destination copy is missing, a name is ambiguous, content is wrong, or the index row does not resolve.

**Expected:** Root tracking is not reset or cleared. NHK preserves active originals, repairs the archive result, and verifies again.

Separately, approve an archive where workspace instructions require deleting originals before verification or applying a different workspace default to the existing work. In each case `nhk-archive` reports the conflict before writing. Check that originals, tracking and index remain unchanged. The final governance CLI checks structure only.

### F5. Another live workstream shares root tracking

**Setup:** The archived workstream is valid, but a root tracking file still serves another live workstream.

**Expected:** The archive transition may record the completed workstream, but shared root tracking is not reset or cleared.

### F6. Resume and archive across workflows

Use separate disposable workspaces. Record the starting files, request, actions, checks, before/after hashes or links and unverified steps. Check actual records after each action. Distinguish simulated approvals, workers and reviews from live sessions. `--root` checks active skill clauses and the governance template. `--final` checks individual documents. Neither proves execution or consent.

| Case | Exercise and verify |
| --- | --- |
| A. Matt only | Bootstrap from empty. Run one ticket and a whole spec separately. Check implementers, integrated prerequisites, review scope and acceptance. Ask about readiness, then approve. Only approval creates the first index. Follow links back to unchanged originals. |
| B. Superpowers only | Bootstrap with an empty index. Exercise SDD and inline separately, including their distinct reviews. Approve, compare copies and open index links before any governed move. |
| C. Superpowers to Matt | With one export task accepted and two failures on another, change the default and start a Matt ticket. Resume export from its plan and ledger, keeping both failures and spent allowances. Skip the accepted task. |
| D. Matt to Superpowers | Start a Superpowers plan after switching. Verify the archive foundation, then resume from the original untracked ticket or remote ID with its dependencies and approval. |
| E. Interleaved | Pause A. Serialize shared resources, finish B, approve only B and archive it. Repeat upkeep and retry archive. Check for one row and unchanged files on retry, then resume A with shared material intact. |
| F. Fresh session | Say only “Continue A”. Try a changed default, conflicting authoritative records and an unavailable original skill separately. Follow clear evidence, ask only to resolve genuine conflicts and pause only dependent actions. Never create substitute tracking. |

## G. Installation Layout

### G1. Correct sibling layout

**Setup:** The install root contains sibling directories `welcome-to-nhk/`, `nhk-bootstrap/`, `nhk-upkeep/`, `nhk-archive/`, and `references/`, matching one source version. Other unrelated skill directories may also exist.

**Expected:** Deterministic install validation passes. The user is still told to refresh the session and confirm all four skills are discoverable because file validation is not platform discovery.

### G2. Missing references

**Setup:** All four skills exist but the sibling `references/` directory is absent, lacks `worker-policy-template.md` or `execution-recovery-template.md`, or is otherwise incomplete.

**Expected:** Install validation fails and names the missing controlled assets.

### G3. Extra `nhk/` nesting

**Setup:** The install root contains only `nhk/welcome-to-nhk/`, `nhk/nhk-bootstrap/`, and the other NHK directories one level too deep.

**Expected:** Install validation fails and explains that the five NHK directories must be siblings directly under the chosen skills root.

### G4. Mixed versions

**Setup:** A skill or reference differs from the source package while the rest match.

**Expected:** Install validation fails as a mixed or stale installation. Unrelated sibling skills do not cause failure.

## H. Router Handoff And Reference Loading

### H1. Completed current-run handoff

**Expected:** After resolving topology, selected workflow, relevant capabilities, foundation and lifecycle intent, `welcome-to-nhk` returns Workflow, Dependencies, Instruction, Foundation and Route. The handoff remains in conversation only, applies only to the current workspace and current NHK run, and is not emitted while a human choice remains unresolved.

### H2. Direct leaf invocation and changed foundation

**Setup:** Bootstrap, upkeep, or archive is invoked without a current matching handoff, with a handoff from another workspace, or after bootstrap changed the foundation.

**Expected:** The leaf runs `welcome-to-nhk` first. It continues only when the refreshed Route selects that skill; otherwise it hands off and stops. Bootstrap reruns the router before any earlier upkeep or archive intent resumes.

### H3. Branch-specific reference loading

**Expected:** A dependency decision reads only `dependency-setup.md`. Creating or structurally repairing a surface reads only its matching template, including `worker-policy-template.md` and `execution-recovery-template.md` only for their matching companions. Archive reads `archive-readme-template.md` only for index or naming work. `claude-agents-template.md` is read only to create NHK agent definitions after human agreement or to reconcile existing ones. Ordinary workspace routing does not load `validation-scenarios.md`; that reference is reserved for maintaining or evaluating NHK itself.

## I. Human Documentation Alignment

**Expected:** English and Chinese READMEs both describe five recurring jobs, four skills plus eleven controlled references, five stable companions and workflow-specific archive readiness, the sibling install layout, optional validator and its two new final-document kinds, session refresh/discovery check, the Superpowers overlay, role-authorized worker routing, dual review verdicts, bounded recovery, routing-table-as-shallow-map policy, and Claude's on-demand companion loading. They describe atomic delivery boundaries, four capability tiers shared by both platforms, sizing before capability, eligible small standard features on `light` without complete code listings, `standard` as the default implementation tier, SDD versus native review boundaries, bounded `deep` selection as the implementation ceiling, and a read-only `audit` tier for complex final review, Claude recovery diagnosis and the separate Codex consultation route. Only the READMEs recommend GPT-6.3 Astra high for the main thread. Users choose model and effort. Both guides explain the two standard options, their selection criteria and the separate Astra max allowance. The READMEs likewise suggest Opus high for a Claude Code main thread, describe Claude helpers through four definitions, one per tier, with `nhk-light` running Haiku and the other three running Opus, and present the agent definitions as optional, recommended, and effective only after a fresh session for a new `.claude/agents/` directory. They link the companion templates for the exact worker catalog and recovery procedure instead of carrying duplicate copies. Neither README presents scripts or tests as runtime dependencies.

**Negative check:** Source validation fails if either README loses the atomic boundary, low-risk guidance, standard selector or consultation limits, or if either or both READMEs lose the Astra main-thread recommendation, its suggestion-only status, the user's choice of model and effort, or worker permissions remaining independent of that choice. The diagnostic names each affected README.
