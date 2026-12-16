<!-- source: DeepWiki mcp.deepwiki.com · repo cursor/plugins · extra page Cursor Team Kit Plugin · fetched 2026-11-19 -->

# Cursor Team Kit Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cursor-team-kit/.cursor-plugin/plugin.json](cursor-team-kit/.cursor-plugin/plugin.json)
- [cursor-team-kit/README.md](cursor-team-kit/README.md)
- [cursor-team-kit/agents/ci-watcher.md](cursor-team-kit/agents/ci-watcher.md)
- [cursor-team-kit/agents/thermo-nuclear-code-quality-review.md](cursor-team-kit/agents/thermo-nuclear-code-quality-review.md)
- [cursor-team-kit/skills/control-cli/SKILL.md](cursor-team-kit/skills/control-cli/SKILL.md)
- [cursor-team-kit/skills/control-ui/SKILL.md](cursor-team-kit/skills/control-ui/SKILL.md)
- [cursor-team-kit/skills/fix-ci/SKILL.md](cursor-team-kit/skills/fix-ci/SKILL.md)
- [cursor-team-kit/skills/get-pr-comments/SKILL.md](cursor-team-kit/skills/get-pr-comments/SKILL.md)
- [cursor-team-kit/skills/loop-on-ci/SKILL.md](cursor-team-kit/skills/loop-on-ci/SKILL.md)
- [cursor-team-kit/skills/review-and-ship/SKILL.md](cursor-team-kit/skills/review-and-ship/SKILL.md)
- [cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md](cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md)
- [cursor-team-kit/skills/verify-this/SKILL.md](cursor-team-kit/skills/verify-this/SKILL.md)
- [cursor-team-kit/skills/what-did-i-get-done/SKILL.md](cursor-team-kit/skills/what-did-i-get-done/SKILL.md)

</details>



## Purpose and Scope

The `cursor-team-kit` plugin provides internal-style workflows for Cursor developers focused on continuous integration monitoring, code quality, and shipping processes. Defined in `cursor-team-kit/.cursor-plugin/plugin.json`, this plugin covers the complete development loop: CI monitoring and failure resolution via `ci-watcher` [cursor-team-kit/agents/ci-watcher.md:1-6](), pull request creation and management via `review-and-ship` [cursor-team-kit/skills/review-and-ship/SKILL.md:1-4](), merge conflict resolution, smoke testing, compiler validation (`check-compiler-errors`) [cursor-team-kit/README.md:28](), code cleanup (`deslop`) [cursor-team-kit/README.md:32](), and work summaries [cursor-team-kit/README.md:29]().

This plugin is categorized as a `developer-tools` plugin [cursor-team-kit/.cursor-plugin/plugin.json:22]() and serves as a practical reference implementation of production development workflows without requiring third-party service integrations beyond standard local tools like the GitHub CLI (`gh`).

Sources: [cursor-team-kit/README.md:1-4](), [cursor-team-kit/.cursor-plugin/plugin.json:1-33]()

---

## Plugin Structure Overview

The `cursor-team-kit` plugin implements a focused set of components optimized for iterative development workflows with GitHub Actions CI/CD pipelines.

| Component Type | Count | Purpose | File / Directory Reference |
|----------------|-------|---------|----------------------------|
| **Agents** | 2 | CI monitoring (`ci-watcher`) and harsh quality audits (`thermo-nuclear-code-quality-review`) | `cursor-team-kit/agents/` [cursor-team-kit/.cursor-plugin/plugin.json:31]() |
| **Skills** | 19 | Workflow automation for CI, PRs, verification, canvas rendering, and local automation | `cursor-team-kit/skills/` [cursor-team-kit/.cursor-plugin/plugin.json:30]() |
| **Rules** | 2 | TypeScript code quality and import structure enforcement | `cursor-team-kit/rules/` [cursor-team-kit/.cursor-plugin/plugin.json:32]() |

Sources: [cursor-team-kit/README.md:11-49](), [cursor-team-kit/.cursor-plugin/plugin.json:30-32]()

---

## CI Watcher Agent Architecture

### Component Definition

The `ci-watcher` agent is a background agent (`is_background: true`) that monitors GitHub Actions CI runs for the current branch [cursor-team-kit/agents/ci-watcher.md:1-6](). It uses the `fast` model for rapid status checks.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        TRIGGER[""Trigger Conditions: Waiting for CI, CI failed, Proactive monitoring""]
    end

    subgraph "CodeEntitySpace [cursor-team-kit/agents/ci-watcher.md]"
        BRANCH[""git branch --show-current""]
        PR_RESOLVE[""gh pr view --json number,url,headRefName""]
        CHECKS[""gh pr checks --json name,bucket,state,workflow,link""]
        WATCH[""gh pr checks --watch --fail-fast""]
        LOGS[""gh run view <run-id> --log-failed""]
        OUTPUT[""CI status (passed/failed), PR metadata, failure excerpt""]
    end

    TRIGGER --> BRANCH
    BRANCH --> PR_RESOLVE
    PR_RESOLVE --> CHECKS
    CHECKS -->|"Pending"| WATCH
    CHECKS -->|"Failed"| LOGS
    WATCH -->|"Failed"| LOGS
    LOGS --> OUTPUT
    WATCH -->|"Passed"| OUTPUT
```

Sources: [cursor-team-kit/agents/ci-watcher.md:1-28]()

---

## CI/CD Workflows

The plugin provides a tiered approach to CI failure resolution and code shipping using the GitHub CLI (`gh`) as the authoritative source of truth.

| Skill / Workflow | Description | Primary Command / Mechanism | File Reference |
| :--- | :--- | :--- | :--- |
| `loop-on-ci` | Watch PR checks and iterate on failures until checks pass | `gh pr checks --watch --fail-fast` | [cursor-team-kit/skills/loop-on-ci/SKILL.md:1-36]() |
| `fix-ci` | Find failing PR checks, inspect logs, and apply focused fixes | `gh run view <run-id> --log-failed` | [cursor-team-kit/skills/fix-ci/SKILL.md:1-18]() |
| `review-and-ship` | Run structured review, commit changes, and open/update a PR | `gh pr checks --json name,bucket,state,workflow,link` | [cursor-team-kit/skills/review-and-ship/SKILL.md:1-28]() |

Sources: [cursor-team-kit/README.md:17-25](), [cursor-team-kit/skills/loop-on-ci/SKILL.md:1-36](), [cursor-team-kit/skills/fix-ci/SKILL.md:1-18](), [cursor-team-kit/skills/review-and-ship/SKILL.md:1-28]()

---

## Code Cleanup Skills

### Deslop
The `deslop` skill removes AI-generated code slop (such as redundant comments, overly defensive checks on trusted internal structures, and unnecessary `any` assertions) while preserving core behavior and style consistency.
Sources: [cursor-team-kit/README.md:32]()

### Check Compiler Errors
The `check-compiler-errors` skill invokes local compile and type-check harnesses to capture and report immediate compilation failures before pushing or requesting reviews.
Sources: [cursor-team-kit/README.md:28]()

---

## Control Surfaces

The toolkit implements local automation harnesses for interacting with interactive terminal programs and browser applications without external services.

*   **`control-cli`**: Builds or adapts a local harness (`tmux` or custom PTY scripts) to drive, inspect, and profile interactive CLIs or TUIs.
*   **`control-ui`**: Builds or adapts a local browser/CDP harness (Playwright or direct Chromium DevTools Protocol) to drive and inspect web, IDE, or Electron UIs [cursor-team-kit/skills/control-ui/SKILL.md:1-74]().

Sources: [cursor-team-kit/README.md:21-22](), [cursor-team-kit/skills/control-cli/SKILL.md:1-95](), [cursor-team-kit/skills/control-ui/SKILL.md:1-109]()

---

## Thermo-Nuclear Code Quality Review

The `thermo-nuclear-code-quality-review` (TNCR) is a rigorous audit system designed to maintain strict standards for maintainability, abstraction quality, and architecture health [cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md:1-103]().

### The TNCR Rubric
Defined in `cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md`, the rubric emphasizes "code judo"—restructurings that eliminate complexity while preserving behavior [cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md:27-33]().

| Rule | Metric/Constraint | File Reference |
| :--- | :--- | :--- |
| **Code Judo** | Search for structural reframes that delete entire categories of complexity. | [cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md:27-33]() |
| **1k-Line Rule** | Treat files pushing past 1000 lines as a default quality smell requiring decomposition. | [cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md:34-39]() |
| **Spaghetti Growth** | Flag ad-hoc conditionals, scattered special cases, and one-off branches. | [cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md:40-45]() |
| **Boundary Cleanliness** | Question unnecessary optionality, `any`, `unknown`, or cast-heavy code. | [cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md:56-60]() |

### Data Flow for TNCR Agent
The agent is executed as a subtask after context gathering [cursor-team-kit/agents/thermo-nuclear-code-quality-review.md:1-23]().

```mermaid
sequenceDiagram
    participant Parent as "Parent Agent"
    participant Shell as "subagent_type: shell [agents/thermo-nuclear-code-quality-review.md]"
    participant TNCR as "subagent_type: thermo-nuclear-code-quality-review [agents/thermo-nuclear-code-quality-review.md]"
    
    Parent->>Shell: "Collect git diff & file contents"
    Shell-->>Parent: "Diff Output & Source Code"
    Parent->>TNCR: "Invoke with ### Git / diff output and ### Changed file contents"
    Note over TNCR: "Loads rubric from skills/thermo-nuclear-code-quality-review/SKILL.md"
    TNCR->>TNCR: "Apply Code Judo & 1k-line analysis"
    TNCR-->>Parent: "High-conviction structural findings"
```

Sources: [cursor-team-kit/agents/thermo-nuclear-code-quality-review.md:1-23](), [cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md:1-103]()

---

## Verify-This

The `verify-this` skill proves or disproves specific claims with repeatable local evidence rather than high-level summaries [cursor-team-kit/skills/verify-this/SKILL.md:6-8]().

### Workflow
1. **Restate Claim**: Formulate a falsifiable condition with metric and threshold [cursor-team-kit/skills/verify-this/SKILL.md:21]().
2. **Capture Baseline**: Record state from the merge base or broken commit [cursor-team-kit/skills/verify-this/SKILL.md:23]().
3. **Capture Treatment**: Record state from the changed branch using identical execution conditions [cursor-team-kit/skills/verify-this/SKILL.md:24]().
4. **Compare**: Analyze raw artifacts (numbers, screenshots, heap dumps, terminal transcripts) [cursor-team-kit/skills/verify-this/SKILL.md:25]().
5. **Verdict**: Return one of three strict outcomes: `VERIFIED`, `NOT VERIFIED`, or `INCONCLUSIVE` [cursor-team-kit/skills/verify-this/SKILL.md:26]().

Sources: [cursor-team-kit/skills/verify-this/SKILL.md:1-74]()

---

## PR Review Canvas Assets

The `pr-review-canvas` skill generates an interactive HTML walkthrough with annotated, categorized diffs to aid reviewers [cursor-team-kit/README.md:19](). The rendering assets include template structures, styling rules, and client-side logic for interactive diff folding, filtering, and reviewer value grouping (core logic, wiring, boilerplate).
Sources: [cursor-team-kit/README.md:19]()

---

## TypeScript Rules

The plugin enforces two static TypeScript analysis rules:

1. **Exhaustive Switch Handling** (`typescript-exhaustive-switch`): Requires exhaustive switch statement handling for unions and enums to prevent unhandled cases when types evolve [cursor-team-kit/README.md:47]().
2. **No Inline Imports** (`no-inline-imports`): Restricts imports to module top-levels to maintain readability and consistency across team codebases [cursor-team-kit/README.md:48]().

Sources: [cursor-team-kit/README.md:43-49]()

---

## Integrated Workflow Diagram

```mermaid
graph TD
    subgraph "LocalEnvironment [cursor-team-kit/skills/]"
        CODE[""Source Code""]
        CLI[""control-cli [SKILL.md]""]
        UI[""control-ui [SKILL.md]""]
        COMP[""check-compiler-errors [README.md]""]
    end

    subgraph "RemoteSystem"
        PR[""Pull Request""]
        GHA[""GitHub Actions""]
    end

    subgraph "Agents [cursor-team-kit/agents/]"
        WATCHER[""ci-watcher [ci-watcher.md]""]
        TNCR_AGENT[""thermo-nuclear-code-quality-review [thermo-nuclear-code-quality-review.md]""]
    end

    subgraph "Skills [cursor-team-kit/skills/]"
        SHIP[""review-and-ship [SKILL.md]""]
        FIX[""fix-ci / loop-on-ci [SKILL.md]""]
        VERIFY[""verify-this [SKILL.md]""]
    end

    CODE --> SHIP
    SHIP --> PR
    PR --> GHA
    GHA --> WATCHER
    WATCHER -->|"Reports Failure"| FIX
    FIX --> CODE
    
    CODE --> TNCR_AGENT
    TNCR_AGENT -->|"Harsh Review"| CODE
    
    VERIFY --> CLI
    VERIFY --> UI
    CLI --> CODE
    UI --> CODE
```

Sources: [cursor-team-kit/README.md:11-49](), [cursor-team-kit/agents/ci-watcher.md:16-24](), [cursor-team-kit/skills/verify-this/SKILL.md:28-36]()

---

