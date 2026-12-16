<!-- source: DeepWiki mcp.deepwiki.com · repo e2e-inc/e2e · page 2 Public SDK & Test Authoring API · fetched 2026-11-19 -->

# Public SDK & Test Authoring API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/migrate/playwright.mdx](docs/migrate/playwright.mdx)
- [docs/reference/engine.mdx](docs/reference/engine.mdx)
- [docs/reference/screen.mdx](docs/reference/screen.mdx)
- [docs/reference/test.mdx](docs/reference/test.mdx)
- [packages/e2e/src/engine/contract.ts](packages/e2e/src/engine/contract.ts)
- [packages/e2e/src/locator/screen.ts](packages/e2e/src/locator/screen.ts)
- [packages/e2e/src/types.ts](packages/e2e/src/types.ts)
- [packages/e2e/tests/types/sdk-types.ts](packages/e2e/tests/types/sdk-types.ts)
- [plugins/e2e/skills/e2e/references/writing-tests.md](plugins/e2e/skills/e2e/references/writing-tests.md)
- [skills/e2e/references/writing-tests.md](skills/e2e/references/writing-tests.md)

</details>



The Public SDK & Test Authoring API (`e2e`) provides the primary programming model for writing agentic end-to-end tests [skills/e2e/references/writing-tests.md:1-22](). It exposes test registration primitives, fixtures (`screen`, `app`, `agent`), locator queries, and assertion engines that operate uniformly across web and mobile targets [skills/e2e/references/writing-tests.md:111-123](). 

As a PARENT page, this document gives a high-level overview of the public surface exported from `e2e`. Detailed technical breakdowns are maintained in the respective child pages.

---

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Test["User Test Script (.e2e.ts)"]
        NL_Query["Semantic Text & Role Queries"]
        NL_Goal["Agent Natural Language Goals"]
    end
    subgraph "Code_Entity_Space"
        CE_Test["test / describe / test.extend [skills/e2e/references/writing-tests.md:52-80]"]
        CE_Screen["Screen / Locator API [packages/e2e/src/locator/screen.ts:104-123]"]
        CE_Expect["expect() & AsyncExpectation [packages/e2e/tests/types/sdk-types.ts:20-22]"]
    end
    NL_Test --> CE_Test
    NL_Query --> CE_Screen
    NL_Goal --> CE_Expect
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Mapping Test Authoring Concepts to SDK Code Entities*
Sources: [skills/e2e/references/writing-tests.md:52-80](), [packages/e2e/src/locator/screen.ts:104-123](), [packages/e2e/tests/types/sdk-types.ts:20-22]()

---

## 2.1 Test, Fixtures and Configuration Types

The test authoring syntax revolves around `test`, `describe`, setup hooks (`beforeEach`, `afterEach`, `beforeAll`, `afterAll`), and fixture composition via `test.extend` [skills/e2e/references/writing-tests.md:52-80](). Declarations execute synchronously during module import, registering test structures into the runner's registry [skills/e2e/references/writing-tests.md:59-60]().

Built-in fixtures like `app`, `screen`, and `agent` are lazy-loaded per test attempt, while custom fixtures allow modular resource provisioning [skills/e2e/references/writing-tests.md:111-123](). Configuration definitions are validated against the `E2EConfig` interface.

For details, see [Test, Fixtures and Configuration Types](#2.1).

Sources: [skills/e2e/references/writing-tests.md:52-123](), [packages/e2e/src/types.ts:1-33]()

---

## 2.2 Locators & Screen Queries

The `screen` fixture provides lazy query methods (`getByRole`, `getByLabel`, `getByPlaceholder`, `getByText`, `getByDisplayValue`, `getByTestId`) that construct a declarative `Locator` expression tree [docs/reference/screen.mdx:8-35](). Locators evaluate dynamically when actions or assertions execute, supporting role normalization, accessible naming rules, and shadow DOM piercing [docs/reference/screen.mdx:8-11]().

Actions performed on locators (`tap`, `fill`, `click`, etc.) translate high-level UI instructions into engine-level primitive events under the hood.

For details, see [Locators & Screen Queries](#2.2).

Sources: [docs/reference/screen.mdx:8-59](), [packages/e2e/src/locator/screen.ts:104-123]()

---

## 2.3 Assertions and expect()

The `expect()` function wraps values, screen locators, and async expectations to perform retrying assertions, visibility checks, and property validations [packages/e2e/tests/types/sdk-types.ts:20-53](). It manages polling windows, assertion timeouts, and visual snapshot comparison routines.

Expectations distinguish between synchronous value assertions (`ValueExpectation`), document screen states (`ScreenExpectation`), and asynchronous polling flows (`AsyncExpectation`) [packages/e2e/tests/types/sdk-types.ts:20-53]().

For details, see [Assertions and expect()](#2.3).

Sources: [packages/e2e/tests/types/sdk-types.ts:20-53]()

---

## 2.4 Configuration Resolution & Errors

The configuration pipeline (`resolveConfig`) loads TypeScript/JavaScript configurations, computes config digests, resolves project paths, and establishes timeout defaults. Errors encountered during setup, validation, or execution adhere to a strict `AgentError` taxonomy mapped to precise exit codes [packages/e2e/src/types.ts:1-16]().

For details, see [Configuration Resolution & Errors](#2.4).

Sources: [packages/e2e/src/types.ts:1-16]()

---

```mermaid
graph TD
    subgraph "Execution_Pipeline"
        Config["resolveConfig() [packages/e2e/src/types.ts]"] --> Registry["test / describe [skills/e2e/references/writing-tests.md]"]
        Registry --> Locator["screen.getByRole() [docs/reference/screen.mdx]"]
        Locator --> Assert["expect() [packages/e2e/tests/types/sdk-types.ts]"]
    end
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Public API Execution Flow Architecture*
Sources: [packages/e2e/src/types.ts:1-16](), [skills/e2e/references/writing-tests.md:52-80](), [docs/reference/screen.mdx:8-35](), [packages/e2e/tests/types/sdk-types.ts:20-53]()

---

