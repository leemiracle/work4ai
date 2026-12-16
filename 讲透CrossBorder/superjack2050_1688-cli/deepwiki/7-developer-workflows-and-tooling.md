<!-- source: DeepWiki mcp.deepwiki.com · repo superjack2050/1688-cli · page 7 Developer Workflows and Tooling · fetched 2026-11-17 -->

# Developer Workflows and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_zh-CN.md](README_zh-CN.md)
- [docs/WORKFLOW.md](docs/WORKFLOW.md)
- [docs/playbooks/update-cli-release.md](docs/playbooks/update-cli-release.md)
- [docs/records/release-omissions.md](docs/records/release-omissions.md)
- [package.json](package.json)
- [scripts/check_release.mjs](scripts/check_release.mjs)

</details>



This page provides a high-level overview of the development lifecycle for the `1688-cli` project. It covers the build pipeline, release automation, and the standardized workflows used by both humans and AI agents to maintain the codebase.

## Development Lifecycle Overview

The project utilizes a TypeScript-based build system with `pnpm` as the primary package manager. The workflow is designed to ensure high reliability for AI agents (like Claude Code or Codex) while maintaining strict human oversight for sensitive operations like npm publishing and financial transactions.

### Build and Verification Pipeline
The build process transforms TypeScript source code in `src/` into executable JavaScript in `dist/`. A critical part of the pipeline is the "Agent Verification" suite, which ensures that changes do not break the JSON contracts or documentation relied upon by AI integrations.

*   **TypeScript Compilation**: Uses `tsc` to target ES Modules [package.json:61-61]().
*   **Bin Mode Fix**: A custom script `scripts/fix_bin_mode.mjs` ensures the generated `dist/cli.js` has correct execution permissions [package.json:61-61]().
*   **Verification Ladder**: A tiered testing approach starting from unit tests up to full agent context validation [docs/WORKFLOW.md:55-62]().

For detailed script documentation and build internals, see **[Build, Release, and Scripts](#7.1)**.

### Release Process
Releases are governed by a strict checklist to prevent common metadata errors, such as incorrect README selection by npm or missing CHANGELOG entries.

*   **Automated Gates**: `scripts/check_release.mjs` validates that the `package.json` version matches the latest `CHANGELOG.md` entry and prevents "README collision" where translated files might override the primary English README [scripts/check_release.mjs:24-49]().
*   **Human-in-the-loop**: While agents can prepare releases and tags, the actual `npm publish` command must be executed by a human [docs/playbooks/update-cli-release.md:37-39]().

For the full release checklist and versioning rules, see **[Build, Release, and Scripts](#7.1)**.

## Tooling and Automation Map

The following diagram illustrates how development scripts interact with the codebase entities to produce build artifacts and release candidates.

### Build and Release Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language / Intent"
        A["'pnpm build'"]
        B["'pnpm release-check'"]
        C["'pnpm agent-verify'"]
    end

    subgraph "Code Entity Space (Scripts & Logic)"
        S1["scripts/fix_bin_mode.mjs"]
        S2["scripts/check_release.mjs"]
        S3["scripts/generate_agent_context.mjs"]
        P1["package.json scripts"]
    end

    subgraph "Code Entity Space (Sources)"
        SRC["src/cli.ts"]
        META["CHANGELOG.md"]
        DOCS["docs/"]
    end

    subgraph "Artifacts"
        DIST["dist/cli.js"]
        AC["AGENTS.md (Context)"]
    end

    A --> P1
    P1 --> S1
    S1 --> DIST
    
    B --> S2
    S2 -- "validates" --> META
    S2 -- "validates" --> SRC

    C --> S3
    S3 -- "aggregates" --> DOCS
    S3 --> AC
```
**Sources:** [package.json:59-72](), [scripts/check_release.mjs:20-25](), [docs/WORKFLOW.md:55-62]()

## Standard Operating Procedures (SOPs)

The project maintains "Playbooks" and "Exec Plans" to standardize complex tasks. This ensures consistency regardless of whether a human or an agent is performing the work.

### Playbooks
Playbooks are step-by-step guides for recurring technical tasks. They include:
*   **New Command Addition**: Standardizes the registration in `src/cli.ts` and the use of the `emit()` pipeline.
*   **Risk Control Debugging**: Procedures for analyzing `BB1688_PROBE` logs and browser artifacts.
*   **Release Management**: The `update-cli-release.md` playbook used to sync tags and npm versions.

### Exec Plans
For long-running architectural changes, the project uses `docs/exec-plans/`. These documents track:
*   **Active Plans**: Ongoing migrations (e.g., moving to a new MTOP interception strategy).
*   **Completed Plans**: Historical context for major design decisions.
*   **Tech Debt**: A dedicated tracker for deferred maintenance.

For the full list of procedures, see **[Playbooks and Exec Plans](#7.2)**.

## Verification and Safety Gates

Before any code is merged or released, it must pass the `agent-verify` ladder. This prevents regressions in the specialized AI-agent interface.

### The Verification Ladder
| Level | Command | Purpose |
| :--- | :--- | :--- |
| **1. Unit** | `pnpm test:unit` | Validates parsers, utilities, and logic without a browser. |
| **2. Context** | `pnpm docs-check` | Ensures `AGENTS.md` and generated docs are in sync with code. |
| **3. Release** | `pnpm release-check` | Validates versioning, changelogs, and npm metadata. |
| **4. Integration** | `pnpm agent-verify` | The "Master Gate" combining all checks above. |

### Workflow State Machine
```mermaid
graph TD
    START["Start Task"] --> PLAN["Create/Update ExecPlan"]
    PLAN --> CODE["Implement Slice"]
    CODE --> TEST["pnpm test:unit"]
    TEST --> DOCS["pnpm agent-context"]
    DOCS --> VERIFY["pnpm agent-verify"]
    VERIFY --> RELEASE["Release Playbook"]
    
    subgraph "Safety Boundaries"
        SB1["Human Approval: Orders"]
        SB2["Human Approval: npm publish"]
    end
    
    RELEASE -.-> SB2
```
**Sources:** [docs/WORKFLOW.md:9-14](), [docs/WORKFLOW.md:55-62](), [docs/WORKFLOW.md:97-108]()

## Child Pages
*   **[Build, Release, and Scripts](#7.1)**: Deep dive into the TypeScript build process, `check_release.mjs` logic, and documentation generation.
*   **[Playbooks and Exec Plans](#7.2)**: Collection of developer guides for adding commands, debugging, and managing the project roadmap.

---

