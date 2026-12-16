<!-- source: DeepWiki mcp.deepwiki.com · repo cobusgreyling/loop-engineering · page 3 Patterns · fetched 2026-11-19 -->

# Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/pattern-picker.md](docs/pattern-picker.md)
- [patterns/README.md](patterns/README.md)
- [patterns/registry.schema.json](patterns/registry.schema.json)
- [patterns/registry.yaml](patterns/registry.yaml)
- [scripts/validate-registry.mjs](scripts/validate-registry.mjs)
- [starters/README.md](starters/README.md)
- [tools/loop-init/registry.yaml](tools/loop-init/registry.yaml)

</details>



This page provides an overview of the production-ready loop patterns available in the registry. These patterns are documented, reusable architectures designed to solve specific engineering bottlenecks using autonomous control systems [patterns/README.md:1-3]().

## The Pattern Registry

The registry contains seven core patterns, each categorized by risk, cadence, and required skills. These patterns are machine-readable and validated against a strict JSON schema [patterns/registry.schema.json:1-105]() to ensure consistency across the `loop-init`, `loop-audit`, and `loop-cost` tools.

| Pattern | Goal | Cadence | Risk | Starter Path |
|:---|:---|:---|:---|:---|
| **Daily Triage** | Morning scan of CI, issues, and commits | 1d–2h | Low | `starters/minimal-loop` |
| **Issue Triage** | Deduplicate and prioritize incoming issues | 2h–1d | Low | `starters/issue-triage` |
| **PR Babysitter** | Shepherd PRs through review, CI, and rebase | 5m–15m | Medium | `starters/pr-babysitter` |
| **CI Sweeper** | React to failing CI with minimal fixes | 5m–15m | Medium | `starters/ci-sweeper` |
| **Dependency Sweeper** | Patch-only updates for dependencies/CVEs | 6h–1d | Medium | `starters/dependency-sweeper` |
| **Post-Merge Cleanup** | Follow-up tech debt after merges | 1d–6h | Low | `starters/post-merge-cleanup` |
| **Changelog Drafter** | Draft release notes from merged PRs | 1d | Low | `starters/changelog-drafter` |

Sources: [patterns/README.md:15-23](), [patterns/registry.yaml:4-151](), [starters/README.md:10-34]()

## Pattern-Picker Decision Flow

Choosing the right pattern depends on the specific "pain point" your team is experiencing. The following flowchart maps symptoms to the appropriate pattern.

### Decision Flowchart: Symptom to Pattern
```mermaid
flowchart TD
    A["What hurts right now?"] --> B{"CI red?"}
    B -- "yes" --> C["CI Sweeper"]
    B -- "no" --> D{"PRs stalling?"}
    D -- "yes" --> E["PR Babysitter"]
    D -- "no" --> F{"Morning chaos or noisy issues?"}
    F -- "yes" --> G["Daily Triage + Issue Triage"]
    F -- "no" --> H{"Dependabot / CVE noise?"}
    H -- "yes" --> I["Dependency Sweeper"]
    H -- "no" --> J{"Merge debt / TODOs piling up?"}
    J -- "yes" --> K["Post-Merge Cleanup"]
    J -- "no" --> L{"Release notes / changelog stale?"}
    L -- "yes" --> M["Changelog Drafter"]
    L -- "no" --> N{"Tight token budget?"}
    N -- "yes" --> M
    N -- "no" --> G
```
Sources: [docs/pattern-picker.md:5-22]()

## Bridging Language to Code Entities

The following diagrams illustrate how abstract pattern concepts map to specific files, skill arrays, and registry IDs within the `loop-engineering` codebase.

### Entity Mapping: Pattern Definition to Registry
```mermaid
graph LR
    subgraph "Natural Language Space"
        P1["PR Babysitter"]
        P2["Daily Triage"]
    end

    subgraph "Code Entity Space (patterns/registry.yaml)"
        ID1["id: pr-babysitter"]
        ID2["id: daily-triage"]
        SK1["skills: [pr-review-triage, minimal-fix, rebase-and-clean]"]
        ST1["state: pr-babysitter-state.md"]
        CO1["tokens_action: 250000"]
    end

    P1 --> ID1
    P2 --> ID2
    ID1 --> SK1
    ID1 --> ST1
    ID1 --> CO1
```
Sources: [patterns/registry.yaml:5-46]()

### Entity Mapping: Initialization and Validation
The `loop-init` tool uses the `PATTERN_STARTERS` mapping to inject templates, while `validate-registry.mjs` ensures all files exist on disk.

```mermaid
graph TD
    subgraph "Registry Logic (scripts/validate-registry.mjs)"
        V1["validatePattern()"]
        V2["CADENCE_RE"]
        V3["VALID_TOOLS"]
    end

    subgraph "Initialization (tools/loop-init/)"
        I1["npx loop-init --pattern daily-triage"]
        I2["copyL2Templates()"]
        I3["PATTERN_STARTERS"]
    end

    subgraph "Filesystem Output"
        O1["loop-budget.md"]
        O2["loop-run-log.md"]
        O3["STATE.md"]
    end

    I1 --> I3
    I3 --> I2
    I2 --> O1
    I2 --> O2
    I2 --> O3
    V1 --> V2
    V1 --> V3
```
Sources: [scripts/validate-registry.mjs:14-60](), [patterns/README.md:30-31](), [docs/pattern-picker.md:30]()

## Multi-Loop Coordination Rules

When running multiple patterns in the same repository, coordination rules prevent resource contention and "agent wars."

| Combination | Rule |
|:---|:---|
| **CI Sweeper + PR Babysitter** | CI Sweeper owns failing checks; PR Babysitter does not re-fix the same branch in the same hour. |
| **Dependency Sweeper + CI Sweeper** | Pause Dependency Sweeper while CI is red on `main`. |
| **Post-Merge + PR Babysitter** | Post-Merge runs off-peak only to avoid worktree collisions. |
| **Daily Triage + Anything** | Daily Triage reports; action loops execute. Triage does not auto-fix in L1 mode. |

Sources: [docs/pattern-picker.md:53-61]()

## Implementation Path

The recommended path for any pattern is to start in **L1 (Report-Only)** mode for the first week. This allows the team to observe the loop's behavior without the risk of automated commits [patterns/README.md:33](), [docs/pattern-picker.md:65]().

1.  **Scaffold**: Use `loop-init` to generate the necessary files for your tool (Grok, Claude Code, etc.) [patterns/README.md:30]().
2.  **Estimate**: Use `loop-cost` to check if your cadence (e.g., 5m vs 1h) fits your token budget [docs/pattern-picker.md:29]().
3.  **Audit**: Run `loop-audit` to ensure the project meets readiness levels (L1–L3) [patterns/README.md:34]().

---

### Pattern Categories

For detailed implementation guides, required state schemas, and skill contracts, see the following child pages:

*   **[Triage Patterns: Daily Triage & Issue Triage](#3.1)**: Low-risk starters for morning reporting and issue queue health. Covers the `loop-triage` skill and `STATE.md` conventions.
*   **[Code-Change Patterns: CI Sweeper, PR Babysitter & Dependency Sweeper](#3.2)**: Action-oriented L2 patterns for automated fixes. Covers branch allowlists, attempt caps, and `minimal-fix` skills.
*   **[Maintenance Patterns: Post-Merge Cleanup & Changelog Drafter](#3.3)**: Background loops for tech debt reduction and release documentation. Covers `changelog-scan` and `post-merge-scan` skills.

---

