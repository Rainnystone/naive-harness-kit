#!/usr/bin/env python3
"""Read-only deterministic validation for the NHK source, install, and final files."""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable
from urllib.parse import urlsplit


SKILLS = (
    "welcome-to-nhk",
    "nhk-bootstrap",
    "nhk-upkeep",
    "nhk-archive",
)

SKILL_DESCRIPTION_LEADS = {
    "welcome-to-nhk": "Route",
    "nhk-bootstrap": "Bootstrap",
    "nhk-upkeep": "Repair",
    "nhk-archive": "Archive",
}

ROUTER_HANDOFF_TOKENS = (
    "## Router Handoff",
    "**Workflow**",
    "**Dependencies**",
    "**Instruction**",
    "**Foundation**",
    "**Route**",
    "only in conversation",
    "current workspace",
    "current NHK run",
    "workflow selection, capability state, instruction topology, foundation state, "
    "lifecycle intent, or workspace changes",
    "human choice remains unresolved",
)

LEAF_HANDOFF_TOKENS = (
    "## Router Handoff",
    "`welcome-to-nhk`",
    "current workspace",
    "current NHK run",
    "selects this skill",
    "absent, unresolved, or stale",
    "If it selects another route",
    "do not continue",
)

BOOTSTRAP_HANDOFF_TOKENS = (
    "After bootstrap changes the foundation, rerun `welcome-to-nhk`",
    "If bootstrap is creating, structurally repairing, or making the specific semantic "
    "policy/recovery migration above",
    "Do not load an instruction template when only a companion or archive surface is "
    "missing and the canonical instruction has no superseded NHK-owned policy or "
    "recovery text.",
)

SKILL_WORKFLOW_CONTRACTS = {
    "welcome-to-nhk": (
        "A glossary by itself does not identify the workflow.",
        "Resolve ownership from the actual records.",
        "Carry over dependencies, approvals, task and gap counts, diagnosis, clarification, recovery and stop state.",
        "Migration requires a separate explicit decision.",
        "Check only capabilities required by the selected route and workstream.",
        "Reuse an explicit selection for this work",
        "Never reinstall for this reason.",
        "one workflow owns implementation and task tracking",
    ),
    "nhk-bootstrap": (
        "Create the archive foundation only when the workspace default is Superpowers.",
        "Add `docs/agents/triage-labels.md` only when the triage skill",
        "merge existing navigation into canonical `AGENTS.md`",
    ),
    "nhk-upkeep": (
        "A changed workspace default applies to the next workstream.",
        "Reapplying upkeep to unchanged workspace state should cause no further edits.",
    ),
    "nhk-archive": (
        "Readiness and verification requests are read-only.",
        "evidence that all required checks passed",
        "Archive only with the human’s explicit approval for this workstream.",
        "Use the owning workflow even when the workspace default differs.",
        "If workspace rules override ownership or require removal before verification, "
        "report the conflict and leave this workstream untouched.",
        "Reuse the existing identity, row, archive date and destination on retry.",
        "Keep local sources and tracking in place.",
        "Reuse matching staged copies even after interruption before indexing.",
        "Never overwrite unrelated material.",
        "Once the copies and index are verified, remove active originals only as workspace "
        "governance requires and only when other work no longer needs them.",
    ),
}

REFERENCES = (
    "AGENTS-template.md",
    "CLAUDE-template.md",
    "coding-agent-guide-template.md",
    "implementation-planning-template.md",
    "worker-policy-template.md",
    "execution-recovery-template.md",
    "documentation-governance-template.md",
    "archive-readme-template.md",
    "claude-agents-template.md",
    "dependency-setup.md",
    "validation-scenarios.md",
)

SDD_PROGRESS_CHECK_RULE = 'In SDD, wait at least 1800 seconds after dispatch or resumption and between unsolicited progress checks.'
SDD_PROGRESS_CHECK_EXCEPTIONS = 'Respond immediately: completion, questions, failures, user messages. Wait returns or silence alone never justify checks, reminders, interruption, replacement, or duplicate investigation.'
SDD_WAIT_PREFERENCE = 'Prefer long event waits within tool limits and higher-priority instructions; avoid empty short polls. NHK overrides shorter workflow cadences.'
SDD_WAIT_BOUNDARY = 'No timeout, polling schedule, cache TTL, or runtime changes; check progress and lifecycle before replacement.'


FINAL_HEADINGS = (
    "Project Map",
    "Execution Rules",
    "Context and Documentation",
    "Subagents and Packets",
    "Blockers and Human Approval",
    "Testing and Verification",
    "Git and Delivery",
)

MARKER_TYPES = {
    "TEMPLATE_ONLY",
    "FINAL_VERBATIM",
    "FINAL_ADAPT",
    "OPTIONAL_BY_COMPLEXITY",
}

FINAL_MARKER_TYPES = MARKER_TYPES - {"TEMPLATE_ONLY"}
MARKER_RE = re.compile(r"\[\[([A-Z_]+):(BEGIN|END)\]\]")
FINAL_MARKER_LEAK_RE = re.compile(
    r"\[\[(?:TEMPLATE_ONLY|FINAL_VERBATIM|FINAL_ADAPT|OPTIONAL_BY_COMPLEXITY)"
    r"(?::(?:BEGIN|END))?\]\]"
)
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
TOP_HEADING_RE = re.compile(r"^##(?!#)\s+(.+?)\s*$")
REFERENCE_RE = re.compile(r"\.\./references/([A-Za-z0-9._-]+)")

SOURCE_TEMPLATE_LIMITS = {
    "AGENTS-template.md": 190,
    "CLAUDE-template.md": 200,
}

PLAIN_REFERENCE_SOURCE_LIMITS = {
    "coding-agent-guide-template.md": 140,
    "implementation-planning-template.md": 120,
    "worker-policy-template.md": 140,
    "execution-recovery-template.md": 140,
    "documentation-governance-template.md": 160,
    "archive-readme-template.md": 40,
    "claude-agents-template.md": 80,
}

FINAL_LIMITS = {"simple": 100, "medium": 125, "complex": 150}

COMPANION_FINAL_LIMITS = {
    "coding-guide": 80,
    "planning-guide": 80,
    "worker-policy": 100,
    "execution-recovery": 80,
    "doc-governance": 100,
}

TASK_ROUTING_COLUMNS = (
    "Task or Symptom",
    "Read First",
    "Likely Change Surface",
    "Targeted Verification",
)

CODING_GUIDE_HEADINGS = (
    "Task Routing",
    "Shared Entry Points",
    "Search and Boundary Hints",
)

DOC_GOVERNANCE_HEADINGS = (
    "Document Roles",
    "Active Documentation Surfaces",
    "Workspace and Document Map",
    "Lifecycle Rules",
    "Naming and Loading",
    "Archive Transition Invariants",
)

PLANNING_GUIDE_HEADINGS = (
    "Workflow Compatibility",
    "Plan Layers",
    "Task Contract",
    "Dependencies and Execution",
    "Wide Changes",
    "Plan Review",
)

WORKER_POLICY_HEADINGS = (
    "Dispatch Contract",
    "Review Gates",
    "Capability Tiers",
    "Codex Routing",
    "Claude Routing",
)

EXECUTION_RECOVERY_HEADINGS = (
    "Triggers and Accounting",
    "Main-thread Reassessment",
    "Independent Diagnosis",
    "Recovery and Stop",
)

SUPERPOWERS_PLANNING_WORKFLOW_TOKENS = (
    "Superpowers",
    "Files",
    "Interfaces",
    "TDD steps",
    "commands",
    "expected results",
    "necessary code",
)

PLANNING_TASK_CONTRACT_TOKENS = (
    "None",
    "mechanical",
    "standard",
    "judgment",
)

PLANNING_WIDE_CHANGE_TOKENS = (
    "expand",
    "migrate",
    "contract",
    "integration branch",
)

PLANNING_FIELD_PATTERNS = {
    field: re.compile(
        rf"^[ \t]*(?:[-+]\s+)?\*\*{re.escape(field)}:\*\*[ \t]+\S",
        re.IGNORECASE | re.MULTILINE,
    )
    for field in ("Delivers", "Blocked by", "Worker class")
}

PLANNING_PRIMARY_WORKFLOW = (
    "Choose one primary workflow per workstream. Other skills may contribute "
    "without replacing the primary workflow or duplicating its artifacts."
)

PLANNING_OTHER_OWNER = (
    "If the current workstream has a different owner, use its original spec, tickets or plan and "
    "the matching workflow section in the installed NHK package’s `references/implementation-planning-template.md`. "
    "Keep the workspace guide on its default."
)

LEGACY_CODING_GUIDE_HEADINGS = {
    "Current Execution State",
    "High-Frequency Packet Routing",
    "Implementation Packet Checklist",
    "Code Entry Map",
    "Default Verification",
    "Anti-Detour Advice",
}

COMPANION_IMPORT_RE = re.compile(
    r"@(?:\./)?(?:coding-agent-guide|implementation-planning|"
    r"worker-policy|execution-recovery|documentation-governance)\.md\b"
)

COMMON_VERBATIM_HEADINGS = {
    "Execution Rules",
    "Context and Documentation",
    "Subagents and Packets",
    "Blockers and Human Approval",
    "Testing and Verification",
    "Git and Delivery",
}

LEGACY_CODEX_PRESET_LADDER = (
    "GPT-5.6 Luna max → GPT-5.5 xhigh → GPT-5.6 Terra high → "
    "GPT-5.6 Terra xhigh → GPT-5.6 Terra max → GPT-5.6 Sol xhigh → "
    "GPT-5.6 Sol max"
)

# Capability Tiers owns permissions. Each ordered row lists its default first.
SOL = "GPT-6.2 Sol"
ASTRA = "GPT-6.3 Astra"
SOL_ID = "gpt-6.2-sol"
ASTRA_ID = "gpt-6.3-astra"
CODEX_TIER_PRESETS = {
    "light": (f"{SOL} xhigh",),
    "standard": (f"{ASTRA} high", f"{SOL} xhigh"),
    "deep": (f"{ASTRA} xhigh",),
    "audit": (f"{ASTRA} xhigh",),
}
CODEX_CONSULTATION_PRESET = f"{ASTRA} max"
CODEX_MAIN_GUIDANCE = {
    Path("README.md"): f"Codex main thread, we suggest {ASTRA} high",
    Path("README_CN.md"): f"Codex 主线程，建议使用 {ASTRA} high",
}
# Human routing exceptions may choose only ordinary tiers, never the read-only audit tier.
CODEX_EXCEPTION_TIERS = ("light", "standard", "deep")
# Any backticked row label in Codex Routing is a catalog row, so an extra tier
# cannot hide beside the exact four.
CODEX_TIER_LINE_RE = re.compile(r"^\s*-\s*(?:`([\w-]+)`|(light|standard|deep|audit)):\s*(.*?)\s*$")
TIER_WORDS = "light|standard|deep|audit"
# Tier names are ordinary English words, so only routing syntax counts: a tier
# row, "<tier> tier/preset/...", "tier <name>", or a routing verb before a tier.
# Applied to normalized text, where code spans have lost their backticks.
TIER_ROUTE_PATTERN = (
    rf"\b(?:{TIER_WORDS})\s+(?:tiers?|presets?|configurations?|workers?|definitions?)\b|"
    rf"\btiers?\s+(?:{TIER_WORDS})\b|"
    rf"\b(?:use[sd]?|using|select\w*|choos\w*|rout\w*|dispatch\w*|escalat\w*|map\w*|assign\w*)"
    rf"\s+(?:the\s+|a\s+|an\s+)?(?:{TIER_WORDS})\b|"
    rf"(?:^|\s-\s)(?:{TIER_WORDS})\s*:|"
    r"\bnhk-[\w-]+"
)
# These names can also describe products or project data, e.g. persistent
# stores. Match selection, configuration or permission syntax in either guide.
CODEX_NAMED_FAMILY = r"(?:Astra|Sol|Terra|Luna|Ultra)"
CODEX_FAMILY = rf"(?:{CODEX_NAMED_FAMILY}|Persistent)"
CODEX_ACTOR = r"(?:workers?|helpers?|(?:sub)?agents?|implementers?|reviewers?|main[ -]thread|orchestrator|Codex|NHK|you)"
CODEX_SELECTION = (
    rf"(?:the |an? )?{CODEX_FAMILY}\b"
    # "Allow Persistent workers." ends a selection. "Use persistent workers
    # to poll the queue" still needs evidence of a model or role below.
    r"(?=(?: workers?)?(?:$|[.,;:!?)])| "
    r"(?:mode|for|as|to|in|by|on|over|when|if|automatically|instead|or|and)\b(?!-))"
)
CODEX_ROUTE_PATTERN = (
    # Explicit assignment targets, e.g. "assign workers to ..." or "set the model to ...".
    rf"\b(?:assign\w*|rout\w*|dispatch\w*|set\w*|switch\w*|default\w*) (?:all |the |an? )?"
    rf"(?:{CODEX_ACTOR}|model|preset|fallback) to {CODEX_SELECTION}|"
    # Ordinary choice verbs need a directive or a routing actor on the left.
    rf"(?:(?:^|[.,;:!?*+-])\s*|\b{CODEX_ACTOR} (?:(?:can|may|must|shall|should|will|(?:is|are) \w+ to) )?)"
    r"(?:(?:please|always|\w+ly|also|never|do not|not) )*"
    rf"(?:use[sd]?|using|select\w*|choos\w*|prefer\w*|pick\w*|favou?r\w*|giv\w*|gave|run\w* (?:in|on)) {CODEX_SELECTION}|"
    rf"\b(?:rout\w*|dispatch\w*|assign\w*|default\w*|grant\w*|switch\w*|enable\w*|allow\w*|approv\w*) "
    rf"(?:to )?{CODEX_SELECTION}|"
    rf"\b(?:model|preset|worker|fallback|dispatch)\s*(?::|=|\bis\b)?\s*{CODEX_FAMILY}\b|"
    # "Persistent workers" can describe a queue. Require a configuration or
    # permission for that phrase, while "Ultra workers" already names a route.
    rf"\b{CODEX_NAMED_FAMILY} workers?\b|"
    rf"\b{CODEX_FAMILY} (?:workers? )?(?:(?:at|with|is|are|is the) )?(?:models?|presets?|low|medium|high|"
    rf"xhigh|max|Extra\s+High|authorization|approval|approved|allowed|permitted|default|fallback|"
    rf"requires (?:human )?approval|(?:automatically )?(?:enabled|dispatch\w*)|"
    rf"(?:(?:may|can|must) )?(?:(?:handle\w*|for) (?:all )?)?(?:coding|implement\w*|debug\w*|review\w*))\b"
)
CODEX_QUALIFIER_STOPWORDS = (
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "can",
    "does",
    "for",
    "from",
    "has",
    "if",
    "in",
    "is",
    "may",
    "must",
    "never",
    "not",
    "of",
    "on",
    "or",
    "should",
    "than",
    "that",
    "the",
    "to",
    "when",
    "which",
    "will",
    "with",
)
CODEX_QUALIFIER_STOP_RE = "|".join(
    sorted(CODEX_QUALIFIER_STOPWORDS, key=len, reverse=True)
)
CODEX_DISPLAY_PRESET_RE = re.compile(
    r"\bGPT-\d+(?:\.\d+)?"
    r"(?:"
    r"(?:\s+[A-Z][A-Za-z0-9]+)+"
    rf"(?:\s+(?!(?:{CODEX_QUALIFIER_STOP_RE})\b)[a-z][a-z0-9]*)?"
    r"|"
    rf"\s+(?!(?:{CODEX_QUALIFIER_STOP_RE})\b)[a-z][a-z0-9]*"
    r")\b"
)
CODEX_RUNTIME_ID_RE = re.compile(r"\bgpt-\d[\w.-]*\b", re.IGNORECASE)
FENCE_MARKER_RE = re.compile(r"^([ \t]{0,3})(`{3,}|~{3,})")
GOVERNANCE_ROLE_PATH_RES = (
    ("worker-policy.md", re.compile(r"`(?:\./)?worker-policy\.md`")),
    ("execution-recovery.md", re.compile(r"`(?:\./)?execution-recovery\.md`")),
)

INSTRUCTION_BEHAVIOR = {
    "Execution Rules": ("Choose the simplest maintainable solution that meets acceptance without introducing avoidable technical debt.",),
    "Blockers and Human Approval": (
        "During authorized implementation, resolve uncertainty, finish unblocked work through verification, and report specific blockers.",
    ),
    "Git and Delivery": ("Lead with the outcome in the user’s language. Use plain words for verified results and decisions they must make.",),
}

INSTRUCTION_COMPANION_ROUTES = (
    "Read `coding-agent-guide.md` to route a task or symptom to code and first-pass verification.",
    "Read `implementation-planning.md` before writing, approving or revising a plan or ticket breakdown.",
    "Read `worker-policy.md` only when orchestrating, dispatching, or reviewing workers. Load its common sections and the current platform section.",
    "Read `execution-recovery.md` for independent consultation, after five failed rounds on one task or acceptance gap, or earlier evidence of architectural stagnation.",
    "Treat `documentation-governance.md` as the source for workflow selection, tracking, and document lifecycles.",
)

INSTALL_COMMAND = (
    "cp -R welcome-to-nhk nhk-bootstrap nhk-upkeep nhk-archive references "
    "<skills-root>/"
)

VALIDATOR_INSTALL_COMMAND = (
    "python3 -B scripts/validate_nhk.py --install-root <skills-root>"
)

VALIDATOR_COMPANION_COMMANDS = (
    "python3 -B scripts/validate_nhk.py --final <coding-agent-guide.md> --kind coding-guide",
    "python3 -B scripts/validate_nhk.py --final <implementation-planning.md> --kind planning-guide",
    "python3 -B scripts/validate_nhk.py --final <worker-policy.md> --kind worker-policy",
    "python3 -B scripts/validate_nhk.py --final <execution-recovery.md> --kind execution-recovery",
    "python3 -B scripts/validate_nhk.py --final <documentation-governance.md> --kind doc-governance",
)

# Definition order, each definition's model family, and strictly rising Opus
# effort are the contract; the effort values themselves are calibrated only in
# claude-agents-template.md so a new Claude generation is a template edit plus,
# for a new model family, one alias here.
CLAUDE_AGENT_DEFINITIONS = ("nhk-light", "nhk-standard", "nhk-deep", "nhk-audit")
CLAUDE_AGENT_MODELS = {
    "nhk-light": "haiku",
    "nhk-standard": "opus",
    "nhk-deep": "opus",
    "nhk-audit": "opus",
}
CLAUDE_EFFORTS = ("low", "medium", "high", "xhigh", "max")
# The top effort stays with the human-chosen Opus main thread; only the
# smaller Haiku family may run a worker at it.
CLAUDE_WORKER_EFFORTS = {"haiku": CLAUDE_EFFORTS, "opus": CLAUDE_EFFORTS[:-1]}
CLAUDE_READ_ONLY_DEFINITION = "nhk-audit"
CLAUDE_RETIRED_DEFINITION_TOKENS = (
    "`nhk-audit` succeeds `nhk-diagnosis`",
    "never deletes or renames one itself",
    "An older `nhk-light` is a current definition and is reconciled like the others",
)
CLAUDE_AGENT_SKILLS = ("nhk-bootstrap", "nhk-upkeep")


@dataclass(frozen=True)
class MarkerBlock:
    kind: str
    content: str
    first_heading: str | None
    start_line: int


def read_text(path: Path, issues: list[str], label: str | None = None) -> str | None:
    display = label or str(path)
    if not path.is_file():
        issues.append(f"{display}: missing file")
        return None
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        issues.append(f"{display}: cannot read UTF-8 text ({error})")
        return None


def line_count(text: str) -> int:
    return len(text.splitlines())


def normalize_space(text: str) -> str:
    return " ".join(text.split())


def heading_title(line: str) -> str | None:
    match = HEADING_RE.match(line)
    return match.group(2).strip() if match else None


def second_level_sections(text: str) -> dict[str, str]:
    sections: dict[str, str] = {}
    # The unnamed section retains active preamble text for conflict scans. It
    # cannot satisfy any named-section contract and adds no heading requirement.
    current: str | None = ""
    body: list[str] = []
    for _, line in active_markdown_lines(text):
        match = TOP_HEADING_RE.match(line)
        if match:
            if current is not None:
                sections[current] = "\n".join(body)
            current = match.group(1).strip()
            body = []
        elif current is not None:
            body.append(line)
    if current is not None:
        sections[current] = "\n".join(body)
    return sections


def final_shape_sections(
    text: str, *,
    start_heading: str = "## Required Final Shape", end_heading: str = "## Final Check",
) -> tuple[tuple[str, ...], dict[str, str]]:
    lines = text.splitlines()
    try:
        start = lines.index(start_heading) + 1
        end = lines.index(end_heading, start)
    except ValueError:
        return (), {}

    headings: list[str] = []
    sections: dict[str, str] = {}
    current: str | None = ""
    # Include both the source preamble and the final-shape preamble, while
    # keeping generation-only sections outside the declared final contract.
    body = second_level_sections(text).get("", "").splitlines()
    for _, line in active_markdown_lines("\n".join(lines[start:end])):
        match = re.match(r"^###(?!#)\s+(.+?)\s*$", line)
        if match:
            if current is not None:
                sections[current] = "\n".join(body)
            current = match.group(1).strip()
            headings.append(current)
            body = []
        elif current is not None:
            body.append(line)
    if current is not None:
        sections[current] = "\n".join(body)
    return tuple(headings), sections


def require_section_text(
    sections: dict[str, str],
    heading: str,
    snippets: Iterable[str],
    label: str,
    issues: list[str],
) -> None:
    body = sections.get(heading, "")
    for snippet in snippets:
        if snippet not in body:
            issues.append(f"{label} {heading} is missing {snippet!r}")


def codex_tier_members(line: str) -> tuple[str, tuple[str, ...]] | None:
    match = CODEX_TIER_LINE_RE.match(line)
    if not match:
        return None
    raw = match.group(3).removesuffix(".")
    return match.group(1) or match.group(2), tuple(item.strip() for item in raw.split(";"))


def validate_exact_codex_tiers(
    codex: str, label: str, issues: list[str]
) -> None:
    found: dict[str, list[tuple[str, ...]]] = {}
    for line in codex.splitlines():
        parsed = codex_tier_members(line)
        if parsed:
            found.setdefault(parsed[0], []).append(parsed[1])

    for tier in sorted(set(found) - set(CODEX_TIER_PRESETS)):
        issues.append(
            f"{label} Codex Routing has unexpected tier `{tier}`; the catalog maps "
            f"exactly {', '.join(CODEX_TIER_PRESETS)}"
        )
    for tier, expected in CODEX_TIER_PRESETS.items():
        if found.get(tier, []) != [expected]:
            issues.append(
                f"{label} Codex Routing tier `{tier}` must declare the exact tier "
                f"presets once, default first: {'; '.join(expected)}"
            )


def validate_codex_declared_presets(
    codex: str, label: str, issues: list[str]
) -> None:
    allowed_display = {
        *(preset.lower() for row in CODEX_TIER_PRESETS.values() for preset in row),
        CODEX_CONSULTATION_PRESET.lower(),
    }
    allowed_runtime = {SOL_ID, ASTRA_ID}
    seen: set[str] = set()

    for match in CODEX_DISPLAY_PRESET_RE.finditer(codex):
        declared = " ".join(match.group(0).split()).lower()
        if declared in allowed_display or declared in seen:
            seen.add(declared)
            continue
        seen.add(declared)
        issues.append(
            f"{label} Codex Routing declares unapproved versioned preset "
            f"{match.group(0)!r}; use the tier catalog or the declared consultation"
        )

    leftover = CODEX_DISPLAY_PRESET_RE.sub(" ", codex)
    for match in CODEX_RUNTIME_ID_RE.finditer(leftover):
        token = match.group(0).lower()
        if token in allowed_runtime or token in seen:
            continue
        seen.add(token)
        issues.append(
            f"{label} Codex Routing declares unapproved versioned preset "
            f"{match.group(0)!r}; use the tier catalog or the declared consultation"
        )


# These checks recognize a bounded declaration format, not arbitrary prose intent.
DIAGNOSTIC_ROUTE = (
    "Dispatch at most one fresh-context read-only diagnostic worker using the independent "
    "diagnosis role in `worker-policy.md` to investigate one concrete causal question."
)
# These clauses are preserved during generation, like the worker declarations.
# They validate the consultation contract, not the quality of a live diagnosis.
CONSULTATION_DECLARATIONS = {
    "Triggers and Accounting": [
        "Record counts, diagnostic use, clarification use, and recovery use for both the task "
        "and stable acceptance gap in that record. Record a Codex consultation as diagnostic use.",
        "Worker, session, model, commit, task rename, or replanning never resets diagnostic or clarification use.",
        "Read-only diagnosis spends no fix round and grants no additional modification authority.",
    ],
    "Main-thread Reassessment": [
        "Before consultation, prepare the original contract, unmet acceptance, fixed revisions and relevant diff, "
        "prior attempts and observed results, counterevidence, open questions, and authoritative execution record.",
        "Include a provisional explanation and recovery direction if available; explicitly state when no credible "
        "hypothesis exists. A complete solution is not a prerequisite for consultation.",
        "The main thread decides directly when evidence is sufficient and remains responsible for the final judgment.",
        "For ordinary uncertainty, the main thread examines available evidence, tests reasonable alternatives, "
        "records consequential decisions, and continues within scope.",
        "After consultation, verify key evidence and record why advice was accepted or rejected and the verification "
        "results. Agreement between agents is not causal evidence.",
        "The main thread decides and continues the authorized work when verified evidence supports a path.",
    ],
    "Independent Diagnosis": [
        "In recovery, use independent diagnosis only for competing explanations, review-versus-implementation "
        "conflict, an unverified old premise, or no credible explanation for repeated failure.",
        "Codex may also consult before recovery when a concrete question could materially affect acceptance, a "
        "public contract, or the ability to finish within scope, and the main thread's evidence and reasonable "
        "experiments leave that question unresolved.",
        DIAGNOSTIC_ROUTE,
        "Codex independent consultation and recovery diagnosis share one allowance. If either the task or stable "
        "acceptance gap has used diagnosis, the allowance is exhausted.",
        "The bounded Codex dispatch is already authorized within the current task. Existing human approval "
        "boundaries still apply to the main thread's decisions.",
        "Give the diagnostic worker the reassessment handoff and an explicit no-write boundary. "
        "Separate observations from prior hypotheses.",
        "Diagnosis checks source evidence and forms its own explanation before comparing the main thread's "
        "provisional explanation; it may support or overturn that explanation. Return evidence explaining previous "
        "failures or a discriminating experiment with expected outcomes; suggest a minimal recovery direction "
        "only when causal evidence supports it.",
        "After the report, allow at most one targeted clarification with the same diagnostic worker, limited to "
        "evidence, omissions, or disagreements about the original causal question. It uses the same diagnosis "
        "allowance and grants no new investigation scope.",
        "A diagnostic worker does not authorize a fix or replace the main thread's judgment; select any recovery "
        "fix and re-review for their own roles in `worker-policy.md`.",
        "If an exhausted task or gap still lacks a credible recovery after diagnosis and any clarification, "
        "present blockers and options to the human. Do not start a diagnostic chain.",
    ],
}
DIAGNOSTIC_MENTION_RE = re.compile(
    r"\b(?:Band\s+\d+|GPT-\d[\w.-]*(?:\s+\w+)?|Sonnet|Opus|Fable|Haiku|"
    r"Extra\s+High|xhigh|max)\b|" + TIER_ROUTE_PATTERN + "|" + CODEX_ROUTE_PATTERN,
    re.IGNORECASE,
)


def validate_diagnostic_route(sections: dict[str, str], label: str, issues: list[str]) -> None:
    body = "\n".join(sections.values())
    # Normalize Markdown code spans and wrapping, while retaining all extra clauses.
    body = " ".join(body.replace("`", "").split())
    remaining = body.replace(normalized_contract(DIAGNOSTIC_ROUTE), "")
    if DIAGNOSTIC_MENTION_RE.search(remaining):
        issues.append(f"{label} diagnostic routing must use the worker-policy role reference; remove additional model or tier declarations")


# Declared routing/review clauses are a bounded format, not a prose interpreter.
# Preserve these clauses in generated companions; extra role authorizations fail.
WORKER_DECLARATIONS = {'Dispatch Contract': ['In SDD, start a fresh implementer context for each atomic task or '
                       'qualifying mechanical batch; preserve the chosen native workflow when SDD '
                       'is not selected.',
                       'Low-risk implementation requires clear behavior and interfaces, an '
                       'established approach, reliable verification, and bounded local impact. '
                       'Security, data integrity, or hidden cross-task risks require a judgment '
                       'role even when the code is short.',
                       'Optimize total delivery cost across planning, context handoff, '
                       'implementation, review, and rework; do not impose model-use quotas.',
                       'Choose capability from the remaining difficulty and impact; architecture '
                       'labels and fix rounds 4-5 do not automatically select a stronger tier.',
                       'Authorization comes from the allowed tier for the packet, not the main '
                       "thread's current model or effort. Explicit user budgets still bind.",
                       'Select an explicitly runtime-supported model and effort; never inherit a '
                       'top preset silently.',
                       'Prefer the original implementer for ordinary fixes and the original '
                       'independent reviewer for scoped re-review. A lower-cost permission never '
                       'requires changing worker or model.',
                       'Use a new cheaper worker only when a self-contained repair handoff makes '
                       'total overhead worthwhile; batch suitable findings into one repair packet.',
                       'Handoff uses the task brief, report, and fixed diff. State objective, '
                       'scope, read/write authority, acceptance, verification, forbidden actions, '
                       'expected return, selected configuration, and binding interfaces and '
                       'constraints.',
                       'Recursive delegation needs separate human authorization for a named '
                       'packet.',
                       'Keep Superpowers SDD implementers sequential. Parallel read-only work '
                       'requires independent ownership, state, artifacts, services and verification resources.',
                       'In Matt `implement-spec` only, independent ready tickets may run concurrently '
                       'if the runtime isolates writes, state, artifacts, services and verification resources. '
                       'Follow the Matt execution rules in `implementation-planning.md`.',
                       'Check runtime progress and lifecycle. A timeout alone is not a blocker and '
                       'does not require a nonexistent close tool.',
                       'The main thread owns integration, cross-task verification, recovery '
                       'decisions, and the final result.',
                       'Verify worker reports against the request, actual changes and test results. '
                       'Finish omitted work through the selected workflow.',
                       'Count fixes after failed acceptance checks as repair rounds. Initial TDD work uses none. '
                       'Respect approval gates, recovery limits and user stop requests.'],
 'Review Gates': ['In SDD, every atomic task or qualifying mechanical batch gets one independent '
                  'read-only reviewer with separate spec-compliance and task-quality verdicts. '
                  'Both must pass; self-review is not a substitute.',
                  'In Superpowers, internal task steps do not dispatch separate reviewers. Its inline '
                  'execution retains task verification and one independent whole-change final review, '
                  'without per-task subagent reviews.',
                  'In Superpowers, use the upstream task-reviewer, re-review, and final-review prompts. Do not '
                  'maintain copied NHK review prompts.',
                  'Pin BASE and HEAD. Resolve invalid revisions or an empty change before dispatch. '
                  'Give reviewers identical snapshots, binding constraints, the report and test evidence.',
                  'Matt reviews changes from the merge base. For work in progress, include staged '
                  'and unstaged edits plus in-scope untracked file contents.',
                  'Check claims against the diff and test output. Skipped or unrun checks never pass.',
                  'A scoped re-review checks prior findings and regressions from the fix. The main '
                  'thread resolves every cannot-verify item before completion.',
                  'A passed SDD task review may satisfy final review only for a single-task '
                  'non-complex plan covering all requirements, changes, and verification evidence '
                  'at identical final scope and fixed version.',
                  'Recheck scope, snapshot and evidence before acceptance. If any changed, discard '
                  'stale approvals, repeat affected checks and reviews, and reassess consolidation.',
                  'All other Superpowers plans, including multi-task and complex plans, retain one '
                  'whole-change final review. Its final review allows at most one concentrated fix '
                  'wave and one scoped re-review.',
                  'Superpowers review consolidation never resets or extends task or acceptance-gap repair counts, '
                  'execution recovery, or final fix-wave bounds.',
                  'Matt’s `code-review` runs independent read-only Standards and Spec reviewers in parallel. '
                  'Use fresh contexts and separate reports.',
                  'Skip the Spec reviewer only when a standalone review lacks a spec. Then mark '
                  'Spec unassessed and withhold whole-spec approval.'],
 'Capability Tiers': ['Route each ordinary worker packet to one tier: `light`, `standard`, `deep`, or `audit`. '
                      'Tiers determine permission; the platform section maps them to '
                      'configurations, and there is no mandatory `light` trial.',
                      '`light`: small mechanical or standard tasks meeting the low-risk '
                      'implementation condition, plus local fixes and scoped re-reviews whose '
                      'cause, intended behavior, approach, impact, and verification are clear '
                      'without design or cross-task judgment. The plan need not supply complete '
                      'implementation code; `light` never performs an initial task review.',
                      '`standard`: the default for ordinary implementation, local design, '
                      'integration, debugging, independent investigation, and initial task '
                      'reviews.',
                      'Before selecting `deep`, check packet size, interfaces, and context; repair '
                      'these first. Load `implementation-planning.md` if the plan needs material '
                      'revision.',
                      '`deep`: a concrete reasoning difficulty remaining after those checks, or '
                      'demonstrated `standard` capability limits. State that difficulty in one '
                      'sentence in the existing brief; a known hard task may start here without a '
                      'failed lower-tier trial.',
                      'A review uses `deep` when the review itself meets that difficulty '
                      'condition; assess review difficulty separately from implementation.',
                      '`audit` is read-only and covers complex whole-change final review and '
                      'independent diagnosis when the platform routes diagnosis to that tier.',
                      'Other whole-change final reviews use `deep`.',
                      'First classify failures as scope, context, environment, verification, or '
                      'capability. Escalate one tier only for demonstrated capability limits of a '
                      'correctly sized packet; failure count alone is not a reason to escalate.',
                      '`deep` is the ordinary ceiling: non-convergence there enters execution '
                      'recovery; earlier stagnation or the five-round bound also triggers '
                      'reassessment. Model changes never reset counts.',
                      'Small line count or a review finding alone does not qualify a fix for '
                      '`light`. Keep judgment and integration with the original task owner or '
                      'select `standard` or `deep` under the difficulty rules.',
                      'Select post-review fixes and re-reviews by these repair rules. “Most '
                      "capable upstream” means most capable within the task's authorization.",
                      'Report configuration unavailability as availability; it never authorizes '
                      'another tier, an older model, or the `audit` configuration as fallback.'],
 'Codex Routing': ['Every fresh Codex worker uses `fork_turns: none` and receives a self-contained '
                   'brief, required files, and binding global constraints.',
                   'Name the role, tier, model and effort. Report missing settings without inheriting or switching presets.',
                   f'Worker model IDs are `{SOL_ID}` and `{ASTRA_ID}`. UI Extra High maps to `xhigh`.',
                   f'For `standard`, default to {ASTRA} high. Choose {SOL} xhigh when the worker '
                   'is likely to need a large amount of context at once or an explicit cost limit favors Sol.',
                   'Use default context settings. Narrow oversized handoffs first. Keep the required tier. '
                   'Repository size alone never selects Sol.',
                   'Never automatically dispatch Ultra or Persistent.',
                   f'Use {CODEX_CONSULTATION_PRESET} (`{ASTRA_ID}`) only for the read-only '
                   'independent consultation defined in `execution-recovery.md`. Its trigger and existing '
                   'authorization cover one fresh-context dispatch, shared with recovery diagnosis.',
                   'The independent consultation grants no authority to implement, fix, review, substitute '
                   'for an unavailable worker, or delegate recursively.',
                   'A qualifying mechanical batch may use runtime-supported Luna only if the human '
                   'explicitly names Luna for that batch in the current run. Never use Luna for automatic '
                   'dispatch, review, recovery, or fallback. Keep that permission out of persistent routing records.',
                   'Preserve an existing human routing exception only as an active `Human routing '
                   'exception:` JSON bullet in Codex Routing with exactly `target`, `scope`, '
                   '`role`, `preset`, and `approval` string fields.',
                   'The target names one task or qualifying mechanical batch; scope is a non-root '
                   'repository-relative path without wildcards or traversal. Role is '
                   '`task-implementation`, `initial-task-review`, `local-fix`, or '
                   '`scoped-re-review`.',
                   "Choose the task's permitted tier first. Initial reviews exclude the `light` tier. "
                   'Exceptions apply only to `light`, `standard`, or `deep`.',
                   'Verify the original decision at its Markdown anchor or HTTPS fragment. Apply the preset '
                   'only if listed for that tier and approved for this target, scope, role, and tier.',
                   'Only the matched preset changes. Preserve worker class, review gates, budgets, '
                   'read-only `audit`, and recursion limits. Never make an exception a project or session default.'],
 'Claude Routing': ['Claude workers run Opus, except that `nhk-light` runs Haiku. When '
                    '`.claude/agents/nhk-*.md` definitions '
                    'exist, dispatch through them and omit the per-invocation model so each '
                    'definition stays authoritative.',
                    'Without those definitions, pass `model: opus` on every dispatch; the worker '
                    'then runs at session effort, as the human chose when declining them.',
                    'The definitions alone carry model and effort. Map tiers to definitions: '
                    '`light` uses `nhk-light`, `standard` uses `nhk-standard`, `deep` uses '
                    '`nhk-deep`, and `audit` uses the read-only `nhk-audit`.',
                    'When delegation is optional, delegate only independent work exceeding a handful '
                    'of tool calls. Use one worker when one suffices.',
                    'A worker report with open acceptance items and no named blocker is a report, '
                    'not completion: continue that worker with the open items, at most twice. '
                    'Continuations are not repair rounds; afterwards classify the failure.',
                    'Dispatch independent diagnosis to a resumable worker: `nhk-audit`, or without '
                    'definitions a general-purpose agent with `model: opus`; never the one-shot '
                    'Explore or Plan agents. Record its agent ID with the diagnostic use. After a failed '
                    '`deep` implementation, this route may be used directly when the diagnosis trigger applies.',
                    'Never continue a diagnostic worker for open items. Its only continuation is the '
                    'one recovery clarification, sent with SendMessage to the recorded worker; if '
                    'that worker cannot be resumed, the clarification lapses and no fresh worker '
                    'replaces it.',
                    'Use Fable only when the human explicitly chooses or approves it for the main '
                    'thread.',
                    'Built-in agents also receive `model: opus` explicitly, so Fable is never '
                    'inherited.']}
PLANNING_ATOMIC_DECLARATIONS = {'Workflow Compatibility': ['The installed or explicitly adopted '
                                                           'Superpowers workflow supplies plan shape, '
                                                           'test workflow, and review prompts; NHK atomic '
                                                           'task sizing, planning detail, role routing, '
                                                           'reuse, and waiting rules override conflicting '
                                                           'generic defaults.',
                            'Preserve its `Files`, `Interfaces`, concrete TDD steps, commands, '
                            'expected results, and necessary code examples. Specify behavior, '
                            'boundaries, and verification; workers own local implementation without a '
                            'mandatory complete code listing in the plan.',
                            'This document is an atomic task-sizing overlay for both Codex and Claude '
                            "Code; preserve the user's chosen SDD or native execution method."],
 'Plan Layers': ['Keep outcome, constraints, architecture, interfaces, and cross-task '
                 'sequencing at plan level.',
                 'An atomic task is the smallest independently testable delivery with a complete '
                 'verification loop worth its own review. Split where a reviewer could accept one '
                 'result and reject its neighbor, including within the same feature.',
                 "Keep Superpowers' small execution steps inside their task. A task may contain "
                 'multiple necessary TDD cycles.',
                 'Group implementation, tests, configuration, migration, and documentation required '
                 "for that task's acceptance.",
                 'Define the delivery before choosing a model; reduce independent decisions and '
                 'context burden without moving all local implementation into the main thread.'],
 'Task Contract': ['File count, code size, and elapsed time are clues, not task-size thresholds. A task may span files; a feature may span tasks.',
                   'One task fits one bounded working context, one observable acceptance result, and '
                   'one independent return; SDD adds one independent reviewer.',
                   'Separate independently acceptable outcomes and judgments; connect dependent tasks '
                   'through explicit interfaces. Keep one transaction, permission decision, or '
                   'recovery path together.',
                   'Batch same-shape mechanical changes only with one transformation rule, an '
                   'explicit file list, shared verification, and no separate judgment. Internal '
                   'execution steps do not become separate dispatches.',
                   '`mechanical` describes deterministic transformations, `standard` clear '
                   'implementation, and `judgment` local design, integration, or debugging decisions. '
                   'Worker class is not a model tier; a small standard task can meet the low-risk '
                   'implementation condition in `worker-policy.md`.'],
 'Dependencies and Execution': ['`Blocked by` lists only real prerequisite tasks and uses '
                                '`None` when there is no dependency.',
                                'Under subagent-driven development, implementation tasks '
                                'remain sequential; dependency metadata does not grant '
                                'parallel-write permission.',
                                'A dispatch brief carries the complete task body, selected '
                                'configuration, and binding `Files`, `Interfaces`, '
                                'acceptance, authority, verification, forbidden actions, '
                                'expected return, and global constraints.',
                                'If a brief helper extracts only the task section, copy '
                                'plan-level constraints into that section or attach one '
                                'self-contained file handoff.',
                                'Use upstream brief, report, diff-package, and ledger artifacts; pass '
                                'relevant interfaces and evidence rather than accumulated session '
                                'history.',
                                'Before increasing capability, separate independent deliveries and '
                                'decisions and resolve missing interfaces or context; preserve '
                                'tightly coupled logic and its verification.',
                                'Split investigation only when it delivers a verifiable conclusion, '
                                'interface contract, or reusable decision; otherwise keep local '
                                'understanding with implementation. Independent investigation starts '
                                'at the default implementation role unless its own difficulty '
                                'justifies more capability.',
                                'Apply `worker-policy.md` for dispatch and review choices. '
                                'Apply `execution-recovery.md` only when its triggers fire.'],
 'Plan Review': ['When many tasks need higher capability, recheck boundaries and shared constraints; '
                 'use no fixed quota and preserve irreducible difficult tasks.']}

MATT_PLANNING_DECLARATIONS = {
    "Workflow Compatibility": (
        PLANNING_PRIMARY_WORKFLOW,
        "When planning a spec, use `to-spec` and `to-tickets` in Matt's configured tracker. "
        "Use native blocking edges where available or one Markdown file per local ticket.",
        "Without triage, pass the configured ready-state mapping or Matt's default `ready-for-agent` to the publishing skill.",
    ),
    "Plan Layers": (
        "Keep shared outcomes, constraints, decisions, and testing seams in the spec. Make each "
        "vertical slice independently testable through the affected layers and small enough for "
        "one fresh context.",
    ),
    "Task Contract": (
        "State end-to-end behavior, observable acceptance criteria, and blocking edges on each "
        "ticket. Link to shared decisions.",
    ),
    "Dependencies and Execution": (
        "With `implement`, handle a small change or named ticket in the current session. "
        "For manual ticket sequences, start a fresh context per ticket.",
        "Use `tdd` at agreed public interfaces. For `implement`, verify and commit before review. "
        "Run `code-review` on this change and commit fixes separately.",
        "Keep ticket state in the configured tracker and link to it from NHK records. "
        "Only the main thread updates it.",
        "Apply `worker-policy.md` for dispatch and review, `execution-recovery.md` only on its triggers.",
        "Schedule the whole spec only when the user selects `implement-spec`.",
        "The main thread checks tracker dependencies. Verify prerequisites have merged and passed "
        "acceptance on the integration branch and external dependencies are resolved. "
        "An open PR alone never blocks downstream work.",
        "Confirm each worker can read the authoritative spec, ticket and required fixtures, "
        "including untracked files. Give pointers, goal, interfaces, write limits, constraints, "
        "test commands and expected evidence.",
        "Assign each ready ticket to a fresh implementer subagent in a new context. "
        "Use separate branches and isolated worktrees based on the integration branch.",
        "Run independent ready tickets concurrently only with isolated writes, state, artifacts, "
        "services and verification resources.",
        "Implementers use `tdd` directly and own all hands-on work, including debugging. "
        "Merge the integration tip into each ticket branch before reporting changes and test results.",
        "A merger subagent merges each result into the integration branch. The main thread verifies "
        "integration and acceptance, then rechecks readiness.",
    ),
    "Wide Changes": (
        "For a wide refactor that cannot land green as vertical slices, expand, migrate in "
        "verifiable batches, then contract. If batches cannot stay green alone, keep the sequence "
        "on an integration branch and finish with an integrate-and-verify ticket.",
    ),
    "Plan Review": (
        "Check spec coverage, slice size, acceptance criteria and blockers first. "
        "For `implement-spec`, run `code-review` for Standards and Spec on the integration branch after all tickets merge. "
        "If findings arise, one fresh implementer fixes and verifies them together. "
        "Verify integrated acceptance before closing tickets.",
    ),
}


def normalized_contract(text: str) -> str:
    return " ".join(text.replace("`", "").split())


def validate_declared_clauses(
    sections: dict[str, str], declarations: dict[str, list[str]], label: str,
    issues: list[str], conflict_pattern: str,
) -> None:
    # Check location before removing known clauses across the document. This also
    # catches appended permissions after a correct declaration and wrapped prose.
    for heading, clauses in declarations.items():
        body = normalized_contract(sections.get(heading, ""))
        for clause in clauses:
            if normalized_contract(clause) not in body:
                issues.append(f"{label} {heading} is missing declared contract {clause!r}")
    remaining = normalized_contract("\n".join(sections.values()))
    for clauses in declarations.values():
        for clause in clauses:
            remaining = remaining.replace(normalized_contract(clause), "")
    if re.search(conflict_pattern, remaining, re.IGNORECASE):
        issues.append(f"{label} contains additional routing or orchestration declarations; use the declared contract only")


def undeclared_clauses(
    sections: dict[str, str], declarations: dict[str, list[str]],
) -> Iterable[str]:
    for body in sections.values():
        for clause in re.split(r"\n\s*\n|\n(?=\s*[-+*]\s)", body):
            remaining = normalized_contract(clause)
            for known in declarations.values():
                for required in known:
                    remaining = remaining.replace(normalized_contract(required), "")
            if remaining:
                yield remaining


def validate_ui_alias_routes(sections: dict[str, str], label: str, issues: list[str]) -> None:
    alias = re.compile(r"\b(?:Extra\s+High|Light|xhigh|max)\b", re.IGNORECASE)
    role = re.compile(r"\b(?:implementation|debugging|recovery|review|workers?|modules?|presets?|models?|effort)\b", re.IGNORECASE)
    selection = re.compile(r"\b(?:use|select|choose)\s+(?:UI\s+)?(?:Extra\s+High|Light|xhigh|max)(?=\s+(?:for|as|to)\b|[.;]|$)", re.IGNORECASE)
    for clause in undeclared_clauses(sections, WORKER_DECLARATIONS):
        if alias.search(clause) and (role.search(clause) or selection.search(clause)):
            issues.append(f"{label} contains an additional effort or UI alias routing declaration; preserve the declared role permissions")


def validate_wait_contract(sections: dict[str, str], label: str, issues: list[str]) -> None:
    # Project verification may have its own timeouts. Outside the orchestration
    # section, inspect only explicit worker/check-in declarations, not every time.
    worker_timing = re.compile(
        r"\b(?:workers?|subagents?|unsolicited|wait(?:-tool)? returns?|silence|poll\w*)\b",
        re.IGNORECASE,
    )
    # A code helper function is not a worker. Outside orchestration, the alias
    # requires both agent-control wording and progress/lifecycle context.
    helper = re.compile(r"\bhelpers?\b(?![ -]+functions?\b)", re.IGNORECASE)
    helper_lifecycle = re.compile(r"\b(?:progress|status|check-in|dispatch\w*|resum\w*|replac\w*|delegat\w*|interrupt\w*|remind\w*)\b", re.IGNORECASE)
    helper_control = re.compile(r"\b(?:check\w*|probe\w*|quer\w*|ping\w*|ask\w*|monitor\w*|dispatch\w*|resum\w*|replac\w*|delegat\w*|interrupt\w*|remind\w*)\b", re.IGNORECASE)
    active = {
        heading: "\n".join(line for _, line in active_markdown_lines(body))
        for heading, body in sections.items()
    }
    sections = {
        heading: "\n".join(
            clause for clause in re.split(r"\n\s*\n|\n(?=\s*[-+*]\s)", body)
            if (heading == "Subagents and Packets" or worker_timing.search(clause)
                or (helper.search(clause) and helper_lifecycle.search(clause) and helper_control.search(clause)))
        )
        for heading, body in active.items()
    }
    clauses = [SDD_PROGRESS_CHECK_RULE, SDD_PROGRESS_CHECK_EXCEPTIONS,
               SDD_WAIT_PREFERENCE, SDD_WAIT_BOUNDARY]
    # Only timing-bearing clauses are exclusive; unrelated canonical rules remain.
    validate_declared_clauses(sections, {"Subagents and Packets": clauses}, label, issues,
                             r"\b(?:\d+\s*(?:seconds?|minutes?)|wait(?:s|ing)?|poll(?:s|ing)?|silence|timeout)\b")


def validate_planning_tasks(sections: dict[str, str], label: str, issues: list[str]) -> None:
    normalized = {key: normalized_contract(value) for key, value in sections.items()}
    for heading, clauses in PLANNING_ATOMIC_DECLARATIONS.items():
        require_section_text(
            normalized, heading,
            [normalized_contract(clause) for clause in clauses], label, issues,
        )
    for clause in undeclared_clauses(sections, PLANNING_ATOMIC_DECLARATIONS):
        # Recognize explicit task/module equations and whole-module delivery
        # requirements while allowing workspace facts about affected modules.
        if re.search(
            r"\btask\s+(?:is|equals?|must\s+be)\s+(?:(?:a|one|the)\s+)?"
            r"(?:(?:whole|complete)\s+)?module\b|"
            r"\btasks?\s+(?:(?:must|should)\s+)?(?:deliver|own|cover|implement)s?\s+"
            r"(?:(?:a|one|the)\s+)?(?:whole|complete)\s+modules?\b|"
            r"\b(?:whole|complete)\s+module\s+(?:per|for\s+(?:each|every))\s+task\b|"
            r"\b(?:every|each) internal(?: TDD)? step (?:is|becomes) (?:a |one )?task\b|"
            r"\bsplit (?:by|based on) (?:file|commit|elapsed)\b|"
            r"\b(?:every|each) task plan must (?:contain|supply) complete implementation code\b",
            clause, re.I,
        ):
            issues.append(f"{label} conflicts with atomic task sizing or planning detail")
        if (re.search(r"\bmodules?\b", clause, re.I)
                and re.search(r"\b(?:mechanical|standard|judgment)\b", clause, re.I)
                and re.search(r"\b(?:workers?|class|whole modules?|complete modules?)\b", clause, re.I)
                and (re.search(r"\b(?:may|must|uses?|assign\w*|rout\w*|classif\w*|permi\w*|allow\w*|select\w*)\b", clause, re.I)
                     or re.search(r"\bworker[ -]+class\s*(?::|\bis\b)", clause, re.I))):
            issues.append(f"{label} contains an additional module worker-class declaration; use the atomic task contract")
    validate_planning_fields(sections, label, issues)


def validate_planning_fields(sections: dict[str, str], label: str, issues: list[str]) -> None:
    task_contract = sections.get("Task Contract", "")
    for field, pattern in PLANNING_FIELD_PATTERNS.items():
        if not pattern.search(task_contract):
            issues.append(f"{label} Task Contract is missing field syntax for {field!r}")
    for token in PLANNING_TASK_CONTRACT_TOKENS:
        if token.lower() not in task_contract.lower():
            issues.append(f"{label} Task Contract is missing {token!r}")


MATT_TICKETS = r"\b(?:every|each|all) (?:the )?(?:(?:ready|Matt) ){0,2}tickets?\b"
MATT_MAIN_WORK = (
    r"\b(?:orchestrator|coordinator|(?:main|primary)[ -](?:thread|agent)) "
    r"(?:(?:must|should|may|can|will|always|directly|itself|personally) )*"
    r"(?:(?:handles?|owns?|does) )?(?:implement(?:s|ation)?|debug(?:s|ging)?)"
    r"(?:(?: and | or |/)(?:implement(?:s|ation)?|debug(?:s|ging)?))? (?:for )?"
)
MATT_MANUAL_TICKET_RE = re.compile(
    r"(?:with|for|in|using) (?:manual )?/?implement(?: mode)?[,:]? (?:the )?"
    rf"{MATT_MAIN_WORK}(?:each|every) (?:ready )?(?:Matt )?ticket "
    r"in (?:a |its own )?(?:fresh|new) (?:session|context)", re.IGNORECASE,
)


def matt_ticket_conflict(clause: str) -> bool:
    # A manual session applies to one ticket only. Check neighboring directives
    # independently, even when they share a paragraph or bullet.
    for part in re.split(r"[.;!?]", clause):
        if MATT_MANUAL_TICKET_RE.fullmatch(part.strip(" -*+")):
            continue
        if re.search(MATT_MAIN_WORK + MATT_TICKETS, part, re.IGNORECASE):
            return True
    return False


def validate_planning_contract(
    headings: Iterable[str], sections: dict[str, str], label: str, issues: list[str],
    *, expected_workflow: str | None = None,
) -> None:
    if tuple(headings) != PLANNING_GUIDE_HEADINGS:
        issues.append(f"{label} headings must be exactly: " + ", ".join(PLANNING_GUIDE_HEADINGS))

    declarations = [
        (heading, line.strip())
        for heading, body in sections.items()
        for line in body.splitlines()
        if re.match(r"^ {0,3}Workflow[ \t]*:", line, re.IGNORECASE)
    ]
    # An unlabeled guide can still pass through the original Superpowers contract.
    workflow = "Superpowers"
    if declarations or expected_workflow is not None:
        choices = (expected_workflow,) if expected_workflow is not None else ("Matt", "Superpowers")
        workflow = next(
            (
                choice for choice in choices
                if declarations == [("Workflow Compatibility", f"Workflow: {choice}")]
            ),
            "",
        )
        if not workflow:
            permitted = " or ".join(repr(f"Workflow: {choice}") for choice in choices)
            issues.append(
                f"{label} Workflow Compatibility must contain exactly one active {permitted} declaration"
            )
            return

    if declarations:
        compatibility = normalized_contract(sections.get("Workflow Compatibility", ""))
        if normalized_contract(PLANNING_OTHER_OWNER) not in compatibility:
            issues.append(f"{label} Workflow Compatibility is missing the route for a workstream with a different owner")

    if workflow == "Matt":
        sdd = r"Superpowers SDD"
        validate_declared_clauses(
            sections, MATT_PLANNING_DECLARATIONS, label, issues,
            rf"\b(?:run|require|use) {sdd} for {MATT_TICKETS}"
            rf"|\b{sdd} is (?:required|mandatory) for {MATT_TICKETS}"
            rf"|{MATT_TICKETS} (?:(?:must|should|shall|always) )*(?:runs?|requires?|uses?|follows?) {sdd}\b"
            r"|\b(?:track|record|maintain) (?:progress|state) (?:separately )?in both ledgers\b",
        )
        extra = undeclared_clauses(sections, MATT_PLANNING_DECLARATIONS)
        if any(matt_ticket_conflict(clause) for clause in extra):
            issues.append(f"{label} contains an orchestration conflict assigning ticket work to the main thread")
        return

    validate_planning_tasks(sections, label, issues)
    compatibility = sections.get("Workflow Compatibility", "")
    if declarations and PLANNING_PRIMARY_WORKFLOW not in normalized_contract(compatibility):
        issues.append(f"{label} Workflow Compatibility is missing {PLANNING_PRIMARY_WORKFLOW!r}")
    for token in SUPERPOWERS_PLANNING_WORKFLOW_TOKENS:
        if token.lower() not in compatibility.lower():
            issues.append(f"{label} Workflow Compatibility is missing {token!r}")
    wide_changes = sections.get("Wide Changes", "")
    for token in PLANNING_WIDE_CHANGE_TOKENS:
        if token.lower() not in wide_changes.lower():
            issues.append(f"{label} Wide Changes is missing {token!r}")


def without_valid_codex_catalogs(codex: str) -> str:
    lines: list[str] = []
    for line in codex.splitlines():
        parsed = codex_tier_members(line)
        if parsed and parsed[1] == CODEX_TIER_PRESETS.get(parsed[0]):
            continue
        lines.append(line)
    return "\n".join(lines)


ROUTING_EXCEPTION_PREFIX = "- Human routing exception:"
ROUTING_EXCEPTION_MARKER_RE = re.compile(r"^\s*-\s+Human routing exception\b", re.IGNORECASE)
ROUTING_EXCEPTION_FIELDS = {"target", "scope", "role", "preset", "approval"}
ROUTING_EXCEPTION_TIERS = {
    "task-implementation": CODEX_EXCEPTION_TIERS,
    "initial-task-review": ("standard", "deep"),
    "local-fix": CODEX_EXCEPTION_TIERS,
    "scoped-re-review": CODEX_EXCEPTION_TIERS,
}


def routing_exception_lines(text: str) -> list[str]:
    return [line for _, line in active_markdown_lines(text)
            if ROUTING_EXCEPTION_MARKER_RE.match(line)]


def unique_json_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    record = dict(pairs)
    if len(record) != len(pairs):
        raise ValueError("duplicate record key")
    return record


def concrete_relative_path(value: str) -> bool:
    if not re.fullmatch(r"[\w .-]+(?:/[\w .-]+)*/?", value):
        return False
    return all(part not in {".", ".."} and part == part.strip()
               for part in value.rstrip("/").split("/"))


def approval_reference(value: str) -> bool:
    if value.startswith("https://"):
        try:
            parsed = urlsplit(value)
            hostname = parsed.hostname
            parsed.port  # Reject malformed or out-of-range ports without fetching the reference.
        except ValueError:
            return False
        return bool(hostname and parsed.path and parsed.fragment
                    and not re.search(r"[\s\x00-\x1f\x7f]", value))
    path, separator, fragment = value.partition("#")
    return bool(separator and path.endswith(".md") and concrete_relative_path(path)
                and re.fullmatch(r"\w[\w.-]*", fragment))


def without_routing_exceptions(
    sections: dict[str, str], label: str, issues: list[str],
) -> dict[str, str]:
    cleaned: dict[str, str] = {}
    seen: set[tuple[str, str, str]] = set()
    for heading, body in sections.items():
        retained: list[str] = []
        for line in body.splitlines():
            if not ROUTING_EXCEPTION_MARKER_RE.match(line):
                retained.append(line)
                continue
            reason = ""
            record = None
            if not line.strip().startswith(ROUTING_EXCEPTION_PREFIX):
                reason = "must start with the exact '- Human routing exception:' label"
            elif heading != "Codex Routing":
                reason = "belongs only in Codex Routing"
            else:
                try:
                    record = json.loads(line.strip().removeprefix(ROUTING_EXCEPTION_PREFIX), object_pairs_hook=unique_json_object)
                except (ValueError, TypeError):
                    reason = "must be one complete JSON object with unique keys and no trailing text"
            if not reason:
                if (not isinstance(record, dict) or set(record) != ROUTING_EXCEPTION_FIELDS
                        or any(not isinstance(value, str) or not value for value in record.values())):
                    reason = "requires exactly five nonempty string fields: target, scope, role, preset, approval"
                elif (not re.fullmatch(r"\w[\w-]{0,79}", record["target"])
                        or re.match(r"^(?:all|any|global|default|current)(?:$|[-_])", record["target"], re.I)
                        or record["target"].lower() in {"project", "workspace", "session"}):
                    reason = "requires a named target, not a blanket or current-context target"
                elif not concrete_relative_path(record["scope"]):
                    reason = "requires a non-root repository-relative scope without traversal or wildcards"
                elif record["role"] not in ROUTING_EXCEPTION_TIERS:
                    reason = "must name one ordinary implementation or review role; it cannot authorize recursion"
                elif not any(record["preset"] in CODEX_TIER_PRESETS[tier]
                             for tier in ROUTING_EXCEPTION_TIERS[record["role"]]):
                    allowed = " or ".join(ROUTING_EXCEPTION_TIERS[record["role"]])
                    reason = f"{record['role']} requires a preset from {allowed}"
                elif not approval_reference(record["approval"]):
                    reason = "requires a specific Markdown-file anchor or HTTPS fragment approval reference"
                else:
                    key = (record["target"], record["scope"], record["role"])
                    if key in seen:
                        reason = "duplicates a target, scope, and role"
                    seen.add(key)
            if reason:
                issues.append(f"{label} human routing exception {reason}")
                retained.append(line)
            # Only a validated record itself is excluded. It cannot exempt any
            # nearby prose or replace the normal section-owned declarations.
        cleaned[heading] = "\n".join(retained)
    return cleaned


def allows_parallel_sdd(clause: str) -> bool:
    parallel = r"(?:in parallel|concurrently)"
    role = r"implement(?:ation|ers?)"
    scope = r"(?:SDD|subagent-driven development)"
    subject = rf"(?:(?:the|Superpowers|{scope})\s+)*{role}"
    action = r"(?:run|work|execute|be (?:run|dispatched|executed))"
    modal = r"(?:may|can|must|should|shall|will|(?:is|are) (?:allowed|permitted) to)"
    grant = (
        rf"(?:^|[,:])\s*[-*+]?\s*(?:"
        rf"{subject}\s+(?:{modal}\s+)?(?:{action}\s+{parallel}|be (?:parallel|concurrent))"
        rf"|(?:parallel|concurrent)\s+{subject}\s+is\s+(?:allowed|permitted|required)"
        rf"|(?:run|dispatch|start|execute)\s+{subject}\s+{parallel}"
        rf"|(?:{scope}\s+)?(?:allows?|permits?|enables?)\s+"
        rf"(?:(?:parallel|concurrent)\s+{subject}|{subject}\s+to\s+{action}\s+{parallel})"
        rf"|parallelize\s+{subject})\b"
    )
    return any(
        re.search(rf"\b{scope}\b", sentence, re.IGNORECASE)
        and re.search(grant, sentence, re.IGNORECASE)
        for sentence in re.split(r"[.;!?]|\b(?:whereas|but|while)\b", clause, flags=re.IGNORECASE)
    )


def validate_worker_policy_contract(
    text: str,
    headings: tuple[str, ...],
    sections: dict[str, str],
    label: str,
    issues: list[str],
) -> None:
    if headings != WORKER_POLICY_HEADINGS:
        issues.append(
            f"{label} headings must be exactly: " + ", ".join(WORKER_POLICY_HEADINGS)
        )

    if len(routing_exception_lines(text)) > len(routing_exception_lines("\n".join(sections.values()))):
        issues.append(f"{label} human routing exception belongs only in the declared Codex Routing section, not generation guidance")
    policy_sections = without_routing_exceptions(sections, label, issues)
    declared_sections = dict(policy_sections)
    # Only exact catalogs in their owning section are exempt from the conflict
    # scan. Row counts and preset order are checked below.
    for heading, body in declared_sections.items():
        if heading == "Codex Routing":
            body = without_valid_codex_catalogs(body)
        for prohibition in (
            "Do not use the `audit` tier for ordinary implementation.",
            "Workers may not inherit Fable for ordinary coding.",
            "The `light` tier must not perform initial task reviews.",
        ):
            body = body.replace(prohibition, "")
        declared_sections[heading] = body
    validate_declared_clauses(
        declared_sections, WORKER_DECLARATIONS, label, issues,
        r"\b(?:Band\s*\d|GPT[- ]|gpt-|modules?|tasks?|mechanical|standard|judgment|"
        r"reviews?|consolidat\w*|repair|fix(?:es)?|Sonnet|Opus|Fable|consult(?:s|ing|ed|ations?|ants?)?)\b|"
        r"\bimplementers?\s+(?:must\s+be\s+)?sequential\b|"
        r"\bimplementation\s+(?:is|remains|runs|must (?:be|remain|run))\s+(?:always\s+)?"
        r"(?:sequential\w*|serial\w*)\b|"
        + TIER_ROUTE_PATTERN + "|" + CODEX_ROUTE_PATTERN,
    )
    if any(allows_parallel_sdd(clause) for clause in undeclared_clauses(declared_sections, WORKER_DECLARATIONS)):
        issues.append(f"{label} contains additional routing that permits parallel SDD implementation")
    validate_ui_alias_routes(declared_sections, label, issues)
    validate_exact_codex_tiers(policy_sections.get("Codex Routing", ""), label, issues)
    validate_codex_declared_presets(policy_sections.get("Codex Routing", ""), label, issues)


def validate_execution_recovery_contract(
    headings: tuple[str, ...],
    sections: dict[str, str],
    label: str,
    issues: list[str],
) -> None:
    validate_diagnostic_route(sections, label, issues)
    normalized = {heading: normalized_contract(body) for heading, body in sections.items()}
    for heading, clauses in CONSULTATION_DECLARATIONS.items():
        require_section_text(normalized, heading, map(normalized_contract, clauses), label, issues)

    # Recognize explicit consultation actors and dispatch/permission/reset syntax,
    # not bare topic words in project facts. Known prohibitions exempt only themselves.
    action = r"\b(?:allow|permit|authorize|dispatch|request|repeat|continue|start|reset|renew)\w*\s+"
    modifiers = (
        r"(?:(?:a|an|the|one|two|three|\d+|second|another|extra|additional|unlimited|more|multiple|"
        r"further|new|fresh(?:-context)?|read-only|targeted|independent|recovery)\s+)*"
    )
    process_object = r"(?:diagnosis|consultations?|clarifications?|follow-ups?)\b"
    allowance_object = (
        r"(?:diagnosis|diagnostic|consultation|clarification|follow-up)\s+"
        r"(?:allowances?|budgets?|limits?|counts?)"
    )
    object_end = (
        r"(?=\s*(?:[;,!?]|\.(?!\w)|$)|\s+(?:for|to|after|before|when|if|until|again|"
        r"as|with|about|without|within|instead|beyond|now)\b)"
    )
    consultation_predicate = (
        r"(?:allow|permit|authoriz|grant|dispatch|request|repeat|continu|start|restart|reset|renew|"
        r"reus|extend|exceed|modif|writ|edit|fix|implement|patch|commit|spawn|delegat|"
        r"recurs|investigat|escalat|approv|decid|overrid|replac)\w*"
    )
    consultation_grant = re.compile(
        r"\b(?:diagnostic workers?|diagnostic use|consultants?|consultations?|diagnosis|"
        r"clarifications?|clarification use|follow-ups?|agreement between agents)"
        r"(?:\s+(?:allowances?|budgets?|limits?|counts?))?\s+"
        # A modal alone is not a grant: "must authenticate" is a project fact.
        # Only permission, scope, or accounting predicates change the contract.
        r"(?:(?:may|can|must|shall)\s+(?:(?:also|then|still|now|always|again|freely)\s+)*"
        r"(?:be\s+)?" + consultation_predicate + r"|"
        r"authorizes?|resets?|renews?|grants?|"
        r"(?:is|are)\s+(?:allowed|permitted|authorized|required|reset|renewed))\b|"
        # Explicit worker/allowance objects and additional counted permissions do
        # not depend on trailing timing prose. Only ambiguous bare topic objects
        # need an end boundary to avoid treating diagnosis logs/codes as a role.
        + action + modifiers
        + r"(?:(?:diagnostic workers?|consultants?|diagnostic use|clarification use|"
        + allowance_object + r")\b(?!/|\.\w)|"
        + process_object + object_end + r")|"
        + action + r"(?:(?:a|an|the)\s+)?"
        r"(?:second|another|extra|additional|unlimited|multiple|further|two|three|[2-9]\d*)\s+"
        + modifiers + process_object + r"(?!/|\.\w)|"
        # Generic use can refer to logs/codes even with a role name or quantity.
        # Recognize it only with a complete policy object in the bounded syntax.
        r"\buses?\s+" + modifiers
        + r"(?:diagnostic workers?|consultants?|diagnostic use|clarification use|"
        + process_object + r")" + object_end,
        re.IGNORECASE,
    )
    consultation_gate = re.compile(
        r"\b(?:ordinary|routine)\s+(?:uncertaint\w*|ambiguit\w*|bugs?)\s+"
        r"(?:requires?|triggers?)\s+(?:an?\s+|independent\s+)*(?:consult\w*|diagnosis)\b|"
        r"\b(?:human approval|permission|consent)\s+(?:is required\s+)?"
        r"(?:before|for)\s+(?:an?\s+|independent\s+)*consult\w*\b|"
        r"\bconsultations?\s+requires?\s+(?:(?:separate|explicit)\s+)?"
        r"(?:human approval|permission|consent)\b|"
        r"\b(?:always|must)\s+consult\s+(?:another|an?|the)\s+(?:agent|worker|model)\b",
        re.IGNORECASE,
    )
    routine_decision = (
        r"(?:(?:every|all|each)\s+)?(?:ordinary|routine|reversible|in-scope)\s+"
        r"(?:(?:engineering|implementation|technical)\s+)?(?:decisions?|choices?)"
    )
    human_decision_gate = re.compile(
        r"\b(?:hand|defer|refer|leave|escalate)\w*\s+"
        rf"(?:(?:every|all|each)\s+(?:decisions?|choices?)|{routine_decision})\s+"
        r"to\s+(?:the\s+)?(?:human|user)\b|"
        r"\b(?:request|require|obtain|await)\w*\s+(?:human|user)\s+"
        rf"(?:approval|confirmation|permission|consent)\s+(?:for|on|before)\s+{routine_decision}\b",
        re.IGNORECASE,
    )
    prohibition = re.compile(
        r"\b(?:do not|never)\s+(?:dispatch|request)\s+(?:a second|another)\s+diagnostic worker[.;]|"
        r"\bdo not allow a second clarification[.;]|"
        r"\bdiagnostic workers must not modify files[.;]|"
        r"\bconsultation never resets repair counts[.;]",
        re.IGNORECASE,
    )
    for clause in undeclared_clauses(sections, CONSULTATION_DECLARATIONS):
        # Normalize ordinary emphasis only for the extra-declaration scan.
        clause = re.sub(r"(?<!\w)(\*{1,2}|_{1,2})(?=\S)(.+?)(?<=\S)\1(?!\w)", r"\2", clause)
        clause = prohibition.sub("", clause)
        if consultation_grant.search(clause) or consultation_gate.search(clause):
            issues.append(f"{label} contains additional consultation permissions; use the declared contract only")
        if human_decision_gate.search(clause):
            issues.append(f"{label} adds a human decision gate for routine engineering choices")

    if headings != EXECUTION_RECOVERY_HEADINGS:
        issues.append(
            f"{label} headings must be exactly: "
            + ", ".join(EXECUTION_RECOVERY_HEADINGS)
        )

    require_section_text(
        sections,
        "Triggers and Accounting",
        (
            "For Superpowers, use systematic-debugging and its architecture check after three failed fixes.",
            "For Matt Pocock, use its native diagnosing-bugs workflow.",
            "five rounds are a ceiling, not a waiting requirement",
            "five fix-review rounds per task",
            "five rounds for the same stable acceptance gap across tasks",
            "A round is one fix attempt (a dispatch in SDD) plus verification and any review required by the selected workflow.",
            "Reaching either the task-round bound or stable-gap bound stops ordinary fixing",
            "Worker, session, model, commit, task rename, or replanning never resets a task or gap count",
            "existing authoritative execution record",
            "In SDD, this is the SDD ledger",
            "do not create an SDD-only or parallel state system",
            "Read-only diagnosis spends no fix round and grants no additional modification authority",
        ),
        label,
        issues,
    )
    require_section_text(
        sections,
        "Main-thread Reassessment",
        (
            "original intent, approved spec and public contracts, verification signal, prior attempts, and cross-task consequences",
            "Classify the failure as implementation, design or ownership, spec conflict, invalid oracle, reviewer error, or external conditions",
            "how the new explanation differs from old hypotheses",
            "concrete command or input, observed result, and expected before-and-after result",
            "original scope and authority",
            "require a human decision",
        ),
        label,
        issues,
    )
    require_section_text(
        sections,
        "Recovery and Stop",
        (
            "at most one recovery fix wave and one independent re-review",
            "may be the sixth modification and supersedes an old absolute “No sixth patch” rule",
            "stop automatic fixes and ask the human",
            "Changing model, plan, or task never renews recovery",
            "Superpowers final review retains one concentrated fix wave and one scoped re-review.",
            "Matt Pocock uses its native review process.",
            "An exhausted earlier gap cannot use final review as another repair allowance",
            "never return to the ordinary loop",
        ),
        label,
        issues,
    )

def strip_html_comments(line: str, in_comment: bool) -> tuple[str, bool]:
    remaining = line
    visible: list[str] = []
    while remaining:
        if in_comment:
            end = remaining.find("-->")
            if end < 0:
                return "".join(visible), True
            remaining = remaining[end + 3 :]
            in_comment = False
            continue
        start = remaining.find("<!--")
        if start < 0:
            visible.append(remaining)
            break
        visible.append(remaining[:start])
        remaining = remaining[start + 4 :]
        in_comment = True
    return "".join(visible), in_comment


def fence_marker(line: str) -> tuple[str, int, int] | None:
    match = FENCE_MARKER_RE.match(line)
    if not match:
        return None
    marker = match.group(2)
    return marker[0], len(marker), match.end()


def active_markdown_lines(text: str) -> Iterable[tuple[int, str]]:
    fence_char: str | None = None
    fence_width = 0
    in_comment = False

    for number, raw_line in enumerate(text.splitlines(), 1):
        if fence_char is not None:
            marker = fence_marker(raw_line)
            if (
                marker is not None
                and marker[0] == fence_char
                and marker[1] >= fence_width
                and raw_line[marker[2] :].strip() == ""
            ):
                fence_char = None
                fence_width = 0
            continue

        visible, in_comment = strip_html_comments(raw_line, in_comment)
        marker = fence_marker(visible)
        if marker is not None:
            fence_char = marker[0]
            fence_width = marker[1]
            continue

        yield number, visible


def valid_import_lines(text: str) -> list[int]:
    imports: list[int] = []

    for number, visible in active_markdown_lines(text):
        trimmed = visible.strip()
        if not trimmed or trimmed.startswith(">"):
            continue
        if trimmed in {"@AGENTS.md", "@./AGENTS.md"}:
            imports.append(number)

    return imports


def active_companion_imports(text: str) -> list[tuple[int, str]]:
    imports: list[tuple[int, str]] = []

    for number, visible in active_markdown_lines(text):
        if not visible.strip() or visible.lstrip().startswith(">"):
            continue
        visible = re.sub(r"`+[^`\n]*`+", "", visible)
        imports.extend(
            (number, match.group(0))
            for match in COMPANION_IMPORT_RE.finditer(visible)
        )

    return imports


def parse_template(
    path: Path, text: str, limit: int, issues: list[str]
) -> list[MarkerBlock]:
    label = path.name
    count = line_count(text)
    if count > limit:
        issues.append(f"{label}: {count} lines exceeds source-template limit {limit}")

    active_kind: str | None = None
    active_line = 0
    active_content: list[str] = []
    blocks: list[MarkerBlock] = []
    seen_types: set[str] = set()

    for number, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        marker = MARKER_RE.fullmatch(stripped)
        if marker:
            kind, action = marker.groups()
            seen_types.add(kind)
            if kind not in MARKER_TYPES:
                issues.append(f"{label}:{number}: unknown marker type {kind}")
            if action == "BEGIN":
                if active_kind is not None:
                    issues.append(
                        f"{label}:{number}: nested marker {kind} inside {active_kind}"
                    )
                    continue
                active_kind = kind
                active_line = number
                active_content = []
                continue

            if active_kind is None:
                issues.append(f"{label}:{number}: marker END without matching BEGIN")
                continue
            if kind != active_kind:
                issues.append(
                    f"{label}:{number}: marker END {kind} does not match {active_kind}"
                )
                continue

            content = "\n".join(active_content)
            first = next(
                (heading_title(item) for item in active_content if heading_title(item)),
                None,
            )
            blocks.append(MarkerBlock(active_kind, content, first, active_line))
            active_kind = None
            active_line = 0
            active_content = []
            continue

        if "[[" in stripped or "]]" in stripped:
            issues.append(f"{label}:{number}: malformed marker syntax")
        if stripped and active_kind is None:
            issues.append(f"{label}:{number}: semantic text outside a marker block")
        if active_kind is not None:
            active_content.append(line)

    if active_kind is not None:
        issues.append(f"{label}:{active_line}: unclosed marker {active_kind}")

    missing_types = MARKER_TYPES - seen_types
    for kind in sorted(missing_types):
        issues.append(f"{label}: required marker type {kind} is absent")

    first_headings: dict[str, int] = {}
    final_headings: list[str] = []
    for block in blocks:
        if block.kind not in FINAL_MARKER_TYPES:
            continue
        if block.first_heading is None:
            issues.append(
                f"{label}:{block.start_line}: final marker block has no Markdown heading"
            )
        elif block.first_heading in first_headings:
            issues.append(
                f"{label}:{block.start_line}: duplicate first heading "
                f"{block.first_heading!r} across final blocks"
            )
        else:
            first_headings[block.first_heading] = block.start_line
        for item in block.content.splitlines():
            match = TOP_HEADING_RE.match(item)
            if match:
                final_headings.append(match.group(1).strip())

    if tuple(final_headings) != FINAL_HEADINGS:
        issues.append(
            f"{label}: final top-level headings must be exactly the seven required "
            "headings in order"
        )

    required_budget_text = (
        "simple: 100 lines",
        "medium: 125 lines",
        "complex: 150 lines",
        "There is no minimum line count",
    )
    for snippet in required_budget_text:
        if snippet not in text:
            issues.append(f"{label}: missing budget contract text {snippet!r}")
    if label == "CLAUDE-template.md" and "35 lines" not in text:
        issues.append(f"{label}: missing thin 35-line limit")

    return blocks


def verbatim_by_heading(blocks: Iterable[MarkerBlock]) -> dict[str, str]:
    return {
        block.first_heading: block.content.strip()
        for block in blocks
        if block.kind == "FINAL_VERBATIM" and block.first_heading is not None
    }


def validate_shared_templates(
    agent_blocks: list[MarkerBlock],
    claude_blocks: list[MarkerBlock],
    claude_text: str,
    issues: list[str],
) -> None:
    agents = verbatim_by_heading(agent_blocks)
    claude = verbatim_by_heading(claude_blocks)

    for heading in sorted(COMMON_VERBATIM_HEADINGS):
        if heading not in agents or heading not in claude:
            issues.append(f"templates: shared verbatim block {heading!r} is missing")
        elif agents[heading] != claude[heading]:
            issues.append(f"templates: shared verbatim block {heading!r} differs")

    agent_only = set(agents) - COMMON_VERBATIM_HEADINGS
    claude_only = set(claude) - COMMON_VERBATIM_HEADINGS
    if agent_only:
        issues.append(
            "AGENTS-template.md: unexpected platform-specific verbatim block(s): "
            + ", ".join(sorted(agent_only))
        )
    if claude_only:
        issues.append(
            "CLAUDE-template.md: unexpected platform-specific verbatim block(s): "
            + ", ".join(sorted(claude_only))
        )

    forbidden_claude_models = re.search(
        r"\b(?:Ultra|Luna|Terra|Sol|Sonnet|Opus|Haiku)\b|\bgpt-\d",
        claude_text,
        re.IGNORECASE,
    )
    if forbidden_claude_models:
        issues.append(
            "CLAUDE-template.md: static model/effort catalog token is forbidden: "
            + forbidden_claude_models.group(0)
        )

    worker_block = agents.get("Subagents and Packets", "")
    worker_contract_tokens = (
        "independent, reviewable packets",
        "fewest workers",
        "Apply `worker-policy.md`",
        "brief self-contained",
        "Run writes sequentially",
        "progress and lifecycle",
        SDD_PROGRESS_CHECK_RULE,
        SDD_PROGRESS_CHECK_EXCEPTIONS,
        SDD_WAIT_PREFERENCE,
        SDD_WAIT_BOUNDARY,
        "main thread owns integration",
    )
    for token in worker_contract_tokens:
        if token not in worker_block:
            issues.append(f"templates: shared worker contract is missing {token!r}")

    validate_wait_contract(agents, "templates: shared worker contract", issues)
    active_sections = second_level_sections("\n".join(agents.values()))
    for heading, clauses in INSTRUCTION_BEHAVIOR.items():
        require_section_text(active_sections, heading, clauses, "shared instruction template", issues)

    for template_name, blocks in (
        ("AGENTS-template.md", agents),
        ("CLAUDE-template.md", claude),
    ):
        context_block = blocks.get("Context and Documentation", "")
        for token in INSTRUCTION_COMPANION_ROUTES:
            if token not in context_block:
                issues.append(
                    f"{template_name}: Context and Documentation conditional companion "
                    f"route is missing {token!r}"
                )


def parse_frontmatter(text: str) -> dict[str, str] | None:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    try:
        end = next(index for index in range(1, len(lines)) if lines[index].strip() == "---")
    except StopIteration:
        return None
    values: dict[str, str] = {}
    for line in lines[1:end]:
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        values[key.strip()] = value.strip()
    return values


def validate_skill(root: Path, name: str, issues: list[str]) -> None:
    path = root / name / "SKILL.md"
    text = read_text(path, issues, f"{name}/SKILL.md")
    if text is None:
        return
    frontmatter = parse_frontmatter(text)
    if frontmatter is None:
        issues.append(f"{name}/SKILL.md: invalid frontmatter fences")
    else:
        if frontmatter.get("name") != name:
            issues.append(
                f"{name}/SKILL.md: frontmatter name must be {name!r}, got "
                f"{frontmatter.get('name')!r}"
            )
        description = frontmatter.get("description")
        if not description:
            issues.append(f"{name}/SKILL.md: frontmatter description is required")
        else:
            leading_word = SKILL_DESCRIPTION_LEADS[name]
            if not description.startswith(f"{leading_word} "):
                issues.append(
                    f"{name}/SKILL.md: description must front-load leading word "
                    f"{leading_word!r}"
                )

    if "## Local References" in text:
        issues.append(
            f"{name}/SKILL.md: replace the flat Local References inventory with "
            "a conditional context pointer beside the branch that needs it"
        )

    handoff_tokens = (
        ROUTER_HANDOFF_TOKENS if name == "welcome-to-nhk" else LEAF_HANDOFF_TOKENS
    )
    if name == "nhk-bootstrap":
        handoff_tokens += BOOTSTRAP_HANDOFF_TOKENS
    for token in handoff_tokens:
        if token not in text:
            issues.append(f"{name}/SKILL.md: router handoff is missing {token!r}")

    active = "\n".join(
        line for _, line in active_markdown_lines(text) if not line.lstrip().startswith(">")
    )
    for token in SKILL_WORKFLOW_CONTRACTS.get(name, ()):
        require_text(active, token, f"{name}/SKILL.md workflow lifecycle", issues)

    update_contracts = {
        "welcome-to-nhk": ("when the user requests upkeep", "after an NHK update needs workspace reconciliation"),
        "nhk-upkeep": (
            "On every upkeep run, compare NHK-owned rules against the currently installed reference contracts",
            "even when workspace documents look complete and project facts have not changed",
            "Reuse applicable content already read in this context only when it is unchanged",
            "Preserve correct project facts and human-authorized exceptions",
            "every compared surface matches the current installed contract or has a recorded human-authorized exception or unresolved conflict",
        ),
    }
    for token in update_contracts.get(name, ()):
        if token not in text:
            issues.append(f"{name}/SKILL.md: NHK update reconciliation is missing {token!r}")

    if name in ("nhk-bootstrap", "nhk-upkeep"):
        for token in (
            "Reconcile atomic task sizing, planning detail",
            "Preserve completed and in-flight task identities and progress",
            "without resetting acceptance-gap counts",
            "Follow the worker-policy template migration contract for legacy module-role records and tier changes",
        ):
            if token not in text:
                issues.append(f"{name}/SKILL.md: atomic migration is missing {token!r}")

    for companion in (
        "coding-agent-guide.md",
        "implementation-planning.md",
        "worker-policy.md",
        "execution-recovery.md",
        "documentation-governance.md",
    ):
        if f"`{companion}`" not in text:
            issues.append(
                f"{name}/SKILL.md: five-companion foundation must name "
                f"`{companion}`"
            )

    if name in CLAUDE_AGENT_SKILLS and "../references/claude-agents-template.md" not in text:
        issues.append(
            f"{name}/SKILL.md: Claude agent definitions must route through "
            "`../references/claude-agents-template.md`"
        )

    reference_root = (root / "references").resolve()
    for match in REFERENCE_RE.finditer(text):
        relative = match.group(0)
        target = (path.parent / relative).resolve()
        try:
            target.relative_to(reference_root)
        except ValueError:
            issues.append(f"{name}/SKILL.md: reference escapes references/: {relative}")
            continue
        if not target.is_file():
            issues.append(f"{name}/SKILL.md: unresolved local reference {relative}")


def require_text(
    text: str,
    snippet: str,
    label: str,
    issues: list[str],
    *,
    case_sensitive: bool = True,
) -> None:
    haystack = text if case_sensitive else text.lower()
    needle = snippet if case_sensitive else snippet.lower()
    if needle not in haystack:
        issues.append(f"{label}: missing required fact {snippet!r}")


def validate_readmes(root: Path, issues: list[str]) -> None:
    english = read_text(root / "README.md", issues, "README.md")
    chinese = read_text(root / "README_CN.md", issues, "README_CN.md")
    if english is None or chinese is None:
        return

    if not re.search(r"\[中文\]\((?:\./)?README_CN\.md\)", english):
        issues.append("README.md: missing Chinese cross-link")
    if not re.search(r"\[English\]\((?:\./)?README\.md\)", chinese):
        issues.append("README_CN.md: missing English cross-link")

    require_text(english, "five recurring jobs", "README.md", issues, case_sensitive=False)
    if not re.search(r"5\s*类", chinese):
        issues.append("README_CN.md: must describe the same 5 类 recurring jobs")

    for name in (*SKILLS, *REFERENCES):
        require_text(english, name, "README.md", issues)
        require_text(chinese, name, "README_CN.md", issues)

    for label, content in (("README.md", english), ("README_CN.md", chinese)):
        for entrypoint in ("`implement`", "`implement-spec`"):
            require_text(content, entrypoint, label, issues)
        for token in ("Workflow: Matt", "Workflow: Superpowers", "docs/agents/issue-tracker.md",
                      "GLOSSARY.md", ".scratch/<feature>/spec.md", CODEX_MAIN_GUIDANCE[Path(label)]):
            require_text(content, token, label, issues)

    normalized_install = normalize_space(INSTALL_COMMAND)
    if normalized_install not in normalize_space(english):
        issues.append("README.md: sibling install command is missing or inconsistent")
    if normalized_install not in normalize_space(chinese):
        issues.append("README_CN.md: sibling install command is missing or inconsistent")

    normalized_validator = normalize_space(VALIDATOR_INSTALL_COMMAND)
    if normalized_validator not in normalize_space(english):
        issues.append("README.md: optional install-validator command is missing")
    if normalized_validator not in normalize_space(chinese):
        issues.append("README_CN.md: optional install-validator command is missing")
    for command in VALIDATOR_COMPANION_COMMANDS:
        normalized = normalize_space(command)
        if normalized not in normalize_space(english):
            issues.append(f"README.md: companion-validator command is missing: {command}")
        if normalized not in normalize_space(chinese):
            issues.append(
                f"README_CN.md: companion-validator command is missing: {command}"
            )

    for token in ("scripts/", "tests/", "not runtime", "optional", "refresh", "discover"):
        require_text(english, token, "README.md", issues, case_sensitive=False)
    for token in ("scripts/", "tests/", "不属于运行时", "可选", "刷新", "可发现"):
        require_text(chinese, token, "README_CN.md", issues, case_sensitive=False)
    for token in (
        "eleven controlled references",
        "Claude's light helper runs Haiku",
        "every other Claude helper runs Opus",
        "Claude Code main thread, we suggest Opus high",
        "five stable guides",
        "Superpowers overlay",
        "permissions tied to the role",
        "sorts helper work into four capability tiers",
        "both must pass",
        "one recovery fix and one independent re-review",
        "`standard` defaults to Astra high",
        "Choose Sol xhigh when a helper needs a lot of context at once or an explicit cost limit favors Sol",
        "`light` uses Sol xhigh",
        "`deep` and read-only `audit` use Astra xhigh",
        "Astra max is reserved for a single read-only consultation",
        "NHK never dispatches Ultra or Persistent automatically",
        "human-facing suggestion only",
        "you choose the main-thread model and effort",
        "NHK worker permissions do not depend on that choice",
        "smallest independently testable deliveries",
        "The plan need not contain complete implementation code",
    ):
        require_text(english, token, "README.md", issues, case_sensitive=False)
    for token in (
        "十一个受控 reference",
        "Claude 的 light 帮手使用 Haiku",
        "其余帮手全部使用 Opus",
        "Claude Code 主线程，建议使用 Opus high",
        "五份配套说明",
        "Superpowers overlay",
        "权限按工作角色确定",
        "把帮手的工作分成四个能力档位",
        "需求符合度与实现质量结论，两项都要通过",
        "一轮恢复修正和一次复审",
        "`standard` 默认用 Astra high",
        "需要同时阅读大量材料，或明确的费用限制让 Sol 更合适时，可选 Sol xhigh",
        "`light` 使用 Sol xhigh",
        "`deep` 和只读 `audit` 使用 Astra xhigh",
        "Astra max 只用于一次只读咨询",
        "NHK 不会自动派发 Ultra 或 Persistent",
        "这只是给使用者的建议",
        "主线程型号和 effort 由你选择",
        "NHK 的 worker 权限不依赖该选择",
        "能够独立测试、值得独立审查的最小交付",
        "计划不必给出完整实现代码",
    ):
        require_text(chinese, token, "README_CN.md", issues, case_sensitive=False)
    for token in ("five-round limit", "same unresolved problem across tasks"):
        require_text(english, token, "README.md", issues, case_sensitive=False)
    for token in ("每项任务最多五轮普通修复与复审", "同一个未解决的问题"):
        require_text(chinese, token, "README_CN.md", issues, case_sensitive=False)
    for token in (
        "routing table is the shallow code map",
        "Thin CLAUDE imports only AGENTS",
        "backticked literal paths",
        "load on demand",
    ):
        require_text(english, token, "README.md", issues, case_sensitive=False)
    for token in (
        "路由表就是新手需要的浅层 code map",
        "thin CLAUDE 只 import AGENTS",
        "反引号普通路径",
        "按需读取",
    ):
        require_text(chinese, token, "README_CN.md", issues, case_sensitive=False)

    old_layout_patterns = (
        r"<skills-root>/nhk(?:/|\b)",
        r"\.agents/skills/nhk(?:/|\b)",
        r"\.claude/skills/nhk(?:/|\b)",
    )
    for label, text in (("README.md", english), ("README_CN.md", chinese)):
        for pattern in old_layout_patterns:
            if re.search(pattern, text):
                issues.append(f"{label}: old extra nhk/ install layer is forbidden")


def validate_repo_split(root: Path, issues: list[str]) -> None:
    agents = read_text(root / "AGENTS.md", issues, "AGENTS.md")
    claude = read_text(root / "CLAUDE.md", issues, "CLAUDE.md")
    if agents is not None and "NHK Repository Agent Instructions" not in agents:
        issues.append("AGENTS.md: root agent-maintenance role is not declared")
    if claude is not None:
        imports = valid_import_lines(claude)
        if len(imports) != 1:
            issues.append("CLAUDE.md: repo entrypoint must contain one valid AGENTS import")
        if line_count(claude) > 35:
            issues.append("CLAUDE.md: repo thin adapter exceeds 35 lines")
        headings = [match.group(1).strip() for line in claude.splitlines() if (match := TOP_HEADING_RE.match(line))]
        if any(heading in FINAL_HEADINGS for heading in headings):
            issues.append("CLAUDE.md: repo thin adapter mixes in standalone headings")


def validate_forbidden_legacy(root: Path, issues: list[str]) -> None:
    paths = [root / "README.md", root / "README_CN.md"]
    paths.extend(root / skill / "SKILL.md" for skill in SKILLS)
    paths.extend(root / "references" / name for name in REFERENCES)
    patterns = (
        ("Opus 4.7", re.compile(r"\bOpus\s+4\.7\b", re.IGNORECASE)),
        (
            "model price table",
            re.compile(
                r"(?:\b(?:model\s+)?(?:price|pricing|cost)\b[^\n]{0,80}"
                r"(?:US\$|\$|USD|CNY|RMB|¥|￥)\s*\d|"
                r"(?:US\$|\$|USD|CNY|RMB|¥|￥)\s*\d[^\n]{0,80}"
                r"\b(?:tokens?|million|1m)\b)",
                re.IGNORECASE,
            ),
        ),
        (
            "static effort enumeration",
            re.compile(
                r"\beffort(?:\s+levels?)?\s*(?::|are)\s*"
                r"[^\n]*(?:,|/|\|)[^\n]*(?:,|/|\|)",
                re.IGNORECASE,
            ),
        ),
        (
            "fixed timeout",
            re.compile(
                r"\b(?:120000|180000|300000)\b|"
                r"\b(?:120|180|300)\s*(?:s|secs?|seconds?|秒)\b",
                re.IGNORECASE,
            ),
        ),
        (
            "40k token cap",
            re.compile(r"\b(?:40,?000|40k)\s+tokens?\b", re.IGNORECASE),
        ),
        (
            "80% default coverage",
            re.compile(
                r"(?:\bcoverage\b[^\n]{0,60}\b80%|\b80%[^\n]{0,60}\bcoverage\b)",
                re.IGNORECASE,
            ),
        ),
        ("old adopt wording", re.compile(r"\bonly imitated\b", re.IGNORECASE)),
        (
            "static deployment table",
            re.compile(
                r"Valid deployment options include|Supported effort levels are|Recommended deployment guidance",
                re.IGNORECASE,
            ),
        ),
        (
            "strict preset ladder",
            re.compile(re.escape(LEGACY_CODEX_PRESET_LADDER), re.IGNORECASE),
        ),
    )
    allowed_versioned_model_surfaces = {
        Path("references/worker-policy-template.md"),
        Path("references/validation-scenarios.md"),
    }
    versioned_model = re.compile(r"\bgpt-\d[\w.-]*\b", re.IGNORECASE)
    for path in paths:
        if not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            continue
        relative = path.relative_to(root)
        if relative != Path("references/worker-policy-template.md") and routing_exception_lines(text):
            issues.append(f"{relative}: human routing exception belongs only in the worker-policy Codex Routing contract")
        model_text = text
        if relative in CODEX_MAIN_GUIDANCE:
            model_text = model_text.replace(CODEX_MAIN_GUIDANCE[relative], "", 1)
        model_matches = list(versioned_model.finditer(model_text))
        if relative not in allowed_versioned_model_surfaces and model_matches:
            issues.append(
                f"{relative}: forbidden versioned model outside Codex policy surfaces: "
                f"{model_matches[0].group(0)}"
            )
        for label, pattern in patterns:
            scan_text = text
            if label == "fixed timeout" and relative in {
                Path("references/AGENTS-template.md"),
                Path("references/CLAUDE-template.md"),
            }:
                # The approved check-in interval is not a worker timeout.
                scan_text = scan_text.replace(SDD_PROGRESS_CHECK_RULE, "")
            match = pattern.search(scan_text)
            if match:
                issues.append(f"{relative}: forbidden {label}: {match.group(0)}")


def validate_claude_agents_template(text: str, issues: list[str]) -> None:
    label = "claude-agents-template.md"
    blocks = re.findall(r"```yaml\n---\n(.*?)\n---\n```", text, re.DOTALL)
    definitions: list[tuple[str, dict[str, str]]] = []
    for block in blocks:
        fields: dict[str, str] = {}
        for line in block.splitlines():
            key, separator, value = line.partition(":")
            if separator:
                fields[key.strip()] = value.strip()
        definitions.append((fields.get("name", ""), fields))

    names = tuple(name for name, _ in definitions)
    if names != CLAUDE_AGENT_DEFINITIONS:
        issues.append(
            f"{label}: definitions must be exactly {', '.join(CLAUDE_AGENT_DEFINITIONS)} in order; "
            f"found {', '.join(names) or 'none'}"
        )

    ranks: list[int] = []
    opus_definitions = 0
    for name, fields in definitions:
        model = CLAUDE_AGENT_MODELS.get(name)
        if model and fields.get("model") != model:
            issues.append(f"{label}: {name} must declare model: {model}")
        allowed = CLAUDE_WORKER_EFFORTS.get(model or "", ())
        effort = fields.get("effort", "")
        if model and effort not in allowed:
            issues.append(
                f"{label}: {name} effort must be one of {', '.join(allowed)}; "
                "the top Opus effort level stays with the main thread"
            )
        elif model == "opus":
            ranks.append(CLAUDE_EFFORTS.index(effort))
        if model == "opus":
            opus_definitions += 1
        description = fields.get("description", "")
        if "worker-policy.md" not in description or re.search(r"proactiv", description, re.IGNORECASE):
            issues.append(
                f"{label}: {name} description must point back to worker-policy.md and "
                "never invite proactive delegation"
            )
        denied = {tool.strip() for tool in fields.get("disallowedTools", "").split(",")}
        if name == CLAUDE_READ_ONLY_DEFINITION and not {"Write", "Edit"} <= denied:
            issues.append(f"{label}: {name} must deny Write and Edit through disallowedTools")
    if len(ranks) == opus_definitions and any(low >= high for low, high in zip(ranks, ranks[1:])):
        issues.append(f"{label}: Opus effort must rise strictly with definition order")

    forbidden = re.search(r"\b(?:Sonnet|Fable|inherit)\b", text, re.IGNORECASE)
    if forbidden:
        issues.append(
            f"{label}: Haiku and Opus definitions must not name {forbidden.group(0)!r}"
        )
    for token in CLAUDE_RETIRED_DEFINITION_TOKENS:
        if token not in text:
            issues.append(f"{label}: retired definitions contract is missing {token!r}")
    if "## Shared Body" not in text or "Your final message ends your run" not in text:
        issues.append(f"{label}: Shared Body must define the worker's final report")
    for token in ("Source-template hard limit: 80 lines", "Never use a Claude `@` import"):
        require_text(text, token, label, issues)


def validate_source(root: Path) -> list[str]:
    issues: list[str] = []
    if not root.is_dir():
        return [f"source root does not exist or is not a directory: {root}"]

    for name in REFERENCES:
        if not (root / "references" / name).is_file():
            issues.append(f"references/{name}: missing required controlled reference")
    for skill in SKILLS:
        validate_skill(root, skill, issues)

    setup_path = "references/dependency-setup.md"
    setup = read_text(root / setup_path, issues, setup_path)
    if setup is not None:
        for token in ("disable-model-invocation: true", "Honor an existing selection.", "Skip installation."):
            require_text(setup, token, setup_path, issues)

    parsed: dict[str, list[MarkerBlock]] = {}
    texts: dict[str, str] = {}
    for name, limit in SOURCE_TEMPLATE_LIMITS.items():
        path = root / "references" / name
        text = read_text(path, issues, f"references/{name}")
        if text is None:
            continue
        texts[name] = text
        parsed[name] = parse_template(path, text, limit, issues)

    if all(name in parsed for name in SOURCE_TEMPLATE_LIMITS):
        validate_shared_templates(
            parsed["AGENTS-template.md"],
            parsed["CLAUDE-template.md"],
            texts["CLAUDE-template.md"],
            issues,
        )

    for name, limit in PLAIN_REFERENCE_SOURCE_LIMITS.items():
        path = root / "references" / name
        text = read_text(path, issues, f"references/{name}")
        if text is None:
            continue
        count = line_count(text)
        if count > limit:
            issues.append(
                f"{name}: {count} lines exceeds source-template limit {limit}"
            )

    coding_template = read_text(
        root / "references" / "coding-agent-guide-template.md",
        issues,
        "references/coding-agent-guide-template.md",
    )
    if coding_template is not None:
        for token in (*TASK_ROUTING_COLUMNS, "80 lines"):
            require_text(
                coding_template,
                token,
                "coding-agent-guide-template.md",
                issues,
            )

    planning_template = read_text(
        root / "references" / "implementation-planning-template.md",
        issues,
        "references/implementation-planning-template.md",
    )
    if planning_template is not None:
        for workflow, start_heading, end_heading in (
            ("Superpowers", "## Required Final Shape", "## Matt Final Shape"),
            ("Matt", "## Matt Final Shape", "## Final Check"),
        ):
            headings, sections = final_shape_sections(
                planning_template, start_heading=start_heading, end_heading=end_heading,
            )
            validate_planning_contract(
                headings, sections, f"implementation-planning-template.md ({workflow})",
                issues, expected_workflow=workflow,
            )
        require_text(planning_template, "80 lines", "implementation-planning-template.md", issues)

    worker_template = read_text(
        root / "references" / "worker-policy-template.md",
        issues,
        "references/worker-policy-template.md",
    )
    if worker_template is not None:
        headings, sections = final_shape_sections(worker_template)
        validate_worker_policy_contract(
            worker_template,
            headings,
            sections,
            "worker-policy-template.md",
            issues,
        )
        for token in (
            "Final file hard limit: 100 lines",
            "Source-template hard limit: 140 lines",
            "Start with `# Worker Policy`",
            "Never use a Claude `@` import",
            "same single task, scope, and confirmed approval",
            "never copy its authorization across the new tasks",
            "Legacy tier migration",
            "retired Terra, GPT-6.1 Sol, GPT-6 Astra and GPT-6.2 Astra",
            "Sol approved only for `deep` cannot move to `standard` or authorize Astra.",
            "its role and preset still match an originally approved ordinary tier",
            "Never transfer approval across tiers or presets",
            "retain the evidence and suspend only the affected exception",
        ):
            require_text(worker_template, token, "worker-policy-template.md", issues)

    claude_agents_template = read_text(
        root / "references" / "claude-agents-template.md",
        issues,
        "references/claude-agents-template.md",
    )
    if claude_agents_template is not None:
        validate_claude_agents_template(claude_agents_template, issues)

    recovery_template = read_text(
        root / "references" / "execution-recovery-template.md",
        issues,
        "references/execution-recovery-template.md",
    )
    if recovery_template is not None:
        headings, sections = final_shape_sections(recovery_template)
        validate_execution_recovery_contract(
            headings,
            sections,
            "execution-recovery-template.md",
            issues,
        )
        for token in (
            "Final file hard limit: 80 lines",
            "Source-template hard limit: 140 lines",
            "Start with `# Execution Recovery`",
            "Never use a Claude `@` import",
        ):
            require_text(
                recovery_template,
                token,
                "execution-recovery-template.md",
                issues,
            )

    governance_template = read_text(
        root / "references" / "documentation-governance-template.md",
        issues,
        "references/documentation-governance-template.md",
    )
    if governance_template is not None:
        for token in (
            *DOC_GOVERNANCE_HEADINGS,
            "100 lines",
            "`implementation-planning.md`",
        ):
            require_text(
                governance_template,
                token,
                "documentation-governance-template.md",
                issues,
            )
        _, shape_sections = final_shape_sections(governance_template)
        require_section_text(
            shape_sections,
            "Document Roles",
            ("`Workflow: Matt`", "`Workflow: Superpowers`"),
            "documentation-governance-template.md workflow lifecycle",
            issues,
        )
        require_section_text(
            shape_sections,
            "Archive Transition Invariants",
            (
                "A workstream keeps its owning workflow when the default changes.",
                "Matt indexes originals in place.",
                "Superpowers verifies copies and index before any move.",
            ),
            "documentation-governance-template.md workflow lifecycle",
            issues,
        )
        roles = shape_sections.get("Document Roles", "")
        for name, pattern in GOVERNANCE_ROLE_PATH_RES:
            if not pattern.search(roles):
                issues.append(
                    "documentation-governance-template.md Required Final Shape "
                    f"Document Roles is missing `{name}`"
                )

    validate_readmes(root, issues)
    validate_repo_split(root, issues)
    validate_forbidden_legacy(root, issues)
    return issues


def validate_install(install_root: Path, source_root: Path) -> list[str]:
    issues: list[str] = []
    if not install_root.is_dir():
        return [f"install root does not exist or is not a directory: {install_root}"]

    nested_root = install_root / "nhk"
    if all((nested_root / name).exists() for name in (*SKILLS, "references")) and not all(
        (install_root / name).exists() for name in (*SKILLS, "references")
    ):
        issues.append(
            "NHK install is one level too deep under nhk/; the four skill directories "
            "and references/ must be siblings directly under the selected install root"
        )

    required_paths = [Path(skill) / "SKILL.md" for skill in SKILLS]
    required_paths.extend(Path("references") / name for name in REFERENCES)
    for relative in required_paths:
        installed = install_root / relative
        source = source_root / relative
        if not installed.is_file():
            issues.append(f"{relative}: missing from install root")
            continue
        if not source.is_file():
            issues.append(f"{relative}: missing from validator source package")
            continue
        try:
            if installed.read_bytes() != source.read_bytes():
                issues.append(f"{relative}: differs from source package (mixed or stale install)")
        except OSError as error:
            issues.append(f"{relative}: cannot compare install file ({error})")

    for skill in SKILLS:
        validate_skill(install_root, skill, issues)
    return issues


def validate_governance_workflow(
    text: str, sections: dict[str, str], issues: list[str]
) -> None:
    def workflow_lines(lines: Iterable[str]) -> list[str]:
        return [
            line.strip()
            for line in lines
            if re.match(r"^ {0,3}workflow[ \t]*:", line, re.IGNORECASE)
        ]

    markers = workflow_lines(line for _, line in active_markdown_lines(text))
    role_markers = workflow_lines(sections.get("Document Roles", "").splitlines())
    accepted = {"Workflow: Matt", "Workflow: Superpowers"}
    if markers and (len(markers) != 1 or markers != role_markers or markers[0] not in accepted):
        issues.append(
            "doc-governance workflow requires one 'Workflow: Matt' or "
            "'Workflow: Superpowers' line under Document Roles"
        )


def validate_final(
    path: Path, kind: str, mode: str | None, complexity: str | None
) -> list[str]:
    issues: list[str] = []
    text = read_text(path, issues, str(path))
    if text is None:
        return issues

    lower = text.lower()
    if kind != "worker-policy" and routing_exception_lines(text):
        issues.append("human routing exception belongs only in worker-policy Codex Routing")
    for number, imported in active_companion_imports(text):
        issues.append(
            f"final file auto-imports companion {imported!r} at line {number}; "
            "use a backticked literal path and load it on demand"
        )
    if FINAL_MARKER_LEAK_RE.search(text):
        issues.append("final file contains a template marker")
    generation_leaks = (
        "generation contract",
        "replace this guidance",
        "replace explanatory examples",
        "source-template hard limit",
        "hard line limits for",
        "choose exactly one mode",
        "marker protocol",
        "template usage",
    )
    for leak in generation_leaks:
        if leak in lower:
            issues.append(f"final file contains generation-only text: {leak!r}")
    if kind == "planning-guide" and "template contract" in lower:
        issues.append("final file contains generation-only text: 'template contract'")
    if kind == "planning-guide" and re.search(
        r"<(?:one observable|task identifiers|mechanical\s*\|\s*standard\s*\|\s*judgment)",
        text,
        re.IGNORECASE,
    ):
        issues.append("final file contains a generation-only planning placeholder")

    headings = [
        match.group(1).strip()
        for _, line in active_markdown_lines(text)
        if (match := TOP_HEADING_RE.match(line))
    ]
    all_heading_titles = [
        title
        for _, line in active_markdown_lines(text)
        if (title := heading_title(line))
    ]
    forbidden_heading_names = {
        "NHK Governance",
        "NHK Govern",
        "Instruction Coverage",
        "Template Notes",
        "Agent Instructions Template",
        "Claude Code Project Instructions Template",
    }
    for _, line in active_markdown_lines(text):
        title = heading_title(line)
        if title in forbidden_heading_names:
            issues.append(f"final file contains invented governance heading {title!r}")

    if kind in COMPANION_FINAL_LIMITS:
        count = line_count(text)
        limit = COMPANION_FINAL_LIMITS[kind]
        if count > limit:
            issues.append(f"{kind} final file has {count} lines; limit is {limit}")

        h1_headings = [
            match.group(1).strip()
            for _, line in active_markdown_lines(text)
            if (match := re.match(r"^#(?!#)\s+(.+?)\s*$", line))
        ]
        expected_h1 = {
            "coding-guide": "Coding Agent Guide",
            "planning-guide": "Implementation Planning",
            "worker-policy": "Worker Policy",
            "execution-recovery": "Execution Recovery",
            "doc-governance": "Documentation Governance",
        }[kind]
        if h1_headings != [expected_h1]:
            issues.append(
                f"{kind} final file must have exactly one '# {expected_h1}' heading"
            )

        if kind == "coding-guide":
            if "Task Routing" not in headings:
                issues.append("coding-guide final file is missing 'Task Routing'")
            header_rows = [
                tuple(cell.strip() for cell in line.strip().strip("|").split("|"))
                for line in text.splitlines()
                if line.strip().startswith("|")
            ]
            if TASK_ROUTING_COLUMNS not in header_rows:
                issues.append(
                    "coding-guide Task Routing table must use columns: "
                    + ", ".join(TASK_ROUTING_COLUMNS)
                )
            expected_headings = tuple(
                heading for heading in CODING_GUIDE_HEADINGS if heading in headings
            )
            if tuple(headings) != expected_headings:
                unexpected = next(
                    (
                        heading
                        for heading in headings
                        if heading not in CODING_GUIDE_HEADINGS
                    ),
                    None,
                )
                if unexpected is not None:
                    issues.append(
                        f"coding-guide final file contains unexpected section {unexpected!r}"
                    )
                else:
                    issues.append(
                        "coding-guide final sections must follow Task Routing, "
                        "Shared Entry Points, Search and Boundary Hints order"
                    )
            for heading in headings:
                if heading in LEGACY_CODING_GUIDE_HEADINGS:
                    issues.append(
                        f"coding-guide final file contains legacy section {heading!r}"
                    )
        elif kind == "planning-guide":
            validate_planning_contract(headings, second_level_sections(text), "planning-guide", issues)
        elif kind == "worker-policy":
            validate_worker_policy_contract(
                text,
                tuple(headings),
                second_level_sections(text),
                "worker-policy final file",
                issues,
            )
        elif kind == "execution-recovery":
            validate_execution_recovery_contract(
                tuple(headings),
                second_level_sections(text),
                "execution-recovery final file",
                issues,
            )
        else:
            if tuple(headings[: len(DOC_GOVERNANCE_HEADINGS)]) != DOC_GOVERNANCE_HEADINGS:
                issues.append(
                    "doc-governance final headings must begin with: "
                    + ", ".join(DOC_GOVERNANCE_HEADINGS)
                )
            allowed_headings = set(DOC_GOVERNANCE_HEADINGS) | {
                "Project-Specific Exceptions"
            }
            for heading in headings:
                if heading not in allowed_headings:
                    issues.append(
                        f"doc-governance final file contains unexpected section {heading!r}"
                    )
            sections = second_level_sections(text)
            validate_governance_workflow(text, sections, issues)
            if "implementation-planning.md" not in lower:
                issues.append("doc-governance planning lifecycle is missing 'implementation-planning.md'")
            archive_lines = sections.get("Archive Transition Invariants", "").splitlines()
            if not any(
                line.strip() and not line.lstrip().startswith(">") and not heading_title(line.strip())
                for line in archive_lines
            ):
                issues.append("doc-governance requires a nonempty Archive Transition Invariants section")
            roles = sections.get("Document Roles", "")
            for name, pattern in GOVERNANCE_ROLE_PATH_RES:
                if not pattern.search(roles):
                    issues.append(
                        f"doc-governance Document Roles is missing `{name}`"
                    )
        return issues

    imports = valid_import_lines(text)
    count = line_count(text)
    if mode == "thin":
        if count > 35:
            issues.append(f"thin CLAUDE file has {count} lines; limit is 35")
        if len(imports) != 1:
            issues.append("thin CLAUDE file must contain exactly one valid import line")
        if any(heading in (*FINAL_HEADINGS, "Agent skills") for heading in all_heading_titles):
            issues.append("thin CLAUDE file mixes in standalone headings")
        return issues

    selected_complexity = complexity or "complex"
    limit = FINAL_LIMITS[selected_complexity]
    if count > limit:
        issues.append(
            f"{selected_complexity} standalone file has {count} lines; limit is {limit}"
        )
    nhk_headings = tuple(heading for heading in headings if heading != "Agent skills")
    if nhk_headings != FINAL_HEADINGS:
        issues.append(
            "standalone final top-level headings must be exactly the seven required "
            "headings in order"
        )
    sections = second_level_sections(text)
    if "Agent skills" in headings:
        if headings.count("Agent skills") != 1:
            issues.append("standalone file must contain at most one Matt Agent skills section")
        navigation = sections["Agent skills"]
        targets = {"Issue tracker": "issue-tracker", "Domain docs": "domain", "Triage labels": "triage-labels"}
        # Preserve the native subsection-to-guide mapping when Matt supplied headings.
        parts = re.split(r"^###(?!#)\s+([^\n]+?)\s*$", navigation, flags=re.MULTILINE)
        named = {title.casefold(): body for title, body in zip(parts[1::2], parts[2::2])}
        linked = False
        for section, guide in targets.items():
            path_pattern = rf"(?:^|[\s`(])(?:\./)?docs/agents/{guide}\.md(?=$|[\s`)]|[.,](?=\s|$))"
            body = named.get(section.casefold(), parts[0])
            if re.search(path_pattern, body, re.MULTILINE):
                linked = True
            elif section.casefold() in named or re.search(path_pattern, navigation, re.MULTILINE):
                issues.append(f"Agent skills must point to docs/agents/{guide}.md under {section}")
        if not linked:
            issues.append("Agent skills must point to at least one configured Matt guide")
    if imports:
        issues.append("standalone final file mixes in a thin AGENTS import")
    for heading, clauses in INSTRUCTION_BEHAVIOR.items():
        require_section_text(sections, heading, clauses, "standalone final", issues)
    validate_wait_contract(sections, "standalone final", issues)
    context = sections.get("Context and Documentation", "")
    for route in INSTRUCTION_COMPANION_ROUTES:
        if route not in context:
            companion = next(
                name
                for name in (
                    "coding-agent-guide.md",
                    "implementation-planning.md",
                    "worker-policy.md",
                    "execution-recovery.md",
                    "documentation-governance.md",
                )
                if name in route
            )
            issues.append(
                "standalone final Context and Documentation must contain the "
                f"conditional literal route for `{companion}`"
            )
    return issues


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Read-only deterministic validation for NHK source, installs, and final files."
    )
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--root", type=Path, help="validate an NHK source repository")
    modes.add_argument("--install-root", type=Path, help="validate an installed skills root")
    modes.add_argument("--final", type=Path, help="validate one generated instruction file")
    parser.add_argument(
        "--kind",
        choices=(
            "agents",
            "claude",
            "coding-guide",
            "planning-guide",
            "worker-policy",
            "execution-recovery",
            "doc-governance",
        ),
    )
    parser.add_argument("--mode", choices=("standalone", "thin"))
    parser.add_argument("--complexity", choices=tuple(FINAL_LIMITS))
    return parser


def report(label: str, issues: list[str]) -> int:
    if issues:
        print(f"FAIL {label}: {len(issues)} issue(s)")
        for issue in issues:
            print(f"- {issue}")
        return 1
    print(f"PASS {label}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    source_root = Path(__file__).resolve().parents[1]

    if args.final is not None:
        if args.kind is None:
            parser.error("--final requires --kind")
        if args.kind in COMPANION_FINAL_LIMITS:
            if args.mode is not None or args.complexity is not None:
                parser.error(
                    "companion --kind does not accept --mode or --complexity"
                )
            issues = validate_final(args.final.resolve(), args.kind, None, None)
            return report(f"final {args.final}", issues)
        if args.mode is None:
            parser.error("instruction --kind requires --mode")
        if args.mode == "thin" and args.kind != "claude":
            parser.error("thin mode is valid only for --kind claude")
        if args.mode == "thin" and args.complexity is not None:
            parser.error("--complexity applies only to standalone mode")
        issues = validate_final(args.final.resolve(), args.kind, args.mode, args.complexity)
        return report(f"final {args.final}", issues)

    if args.kind is not None or args.mode is not None or args.complexity is not None:
        parser.error("--kind, --mode, and --complexity may be used only with --final")

    if args.install_root is not None:
        install_root = args.install_root.resolve()
        return report(
            f"install {install_root}", validate_install(install_root, source_root)
        )

    root = (args.root or source_root).resolve()
    return report(f"source {root}", validate_source(root))


if __name__ == "__main__":
    sys.exit(main())
