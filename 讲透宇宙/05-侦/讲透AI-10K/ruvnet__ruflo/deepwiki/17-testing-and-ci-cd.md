<!-- source: DeepWiki mcp.deepwiki.com · repo ruvnet/ruflo · page 17 Testing and CI/CD · fetched 2026-11-19 -->

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/v3-ci.yml](.github/workflows/v3-ci.yml)
- [verification/linux/history.jsonl](verification/linux/history.jsonl)
- [verification/linux/manifest.md.json](verification/linux/manifest.md.json)
- [verification/macos/history.jsonl](verification/macos/history.jsonl)
- [verification/macos/manifest.md.json](verification/macos/manifest.md.json)
- [verification/windows/history.jsonl](verification/windows/history.jsonl)
- [verification/windows/manifest.md.json](verification/windows/manifest.md.json)
- [verification/witness-fixes.json](verification/witness-fixes.json)

</details>



The Ruflo platform employs a multi-layered testing infrastructure and automated CI/CD pipelines to ensure the reliability of its 60+ specialized agents and complex swarm orchestration logic. The system integrates unit testing, multi-agent integration scenarios, security auditing, and a unique "witness" verification system that signs and tracks specific bug fixes.

## Testing Infrastructure Overview

Ruflo utilizes a comprehensive testing suite to verify the stability of its distributed architecture. The testing infrastructure is categorized into five primary areas:

1. **Unit and Type Testing**: These focus on individual components such as CLI argument parsing and package-level logic. The V3 monorepo executes full type checking and tests across packages using workflows like `v3-ci.yml` and verification pipelines, ensuring core logic and interfaces remain correct `[.github/workflows/v3-ci.yml:1-128]`.

2. **Smoke and Regression Testing**: Specialized smoke test scripts guard critical path functionality, such as WASM agent initialization (`scripts/smoke-ruvllm-wasm-auto-init.mjs`) and legacy memory database behavior (`scripts/smoke-memory-stats-legacy-db.mjs`) `[.github/workflows/v3-ci.yml:75-109]`.

3. **Cross-Agent Integration**: These tests validate multi-agent swarms coordinating on complex tasks, including memory sharing and fault tolerance. Integration scenarios simulate realistic usage patterns across diverse agent types to catch orchestration-level issues.

4. **Verification Witnessing**: Ruflo employs a “witness” attestation process that tracks hashes and unique code markers of verified fixes and ADR compliance across major platforms (Linux, macOS, Windows). This system ensures that important bug fixes remain intact and are verifiable through signed manifests `[verification/witness-fixes.json:1-25]`, `[verification/linux/manifest.md.json:1-22]`.

5. **Automated Rollback Management**: A rollback manager workflow monitors verification and testing pipeline outputs for failures. When detected, it triggers automated rollback procedures to the last known good commit to maintain production stability.

### Testing Entity Relationship Diagram

The diagram below illustrates key code components mapped to their corresponding testing and verification artifacts, bridging “Natural Language Space” to “Code Entity Space”:

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        CLI_BIN["v3/@claude-flow/cli/bin/cli.js"]
        MEM_BRIDGE["v3/@claude-flow/cli/src/memory/memory-bridge.ts"]
        MCP_SERVER["v3/@claude-flow/mcp/dist/server.js"]
        FED_ENGINE["v3/@claude-flow/plugin-agent-federation/dist/application/policy-engine.js"]
        WASM_AGENT["v3/@claude-flow/cli/src/ruvector/agent-wasm.ts"]
    end

    subgraph "TestingVerificationSpace"
        V3_CI[".github/workflows/v3-ci.yml"]
        SMOKE_MEM["scripts/smoke-memory-stats-legacy-db.mjs"]
        WITNESS_JSON["verification/witness-fixes.json"]
        VERIFY_PIPE[".github/workflows/verification-pipeline.yml"]
        SMOKE_WASM["scripts/smoke-ruvllm-wasm-auto-init.mjs"]
    end

    V3_CI -->|"Executes build test on"| CLI_BIN
    SMOKE_MEM -->|"Verifies Null Handling in"| MEM_BRIDGE
    WITNESS_JSON -->|"Tracks Fixes for"| MCP_SERVER
    WITNESS_JSON -->|"Verifies ADR Compliance in"| FED_ENGINE
    SMOKE_WASM -->|"Guards auto-init in"| WASM_AGENT
    VERIFY_PIPE -->|"Orchestrates Quality for"| CLI_BIN
```

Sources: `[.github/workflows/v3-ci.yml:75-109]`, `[verification/witness-fixes.json:1-15]`, `[verification/linux/manifest.md.json:1-22]`


## CI/CD Pipelines

Ruflo’s CI/CD automation is implemented primarily through GitHub Actions workflows orchestrating build, test, and verification workflows across multiple operating systems and node versions.

- **V3 CI/CD Pipeline (`v3-ci.yml`)**: This is the main pipeline for the v3 monorepo. It runs on pushes to `main`, `develop`, and `v3`, handling path filtering, multi-OS builds, unit tests, smoke tests, type checks, linting, and dependency audits `[.github/workflows/v3-ci.yml:1-128]`.

- **Verification Pipeline (`verification-pipeline.yml`)**: Invoked on pushes and PRs to main branches, it performs security auditing with `npm audit`, license compliance checks, complexity analysis, ESLint runs, type checking, and multi-platform test matrix execution.

- **Integration Test Pipeline**: Focuses on cross-agent integration, configuring dynamic agent counts and test scenarios, setting up test databases, and running swarm initialization and coordination tests.

- **Rollback Manager**: Automated workflow triggered after failures in verification, truth-scoring, or integration pipelines to revert erroneous deployments promptly.

### CI/CD Workflow Architecture Diagram

This diagram depicts the flow of code through continuous integration stages, from pushes through testing, verification, and potential rollback:

```mermaid
graph LR
    subgraph "PipelineExecution"
        PUSH["git push"] --> V3CI[".github/workflows/v3-ci.yml"]
        V3CI --> BUILD["npm run build:ts"]
        V3CI --> SMOKE["Smoke tests"]
    end

    subgraph "SafetyVerification"
        PUSH --> VERIFY[".github/workflows/verification-pipeline.yml"]
        VERIFY --> SEC["Security Audit"]
        VERIFY --> COMP["Code Complexity Analysis"]
        VERIFY --> TEST_VERIFY["Multi-Platform Test Matrix"]
    end

    subgraph "Recovery"
        VERIFY -->|"Failure detected"| ROLLBACK[".github/workflows/rollback-manager.yml"]
        ROLLBACK --> REVERT["Auto-Rollback to Last Safe Commit"]
    end
```

Sources: `[.github/workflows/v3-ci.yml:1-128]`, `[verification/linux/manifest.md.json:1-22]`


## Quality Assurance Processes

Ruflo’s quality assurance is fully automated and tightly integrated with its verification pipelines and witnessing system:

- **Security Auditing**: The verification pipeline runs `npm audit` against dependencies at moderate to high severity thresholds, while license compliance is validated to enforce approved licenses.

- **Witness Verification**: The platform maintains platform-specific manifests listing SHA-256 file hashes plus verified code markers that attest the integrity of critical bug fixes and ADRs across Linux, macOS, and Windows. The `verification/witness-fixes.json` registry enumerates all fixes registered for attestation [verification/witness-fixes.json:1-25](), `[verification/linux/manifest.md.json:1-22]()`.

- **ADR Compliance and Roll-forward Assurance**: New fixes and design decisions codified in ADRs are automatically integrated into the witnessing system, preventing regressions or unverified modifications.

- **Regression Test Ratcheting**: The CI test ratchet enforces a monotonic "no regression" condition on tests, blocking merges and releases on newly detected test failures.

- **Supply Chain Hardening**: Modifications to `package.json` or lockfiles trigger supply-chain audits using `scripts/audit-supply-chain.mjs` to protect against dependency confusion attacks `[.github/workflows/v3-ci.yml:36-42]()`.

## Child Pages for Detailed Coverage

For more specific information on the components introduced here, the following child pages cover individual aspects in greater depth:

- **[Agent Skills Library](#17.1)**  
  Documents the extensive `.agents/skills/` directory containing 143 reusable skill definitions empowering the specialization of agents in areas such as swarm orchestration, memory management, SPARC methodology, security auditing, and more. It also covers the `.claude-plugin/skills/` skill sets integrated directly with Claude Code for seamless plugin use.

- **[CI/CD and Test Infrastructure](#17.2)**  
  Details the setup and configuration of all GitHub Actions workflows, including the main CI pipelines (`ci.yml`, `v3-ci.yml`), verification workflow, plugin smoke tests, test categories (unit, integration, performance), vitest testing framework configuration, docker regression test suite, test ratchet baseline enforcement, and conventions around plugin smoke testing.

- **[Witness Verification](#17.3)**  
  Explains the attestation infrastructure centered around `ruflo-witness/v1`. Includes per-OS manifest files with cryptographic SHA-256 hashes, code marker definitions, the `witness-fixes.json` registry, and key code files `verify.mjs` and `lib.mjs` in `ruflo-core` that underpin marker drift smoke tests and witness regeneration tooling.

Sources:  
`[.github/workflows/v3-ci.yml:1-128]()`, `[verification/witness-fixes.json:1-25]()`, `[verification/linux/manifest.md.json:1-22]()`

---

