<!-- source: DeepWiki mcp.deepwiki.com · repo alirezarezvani/claude-skills · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [.codex/skills-index.json](.codex/skills-index.json)
- [.gemini/skills-index.json](.gemini/skills-index.json)
- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [agent-launcher/PUBLISH-CLAWHUB.md](agent-launcher/PUBLISH-CLAWHUB.md)
- [agent-launcher/skills/agent-launcher-orchestrator/README.md](agent-launcher/skills/agent-launcher-orchestrator/README.md)
- [agent-launcher/skills/agent-launcher-orchestrator/SKILL.md](agent-launcher/skills/agent-launcher-orchestrator/SKILL.md)
- [agent-launcher/skills/grade-iterate/README.md](agent-launcher/skills/grade-iterate/README.md)
- [agent-launcher/skills/grade-iterate/SKILL.md](agent-launcher/skills/grade-iterate/SKILL.md)
- [agent-launcher/skills/interview/README.md](agent-launcher/skills/interview/README.md)
- [agent-launcher/skills/interview/SKILL.md](agent-launcher/skills/interview/SKILL.md)
- [agent-launcher/skills/run-without-you/README.md](agent-launcher/skills/run-without-you/README.md)
- [agent-launcher/skills/run-without-you/SKILL.md](agent-launcher/skills/run-without-you/SKILL.md)
- [agent-launcher/skills/stage-launch/SKILL.md](agent-launcher/skills/stage-launch/SKILL.md)
- [agent-launcher/skills/wrap-up/SKILL.md](agent-launcher/skills/wrap-up/SKILL.md)
- [assets/icon.png](assets/icon.png)
- [docs/agents/index.md](docs/agents/index.md)
- [docs/commands/index.md](docs/commands/index.md)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/index.md](docs/index.md)
- [docs/skills/engineering/index.md](docs/skills/engineering/index.md)
- [engineering/agent-harness/skills/agent-harness/SKILL.md](engineering/agent-harness/skills/agent-harness/SKILL.md)
- [engineering/agent-harness/skills/agent-harness/references/verification_discipline.md](engineering/agent-harness/skills/agent-harness/references/verification_discipline.md)
- [engineering/agent-harness/skills/agent-harness/scripts/loop_controller.py](engineering/agent-harness/skills/agent-harness/scripts/loop_controller.py)
- [engineering/agent-memory/.claude-plugin/authoring-notes.json](engineering/agent-memory/.claude-plugin/authoring-notes.json)
- [engineering/agent-memory/.claude-plugin/plugin.json](engineering/agent-memory/.claude-plugin/plugin.json)
- [engineering/agent-memory/DESIGN.md](engineering/agent-memory/DESIGN.md)
- [engineering/agent-memory/README.md](engineering/agent-memory/README.md)
- [engineering/agent-memory/agents/cs-memory-curator.md](engineering/agent-memory/agents/cs-memory-curator.md)
- [engineering/agent-memory/commands/cs-memory.md](engineering/agent-memory/commands/cs-memory.md)
- [engineering/agent-memory/hooks/hooks.json](engineering/agent-memory/hooks/hooks.json)
- [engineering/agent-memory/hooks/session_end.py](engineering/agent-memory/hooks/session_end.py)
- [engineering/agent-memory/skills/agent-memory/scripts/memory_promote.py](engineering/agent-memory/skills/agent-memory/scripts/memory_promote.py)
- [engineering/agent-memory/skills/agent-memory/scripts/validate_examples.py](engineering/agent-memory/skills/agent-memory/scripts/validate_examples.py)
- [engineering/human-gate/.claude-plugin/plugin.json](engineering/human-gate/.claude-plugin/plugin.json)
- [engineering/human-gate/README.md](engineering/human-gate/README.md)
- [engineering/human-gate/commands/cs-human-gate.md](engineering/human-gate/commands/cs-human-gate.md)
- [engineering/human-gate/skills/human-gate/SKILL.md](engineering/human-gate/skills/human-gate/SKILL.md)
- [engineering/human-gate/skills/human-gate/scripts/feedback_parser.py](engineering/human-gate/skills/human-gate/scripts/feedback_parser.py)
- [engineering/human-gate/skills/human-gate/scripts/human_gate.py](engineering/human-gate/skills/human-gate/scripts/human_gate.py)
- [engineering/human-gate/skills/human-gate/scripts/review_page_builder.py](engineering/human-gate/skills/human-gate/scripts/review_page_builder.py)
- [mkdocs.yml](mkdocs.yml)
- [ra-qm-team/skills/fda-consultant-specialist/SKILL.md](ra-qm-team/skills/fda-consultant-specialist/SKILL.md)
- [scripts/check_model_freshness.py](scripts/check_model_freshness.py)
- [scripts/check_model_freshness_allowlist.txt](scripts/check_model_freshness_allowlist.txt)
- [scripts/convert.sh](scripts/convert.sh)
- [scripts/derive_counters.py](scripts/derive_counters.py)
- [scripts/install.sh](scripts/install.sh)

</details>



## Purpose and Scope

This wiki page defines 32 codebase-specific terms, architectural patterns, subsystem identifiers, and governance rules used across the Claude Skills repository (`https://github.com/alirezarezvani/claude-skills`). Each entry details the term's technical purpose, data flow role, and exact code pointers to implementation files, scripts, and validation mechanisms.

---

## 1. Core Skill & Package Architecture

### Agent Skill
A self-contained modular instruction package designed to equip AI coding agents with domain-specific expertise. Each skill bundles a playbook, deterministic CLI tools, curated references, and templates without external dependencies [docs/index.md:61-75]().
* **Structure:** Comprises `SKILL.md`, a `scripts/` directory for Python automation, a `references/` directory for domain documentation, and an `assets/` directory for output templates [docs/index.md:67-73]().
* **Sources:** `docs/index.md:61-75](), [README.md:24-31()`

### SKILL.md
The primary Markdown control file inside any skill directory. It contains YAML frontmatter defining skill metadata, tool invocations, and step-by-step operational workflows that the AI agent follows autonomously [README.md:24-28]().
* **Sources:** `README.md:24-28](), [docs/index.md:69()`

### plugin.json
The JSON manifest file required for marketplace registration and plugin loading [README.md:113-122](). It defines plugin metadata, descriptions, version numbers, and keyword categorizations under `.claude-plugin/plugin.json` or domain-specific subfolders [README.md:113-122]().
* **Sources:** `.claude-plugin/marketplace.json:1-13](), [README.md:113-122()`

### Marketplace Bundle vs Standalone
* **Marketplace Bundle:** An installable plugin package containing an entire domain or group of related skills (e.g., `engineering-advanced-skills@claude-code-skills` bundling 25 POWERFUL-tier engineering skills) [README.md:73]().
* **Standalone Package:** A single targeted skill package installed independently via the marketplace (e.g., `skill-security-auditor@claude-code-skills`) [README.md:83]().
* **Sources:** `README.md:65-87](), [.claude-plugin/marketplace.json:14-113()`

### Canonical Tree
The filtered filesystem tree containing the authoritative source code of the repository, explicitly excluding sync mirrors (`.codex/`, `.gemini/`, `.hermes/`, `.vibe/`), documentation build artifacts (`docs/`), internal audit directories (`audit/`), and VCS metadata [scripts/derive_counters.py:41-54]().
* **Sources:** `scripts/derive_counters.py:41-54()`

### Progressive Disclosure
An architectural design pattern wherein detailed domain knowledge, heavy references, and edge-case instructions are hidden behind high-level summaries in `SKILL.md` and loaded on demand only when specific triggers occur, preventing context-window exhaustion [README.md:24-28]().
* **Sources:** `README.md:24-28](), [docs/index.md:61-82()`

---

## Diagram: Natural Language Space to Code Entity Space (Skill Lifecycle)

The following diagram maps high-level user intents (Natural Language Space) directly to concrete filesystem paths and Python execution scripts (Code Entity Space) within the skill authoring and execution lifecycle.

```mermaid
graph TD
    A["Natural Language Intent"] --> B["Command Invocation /cs:write-skill"]
    B --> C["SKILL.md Playbook Parsing"]
    C --> D["Deterministic Script Execution"]
    
    subgraph "Code Entity Space"
        D --> E["scripts/write_a_skill.py"]
        D --> F["scripts/skill_doctor.py"]
        D --> G["scripts/derive_counters.py"]
    end

    E --> H["Markdown & Frontmatter Validation"]
    F --> I["Scoring & Token Budget Check"]
    G --> J["Headline Counter Sync Verification"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: `scripts/derive_counters.py:1-37](), [README.md:24-31()*

---

## 2. Execution & Orchestration Subsystems

### POWERFUL Tier
An advanced tier of high-complexity engineering skills (e.g., `mcp-server-builder`, `rag-architect`, `slo-architect`, `chaos-engineering`) designed for sophisticated systems architecture, deep code analysis, and production-grade deployments [README.md:73]().
* **Sources:** `README.md:73](), [mkdocs.yml:191()`

### Persona
A cross-domain, role-based agent identity (e.g., `startup-cto`, `growth-marketer`, `solo-founder`) that bundles curated skill loadouts, distinct decision-making frameworks, and specific communication styles [docs/index.md:129-135]().
* **Sources:** `.gemini/skills-index.json:17-25](), [docs/index.md:129-135()`

### cs-* Command / Agent
A naming convention and prefix for specialized C-suite and domain orchestrator agents (e.g., `cs-backend-engineer`, `cs-ceo-advisor`) and their corresponding slash commands (e.g., `/cs:backend-review`) [README.md:5]().
* **Sources:** `README.md:5](), [.gemini/skills-index.json:32-36()`

### Fork-Orchestrator
An orchestration pattern utilizing `context: fork` in agent definitions to isolate heavy intake processing, large payloads, and tool execution outputs from the parent terminal session thread [CLAUDE.md:9]().
* **Sources:** `CLAUDE.md:9](), [.codex/skills-index.json:12()`

### Stdlib-Only Policy
A strict repository governance rule mandating that all automation scripts written in Python (`.py`) must rely exclusively on the Python standard library, with zero third-party `pip` packages permitted [README.md:29]().
* **Sources:** `README.md:29](), [CLAUDE.md:8()`

---

## 3. Agent Launcher & CMA Mechanics

### CMA (Claude Managed Agent)
An autonomous background or scheduled agent built using the `agent-launcher/` domain framework, executed securely within the user's own Anthropic account via API primitives [CLAUDE.md:8]().
* **Sources:** `CLAUDE.md:8](), [.codex/skills-index.json:9-13()`

### BYOK (Bring Your Own Key)
An operational security pattern where workflow tools never embed credentials or make direct network calls; instead, execution scripts generate secure `curl` commands or expect runtime environment variables like `$ANTHROPIC_API_KEY` to be supplied by the user [README.md:12]().
* **Sources:** `.codex/skills-index.json:12](), [agent-launcher/skills/stage-launch/SKILL.md()`

### Build Sheet
The structured JSON artifact (`build-sheet.json`) generated during Phase 1 (`interview`) of CMA agent creation that captures intake parameters, primitive mappings, v1/v2 deferrals, and evaluation plans [README.md:24]().
* **Sources:** `.codex/skills-index.json:24()`

### Loop Shape
The execution architecture compiled by `loop_compiler.py` in the `agent-launcher` subsystem, defining whether a CMA runs as a single-pass workflow, a bounded `grade→iterate` loop, or a recurring POSIX-cron scheduled deployment [CLAUDE.md:8]().
* **Sources:** `.codex/skills-index.json:12](), [CLAUDE.md:8()`

---

## Diagram: Natural Language Space to Code Entity Space (CMA Compilation)

This diagram illustrates how user requests to build and deploy managed agents translate through orchestration routers into concrete execution scripts and JSON build sheets.

```mermaid
graph TD
    A["User Request: Build Managed Agent"] --> B["goal_router.py (Phase Dispatch)"]
    B --> C["interview Skill / interview_planner.py"]
    C --> D["build_sheet_builder.py"]
    D --> E["build-sheet.json Artifact"]
    E --> F["stage-launch Skill / payload_generator.py"]
    F --> G["launch.sh (BYOK Runtime Execution)"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: `.codex/skills-index.json:12-36](), [CLAUDE.md:8()*

---

## 4. Quality Gates, Validation & Testing

### Verification Ladder
A graduated, multi-stage testing discipline (progressing from syntax verification and unit testing to integration checks and production safety validation) enforced by engineering harness specifications [engineering/agent-harness/skills/agent-harness/references/verification_discipline.md]().
* **Sources:** `engineering/agent-harness/skills/agent-harness/references/verification_discipline.md()`

### Verification Theater
The anti-pattern of passing superficial, mock, or rubber-stamped checks without performing genuine functional verification or rigorous testing, actively blocked by repository gate rules [engineering/agent-harness/skills/agent-harness/references/verification_discipline.md]().
* **Sources:** `engineering/agent-harness/skills/agent-harness/references/verification_discipline.md()`

### Gates G1–G10 (Gate Rules G1–G7)
Automated CI validation checks and script-driven guardrails (e.g., `scripts/derive_counters.py --check`) that inspect frontmatter validity, marketplace metadata, JSON outputs, path structures, and skill counts before pull request merges [scripts/derive_counters.py:21-28]().
* **Sources:** `scripts/derive_counters.py:21-28](), [CLAUDE.md:8()`

### Headline Counters
Aggregate repository metrics (total active skills, registered plugins, python tools, references, agents, and commands) computed dynamically from the canonical tree by `scripts/derive_counters.py` [scripts/derive_counters.py:2-17]().
* **Sources:** `scripts/derive_counters.py:2-17](), [CLAUDE.md:8()`

### Sidecar
A supplemental companion file (such as `.claude-plugin/authoring-notes.json` or `.review.md` review logs) stored alongside a primary artifact to record metadata, feedback, or validation results without violating core manifest schemas [CHANGELOG.md:49]().
* **Sources:** `CHANGELOG.md:49](), [.gitignore:67-70()`

---

## 5. Memory, Context & Advanced Systems

### Atom
A granular, atomic unit of L1 memory extracted from session transcripts within the `agent-memory` subsystem, representing a single observed operational fact or correction [engineering/agent-memory/README.md]().
* **Sources:** `engineering/agent-memory/README.md](), [.gitignore:74-79()`

### L0–L3 Tiers
A hierarchical durability-based memory model used in agent memory engineering [engineering/agent-memory/DESIGN.md:24-25]():
* **L0:** Raw session transcript harvest (`SessionDigest`).
* **L1:** Extracted candidate memory atoms (`atoms.jsonl`).
* **L2:** Curated project-level operating rules (`CLAUDE.md`).
* **L3:** Global multi-project operational principles.
* **Sources:** `engineering/agent-memory/DESIGN.md:24-25](), [CHANGELOG.md()`

### Recurrence Gate
A validation threshold ensuring that a learned fact or operational adjustment has recurred across multiple independent user sessions before being promoted to higher memory tiers, distinguishing durability from one-off quality [engineering/agent-memory/DESIGN.md:78-81]().
* **Sources:** `engineering/agent-memory/DESIGN.md:78-81()`

### Contested Claim
An explicit finding or historical contradiction that is marked as debated or disputed in documentation and deltas rather than falsely harmonized or quietly discarded [CHANGELOG.md:79]().
* **Sources:** `CHANGELOG.md:79()`

### Two-Layer Memory
A memory architecture that separates short-term operational capture and transcript harvesting from long-term curated human-vetted instruction sets [CLAUDE.md:8()dat].
* **Sources:** `CLAUDE.md:8()`

### BYO-Sync Tier
A platform integration tier (supporting agents like Hermes Agent and Mistral Vibe) where users clone the core repository and execute local synchronization scripts (e.g., `python scripts/sync-hermes-skills.py`) to populate local skill directories without remote marketplace dependencies [README.md:9-10]().
* **Sources:** `README.md:9-10](), [docs/getting-started.md:64-104()`

### Mirror Tree
A specialized filesystem directory structure (`.codex/`, `.gemini/`, `.hermes/`, `.vibe/`) maintained at the repository root to mirror skill packages into alternative agent CLI runtimes [README.md:49]().
* **Sources:** `README.md:49](), [scripts/derive_counters.py:41-54()`

### QMSR / AIMS
* **QMSR (Quality System Regulation):** Regulatory frameworks and compliance guidelines implemented within the `ra-qm-team/` domain (e.g., FDA QMS, ISO 13485) [README.md:5]().
* **AIMS (AI Management Systems):** Governance standards covering AI trustworthiness and operational controls (e.g., ISO 42001, EU AI Act compliance) [README.md:5]().
* **Sources:** `README.md:5](), [.claude-plugin/marketplace.json:7()`