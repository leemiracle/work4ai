<!-- source: DeepWiki mcp.deepwiki.com · repo SpecterOps/skills · page 4 Code Review and Security Analysis Plugins · fetched 2026-11-16 -->

# Code Review and Security Analysis Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json)
- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)
- [plugins/code-review-and-qa/.codex-plugin/plugin.json](plugins/code-review-and-qa/.codex-plugin/plugin.json)
- [plugins/code-review-and-qa/README.md](plugins/code-review-and-qa/README.md)
- [plugins/code-review-and-qa/ownership.json](plugins/code-review-and-qa/ownership.json)
- [plugins/code-review-and-qa/skills/README.md](plugins/code-review-and-qa/skills/README.md)
- [tools/maintenance/catalog.toml](tools/maintenance/catalog.toml)

</details>



This page provides a high-level overview of the code review, security analysis, and binary auditing capabilities packaged within the SpecterOps skills repository. These capabilities encompass automated multi-phase code scanning pipelines, language-specific guidelines, vulnerability corpus analysis skills, and reverse engineering integrations for AI assistants [.claude-plugin/marketplace.json:138-143](), [tools/maintenance/catalog.toml:8-49]().

---

## 4.1 Go Security Review Pipeline

The `go-review` plugin provides a 7-phase automated pipeline designed to audit Go packages and services [,.claude-plugin/marketplace.json:138-143](). It systematically inspects trust boundaries, injection flaws, filesystem operations, cryptography usage, concurrency patterns, and unsafe/cgo edges.

Title: Go Security Review Pipeline Architecture
```mermaid
graph TD
    "UserRequest" -->|"prepare_review.py"| "go_inventory.go"
    "go_inventory.go" -->|"ReviewClusters"| "build_run_plan.py"
    "build_run_plan.py" -->|"FindingShards"| "WorkerAgents"
    "WorkerAgents" -->|"SARIFOutput"| "finalize_run.py"
    "finalize_run.py" -->|"JudgeAgents"| "FinalReport"

    subgraph "Code Entity Space"
    "go_inventory.go"
    "prepare_review.py"
    "build_run_plan.py"
    "finalize_run.py"
    end
```
Sources: [.claude-plugin/marketplace.json:138-143](), [tools/maintenance/catalog.toml:99-101]()

For full technical specifications regarding AST inventory generation, capability flags, review clusters, finding shards, SARIF output formatting, and judge/worker orchestration, see [Go Security Review Pipeline](#4.1).

---

## 4.2 Standalone Security Review Skills — CWE, OpenSSF, OWASP

Standalone review skills provide structured vulnerability knowledge bases, weakness indexes, and adversarial review frameworks that can be invoked independently or integrated into broader assessment workflows. These include Common Weakness Enumeration (CWE) corpuses, OpenSSF Python review guidelines focusing on trust boundary surfaces, and OWASP-based security code review patterns and attack trees.

For details on schema guides, lookup scripts, vulnerability patterns, and adversarial review instructions, see [Standalone Security Review Skills — CWE, OpenSSF, OWASP](#4.2).

Sources: [README.md:117-117](), [.claude-plugin/marketplace.json:40-45]()

---

## 4.3 Code Review and QA Plugin, and Reverse Engineering

The `code-review-and-qa` plugin provides focused workflows for evaluating code diffs against standards like the C++ Core Guidelines, conducting web application quality assurance, and validating implementation quality prior to merging [plugins/code-review-and-qa/.codex-plugin/plugin.json:1-36](). Concurrently, the `reverse-engineering` plugin and related observability tools integrate Model Context Protocol (MCP) servers for Binary Ninja and Ghidra analysis [.claude-plugin/marketplace.json:82-87](), [tools/maintenance/catalog.toml:46-48]().

Title: Code Review and QA Plugin Entity Mapping
```mermaid
graph TD
    "NaturalLanguagePrompt" -->|"code-review-and-qa"| "code-reviewer"
    "code-reviewer" -->|"code-review"| "code_review_skill"
    "code-reviewer" -->|"cpp-core-guidelines"| "cpp_guidelines_skill"
    "qa-tester" -->|"webapp-qa"| "webapp_qa_skill"

    subgraph "Code Entity Space"
    "code-reviewer"
    "qa-tester"
    "code-review-and-qa"
    end
```
Sources: [plugins/code-review-and-qa/.codex-plugin/plugin.json:1-36](), [plugins/code-review-and-qa/ownership.json:1-13]()

For details on agent roles (`code-reviewer`, `qa-tester`, `reverse-engineer`), MCP integrations, and telemetry reporting, see [Code Review and QA Plugin, and Reverse Engineering](#4.3).

Sources: [plugins/code-review-and-qa/README.md:1-14](), [plugins/code-review-and-qa/ownership.json:1-13]()

---

