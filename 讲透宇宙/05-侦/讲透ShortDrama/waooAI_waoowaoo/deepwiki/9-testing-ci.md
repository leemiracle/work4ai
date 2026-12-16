<!-- source: DeepWiki mcp.deepwiki.com · repo waooAI/waoowaoo · page 9 Testing & CI · fetched 2026-11-12 -->

# Testing & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/verify.yml
- docs/architecture/modules/test-governance.md

</details>



This page provides a high-level overview of the testing strategy and Continuous Integration (CI) pipelines within the `waoowaoo` codebase. The testing approach is governed by a strict set of principles outlined in the test governance architecture contract, focusing on high-value, independently verifiable tests rather than broad coverage metrics. The CI pipelines are responsible for automatically executing these tests and other verification steps to maintain code quality and security.

The core philosophy emphasizes independent oracles, critical infrastructure validation, and conformance to production registries, while explicitly avoiding self-proving tests or those that merely mirror implementation details [docs/architecture/modules/test-governance.md:13-49]().

## Test Taxonomy

The `waoowaoo` codebase categorizes its tests into several key types, each serving a specific purpose and adhering to strict admission rules. This taxonomy ensures that only high-value tests are maintained, focusing on critical invariants and external contracts.

### Logic Tests
These tests validate non-trivial pure logic components such as parsers, resolvers, state machines, algorithms, and canonical identity functions [docs/architecture/modules/test-governance.md:55](). They ensure the correctness of core computational units that have clear, independent specifications.

### Conformance Tests
Conformance tests exhaustively check the wiring and declarations against production registries. This includes verifying that all members of a registry (e.g., AI models, capabilities, policies) adhere to their required declarations, preventing inconsistencies or missing configurations [docs/architecture/modules/test-governance.md:56]().

### Critical Infrastructure Tests
This category encompasses tests for critical infrastructure components, focusing on real-world interactions with databases, Redis, and external wire boundaries. These tests cover financial transactions, concurrency, idempotency, permissions, retries, and recovery mechanisms. They are designed to explicitly fail if dependencies are unavailable, rather than falling back to in-memory mocks [docs/architecture/modules/test-governance.md:57-62](). Specific critical tests include:
*   **Provider Critical**: Validates real adapter/wire protocols with external providers, ensuring zero implicit retries [docs/architecture/modules/test-governance.md:57]().
*   **Task Critical**: Focuses on atomicity, idempotency, concurrency, and ledger boundaries within the real database/Redis for task management [docs/architecture/modules/test-governance.md:58]().
*   **Temporal Critical**: Verifies the durable execution plane, including worker loss, heartbeats, ACK loss, and replay scenarios with the real Temporal service [docs/architecture/modules/test-governance.md:59]().
*   **Billing Critical**: Ensures the integrity of balances, freezes, settlements, reverse financial events, and concurrent ledgers [docs/architecture/modules/test-governance.md:60]().
*   **Security Critical**: Validates real owner/scope, media read permissions, and rejection of cross-project writes [docs/architecture/modules/test-governance.md:61]().

### Browser Security Tests
These tests focus on minimal browser security boundaries, specifically verifying authenticated/unauthenticated permissions, session recovery, cross-user project isolation, and cross-project asset rejection [docs/architecture/modules/test-governance.md:62](). They do not simulate complex product journeys or creative behaviors. For details, see [Browser Security Tests](#9.2).

### Contracts Tests
While not explicitly listed as a top-level category in the test governance document, contract tests are implicitly covered by conformance and critical tests, ensuring that interfaces and data structures adhere to agreed-upon specifications, especially for API routes and external provider integrations.

### Integration Tests
Integration tests verify interactions between different components of the system. These are often part of the "Critical Infrastructure Tests" where real dependencies are involved, ensuring that modules work together as expected.

## CI Pipelines

The Continuous Integration (CI) pipelines are defined using GitHub Actions and are responsible for automatically running various verification steps upon code changes. The primary CI workflow is `verify.yml`, which orchestrates the execution of the test taxonomy and other checks.

### `verify.yml` Workflow
The `verify.yml` workflow is triggered on pushes to `main`, pull requests, manual dispatches, and workflow calls [.github/workflows/verify.yml:7-13](). It sets up the environment, installs dependencies, and then executes a series of jobs:

1.  **Secret Scan**: Runs `npm run security:secrets:repo` to scan the repository for accidental secret exposure [.github/workflows/verify.yml:66]().
2.  **Static Verification**: Executes `npm run verify:push` for static code analysis and architectural contract checks [.github/workflows/verify.yml:69]().
3.  **Logic Tests**: Runs `npm run test:logic` to validate pure logic components [.github/workflows/verify.yml:72]().
4.  **Registry Conformance**: Executes `npm run test:conformance` to verify adherence to production registries [.github/workflows/verify.yml:75]().
5.  **Critical Infrastructure Tests**: Runs `npm run test:critical` which aggregates the various critical sub-tests (provider, task, temporal, billing, security) [docs/architecture/modules/test-governance.md:64](), [.github/workflows/verify.yml:78]().
6.  **Browser Security Tests**: Installs Playwright browsers and runs `npm run test:security` to validate browser-based security boundaries. This step is skipped for pull requests [.github/workflows/verify.yml:81-86]().

The workflow uses a `ubuntu-latest` runner and has a timeout of 120 minutes [.github/workflows/verify.yml:21-22](). It configures various environment variables necessary for the test environment, including database credentials, Redis host, and NextAuth secrets [.github/workflows/verify.yml:27-42]().

### `docker-publish.yml` Workflow
In addition to `verify.yml`, the `docker-publish.yml` workflow handles the publication of multi-architecture Docker images. This workflow is typically triggered after successful verification and ensures that deployable artifacts are correctly built and tagged. For details, see [CI/CD Workflows & Git Hooks](#9.3).

### Git Hooks
The codebase also utilizes Git hooks, managed by `husky`, to enforce certain checks locally before commits (`pre-commit`) or pushes (`pre-push`). These hooks often include static analysis and linting to catch issues early, preventing them from reaching the CI pipeline. However, Git hooks do not run tests as per the test governance rules [docs/architecture/modules/test-governance.md:44](). For details, see [CI/CD Workflows & Git Hooks](#9.3).

## Test Execution Flow in CI

The following diagram illustrates the high-level flow of test execution within the `verify.yml` GitHub Actions workflow.

```mermaid
graph TD
    A[Push / Pull Request / Manual Trigger] --> B{GitHub Actions: verify.yml}

    B --> C[Setup Environment]
    C --> D[Install Dependencies]

    D --> E[Secret Scan (npm run security:secrets:repo)]
    D --> F[Static Verification (npm run verify:push)]
    D --> G[Logic Tests (npm run test:logic)]
    D --> H[Registry Conformance (npm run test:conformance)]
    D --> I[Critical Infrastructure Tests (npm run test:critical)]

    I --> I1.1[Provider Critical]
    I --> I.1.2[Task Critical]
    I --> I.1.3[Temporal Critical]
    I --> I.1.4[Billing Critical]
    I --> I.1.5[Security Critical]

    D --> J{Install Playwright Browser (if not PR)}
    J --> K[Browser Security (npm run test:security)]

    E & F & G & H & I & K --> L[All Checks Pass]
    L --> M[Workflow Success]

    style I.1.1 fill:#fff,stroke:#333,stroke-width:2px
    style I.1.2 fill:#fff,stroke:#333,stroke-width:2px
    style I.1.3 fill:#fff,stroke:#333,stroke-width:2px
    style I.1.4 fill:#fff,stroke:#333,stroke-width:2px
    style I.1.5 fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [.github/workflows/verify.yml:1-86](), [docs/architecture/modules/test-governance.md:53-62]()

## Test Governance Principles

The test governance contract (`docs/architecture/modules/test-governance.md`) defines strict invariants for testing, ensuring that tests are valuable, maintainable, and provide independent verification. Key principles include:

*   **Default No Test**: Tests are not written by default; they must justify their existence based on specific admission criteria [docs/architecture/modules/test-governance.md:15]().
*   **Independent Oracle**: Tests must derive their expected behavior from independent sources (e.g., mathematical specifications, public protocols, production registries), not from the current implementation or mocks [docs/architecture/modules/test-governance.md:18-20]().
*   **Four Admission Categories**: Only pure logic, critical infrastructure, registry conformance, and minimal browser security tests are admitted [docs/architecture/modules/test-governance.md:21-25]().
*   **No Self-Proving**: Tests must not mock the system under test's own components and then assert on those mocks [docs/architecture/modules/test-governance.md:27-29]().
*   **Real Owners for Critical Tests**: Critical infrastructure tests must use real transactions, persistent owners, and formal protocol entry points, allowing fault injection only at clear external boundaries [docs/architecture/modules/test-governance.md:30-31]().
*   **Conformance from Registry**: Conformance tests must enumerate the full set from production registries and check required declarations, avoiding manual lists or snapshots [docs/architecture/modules/test-governance.md:32-33]().
*   **Browser Security Only**: Browser tests are limited to security boundaries, not simulating complex creative journeys [docs/architecture/modules/test-governance.md:35-36]().
*   **Audit Failed Tests**: If an existing test fails, its validity and oracle must be audited first; invalid tests are removed [docs/architecture/modules/test-governance.md:38-39]().
*   **Harness Fail Closed**: Test harnesses must explicitly fail if required test cases are missing, skipped, or dependencies are unavailable [docs/architecture/modules/test-governance.md:42-43]().
*   **No Implicit Mounting**: Git hooks do not run tests, and CI only runs the explicitly listed reserved set; new tests require updating the admission rules [docs/architecture/modules/test-governance.md:44-45]().

## Child Pages

For more detailed information on specific testing domains and CI/CD aspects, refer to the following pages:

*   **[Test Suites & Governance](#9.1)**: Provides a deep dive into the layout of the `tests/` directory, including unit, integration, contracts, and concurrency tests, along with the governance rules from `docs/architecture/modules/test-governance.md` and verification scripts.
*   **[Browser Security Tests](#9.2)**: Details the `tests/browser-security` setup, Playwright configuration, browser specifications, oracle and runtime helpers, and how `npm run test:security` is integrated into CI.
*   **[CI/CD Workflows & Git Hooks](#9.3)**: Explores the GitHub Actions workflows, specifically `verify.yml` (covering secret scanning, static verification, and various test types) and `docker-publish.yml` (for multi-arch image publication), as well as `husky` pre-commit/pre-push hooks.

Sources: [.github/workflows/verify.yml:1-86](), [docs/architecture/modules/test-governance.md:1-70]()

---

