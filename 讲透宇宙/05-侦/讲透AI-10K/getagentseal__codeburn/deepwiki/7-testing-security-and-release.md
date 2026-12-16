<!-- source: DeepWiki mcp.deepwiki.com · repo getagentseal/codeburn · page 7 Testing, Security, and Release · fetched 2026-11-19 -->

# Testing, Security, and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/providers/codebuff.md](docs/providers/codebuff.md)
- [docs/providers/gemini.md](docs/providers/gemini.md)
- [docs/providers/open-design.md](docs/providers/open-design.md)
- [docs/release-acceptance/AGENT-RUNBOOK.md](docs/release-acceptance/AGENT-RUNBOOK.md)
- [docs/release-acceptance/ledger.schema.json](docs/release-acceptance/ledger.schema.json)
- [docs/release-acceptance/ledger/history.jsonl](docs/release-acceptance/ledger/history.jsonl)
- [docs/release-acceptance/templates/accuracy.csv](docs/release-acceptance/templates/accuracy.csv)
- [docs/release-acceptance/templates/click-through.csv](docs/release-acceptance/templates/click-through.csv)
- [docs/release-acceptance/templates/findings.csv](docs/release-acceptance/templates/findings.csv)
- [docs/release-acceptance/templates/residue.csv](docs/release-acceptance/templates/residue.csv)
- [tests/release-build-contract.test.ts](tests/release-build-contract.test.ts)

</details>



The CodeBurn project implements a rigorous, multi-layered quality, security, and release infrastructure. Because the tool indexes sensitive local LLM logs, executes in various system contexts (CLI, Electron desktop app, macOS menubar, and Windows tray), and manages external provider integrations, its reliability and defense-in-depth measures span Vitest suites, Semgrep hardening rules, cross-platform GitHub Actions workflows, and release-acceptance ledgers.

For details on test harnesses, see [Test Infrastructure and Patterns](#7.1).
For security guardrails, see [Security Hardening](#7.2).
For pipelines, see [CI, Packaging, and Release](#7.3).

## Test Infrastructure and Patterns

CodeBurn relies primarily on **Vitest** for TypeScript testing and **Swift XCTest** for the macOS menubar application (`mac/`). The test suite emphasizes isolated integration tests that simulate real-world provider directories using temporary home directories and static fixtures.

Tests are organized under `tests/` matching functional domains: provider parsers reside in `tests/providers/`, optimization detectors in `tests/optimize.test.ts`, and concurrency-sensitive lock tests under `tests/cache-refresh-lock-*.test.ts`. Because cross-process file locks are sensitive to worker pressure, the test script bifurcates parallel execution from serial lock validation as orchestrated in [.github/workflows/tests.yml:34-45]().

**Parsing Engine Test Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Tests)"
        T1[""should parse Claude logs""]
        T2[""should detect Cursor sessions""]
    end

    subgraph "Code Entity Space"
        VH[""Vitest makeTurn helper""]
        P_CL[""src/providers/claude.ts""]
        P_CU[""src/providers/sqlite.ts""]
        FIX[""tests/fixtures/""]
    end

    T1 --> P_CL
    T2 --> P_CU
    P_CL --> FIX
    P_CU --> FIX
    P_CL --> VH
    P_CU --> VH
```
Sources: [.github/workflows/tests.yml:34-45](), [CONTRIBUTING.md:27-44]()

For complete details on setup isolation, fake-home integration tests, upgrade-path corpora, performance harnesses, and Swift XCTest suites, see [Test Infrastructure and Patterns](#7.1).

## Security Hardening

CodeBurn adopts a defense-in-depth posture to safely process untrusted third-party log files, configure local credentials, and manage subprocess communications. 

Core hardening mechanisms include strict prevention of prototype pollution by banning unsafe property assignments on external inputs in hot paths [CONTRIBUTING.md:68-70](), bounded memory reads to prevent denial-of-service on bloated session files, safe argument patterns across CLI bridges, and credential sealing via platform keychains or DPAPI.

**Security Hardening Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Policies)"
        P1[""Prevent Prototype Pollution""]
        P2[""Bounded File Reads""]
    end

    subgraph "Code Entity Space"
        SG["".semgrep/rules/no-bracket-assign-hot-paths.yml""]
        SRC[""src/parser.ts""]
        PROV[""src/providers/""]
    end

    P1 --> SG
    P2 --> SRC
    SG --> SRC
    SG --> PROV
```
Sources: [CONTRIBUTING.md:68-70](), [.semgrep/rules/no-bracket-assign-hot-paths.yml]() (implied structure)

For details on Semgrep enforcement rules, CSV injection guards, safe argv validation, and credential sealing, see [Security Hardening](#7.2).

## CI, Packaging, and Release

Automated pipelines in GitHub Actions enforce continuous integration checks across Linux, macOS, and Windows environments [.github/workflows/tests.yml:1-92](). The build scripts enforce strict contracts, such as building from checked-in pricing catalogs rather than network mutations [tests/release-build-contract.test.ts:8-18]().

Releases follow structured acceptance protocols governed by agents and maintainers, tracking artifacts, checksums, and compliance against the release acceptance ledger schema (`docs/release-acceptance/ledger.schema.json`).

**CI and Release Pipeline Architecture**
```mermaid
graph LR
    subgraph "GitHub Actions Workflows"
        WF1["".github/workflows/tests.yml""]
        DP[""Desktop & Platform Matrices""]
    end

    subgraph "Release and Packaging Code Entities"
        BC[""tests/release-build-contract.test.ts""]
        LEDGER[""docs/release-acceptance/ledger.schema.json""]
        RUNBOOK[""docs/release-acceptance/AGENT-RUNBOOK.md""]
    end

    WF1 --> DP
    DP --> BC
    BC --> LEDGER
    LEDGER --> RUNBOOK
```
Sources: [.github/workflows/tests.yml:1-92](), [tests/release-build-contract.test.ts:1-18](), [docs/release-acceptance/ledger.schema.json:1-103]()

For details on GitHub Actions configurations, release-acceptance ledgers, NSIS/WiX installers, and distribution channels, see [CI, Packaging, and Release](#7.3).

---

