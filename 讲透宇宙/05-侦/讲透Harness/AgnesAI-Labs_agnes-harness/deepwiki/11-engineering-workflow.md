<!-- source: DeepWiki mcp.deepwiki.com · repo AgnesAI-Labs/agnes-harness · page 11 Engineering Workflow · fetched 2026-11-13 -->

# Engineering Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [docs/develop/contributing.md](docs/develop/contributing.md)
- [docs/develop/contributing.zh-CN.md](docs/develop/contributing.zh-CN.md)
- [packages/cli/launch/web-command.ts](packages/cli/launch/web-command.ts)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/tools/web-local.ts](packages/cli/tools/web-local.ts)
- [packages/daemon/test/conversation-mcp.test.ts](packages/daemon/test/conversation-mcp.test.ts)
- [packages/host/src/configuration-lock.ts](packages/host/src/configuration-lock.ts)
- [packages/host/test/configuration-lock.test.ts](packages/host/test/configuration-lock.test.ts)
- [packages/web-server/src/server.ts](packages/web-server/src/server.ts)
- [packages/web/README.md](packages/web/README.md)
- [packages/web/package.json](packages/web/package.json)
- [packages/web/test/approval-region.test.ts](packages/web/test/approval-region.test.ts)
- [tools/ci/result.mjs](tools/ci/result.mjs)
- [tools/ci/routing.test.ts](tools/ci/routing.test.ts)
- [tools/ci/scope.mjs](tools/ci/scope.mjs)
- [vitest.shared.ts](vitest.shared.ts)

</details>



## Purpose and Scope

The Engineering Workflow for Agnes Harness (AGH) encompasses continuous integration (CI) pipelines, multi-tier testing architectures, automated structural and security guards, documentation contracts, and local build/release tooling. This parent page provides a high-level overview of how changes flow from developer environments through static checks, execution tiers, and validation gates before reaching release artifacts. 

For detailed technical specifications, configuration parameters, and implementation mechanics, refer to the child pages:
- [CI Pipeline and Test Tiers](#11.1)
- [Guards and the Line-Count Ratchet](#11.2)
- [Documentation Contract and Verification](#11.3)

---

## 11.1 CI Pipeline and Test Tiers

The CI pipeline is orchestrated via GitHub Actions [.github/workflows/ci.yml:1-120]() and relies on change classification to optimize execution times. When a pull request is submitted, the `changes` job runs [tools/ci/scope.mjs:1-49]() to determine if the changes are documentation-only (`docs-only`). If true, heavy runtime tests are bypassed, skipping expensive cross-platform jobs while ensuring strict static verification passes.

When source code changes are detected, the pipeline fans out across Linux, macOS, and Windows matrix shards [.github/workflows/ci.yml:53-67](). Tests are partitioned into two distinct projects defined in `vitest.shared.ts`: the **fast** tier (running standard unit and integration tests) and the **heavy** tier (running end-to-end `*.e2e.test.*` and timer/ledger-intensive `*.slow.test.*` suites) [vitest.shared.ts:21-44](). Local development workflows mirror these execution tiers through everyday CLI commands defined in `packages/cli/package.json:27-36` and documented in `docs/develop/contributing.md:73-86`.

For detailed documentation on workflow jobs, matrix exclusions, sharding strategies, and Single Executable Application (SEA) packaging, see [CI Pipeline and Test Tiers](#11.1).

Sources:
- [.github/workflows/ci.yml:1-120]()
- [vitest.shared.ts:1-45]()
- [tools/ci/scope.mjs:1-49]()
- [docs/develop/contributing.md:73-86]()

---

## 11.2 Guards and the Line-Count Ratchet

AGH enforces strict structural constraints, architectural boundaries, and code-size limits through automated guards located in `tools/guards/src`. The line-count ratchet (`ratchet.json`) tracks metrics across packages to prevent uncontrolled code expansion and enforce modular isolation. 

Additionally, static guards enforce secrets allowlists, module import directions (preventing UI components from deep-importing Host layer internals), and test runner invariants (such as the zero-test reporter ensuring no test file executes without collecting assertions) [vitest.shared.ts:4-33](). These guards run during the `static` checks job in CI [.github/workflows/ci.yml:30-52]() and can be executed locally via root script execution.

For detailed information on ratchet schemas, allowance policies, and structural rule enforcement, see [Guards and the Line-Count Ratchet](#11.2).

Sources:
- [.github/workflows/ci.yml:30-52]()
- [vitest.shared.ts:1-45]()
- [docs/develop/contributing.md:79-84]()

---

## 11.3 Documentation Contract and Verification

Documentation in the AGH repository operates under a strict verification contract. Bilingual guidelines mandate corresponding updates across English and localized markdown guides (`docs/develop/contributing.md:1-110`, `docs/develop/contributing.zh-CN.md:1-110`). 

Automated verification scripts such as `tools/public-docs/verify.mjs` inspect documentation integrity, validate internal anchor links, check code examples (`tools/public-docs/examples.test.ts`), and verify architecture diagram consistency. Maintainers must ensure all public guides remain synchronized with core protocol schemas and CLI flags.

For detailed guidelines on bilingual documentation rules, verification script execution, and SVG asset generation, see [Documentation Contract and Verification](#11.3).

Sources:
- [.github/workflows/ci.yml:41-45]()
- [docs/develop/contributing.md:107-110]()
- [docs/develop/contributing.zh-CN.md:107-109]()

---

## Workflow Architecture and Verification Flow

The following diagrams illustrate the end-to-end engineering workflow, bridging natural language concepts to concrete code entities across CI classification, testing tiers, and guard enforcement.

### Diagram 1: CI Pipeline Job Dispatch & Test Partitioning

```mermaid
flowchart TD
  subgraph NaturalLanguage["Natural Language Space"]
    PR["Pull Request Event"]
    ScopeCheck["Change Classification"]
    FastTier["Fast Unit Testing Tier"]
    HeavyTier["Heavy E2E & Slow Test Tier"]
    SEA["Single Executable Application Build"]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    Workflow[".github/workflows/ci.yml"]
    ScopeScript["tools/ci/scope.mjs"]
    SharedVitest["vitest.shared.ts"]
    CliPackage["packages/cli/package.json"]
  end

  PR --> Workflow
  Workflow -->|"Executes"| ScopeScript
  ScopeScript -->|"Outputs docs-only status"| Workflow
  Workflow -->|"Partitions projects"| SharedVitest
  SharedVitest -->|"Defines Fast/Heavy globs"| FastTier
  SharedVitest -->|"Defines E2E globs"| HeavyTier
  Workflow -->|"Packages binaries"| CliPackage
```
Sources:
- [.github/workflows/ci.yml:1-120]()
- [tools/ci/scope.mjs:1-49]()
- [vitest.shared.ts:21-45]()
- [packages/cli/package.json:27-36]()

### Diagram 2: Static Checks, Guards, and Documentation Verification

```mermaid
flowchart TD
  subgraph NaturalLanguage["Natural Language Space"]
    StaticAnalysis["Static Code Linting & Typecheck"]
    RatchetGuard["Line-Count Ratchet & Structural Guards"]
    DocVerification["Documentation Link & Example Verification"]
    WorkingTreeCheck["Clean Working Tree Validation"]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    CIWorkflow[".github/workflows/ci.yml"]
    GuardSrc["tools/guards/src"]
    VerifyScript["tools/public-docs/verify.mjs"]
    ExamplesTest["tools/public-docs/examples.test.ts"]
  end

  CIWorkflow -->|"Runs pnpm lint & typecheck"| StaticAnalysis
  CIWorkflow -->|"Executes guard suite"| GuardSrc
  CIWorkflow -->|"Runs verification script"| VerifyScript
  VerifyScript -->|"Validates examples"| ExamplesTest
  CIWorkflow -->|"Asserts git diff"| WorkingTreeCheck
```
Sources:
- [.github/workflows/ci.yml:30-52]()
- [vitest.shared.ts:4-33]()
- [docs/develop/contributing.md:79-84]()

---

