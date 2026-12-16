<!-- source: DeepWiki mcp.deepwiki.com · repo morluto/rea · page 8 Testing and Verification · fetched 2026-11-19 -->

# Testing and Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [scripts/generate-mcp-tool-catalog.mjs](scripts/generate-mcp-tool-catalog.mjs)
- [scripts/lib/test-projects.d.mts](scripts/lib/test-projects.d.mts)
- [scripts/lib/test-projects.mjs](scripts/lib/test-projects.mjs)
- [scripts/lint/index.mjs](scripts/lint/index.mjs)
- [scripts/lint/rules/no-shared-module-mock.d.mts](scripts/lint/rules/no-shared-module-mock.d.mts)
- [scripts/lint/rules/no-shared-module-mock.mjs](scripts/lint/rules/no-shared-module-mock.mjs)
- [tests/boundary/filesystem/ciTestProjects.test.ts](tests/boundary/filesystem/ciTestProjects.test.ts)
- [tests/process-global/directAnalysisStatFailure.test.ts](tests/process-global/directAnalysisStatFailure.test.ts)
- [tsconfig.build.json](tsconfig.build.json)
- [tsconfig.json](tsconfig.json)
- [vitest.config.ts](vitest.config.ts)

</details>



REA employs a comprehensive testing and verification strategy to ensure correctness and robustness across its layered architecture [vitest.config.ts:38-96](). This strategy encompasses a variety of test tiers configured via Vitest [vitest.config.ts:35-180](), simulated environments with fakes and fixtures, real-provider verification workflows, and analysis efficiency evaluations. The approach balances fast local feedback with trustworthy end-to-end validation involving production tools like Hopper and Ghidra.

---

## Test Strategy Overview

The testing approach spans core tiers configured in `vitest.config.ts` [vitest.config.ts:38-96]() and managed via test project definitions [scripts/lib/test-projects.mjs:4-87]():

- **Domain and Unit Tests:** Verify pure, provider-neutral domain and contract modules without launching subprocesses [vitest.config.ts:40-45]().
- **Composition Tests:** Assemble provider-neutral sessions and registries, exercising application-layer wiring [vitest.config.ts:53-58]().
- **Boundary Tests:** Verify real production boundaries (filesystem, process, network, browser, CLI, or provider), including in-memory MCP session boundaries [vitest.config.ts:59-83]().
- **Acceptance Tests:** Exercise compiled CLI or MCP journeys end-to-end [vitest.config.ts:84-84]().
- **Conformance Tests:** Use source-built, capability-parameterized corpora across languages and target formats [vitest.config.ts:86-90]().
- **Evaluation Tests:** Verify deterministic evaluator parsing, scoring, and report generation [vitest.config.ts:91-96]().

---

### Testing Tiers and Code Entities

```mermaid
graph TD
    NL1["Natural Language Space: Test Tiers"]
    CE1["Code Entity Space: Test Suites and Vitest Projects"]
    
    NL1 -->|Domain & Unit Tests| CE1_domain["src/domain/**/*.test.ts"]
    NL1 -->|Composition Tests| CE1_composition["tests/composition/**/*.test.ts"]
    NL1 -->|Boundary Tests| CE1_boundary["tests/boundary/**/*.test.ts"]
    NL1 -->|Acceptance Tests| CE1_acceptance["tests/acceptance/**/*.test.ts"]
    NL1 -->|Conformance Tests| CE1_conformance["tests/conformance/**/*.test.ts"]
    NL1 -->|Evaluation Tests| CE1_evaluation["tests/evaluation/**/*.test.ts"]
    
    CE1_domain -->|Configured in| vitest_cfg["vitest.config.ts"]
    CE1_composition -->|Configured in| vitest_cfg
    CE1_boundary -->|Configured in| vitest_cfg
    CE1_acceptance -->|Configured in| vitest_cfg
    CE1_conformance -->|Configured in| vitest_cfg
    CE1_evaluation -->|Configured in| vitest_cfg
```
Sources: `vitest.config.ts:38-96`, `scripts/lib/test-projects.mjs:4-87`

---

## Vitest Testing Configuration and Execution

Vitest drives automated test execution, dividing suites into dedicated projects with customized isolation and worker policies [vitest.config.ts:38-132](). Canonical test file ownership is enforced to guarantee every `.test.ts` file belongs to exactly one test project [tests/boundary/filesystem/ciTestProjects.test.ts:68-100](), [scripts/lib/test-projects.mjs:91-114]().

| Tier | Location Pattern | Isolation Type | Max Workers | Notes |
|---|---|---|---|---|
| domain | `src/{contracts,domain}/**/*.test.ts` | threads | ≤2 | Pure, provider-neutral code, no process-global state [vitest.config.ts:40-45]() |
| services | `src/application/**/*.test.ts` | threads | ≤2 | Uses recording ports; no process-global state [vitest.config.ts:46-51]() |
| adapters | `src/*.test.ts`, `src/{artifacts,browser,...}/**/*.test.ts` | forks | ≤2 | Covers provider adapters and boundary layers [vitest.config.ts:52-52]() |
| composition | `tests/composition/**/*.test.ts` | threads | ≤2 | Provider-neutral session and registry wiring [vitest.config.ts:53-58]() |
| boundary | `tests/boundary/**/*.test.ts` | forks | ≤2 | Focuses on a single production boundary [vitest.config.ts:59-59]() |
| cli-boundary | `tests/boundary/cli/**/*.test.ts` | forks | ≤2 | CLI command and process checks with memory limits [vitest.config.ts:60-69]() |
| process-boundary | `tests/boundary/process/**/*.test.ts` | forks | ≤2 | Serialized lane due to shared host sampling resources [vitest.config.ts:70-77]() |
| mcp-boundary | `tests/boundary/mcp/**/*.test.ts` | threads | ≤2 | Each file manages in-memory MCP session lifecycle [vitest.config.ts:78-83]() |
| acceptance | `tests/acceptance/**/*.test.ts` | forks | ≤2 | Exercises compiled CLI or MCP journeys [vitest.config.ts:84-84]() |
| process-global | `tests/process-global/**/*.test.ts` | forks | ≤2 | For tests with process-global state dependencies [vitest.config.ts:85-85]() |
| conformance | `tests/conformance/**/*.test.ts` | threads | ≤2 | Uses source-built conformance input corpora [vitest.config.ts:86-90]() |
| evaluation | `tests/evaluation/**/*.test.ts` | threads | ≤2 | Deterministic evaluator and scoring tests [vitest.config.ts:91-96]() |

---

### Test Orchestration and Verification Flow

```mermaid
graph TD
    subgraph NaturalLanguage ["Natural Language Verification Lanes"]
      NL_Local["Local Developer Feedback"]
      NL_CI["Continuous Integration Gate"]
      NL_Release["Package & Release Verification"]
    end

    subgraph CodeSpace ["Code Entities & Scripts"]
      CS_Vitest["vitest run vitest.config.ts"]
      CS_Verify["Real-Provider Scripts scripts/verify-real-*"]
      CS_Package["Package Verification scripts/verify-package*"]
    end

    NL_Local -->|Run unit/fast/boundary| CS_Vitest
    NL_CI -->|Execute parallel shards| CS_Vitest
    NL_CI -->|Run provider checks| CS_Verify
    NL_Release -->|Exercise published artifacts| CS_Package
```
Sources: `vitest.config.ts:134-180`, `tests/boundary/filesystem/ciTestProjects.test.ts:68-115`

---

## Fake and Fixture Usage

To support fast and deterministic test runs, REA uses fakes and fixtures extensively:
- **Fake Provider Seams:** Simulating provider backends (`fakeHopper`, `fakeGhidra`, `fakeCdpBrowser`) for boundary and composition tests without launching real external processes.
- **Fixtures:** Maintained static corpora (decompiled binaries, JavaScript/Electron app snapshots, managed assembly fixtures).
- **MCP Harnesses:** In-memory client-server exchange simulation at the protocol layer.

For details, see [Unit, Boundary and Composition Tests](#8.1).
Sources: `vitest.config.ts:38-96`

---

## Conformance Fixtures and Trust Gates

REA validates parser and analyzer correctness against source-built conformance corpora across languages (C, ObjC, Swift, napi, ghidra, ida, native). These exercise build/verify fixture scripts, conformance replay, and trust gate logic.

For details, see [Conformance Fixtures and Trust Gates](#8.2).
Sources: `vitest.config.ts:86-90`, `scripts/lib/test-projects.mjs:32-37`

---

## Real-Provider and Package Verification

Beyond simulated environments, REA verifies critical paths using real toolchains and package installation checks:
- **Real-Provider Verifiers:** Scripts like `scripts/verify-real-hopper`, `verify-real-ghidra`, `verify-real-browser`, `verify-native-ui`, and `verify-windows-native`.
- **Package Verification Family:** `verify-package*` scripts validating installation, environment, artifacts, managed components, prompts, and published packages.

For details, see [Real-Provider and Package Verification](#8.3).
Sources: `tests/boundary/filesystem/ciTestProjects.test.ts:102-114`

---

## Analysis Efficiency Experiments and Evaluations

REA measures and evaluates agent analysis effectiveness using the `experiments/analysis-efficiency` corpus, measure/compare harnesses, agent trial scripts, and `tests/evaluation` model evaluations.

For details, see [Analysis Efficiency Experiments and Evaluations](#8.4).
Sources: `vitest.config.ts:91-96`

---

## Further Reading

For detailed guides on each test tier and verification suite, see:

- [Unit, Boundary and Composition Tests](#8.1) — Vitest setup, boundary tests against fake seams (`fakeHopper`, `fakeGhidra`, `fakeCdpBrowser`, jadx fixtures), MCP harnesses, contract snapshot and schema validity tests.
- [Conformance Fixtures and Trust Gates](#8.2) — Source-built conformance corpora (C, ObjC, Swift, napi, ghidra, ida, native), build/verify fixture scripts, conformance replay and trust gate logic, managed conformance manifest.
- [Real-Provider and Package Verification](#8.3) — `scripts/verify-real-hopper`, `verify-real-ghidra`, `verify-real-browser`, `verify-native-ui`, `verify-windows-native`, and the `verify-package*` family.
- [Analysis Efficiency Experiments and Evaluations](#8.4) — The `experiments/analysis-efficiency` corpus, measure/compare harnesses, agent trial scripts, and `tests/evaluation` model evals.

Sources: `vitest.config.ts:1-180`, `scripts/lib/test-projects.mjs:1-114`, `tests/boundary/filesystem/ciTestProjects.test.ts:1-115`

---

