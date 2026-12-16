<!-- source: DeepWiki mcp.deepwiki.com · repo mattpocock/sandcastle · page 9 Testing and Verification Infrastructure · fetched 2026-11-16 -->

# Testing and Verification Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.husky/pre-commit](.husky/pre-commit)
- [biome.json](biome.json)
- [lint-staged.config.mjs](lint-staged.config.mjs)
- [scripts/check-no-partially-staged.mjs](scripts/check-no-partially-staged.mjs)
- [scripts/check-no-partially-staged.test.ts](scripts/check-no-partially-staged.test.ts)
- [src/testSandbox.ts](src/testSandbox.ts)
- [vitest.config.ts](vitest.config.ts)

</details>



Sandcastle's testing and verification infrastructure is built on **Vitest** and leverages a modular architecture to swap real containerized environments for high-fidelity mocks. The suite is designed to validate the orchestration loop, git worktree management, CLI behavior, and end-to-end sandbox providers across multiple test projects and verification harnesses.

For deep technical details, mock agent layers, and specific test cases, refer to the child pages:
*   **[Unit Testing Patterns](#9.1)**
*   **[CLI and Integration Testing](#9.2)**
*   **[End-to-End Verification Harness (.sandcastle/verify and .agents/skills)](#9.3)**

### Testing Strategy and Vitest Configuration

The codebase employs a tiered testing strategy configured via `vitest.config.ts` [vitest.config.ts:61-92](). The test runner defines three primary projects alongside setup files:
1.  **`e2e`**: End-to-end tests located in `tests/` that import Sandcastle by package name using path aliases mapped to `src/` [vitest.config.ts:13-15,67-76]().
2.  **`tooling`**: Validates the repository's own scripts (`scripts/`, `.sandcastle/`) [vitest.config.ts:16-17,77-86]().
3.  **`legacy`**: Unit tests co-located next to code in `src/` (`*.test.ts`), which are gradually migrated under the test ratchet [vitest.config.ts:18-19,87-89]().

A global setup file, `src/testGlobalSetup.ts`, and worker setup file, `src/testSetup.ts`, ensure proper isolation across parallel test workers [vitest.config.ts:59,65]().

**Test Environment Component Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Vitest Runner"["Vitest Runner"]
        "Test Configuration"["Test Configuration"]
        "Global Setup"["Global Worker Setup"]
        "Entry Aliases"["Package Aliases"]
    end

    subgraph "Code Entity Space"
        "Vitest Runner" --> "vitestConfig"["vitest.config.ts"]
        "Test Configuration" --> "e2eTests"["E2E_TESTS"]
        "Test Configuration" --> "toolingTests"["TOOLING_TESTS"]
        "Global Setup" --> "testSetup"["src/testSetup.ts"]
        "Global Setup" --> "testGlobalSetup"["src/testGlobalSetup.ts"]
        "Entry Aliases" --> "pkgExports"["package.json exports"]
    end

    "vitestConfig" -.-> "projects"["projects: [e2e, tooling, legacy]"]
    "testSetup" -.-> "gitConfig"["Isolated Git Config"]
```
Sources: [vitest.config.ts:4-92](), [src/testSetup.ts:1-32]()

### Mocking and Test Utilities

To facilitate testing without a full container daemon, Sandcastle provides test doubles and filesystem utilities.

#### Local Sandbox Utility
The `makeLocalSandbox` utility in `src/testSandbox.ts` creates a filesystem-based `SandboxService` for unit tests [src/testSandbox.ts:27-31](). It isolates global git configuration using `createIsolatedGitEnv` to prevent modifying the host's `~/.gitconfig` [src/testSandbox.ts:20-25](), and executes commands via `node:child_process` `spawn` [src/testSandbox.ts:33-47]().

**Local Sandbox Test Flow**
```mermaid
sequenceDiagram
    participant T as "Test Suite"
    participant L as "makeLocalSandbox"
    participant S as "SandboxService"
    participant F as "Local Filesystem"

    T->>L: "makeLocalSandbox(sandboxDir)"
    L->>F: "createIsolatedGitEnv()"
    L-->>S: "Return Sandbox implementation"
    T->>S: "exec(command, options)"
    S->>F: "spawn('sh', ['-c', command], { env })"
    F-->>S: "Exit code & Stream Buffers"
    S-->>T: "Effect<ExecResult>"
```
Sources: [src/testSandbox.ts:20-105]()

### Verification and E2E Harnesses

Beyond unit and integration tests, Sandcastle features dedicated verification harnesses such as `.sandcastle/verify/` and agent-run skill verification suites (`.agents/skills/verify`). These components exercise real providers, environment leak detection, session ledgers, and attribution checkers.

**Verification Infrastructure Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Verification Suite"["Verification Suite"]
        "Sandbox Providers"["Real Sandbox Providers"]
        "Agent Skills"["Agent Skill Verification"]
        "Ledger & Attribution"["Ledger and Attribution"]
    end

    subgraph "Code Entity Space"
        "Verification Suite" --> "verifyHarness"[".sandcastle/verify/verify.ts"]
        "Verification Suite" --> "worldService"[".sandcastle/verify/world.ts"]
        "Sandbox Providers" --> "dockerProvider"["src/sandboxes/docker.ts"]
        "Sandbox Providers" --> "isolatedProvider"["src/sandboxes/isolated.ts"]
        "Agent Skills" --> "skillDocs"[".agents/skills/verify"]
        "Ledger & Attribution" --> "ledgerService"[".sandcastle/verify/ledger.ts"]
    end
```
Sources: [vitest.config.ts:1-25]()

### Child Pages

For detailed implementation patterns, specific test suites, and helper harnesses, refer to the following child pages:

*   **[Unit Testing Patterns](#9.1)** — How individual modules are tested: `SilentDisplay`, mock agent layers, `test-isolated`/`test-bind-mount` providers, pure-function tests (`RecoveryMessage`, `BoundedTail`), `mkdtemp` + `git init` fixtures, and global setup files.
*   **[CLI and Integration Testing](#9.2)** — Integration suites in `tests/`: CLI boundary tests, `InitService` scaffolding checks, real-git worktree tests, `createSandbox`/`createWorktree` with local sandbox and mock agents, Windows-mount suites, containment and signal-termination tests, and helper harnesses.
*   **[End-to-End Verification Harness (.sandcastle/verify and .agents/skills)](#9.3)** — The `.sandcastle/verify/` suite (`verify.ts`, `world.ts`, `ledger.ts`, attribution, envLeaks, reap, nativeSandboxes, remoteAccounts) exercising real providers, alongside `.agents/skills/verify` feature docs driving agent-run verification.

---

