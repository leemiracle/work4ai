<!-- source: DeepWiki mcp.deepwiki.com · repo alirezarezvani/claude-skills · page 5 Quality and Governance · fetched 2026-11-19 -->

# Quality and Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [.github/workflows/ci-quality-gate.yml](.github/workflows/ci-quality-gate.yml)
- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.github/workflows/pr-issue-auto-close.yml](.github/workflows/pr-issue-auto-close.yml)
- [.github/workflows/smart-sync.yml](.github/workflows/smart-sync.yml)
- [.yamllintignore](.yamllintignore)
- [assets/icon.png](assets/icon.png)
- [engineering/agent-harness/skills/agent-harness/SKILL.md](engineering/agent-harness/skills/agent-harness/SKILL.md)
- [engineering/agent-harness/skills/agent-harness/references/verification_discipline.md](engineering/agent-harness/skills/agent-harness/references/verification_discipline.md)
- [engineering/agent-harness/skills/agent-harness/scripts/loop_controller.py](engineering/agent-harness/skills/agent-harness/scripts/loop_controller.py)
- [ra-qm-team/skills/fda-consultant-specialist/SKILL.md](ra-qm-team/skills/fda-consultant-specialist/SKILL.md)
- [scripts/check_model_freshness.py](scripts/check_model_freshness.py)
- [scripts/check_model_freshness_allowlist.txt](scripts/check_model_freshness_allowlist.txt)
- [scripts/check_plugin_json.py](scripts/check_plugin_json.py)
- [scripts/derive_counters.py](scripts/derive_counters.py)
- [scripts/openclaw-install.sh](scripts/openclaw-install.sh)
- [scripts/sync_skill_bundles.py](scripts/sync_skill_bundles.py)

</details>



## Purpose and Scope

This document provides a high-level overview of the repository's quality assurance and governance systems, which enforce strict validation standards across all skills, agents, and automation scripts. The system enforces "zero defect handoff" through a multi-layered standards library, robust repository validation scripts, automated CI/CD quality gates (G1–G10), and workflow automation.

As a parent page, this guide introduces the core subsystems and links to detailed child pages:
- For standards details, see [Standards Library](#5.1)
- For validation script mechanics, see [Repository Validation Scripts](#5.2)
- For test gates and execution flows, see [Quality Gates and Testing](#5.3)
- For CI/CD workflows and automation controls, see [Automation and CI/CD](#5.4)

Sources: `[standards/CLAUDE.md:1-176]()`, `[.github/workflows/ci-quality-gate.yml:1-164]()`

---

## 5.1 Standards Library

The standards library establishes enforceable requirements across five core domains, ordered by strict priority. All code, skills, and documentation must adhere to these policies before merging into `main`.

```mermaid
graph TB
    subgraph "Standards Priority Hierarchy"
        SEC[""1. Security Standards<br/>standards/security/security-standards.md<br/>HIGHEST PRIORITY""]
        QUAL[""2. Quality Standards<br/>standards/quality/quality-standards.md<br/>Zero Defect Handoff""]
        GIT[""3. Git Workflow Standards<br/>standards/git/git-workflow-standards.md<br/>Conventional Commits""]
        DOC[""4. Documentation Standards<br/>standards/documentation/documentation-standards.md<br/>Living Docs, Max 200 Lines""]
        COMM[""5. Communication Standards<br/>standards/communication/communication-standards.md<br/>Absolute Honesty""]
    end
    
    SEC --> QUAL
    QUAL --> GIT
    GIT --> DOC
    DOC --> COMM
```

### Key Policy Highlights
- **Priority Ordering:** Security overrides quality, which overrides git workflows, documentation, and communication.
- **Python Policy:** All automation tools shipped inside skill or plugin folders must be pure Python utilizing the standard library only (`stdlib-only`).
- **Documentation Limits:** Individual `CLAUDE.md` files maintain a strict ceiling (typically max 200 lines) to prevent context bloat.

For comprehensive details on each standard, see [Standards Library](#5.1).

Sources: `[standards/CLAUDE.md:1-176]()`, `[scripts/derive_counters.py:1-31]()`

---

## 5.2 Repository Validation Scripts

The `scripts/` directory contains an extensive suite of standalone Python validators that enforce consistency across the canonical skill tree. These scripts execute locally during development and remotely within GitHub Actions workflows.

```mermaid
graph LR
    subgraph "Validation Script Suite"
        COUNTERS[""derive_counters.py<br/>Headline counters & G3 check""]
        FRESH[""check_model_freshness.py<br/>Gate G7 retired model linter""]
        PATHS[""check_paths.py<br/>Gate G1 path-existence linter""]
        FRONT[""check_frontmatter.py<br/>Gate G10 YAML parser""]
        PLUGIN[""check_plugin_json.py<br/>Manifest schema validator""]
        DUAL[""check_dual_publish.py<br/>Gate G4 dual-publish guard""]
        SMOKE[""smoke_scripts.py<br/>Gate G8 script --help smoke""]
    end

    TREE[""Canonical Skill Tree""] --> COUNTERS
    TREE --> FRESH
    TREE --> PATHS
    TREE --> FRONT
    TREE --> PLUGIN
    TREE --> DUAL
    TREE --> SMOKE
```

### Core Validators
- **`derive_counters.py`**: Acts as the single source of truth for repository headline counters (skills, plugins, python tools, references, agents, commands, domains) and implements CI Gate G3 via `--check` `[scripts/derive_counters.py:1-28]`.
- **`check_model_freshness.py`**: Implements Gate G7 to flag retired or superseded model identifiers (e.g., Claude 3 family, old GPT iterations) in codebases and docs `[scripts/check_model_freshness.py:1-29]`.
- **`check_paths.py` & `check_frontmatter.py`**: Enforces path existence (Gate G1) and validates YAML frontmatter correctly (Gate G10) `[.github/workflows/ci-quality-gate.yml:105-115]`.
- **`check_plugin_json.py`**: Validates `plugin.json` manifests against ClawHub schemas, ensuring required fields and correct `./` relative paths `[scripts/check_plugin_json.py:1-48]`.
- **`smoke_scripts.py` & `smoke_json_output.py`**: Executes script `--help` smoke tests (Gate G8) and validates JSON output samples (Gate G9) `[.github/workflows/ci-quality-gate.yml:128-136]`.

For deep-dive documentation on each script and its allowlists, see [Repository Validation Scripts](#5.2).

Sources: `[scripts/derive_counters.py:1-31]`, `[scripts/check_model_freshness.py:1-29]`, `[scripts/check_plugin_json.py:1-48]`, `[.github/workflows/ci-quality-gate.yml:91-140]()`

---

## 5.3 Quality Gates and Testing

Code changes must pass a rigorous defense-in-depth gate system comprising local pre-commit checks and remote post-push validation jobs.

```mermaid
graph TB
    DEV[""Developer Commit""] --> LOCAL[""Local Review & Security Scans<br/>/review, /security-scan""]
    LOCAL --> PUSH[""git push / Pull Request""]
    PUSH --> CI[""ci-quality-gate.yml<br/>25-Minute Timeout Job""]
    
    subgraph ""Remote Quality Gates (G1–G10)""
        CI --> G1[""G1: Path Existence (check_paths.py)""]
        CI --> G3[""G3: Counters Check (derive_counters.py)""]
        CI --> G4[""G4: Dual-Publish Guard (check_dual_publish.py)""]
        CI --> G7[""G7: Model Freshness (check_model_freshness.py)""]
        CI --> G8[""G8: Script Smoke (smoke_scripts.py)""]
        CI --> G10[""G10: Frontmatter YAML (check_frontmatter.py)""]
    end
    
    CI --> REVIEW[""claude-code-review.yml<br/>AI-powered analysis""]
    REVIEW --> MERGE[""Branch Protection & Merge""]
```

### Summary of Quality Gates (G1–G10)
- **Gate G1 (`check_paths.py`)**: Validates internal file and link paths.
- **Gate G3 (`derive_counters.py --check`)**: Ensures README and docs aggregate counters match disk reality.
- **Gate G4 (`check_dual_publish.py`)**: Checks dual-publish synchronization.
- **Gate G7 (`check_model_freshness.py`)**: Rejects unexplained retired model strings.
- **Gate G8 (`smoke_scripts.py`)**: Verifies CLI script executability via `--help`.
- **Gate G9 (`smoke_json_output.py`)**: Advisory check validating JSON output formatting.
- **Gate G10 (`check_frontmatter.py`)**: Parses skill YAML frontmatter cleanly.

For instructions on executing local review and security scans (`/review`, `/security-scan`), see [Quality Gates and Testing](#5.3).

Sources: `[.github/workflows/ci-quality-gate.yml:1-165]`, `[scripts/derive_counters.py:1-31]`, `[scripts/check_model_freshness.py:1-29]`

---

## 5.4 Automation and CI/CD

Automation workflows hosted in `.github/workflows/` manage continuous integration, issue tracking synchronization, and emergency safeguards.

```mermaid
graph TB
    subgraph ""GitHub Workflows""
        CI_WORKFLOW[""ci-quality-gate.yml<br/>Lint, Tests, Docs, Security""]
        CLAUDE_WORKFLOW[""claude.yml / claude-code-review.yml<br/>AI Code Review""]
        AUTO_CLOSE[""pr-issue-auto-close.yml<br/>Auto-close linked issues on merge""]
        SMART_SYNC[""smart-sync.yml<br/>Bidirectional project board sync""]
    end

    subgraph ""Emergency Control""
        KILLSWITCH["".github/WORKFLOW_KILLSWITCH<br/>Emergency workflow shutdown""]
    end

    KILLSWITCH -.->|disables| CI_WORKFLOW
    KILLSWITCH -.->|disables| AUTO_CLOSE
    KILLSWITCH -.->|disables| SMART_SYNC
```

### Automation Subsystems
- **GitHub Workflows:** Core workflows handle syntax validation (`ci-quality-gate.yml`), AI-driven PR assessments (`claude.yml`), automatic issue resolution (`pr-issue-auto-close.yml`), and debounced project board synchronization (`smart-sync.yml`) `[.github/workflows/ci-quality-gate.yml:1-25]`, `[.github/workflows/smart-sync.yml:1-15]`.
- **Rate-Limit Circuit Breakers:** Synchronization workflows query GitHub API rate limits before operating, avoiding disruptions if API quotas fall below safe thresholds `[.github/workflows/smart-sync.yml:65-104]`.
- **Emergency Kill Switch:** The presence of `.github/WORKFLOW_KILLSWITCH` set to `DISABLED` immediately short-circuits automated actions across workflows `[.github/workflows/pr-issue-auto-close.yml:23-31]`.

For complete documentation on branch protection setup, circuit breakers, and workflow configurations, see [Automation and CI/CD](#5.4).

Sources: `[.github/workflows/ci-quality-gate.yml:1-25]`, `[.github/workflows/smart-sync.yml:1-104]`, `[.github/workflows/pr-issue-auto-close.yml:20-31]`

---

