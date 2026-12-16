<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/playwright · page 4 Test Framework · fetched 2026-11-19 -->

# Test Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/browser-contexts.md](docs/src/browser-contexts.md)
- [docs/src/test-annotations-js.md](docs/src/test-annotations-js.md)
- [docs/src/test-api/class-fullconfig.md](docs/src/test-api/class-fullconfig.md)
- [docs/src/test-api/class-test.md](docs/src/test-api/class-test.md)
- [docs/src/test-api/class-testconfig.md](docs/src/test-api/class-testconfig.md)
- [docs/src/test-api/class-testoptions.md](docs/src/test-api/class-testoptions.md)
- [docs/src/test-api/class-testproject.md](docs/src/test-api/class-testproject.md)
- [docs/src/test-configuration-js.md](docs/src/test-configuration-js.md)
- [docs/src/test-fixtures-js.md](docs/src/test-fixtures-js.md)
- [docs/src/test-global-setup-teardown-js.md](docs/src/test-global-setup-teardown-js.md)
- [docs/src/test-parameterize-js.md](docs/src/test-parameterize-js.md)
- [docs/src/test-projects-js.md](docs/src/test-projects-js.md)
- [docs/src/test-reporters-js.md](docs/src/test-reporters-js.md)
- [docs/src/test-retries-js.md](docs/src/test-retries-js.md)
- [docs/src/test-timeouts-js.md](docs/src/test-timeouts-js.md)
- [docs/src/test-use-options-js.md](docs/src/test-use-options-js.md)
- [docs/src/videos.md](docs/src/videos.md)
- [packages/playwright/src/common/configLoader.ts](packages/playwright/src/common/configLoader.ts)
- [packages/playwright/src/common/testType.ts](packages/playwright/src/common/testType.ts)
- [packages/playwright/types/test.d.ts](packages/playwright/types/test.d.ts)
- [tests/playwright-test/config.spec.ts](tests/playwright-test/config.spec.ts)
- [utils/generate_types/overrides-test.d.ts](utils/generate_types/overrides-test.d.ts)

</details>



This page covers the `@playwright/test` package, the integrated test runner bundled within the Playwright monorepo. It introduces the core subsystems that form the comprehensive end-to-end testing solution: the configuration model, the fixture system for setup and teardown, the test execution pipeline, and the built-in assertion library. These parts work in tandem to provide a robust environment for writing, running, and validating tests alongside browser automation capabilities discussed in [Core API](#3).

For additional context on reporting and developer tooling tightly integrated with the test framework, see [Reporting System](#6) and [Developer Tools](#5). Component testing atop these foundations is documented in [Component Testing](#8.1).

---

## Package Entry Point

The main Playwright test framework source lies in `packages/playwright`. The public API is exported from [packages/playwright/src/index.ts]() with TypeScript typings available in [packages/playwright/types/test.d.ts]().

| Export                 | Description                                                        |
|------------------------|--------------------------------------------------------------------|
| `test`                 | A preconfigured `TestType` instance including Playwright’s fixtures, used as the main interface for declaring tests ([packages/playwright/src/index.ts:46-46]()) |
| `expect`               | The assertion library tightly integrated with Playwright for expressive test validation ([packages/playwright/src/index.ts:45-45]()) |
| `defineConfig`         | Utility to type and construct test configuration files, supporting merging and validation |
| `mergeTests` and `mergeExpects` | Advanced utilities for extending and combining test and expect behavior |
| `_baseTest`            | Base `TestType` without any predefined fixtures, for custom extensions |

---

## Configuration Model

Playwright tests are configured through a JavaScript or TypeScript file, conventionally named `playwright.config.ts`, that exports a `TestConfig` object wrapped in `defineConfig()`. This hierarchical configuration supports declaring global defaults and multiple test projects, each customizing or overriding specific options — for example to run against different browsers or environments.

### Configuration Relationships

```mermaid
graph TD
  defineConfig["defineConfig(config)"]
  TestConfig["TestConfig (global defaults)"]
  TestProjects["TestProject[] (per-project overrides)"]
  FullConfig["FullConfig (resolved runtime config)"]
  FullProjects["FullProject[] (resolved runtime projects)"]

  defineConfig --> TestConfig
  TestConfig --> TestProjects
  TestConfig --> FullConfig
  TestProjects --> FullProjects
```

- The top-level `TestConfig` specifies global options such as `timeout`, `reporter`, and `webServer`, along with an array of `TestProject` configurations.
- Each `TestProject` customizes options for running tests under different contexts or browsers.
- Runtime resolution produces `FullConfig` and `FullProject` types that represent finalized values accessible by the test runner and plugins.

### Key Configuration Fields

| Field                  | Type                                             | Default           | Description                                           |
|------------------------|-------------------------------------------------|-------------------|-------------------------------------------------------|
| `testDir`              | `string`                                        | Directory of config file | Directory where tests are located                    |
| `timeout`              | `number` (milliseconds)                         | `30000` ms        | Default timeout per test                                |
| `reporter`             | `string` or `ReporterDescription[]`             | `'list'`          | Reporter(s) that consume test results                  |
| `use`                  | `UseOptions` (fixture option overrides)         | `{}`              | Global options for fixtures per test                   |
| `projects`             | `Project[]`                                     | `[]`              | List of projects with specific overrides               |
| `webServer`            | `ServerConfig` or array                          | `null`            | Web server(s) to start before running tests           |
| `expect`               | Assertion config object                           | `{}`              | Global options configuring the assertion library      |

### Key Project Fields

| Field                  | Description                                                                                 |
|------------------------|---------------------------------------------------------------------------------------------|
| `name`                 | Identifier shown in test reports                                                         |
| `dependencies`         | Projects that must complete before this project starts running                            |
| `teardown`             | Project that runs after this project finishes                                            |
| `grep` / `grepInvert`  | Regex or glob filters for selecting or excluding tests                                   |
| `fullyParallel`        | Enables running all tests within the project concurrently                                 |
| `snapshotPathTemplate` | Template string controlling the location of snapshot files                               |

Sources:  
[packages/playwright/types/test.d.ts:18-171](), [docs/src/test-api/class-testconfig.md:1-136](), [utils/generate_types/overrides-test.d.ts:20-84](), [tests/playwright-test/config.spec.ts:21-150]()

For comprehensive details, see [Test Configuration and Projects](#4.1).

---

## Fixture System

Fixtures power flexible and composable test setup and teardown through dependency injection. They provide exactly the environment each test needs, no more and no less, with isolation between test runs.

### Fixture Scopes

| Scope   | Instantiated Per                         | Shared Across                           |
|---------|----------------------------------------|---------------------------------------|
| `worker` | Once per worker process startup        | All tests executing within that process |
| `test`   | Before each individual test            | Only active for the duration of the test |

Workers create and maintain resources reusable by multiple tests, while test-scoped fixtures isolate state per test.

### Defining Fixtures

Fixtures are declared via `test.extend()`, defining parameter keys, setup functions, and teardown guarantees. Each fixture function receives:

1. An object of resolved dependencies,
2. A `use` callback to provide the fixture's value to the test,
3. Optionally, a `TestInfo` object for metadata and control.

Example snippet (fixture definitions):

```js
// [packages/playwright/src/index.ts:78-155]
const utilityFixtures = {
  playwright: [async ({}, use) => {
    await use(require('playwright-core'));
  }, { scope: 'worker', box: true }],
  // Other fixtures omitted for brevity...
};
```

### Built-in Playwright Fixtures

Core fixtures delivered with `@playwright/test` include:

```mermaid
graph TD
  playwright["playwright (worker scope)"]
  browser["browser (worker scope)"]
  screenshot["screenshot (worker option)"]
  trace["trace (worker option)"]
  combinedContextOptions["_combinedContextOptions (test scope)"]
  setupArtifacts["_setupArtifacts (test scope, auto)"]
  context["context (test scope)"]
  page["page (test scope)"]
  request["request (test scope)"]

  playwright --> browser
  browser --> context
  context --> page
  playwright --> request
  combinedContextOptions --> setupArtifacts
  screenshot --> setupArtifacts
  playwright --> setupArtifacts
```

- `playwright` provides the Playwright library instance.
- `browser` enables launching or connecting to a browser instance.
- `context` creates isolated browser contexts per test.
- `page` creates a new page within the browser context.
- `request` provides an APIRequestContext for making HTTP requests.
- `screenshot` and `trace` are optional configurations influencing artifact capture.

Sources:  
[packages/playwright/src/index.ts:78-155](), [docs/src/test-fixtures-js.md]()

For a full explanation, see [Fixtures and Lifecycle](#4.2).

---

## Test Execution Architecture

The test runner splits test orchestration and execution between a main runner process and multiple worker processes which isolate test execution.

### High-Level Components

```mermaid
graph LR
  subgraph RunnerProcess
    Dispatcher["Dispatcher\n(packages/playwright/src/runner/dispatcher.ts)"]
    WorkerHost["WorkerHost\n(packages/playwright/src/runner/workerHost.ts)"]
  end

  subgraph WorkerProcess
    WorkerMain["WorkerMain\n(packages/playwright/src/worker/workerMain.ts)"]
    FixtureRunner["FixtureRunner\n(packages/playwright/src/worker/fixtureRunner.ts)"]
    TestInfoImpl["TestInfoImpl\n(packages/playwright/src/worker/testInfo.ts)"]
    TimeoutManager["TimeoutManager\n(packages/playwright/src/worker/timeoutManager.ts)"]
  end

  Dispatcher --> WorkerHost
  WorkerHost -->|"IPC"| WorkerMain
  WorkerMain --> FixtureRunner
  WorkerMain --> TestInfoImpl
  TestInfoImpl --> TimeoutManager
```

- **Dispatcher**: Runs in the main process, manages test queuing and worker assignment.
- **WorkerHost**: Manages communication and manages worker lifecycle.
- **WorkerMain**: Runs inside worker processes, manages test invocation and lifecycle.
- **FixtureRunner**: Applies fixture orchestration, resolving dependencies for each test.
- **TestInfoImpl**: Tracks test metadata, status, retry info, and reporting attachments.
- **TimeoutManager**: Enforces test and hook timeouts, aborting slow or stuck tests.

Inter-process communication (IPC) between runner and workers synchronizes execution status, console output, and artifacts such as screenshots or logs.

Sources:  
[packages/playwright/src/worker/testInfo.ts:50-130](), [packages/playwright/src/worker/timeoutManager.ts:1-60]()

For full architecture and internals, see [Test Execution Architecture](#4.3).

---

## Assertions and Expectations

Playwright Test provides a powerful, asynchronous assertion library via the `expect` function, which integrates deeply with the browser automation context.

### Global `expect` Configuration

Options defined in `TestConfig.expect` allow fine-tuning assertion behavior:

| Feature                      | Configuration Option                                |
|------------------------------|----------------------------------------------------|
| Async wait timeout           | `timeout` in milliseconds (default 5000 ms)        |
| Screenshot comparison settings | Nested options under `toHaveScreenshot`            |
| Accessibility snapshot settings | Nested options under `toMatchAriaSnapshot`          |
| Polling intervals for async tests | Nested options under `toPass`                        |

Example easing screenshot comparison tolerances or timeouts:

```js
expect: {
  timeout: 10000,
  toHaveScreenshot: {
    maxDiffPixels: 10,
  },
  toMatchSnapshot: {
    maxDiffPixelRatio: 0.1,
  },
},
```

### Common Matcher Types

- **Locator Assertions**: e.g., `toBeVisible()`, `toHaveText()`, `toBeEnabled()`
- **Page Assertions**: e.g., `toHaveTitle()`
- **API Response Assertions**: e.g., `toHaveStatus()`, `toHaveJSON()`
- **Snapshot-based Matchers**: `toHaveScreenshot()`, `toMatchAriaSnapshot()`, and more

The assertion library automatically retries until the conditions are met or a timeout occurs, improving stability and reducing flaky tests.

Sources:  
[docs/src/test-api/class-testconfig.md:71-111](), [packages/playwright/src/matchers/expect.ts:179-211](), [packages/playwright/src/index.ts:45-45]()

For exhaustive details, see [Assertions and Expectations](#4.4).

---

This overview illustrates how Playwright Test combines configuration, fixtures, a robust isolated execution pipeline, and a powerful assertion library into a unified framework, enabling reliable end-to-end testing tightly integrated with Playwright's browser automation capabilities.

For detailed subsystems, visit the respective child pages:

- [Test Configuration and Projects](#4.1)
- [Fixtures and Lifecycle](#4.2)
- [Test Execution Architecture](#4.3)
- [Assertions and Expectations](#4.4)

---

# Diagrams connecting Natural Language Concepts to Code Entities

### Diagram 1: Configuration Concepts to Code Types

```mermaid
graph TD
  ConfigFile["playwright.config.ts"] -->|exports| DefineConfig["defineConfig()"]
  DefineConfig --> TestConfigType["TestConfig (interface)"]
  TestConfigType --> ProjectsArray["TestProject[]"]
  ProjectsArray --> ProjectType["TestProject (interface)"]
  TestConfigType --> FullConfigImplementation["FullConfigInternal (class)"]
  TestProject --> FullProjectImplementation["FullProject (interface)"]
```

### Diagram 2: Runtime Test API Entity Mapping

```mermaid
graph TD
  TestSymbol["test (exported)"] --> TestTypeImplClass["TestTypeImpl (packages/playwright/src/common/testType.ts)"]
  TestTypeImplClass --> TestFunctionality["test(), describe(), hooks, modifiers"]
  TestFunctionality --> Fixtures["Fixtures (worker & test scoped)"]
  TestFunctionality --> Expect["expect (assertion library)"]
  Fixtures --> BrowserFixture["browser (worker fixture)"]
  Fixtures --> ContextFixture["context (test fixture)"]
  Fixtures --> PageFixture["page (test fixture)"]
```

---

Sources:  
[packages/playwright/types/test.d.ts:1-171](),  
[utils/generate_types/overrides-test.d.ts:1-84](),  
[docs/src/test-api/class-testconfig.md:1-136](),  
[docs/src/test-fixtures-js.md:1-197](),  
[packages/playwright/src/index.ts:40-160](),  
[packages/playwright/src/common/testType.ts:34-124](),  
[packages/playwright/src/worker/testInfo.ts:50-130](),  
[packages/playwright/src/worker/timeoutManager.ts:1-60](),  
[docs/src/test-api/class-testproject.md:1-142](),  
[docs/src/test-api/class-test.md:1-232](),  
[packages/playwright/src/matchers/expect.ts:179-211]()

---

