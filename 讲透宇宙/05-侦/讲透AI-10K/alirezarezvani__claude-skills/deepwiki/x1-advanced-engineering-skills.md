<!-- source: DeepWiki mcp.deepwiki.com · repo alirezarezvani/claude-skills · extra page Advanced Engineering Skills · fetched 2026-11-19 -->

# Advanced Engineering Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/skills/engineering/ci-cd-pipeline-builder.md](docs/skills/engineering/ci-cd-pipeline-builder.md)
- [docs/skills/engineering/mcp-server-builder.md](docs/skills/engineering/mcp-server-builder.md)
- [docs/skills/engineering/performance-profiler.md](docs/skills/engineering/performance-profiler.md)
- [docs/skills/ra-qm-team/capa-officer.md](docs/skills/ra-qm-team/capa-officer.md)
- [docs/skills/ra-qm-team/quality-documentation-manager.md](docs/skills/ra-qm-team/quality-documentation-manager.md)
- [docs/skills/ra-qm-team/quality-manager-qmr.md](docs/skills/ra-qm-team/quality-manager-qmr.md)
- [docs/skills/ra-qm-team/quality-manager-qms-iso13485.md](docs/skills/ra-qm-team/quality-manager-qms-iso13485.md)
- [engineering/llm-cost-optimizer/.claude-plugin/plugin.json](engineering/llm-cost-optimizer/.claude-plugin/plugin.json)
- [engineering/prompt-governance/.claude-plugin/plugin.json](engineering/prompt-governance/.claude-plugin/plugin.json)
- [engineering/skills/api-design-reviewer/SKILL.md](engineering/skills/api-design-reviewer/SKILL.md)
- [engineering/skills/changelog-generator/SKILL.md](engineering/skills/changelog-generator/SKILL.md)
- [engineering/skills/ci-cd-pipeline-builder/SKILL.md](engineering/skills/ci-cd-pipeline-builder/SKILL.md)
- [engineering/skills/ci-cd-pipeline-builder/references/pipeline-design-notes.md](engineering/skills/ci-cd-pipeline-builder/references/pipeline-design-notes.md)
- [engineering/skills/codebase-onboarding/SKILL.md](engineering/skills/codebase-onboarding/SKILL.md)
- [engineering/skills/dependency-auditor/SKILL.md](engineering/skills/dependency-auditor/SKILL.md)
- [engineering/skills/mcp-server-builder/SKILL.md](engineering/skills/mcp-server-builder/SKILL.md)
- [engineering/skills/mcp-server-builder/references/production-hardening-guide.md](engineering/skills/mcp-server-builder/references/production-hardening-guide.md)
- [engineering/skills/migration-architect/SKILL.md](engineering/skills/migration-architect/SKILL.md)
- [engineering/skills/observability-designer/SKILL.md](engineering/skills/observability-designer/SKILL.md)
- [engineering/skills/performance-profiler/SKILL.md](engineering/skills/performance-profiler/SKILL.md)
- [engineering/skills/performance-profiler/references/optimization-playbook.md](engineering/skills/performance-profiler/references/optimization-playbook.md)
- [engineering/skills/runbook-generator/SKILL.md](engineering/skills/runbook-generator/SKILL.md)
- [engineering/skills/ship-gate/SKILL.md](engineering/skills/ship-gate/SKILL.md)
- [engineering/skills/ship-gate/references/checks.md](engineering/skills/ship-gate/references/checks.md)
- [engineering/skills/ship-gate/references/patterns.md](engineering/skills/ship-gate/references/patterns.md)
- [engineering/skills/ship-gate/scripts/ship_gate_scanner.py](engineering/skills/ship-gate/scripts/ship_gate_scanner.py)
- [engineering/skills/skill-security-auditor/SKILL.md](engineering/skills/skill-security-auditor/SKILL.md)
- [engineering/skills/skill-security-auditor/references/threat-model.md](engineering/skills/skill-security-auditor/references/threat-model.md)
- [engineering/skills/skill-security-auditor/scripts/skill_security_auditor.py](engineering/skills/skill-security-auditor/scripts/skill_security_auditor.py)
- [engineering/terraform-patterns/.claude-plugin/plugin.json](engineering/terraform-patterns/.claude-plugin/plugin.json)
- [finance/business-investment-advisor/.claude-plugin/plugin.json](finance/business-investment-advisor/.claude-plugin/plugin.json)
- [marketing-skill/video-content-strategist/.claude-plugin/plugin.json](marketing-skill/video-content-strategist/.claude-plugin/plugin.json)

</details>



## Purpose and Scope

This wiki page documents the **POWERFUL-tier** engineering skills located in the `engineering/` domain of the repository. These advanced capabilities provide production-grade automation for API-to-LLM bridge generation (`mcp-server-builder`), pre-installation security analysis (`skill-security-auditor`), system performance profiling (`performance-profiler`), CI/CD baseline generation (`ci-cd-pipeline-builder`), pre-production deployment gating (`ship-gate`), and infrastructure-as-code pattern enforcement (`terraform-patterns`). 

Targeted at senior engineers and architects, this document details script interfaces, data flows, and internal classes for each skill module.

Sources: 
- `engineering/skills/mcp-server-builder/SKILL.md`
- `engineering/skills/skill-security-auditor/SKILL.md`
- `engineering/skills/performance-profiler/SKILL.md`
- `engineering/skills/ci-cd-pipeline-builder/SKILL.md`
- `engineering/skills/ship-gate/SKILL.md`

---

## MCP Server Builder (`mcp-server-builder`)

The `mcp-server-builder` skill standardizes the translation of OpenAPI specifications into Model Context Protocol (MCP) server scaffolds in Python and TypeScript [engineering/skills/mcp-server-builder/SKILL.md:14-19](). 

### Architecture & Data Flow

```mermaid
graph TD
    A["OpenAPIInput"] -->|"openapi_to_mcp.py"| B["ToolManifest"]
    B -->|"mcp_validator.py"| C["ValidationResult"]
    C -->|"Strict Mode Check"| D["PythonOrTSScaffold"]

    subgraph "Code Entity Space"
    A
    B
    C
    D
    end
```
Sources: 
- `engineering/skills/mcp-server-builder/SKILL.md`

### Core Scripts and Interfaces
- `scripts/openapi_to_mcp.py`: Parses OpenAPI JSON/YAML from stdin or `--input` [engineering/skills/mcp-server-builder/SKILL.md:43-55]() and emits tool manifests along with starter server code (`--language python` or `--language typescript`) [engineering/skills/mcp-server-builder/SKILL.md:43-48]().
- `scripts/mcp_validator.py`: Evaluates generated `tool_manifest.json` files for naming collisions, empty required fields, and schema compliance under strict exit codes [engineering/skills/mcp-server-builder/SKILL.md:57-65]().

Sources: 
- `engineering/skills/mcp-server-builder/SKILL.md`

---

## Skill Security Auditor (`skill-security-auditor`)

The `skill-security-auditor` scans third-party AI agent skills for command injection, code execution risks, and malicious obfuscation before local installation [engineering/skills/skill-security-auditor/scripts/skill_security_auditor.py:3-14]().

### Data Structures & Audit Lifecycle

```mermaid
graph TD
    A["TargetDirectory"] -->|"walk_files"| B["AuditReport"]
    B -->|"CODE_PATTERNS"| C["FindingCollection"]
    C -->|"Severity Evaluation"| D["VerdictDecision"]

    subgraph "Code Entity Space"
    B["AuditReport.to_dict()"]
    C["Finding"]
    D["Severity.CRITICAL"]
    end
```
Sources: 
- `engineering/skills/skill-security-auditor/scripts/skill_security_auditor.py`

### Key Classes and Functions
- `Severity` (`IntEnum`): Classifies findings into `INFO`, `HIGH`, and `CRITICAL` levels [engineering/skills/skill-security-auditor/scripts/skill_security_auditor.py:39-43]().
- `Finding` (`dataclass`): Holds violation context including `severity`, `category`, `file`, `line`, and recommended `fix` [engineering/skills/skill-security-auditor/scripts/skill_security_auditor.py:58-66]().
- `AuditReport` (`dataclass`): Aggregates scan stats and computes exit verdicts (`PASS`, `WARN`, `FAIL`) via `verdict` property [engineering/skills/skill-security-auditor/scripts/skill_security_auditor.py:74-101]().
- `CODE_PATTERNS`: Regex rule bank targeting risky calls such as `os.system()`, `eval()`, `exec()`, and `subprocess.run(..., shell=True)` [engineering/skills/skill-security-auditor/scripts/skill_security_auditor.py:127-149]().

Sources: 
- `engineering/skills/skill-security-auditor/scripts/skill_security_auditor.py`

---

## Performance Profiler (`performance-profiler`)

The `performance-profiler` skill guides systematic performance investigations across Node.js, Python, and Go applications, focusing on CPU bottlenecks, memory leaks, and query inefficiencies [engineering/skills/performance-profiler/SKILL.md:3-16]().

### Execution Flow and Rules
1. **Baseline Measurement**: Record P50, P95, P99 latency, request rates, error rates, and memory consumption before making modifications [engineering/skills/performance-profiler/references/optimization-playbook.md:22-31]().
2. **Targeted Profiling**: Execute language-specific profilers (py-spy for Python, pprof for Go, V8 heap snapshots for Node.js) [engineering/skills/performance-profiler/SKILL.md:20-21]().
3. **Remediation & Verification**: Apply fixes iteratively (e.g., eliminating N+1 queries, introducing dynamic imports) and re-run load tests via `k6` or `Artillery` [engineering/skills/performance-profiler/SKILL.md:16]().

Sources: 
- `engineering/skills/performance-profiler/SKILL.md`
- `engineering/skills/performance-profiler/references/optimization-playbook.md`

---

## CI/CD Pipeline Builder (`ci-cd-pipeline-builder`)

The `ci-cd-pipeline-builder` analyzes project dependencies and lockfiles to automatically generate environment-aware CI/CD pipelines [engineering/skills/ci-cd-pipeline-builder/SKILL.md:3-23]().

### Script Modules
- `scripts/stack_detector.py`: Scans repository files to detect language runtimes, testing frameworks, and build tools, outputting JSON payloads [engineering/skills/ci-cd-pipeline-builder/SKILL.md:37-40]().
- `scripts/pipeline_generator.py`: Converts stack detection payloads into GitHub Actions (`.github/workflows/ci.yml`) or GitLab CI configurations (`.gitlab-ci.yml`) [engineering/skills/ci-cd-pipeline-builder/SKILL.md:46-58]().

Sources: 
- `engineering/skills/ci-cd-pipeline-builder/SKILL.md`

---

## Ship Gate (`ship-gate`)

The `ship-gate` skill executes pre-production audits across application codebases to prevent shipping unvalidated secrets, database misconfigurations, or unhandled security flaws [engineering/skills/ship-gate/scripts/ship_gate_scanner.py:3-20]().

### Core Scanning Architecture

```mermaid
graph TD
    A["TargetDirectory"] -->|"walk_files"| B["StackDetection"]
    B -->|"grep_files"| C["CheckDefExecution"]
    C -->|"Result Collection"| D["ExitCodeEvaluation"]

    subgraph "Code Entity Space"
    B["Stack"]
    C["CheckDef"]
    D["Result"]
    end
```
Sources: 
- `engineering/skills/ship-gate/scripts/ship_gate_scanner.py`

### Key Data Structures
- `Status` (`Enum`): Represents check outcomes including `PASS`, `FAIL`, `SKIP`, and `MANUAL` [engineering/skills/ship-gate/scripts/ship_gate_scanner.py:76-81]().
- `Severity` (`Enum`): Categorizes check urgency into `CRITICAL`, `HIGH`, and `ADVISORY` [engineering/skills/ship-gate/scripts/ship_gate_scanner.py:83-87]().
- `CheckDef` & `Result`: Define individual compliance rules and group matched findings by file path and line number [engineering/skills/ship-gate/scripts/ship_gate_scanner.py:97-111]().

Sources: 
- `engineering/skills/ship-gate/scripts/ship_gate_scanner.py`

---

## Infrastructure and IaC Plugins

Advanced engineering also encompasses domain-specific infrastructure plugins such as `terraform-patterns` [engineering/terraform-patterns/.claude-plugin/plugin.json:2-3](), alongside container and orchestrator modules.

### Plugin Metadata Overview
- `terraform-patterns`: Provides agent guidance on module design structures, workspace configurations, state management protocols, and security hardening [engineering/terraform-patterns/.claude-plugin/plugin.json:3]().

Sources: 
- `engineering/terraform-patterns/.claude-plugin/plugin.json`

---

