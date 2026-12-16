<!-- source: DeepWiki mcp.deepwiki.com · repo QoderAI/better-harness · page 6 Git Hooks · fetched 2026-11-13 -->

# Git Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/specs/2026-07-31-security-reliability-boundaries.md](docs/specs/2026-07-31-security-reliability-boundaries.md)
- [docs/specs/2026-07-31-windows-file-identity.md](docs/specs/2026-07-31-windows-file-identity.md)
- [hooks/hooks.json.template](hooks/hooks.json.template)
- [scripts/agent-guardrails/secret-scan.mjs](scripts/agent-guardrails/secret-scan.mjs)
- [scripts/coding-agent-practices/checkup/apply.mjs](scripts/coding-agent-practices/checkup/apply.mjs)
- [scripts/review-trigger/cli.mjs](scripts/review-trigger/cli.mjs)

</details>



The `hooks/` directory provides a suite of lifecycle-integrated scripts designed to enforce quality gates and provide real-time feedback to both human developers and AI agents. These hooks operate across the git lifecycle (pre-commit, pre-push) and custom host events (Stop, PostToolUse) to ensure changes are safe, tested, and traceable.

### Lifecycle Configuration
The system uses a `hooks.json.template` to define how various scripts attach to environment events [hooks/hooks.json.template:1-14](). This configuration allows for flexible gating based on the severity of the impact or the presence of specific file changes.

## Hook Architecture

The following diagram illustrates how Git Hooks bridge the gap between filesystem changes and the AI agent's awareness during a Task Episode.

**Hook Event Propagation**
```mermaid
graph TD
    subgraph "Natural Language Space (Intent)"
        Task["Task Goal"]
    end

    subgraph "Code Entity Space (Execution)"
        Git["Git Lifecycle / Host Events"]
        BR["hooks/git-scripts/blast-radius.mjs"]
        TM["hooks/git-scripts/mapping-gate.mjs"]
        RT["scripts/review-trigger/cli.mjs"]
        
        Git -- "pre-commit / Stop" --> BR
        Git -- "pre-push / Stop" --> TM
        Git -- "Stop" --> RT
    end

    subgraph "Feedback Loop"
        Msg["Review Message / Exit Code"]
        Task -- "Triggers Change" --> Git
        BR -- "formatReviewMessage()" --> Msg
        TM -- "formatTestMappingMessage()" --> Msg
        RT -- "summarizeFindings()" --> Msg
        Msg -- "Feedback to Agent" --> Task
    end
```
**Sources:** [hooks/hooks.json.template:3-12](), [scripts/review-trigger/cli.mjs:78-100](), [scripts/review-trigger/cli.mjs:192-216]()

---

## Core Hooks

### Blast-Radius Hook
The **Blast-Radius** hook analyzes the impact of code changes by constructing a symbol graph and identifying downstream dependencies. It calculates an impact score and recommends a formal AI review if the "blast radius" of a change exceeds safety thresholds.

*   **Logic:** It identifies changed symbols and their callers to assess risk.
*   **Gate:** Can block the `Stop` event (marking a task as done) with a non-zero exit code if a review is recommended based on change metrics [scripts/review-trigger/cli.mjs:195-216]().

For details, see [Blast-Radius Hook](#6.1).

### Test-Mapping Gate
The **Test-Mapping** hook ensures that source code changes are accompanied by corresponding test updates. It uses language-specific resolvers to locate candidate test files for any modified source file.

*   **Logic:** `analyzeTestMappings` identifies if related tests are `changed`, `exists`, or `missing`.
*   **Policy:** Applies a mapping policy to determine if the lack of tests should `block` the lifecycle or simply `remind` the user [scripts/review-trigger/cli.mjs:218-227]().

For details, see [Test-Mapping & Review-Trigger Hooks](#6.2).

### Review-Trigger Hook
The **Review-Trigger** hook serves as a centralized reporter that aggregates findings from multiple sources (Blast Radius, Test Mapping, Agent Lint) during the `Stop` lifecycle event [hooks/hooks.json.template:8-9]().

*   **File:** `scripts/review-trigger/cli.mjs` [scripts/review-trigger/cli.mjs:1-7]()
*   **Functionality:** It normalizes findings, assigns severity ranks, and generates recommendations [scripts/review-trigger/cli.mjs:102-124]().
*   **Thresholds:** Uses configurable thresholds for `changedFiles`, `changedLines`, and `changedSymbols` to determine the `strongestChangeLevel` [scripts/review-trigger/cli.mjs:139-155]().

**Sources:** [scripts/review-trigger/cli.mjs:126-137](), [scripts/review-trigger/cli.mjs:181-190]()

---

## Safety and Security Guardrails

The hooks system integrates with the `agent-guardrails` to prevent accidental exposure of secrets or unauthorized filesystem mutations during the development loop.

**Security Guardrail Integration**
```mermaid
graph LR
    subgraph "Security Gates"
        SS["scripts/agent-guardrails/secret-scan.mjs"]
        CP["scripts/coding-agent-practices/checkup/apply.mjs"]
    end

    subgraph "Execution Context"
        GitHook["Git Hook / CLI Entry"]
        FS["Filesystem"]
    end

    GitHook -- "validate" --> SS
    GitHook -- "mutate" --> CP
    SS -- "RULES / entropy" --> FS
    CP -- "assertSafeSourceTarget" --> FS
```
**Sources:** [scripts/agent-guardrails/secret-scan.mjs:95-237](), [scripts/coding-agent-practices/checkup/apply.mjs:85-101]()

### Secret Scanning
The `secret-scan.mjs` script is often invoked as part of the commit gate to identify high-entropy strings and known credential patterns (AWS, GitHub, OpenAI, etc.) [scripts/agent-guardrails/secret-scan.mjs:95-185](). It includes a `sameFileIdentity` check to ensure files are not swapped during the scan [docs/specs/2026-07-31-windows-file-identity.md:11-14]().

### Source Mutation Protection
The `checkup/apply.mjs` script enforces safety boundaries when an agent attempts to patch source files. It prevents path traversal by rejecting targets that escape the authorized root or contain symbolic links [scripts/coding-agent-practices/checkup/apply.mjs:85-101]().

---

## Lifecycle Integration Summary

| Event | Hook/Script | Purpose |
| :--- | :--- | :--- |
| `Stop` | `review-trigger/cli.mjs` | Aggregates impact analysis and test coverage findings to gate task completion [hooks/hooks.json.template:8-9](). |
| `pre-commit` | `secret-scan.mjs` | Prevents committing private keys, API tokens, and other sensitive credentials [scripts/agent-guardrails/secret-scan.mjs:95-103](). |
| `PostToolUse` | `checkup/apply.mjs` | Validates that file mutations performed by agents stay within safe boundaries [scripts/coding-agent-practices/checkup/apply.mjs:74-81](). |

**Sources:** [scripts/review-trigger/cli.mjs:192-216](), [docs/specs/2026-07-31-security-reliability-boundaries.md:10-12]()

---

