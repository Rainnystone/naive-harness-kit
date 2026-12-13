from __future__ import annotations

import hashlib
import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REFERENCES = ROOT / "references"
FIXTURE = ROOT / "tests" / "fixtures" / "instruction-examples" / "baseline-metrics.json"

MARKER_RE = re.compile(r"^\[\[([A-Z_]+):(BEGIN|END)\]\]$")
HEADING_RE = re.compile(r"^#{1,6}\s+(.+?)\s*$")
WORD_RE = re.compile(r"[A-Za-z0-9]+(?:[-'][A-Za-z0-9]+)*")
FINAL_HEADINGS = (
    "Project Map",
    "Execution Rules",
    "Context and Documentation",
    "Subagents and Packets",
    "Blockers and Human Approval",
    "Testing and Verification",
    "Git and Delivery",
)
FINAL_LIMITS = {"simple": 100, "medium": 125, "complex": 150}
COMPANION_PATHS = (
    "coding-agent-guide.md",
    "implementation-planning.md",
    "worker-policy.md",
    "execution-recovery.md",
    "documentation-governance.md",
)
COMPANION_FINAL_CONTRACTS = {
    "implementation-planning-template.md": (
        80,
        "Implementation Planning",
        ("Workflow Compatibility", "Plan Layers", "Task Contract", "Dependencies and Execution", "Wide Changes", "Plan Review"),
    ),
    "worker-policy-template.md": (
        100,
        "Worker Policy",
        ("Dispatch Contract", "Review Gates", "Capability Tiers", "Codex Routing", "Claude Routing"),
    ),
    "execution-recovery-template.md": (
        80,
        "Execution Recovery",
        (
            "Triggers and Accounting",
            "Main-thread Reassessment",
            "Independent Diagnosis",
            "Recovery and Stop",
        ),
    ),
}

PROJECT_ADAPTATIONS = {
    "simple": {
        "Project Map": """## Project Map

- Atlas Notes is a Python CLI that turns reviewed Markdown notes into a local search index.
- Read `coding-agent-guide.md` to route a task or symptom to code and first-pass verification.
- Treat `fixtures/source-notes/` as immutable input.""",
        "Project-specific Approval Boundaries": "",
        "Project Verification Commands": """### Project Verification Commands

- Run `python3 -B -m unittest discover -s tests -p 'test_*.py' -v` as the final delivery gate.""",
        "Project Git and Delivery Policy": """### Project Git and Delivery Policy

- Work on the current feature branch and commit only files owned by the task.""",
    },
    "medium": {
        "Project Map": """## Project Map

- Atlas Notes is a Python CLI and SQLite indexer for a shared research workspace.
- Read `coding-agent-guide.md` to route a task or symptom to code and first-pass verification.
- Treat `fixtures/source-notes/` as immutable input.
- Preserve the public JSON export schema unless the human approves a contract change.""",
        "Additional Project Boundaries": """### Additional Project Boundaries

- Route database migrations and export-schema changes through the compatibility checks in `coding-agent-guide.md`.""",
        "Project-specific Approval Boundaries": """### Project-specific Approval Boundaries

- Ask before changing the export schema or rewriting an existing index; diagnose against a disposable copy first.""",
        "Project Verification Commands": """### Project Verification Commands

- Run the focused module test while iterating.
- Run `python3 -B -m unittest discover -s tests -p 'test_*.py' -v` and `python3 -m atlas smoke fixtures/source-notes` before delivery.""",
        "Project Git and Delivery Policy": """### Project Git and Delivery Policy

- Work on the current feature branch, preserve unrelated edits, and commit only files owned by the task.""",
    },
    "complex": {
        "Project Map": """## Project Map

- Atlas Notes is a Python CLI, SQLite indexer, and JSON export service for a shared research workspace.
- Read `coding-agent-guide.md` to route a task or symptom to code and first-pass verification.
- Treat `fixtures/source-notes/` as immutable input.
- Preserve the public JSON export schema and transactional index replacement unless the human approves a contract change.""",
        "Additional Project Boundaries": """### Additional Project Boundaries

- Route database migrations, concurrent indexing, and export-schema changes through the compatibility checks in `coding-agent-guide.md`.
- Run destructive migration experiments only against the disposable workspace fixture.""",
        "Project-specific Approval Boundaries": """### Project-specific Approval Boundaries

- Ask before changing the export schema, transaction boundary, or index replacement semantics.
- Reproduce data-loss symptoms against a disposable copy before proposing a repair.""",
        "Project Verification Commands": """### Project Verification Commands

- Run the focused module test while iterating.
- Run the full unit suite, schema compatibility suite, and concurrent-indexing smoke test before delivery.
- Use `python3 -B -m unittest discover -s tests -p 'test_*.py' -v` as the final delivery gate.""",
        "Project Git and Delivery Policy": """### Project Git and Delivery Policy

- Work on the current feature branch, preserve unrelated edits, and commit only files owned by the task.
- Record the schema and migration checks in the handoff for any release-bound change.""",
    },
}


def first_heading(content: str) -> str | None:
    for line in content.splitlines():
        match = HEADING_RE.match(line)
        if match:
            return match.group(1)
    return None


def parse_blocks(text: str) -> list[tuple[str, str, str | None]]:
    blocks: list[tuple[str, str, str | None]] = []
    active_kind: str | None = None
    active_lines: list[str] = []
    for line in text.splitlines():
        marker = MARKER_RE.match(line.strip())
        if marker:
            kind, action = marker.groups()
            if action == "BEGIN":
                if active_kind is not None:
                    raise AssertionError(f"nested marker {kind} inside {active_kind}")
                active_kind = kind
                active_lines = []
            else:
                if active_kind != kind:
                    raise AssertionError(f"unmatched marker end {kind}")
                content = "\n".join(active_lines).strip()
                blocks.append((kind, content, first_heading(content)))
                active_kind = None
                active_lines = []
            continue
        if active_kind is not None:
            active_lines.append(line)
    if active_kind is not None:
        raise AssertionError(f"unclosed marker {active_kind}")
    return blocks


def assemble_standalone(template: Path, complexity: str) -> str:
    adaptation = PROJECT_ADAPTATIONS[complexity]
    output: list[str] = []
    for kind, content, heading in parse_blocks(template.read_text(encoding="utf-8")):
        if kind == "FINAL_VERBATIM":
            output.append(content)
        elif kind == "FINAL_ADAPT":
            output.append(adaptation.get(heading or "", ""))
        elif kind == "OPTIONAL_BY_COMPLEXITY" and complexity != "simple":
            output.append(adaptation.get(heading or "", ""))
    return "\n\n".join(part for part in output if part).strip() + "\n"


def assemble_thin_claude() -> str:
    return """@AGENTS.md

# Claude Code Notes

- Treat the imported `AGENTS.md` as canonical and follow its literal companion routes on demand.
"""


def assemble_companion(
    template: Path, h1: str, *,
    start_heading: str = "## Required Final Shape", end_heading: str = "## Final Check",
) -> str:
    lines = template.read_text(encoding="utf-8").splitlines()
    try:
        start = lines.index(start_heading)
        end = lines.index(end_heading, start + 1)
    except ValueError as error:
        raise AssertionError(f"{template.name} lacks its final-shape boundary") from error

    output = [f"# {h1}"]
    in_final_section = False
    for line in lines[start + 1 : end]:
        if line.startswith("### "):
            output.extend(("", f"## {line.removeprefix('### ')}"))
            in_final_section = True
        elif in_final_section:
            output.append(line)
    return "\n".join(output).strip() + "\n"


def assemble_planning_guide(workflow: str) -> str:
    template = REFERENCES / "implementation-planning-template.md"
    if workflow == "Matt":
        return assemble_companion(template, "Implementation Planning", start_heading="## Matt Final Shape")
    text = assemble_companion(template, "Implementation Planning", end_heading="## Matt Final Shape")
    for placeholder in (
        "one observable, independently acceptable result",
        "task identifiers, or None",
        "mechanical | standard | judgment",
    ):
        text = text.replace(f"<{placeholder}>", placeholder)
    return text


def section_text(document: str, heading: str) -> str:
    lines = document.splitlines()
    start = lines.index(f"## {heading}") + 1
    end = next(
        (index for index in range(start, len(lines)) if lines[index].startswith("## ")),
        len(lines),
    )
    return "\n".join(lines[start:end]).strip()


def word_count(text: str) -> int:
    return len(WORD_RE.findall(text))


def adaptation_sha256() -> str:
    payload = json.dumps(PROJECT_ADAPTATIONS, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


class InstructionExampleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.baseline = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_generated_examples_reduce_always_loaded_words(self) -> None:
        self.assertEqual(self.baseline["base_commit"], "fb107f66c92fcc3d1d2672209c3984c7f3842972")
        self.assertEqual(self.baseline["adaptation_sha256"], adaptation_sha256())
        self.assertEqual(
            self.baseline["source_template_sha256"],
            {
                "AGENTS-template.md": "541b93699ec1e49864c5901cb353aa5f6d461bbe60ecec782abc7b2c283eb139",
                "CLAUDE-template.md": "294ecc4fc89817294cb1db1157bcce18fe36ee17494cc8f0433294306ca6945e",
            },
        )
        for template_name in ("AGENTS-template.md", "CLAUDE-template.md"):
            for complexity in FINAL_LIMITS:
                with self.subTest(template=template_name, complexity=complexity):
                    key = f"{template_name}:{complexity}"
                    current = word_count(
                        assemble_standalone(REFERENCES / template_name, complexity)
                    )
                    baseline = self.baseline["word_counts"][key]
                    self.assertLessEqual(
                        current * 100,
                        baseline * 80,
                        f"{key}: {current} words is not at least 20% below {baseline}",
                    )

    def test_generated_standalone_examples_are_clean_and_readable(self) -> None:
        for template_name in ("AGENTS-template.md", "CLAUDE-template.md"):
            for complexity, limit in FINAL_LIMITS.items():
                with self.subTest(template=template_name, complexity=complexity):
                    example = assemble_standalone(REFERENCES / template_name, complexity)
                    lines = example.splitlines()
                    headings = tuple(
                        line.removeprefix("## ")
                        for line in lines
                        if line.startswith("## ") and not line.startswith("### ")
                    )
                    self.assertEqual(headings, FINAL_HEADINGS)
                    self.assertLessEqual(len(lines), limit)
                    self.assertNotRegex(example, r"\[\[[A-Z_]+:(?:BEGIN|END)\]\]")
                    self.assertNotIn("Replace this guidance", example)
                    self.assertNotIn("Write two to four bullets", example)
                    self.assertLessEqual(max(word_count(line) for line in lines), 32)
                    self.assertIn(
                        "During authorized implementation, resolve uncertainty, finish unblocked "
                        "work through verification, and report specific blockers.",
                        section_text(example, "Blockers and Human Approval"),
                    )
                    self.assertIn('In SDD, wait at least 1800 seconds after dispatch or resumption and between unsolicited progress checks.', " ".join(example.split()))
                    self.assertIn('Respond immediately: completion, questions, failures, user messages. Wait returns or silence alone never justify checks, reminders, interruption, replacement, or duplicate investigation.', " ".join(example.split()))
                    for path in COMPANION_PATHS:
                        self.assertIn(f"`{path}`", example)

    def test_generated_standalone_examples_name_concrete_recovery_triggers(self) -> None:
        for template_name in ("AGENTS-template.md", "CLAUDE-template.md"):
            with self.subTest(template=template_name):
                example = assemble_standalone(REFERENCES / template_name, "simple")
                self.assertIn(
                    "- Resolve defects at their cause using the selected workflow’s debugging method.",
                    example,
                )
                self.assertIn(
                    "- Read `execution-recovery.md` for independent consultation, after five failed rounds on one task or acceptance gap, or earlier evidence of architectural stagnation.",
                    example,
                )

    def test_thin_claude_example_is_small_clean_and_literal(self) -> None:
        example = assemble_thin_claude()
        lines = example.splitlines()
        self.assertLessEqual(len(lines), 35)
        self.assertEqual(lines.count("@AGENTS.md"), 1)
        self.assertNotRegex(example, r"@(?:\./)?(?:coding-agent-guide|implementation-planning|worker-policy|execution-recovery|documentation-governance)\.md")
        self.assertNotIn("[[", example)
        self.assertLessEqual(max(word_count(line) for line in lines), 24)

    def test_generated_companions_are_clean_and_within_final_budgets(self) -> None:
        for name, (limit, h1, h2s) in COMPANION_FINAL_CONTRACTS.items():
            with self.subTest(template=name):
                template = REFERENCES / name
                source_lines = template.read_text(encoding="utf-8").splitlines()
                self.assertLessEqual(len(source_lines), 140)
                examples = (
                    tuple(assemble_planning_guide(workflow) for workflow in ("Matt", "Superpowers"))
                    if name == "implementation-planning-template.md"
                    else (assemble_companion(template, h1),)
                )
                for example in examples:
                    lines = example.splitlines()
                    headings = tuple(
                        line.removeprefix("## ")
                        for line in lines
                        if line.startswith("## ")
                    )
                    self.assertEqual(lines[0], f"# {h1}")
                    self.assertEqual(headings, h2s)
                    self.assertLessEqual(len(lines), limit)
                    content = example.replace("`references/implementation-planning-template.md`", "")
                    self.assertNotRegex(content, r"(?i)template|placeholder|replace this")

    def test_generated_worker_common_sections_are_platform_neutral(self) -> None:
        example = assemble_companion(
            REFERENCES / "worker-policy-template.md", "Worker Policy"
        )
        common = "\n".join(
            section_text(example, heading)
            for heading in ("Dispatch Contract", "Review Gates", "Capability Tiers")
        )
        self.assertNotRegex(
            common,
            r"\b(?:Codex|GPT-\d|Luna|Terra|Sol|Astra|Ultra|Persistent|fork_turns|Opus|Fable|nhk-\w+)\b",
        )
        codex = section_text(example, "Codex Routing")
        for token in (
            "fork_turns: none",
            "`light`: GPT-6.2 Sol xhigh.",
            "`standard`: GPT-6.3 Astra high; GPT-6.2 Sol xhigh.",
            "`deep`: GPT-6.3 Astra xhigh.",
            "`audit`: GPT-6.3 Astra xhigh.",
            "For `standard`, default to GPT-6.3 Astra high. Choose GPT-6.2 Sol xhigh when the worker "
            "is likely to need a large amount of context at once or an explicit cost limit favors Sol.",
            "Use GPT-6.3 Astra max (`gpt-6.3-astra`) only for the read-only independent consultation",
            "Never automatically dispatch Ultra or Persistent.",
        ):
            self.assertIn(token, codex)
        self.assertEqual(codex.count("Astra max"), 1)
        self.assertNotRegex(codex, r"\bBand\s+\d|Terra|6\.2 Astra")
        claude = section_text(example, "Claude Routing")
        self.assertIn(
            "`light` uses `nhk-light`, `standard` uses `nhk-standard`, `deep` uses "
            "`nhk-deep`, and `audit` uses the read-only `nhk-audit`",
            claude,
        )
        for token in (
            "never the one-shot Explore or Plan agents",
            "Never continue a diagnostic worker for open items.",
            "the clarification lapses and no fresh worker replaces it",
        ):
            self.assertIn(token, claude)

    def test_generated_recovery_preserves_runtime_boundaries(self) -> None:
        example = assemble_companion(
            REFERENCES / "execution-recovery-template.md", "Execution Recovery"
        )
        for token in (
            "existing authoritative execution record",
            "In SDD, this is the SDD ledger",
            "five fix-review rounds per task",
            "five rounds for the same stable acceptance gap across tasks",
            "why prior attempts failed",
            "discriminating observation",
            "original scope and authority",
            "For Matt Pocock, use its native diagnosing-bugs workflow.",
            "Codex independent consultation and recovery diagnosis share one allowance.",
        ):
            self.assertIn(token, example)
        self.assertIn("do not create an SDD-only or parallel state system", example)


if __name__ == "__main__":
    unittest.main()
