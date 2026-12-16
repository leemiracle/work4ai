<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/playwright · page 6 Reporting System · fetched 2026-11-19 -->

# Reporting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/test-api/class-testinfo.md](docs/src/test-api/class-testinfo.md)
- [docs/src/test-reporter-api/class-reporter.md](docs/src/test-reporter-api/class-reporter.md)
- [docs/src/test-reporter-api/class-suite.md](docs/src/test-reporter-api/class-suite.md)
- [docs/src/test-reporter-api/class-testcase.md](docs/src/test-reporter-api/class-testcase.md)
- [docs/src/test-reporter-api/class-testresult.md](docs/src/test-reporter-api/class-testresult.md)
- [docs/src/test-reporter-api/class-teststep.md](docs/src/test-reporter-api/class-teststep.md)
- [packages/playwright/src/common/test.ts](packages/playwright/src/common/test.ts)
- [packages/playwright/src/reporters/internalReporter.ts](packages/playwright/src/reporters/internalReporter.ts)
- [packages/playwright/src/reporters/json.ts](packages/playwright/src/reporters/json.ts)
- [packages/playwright/src/reporters/multiplexer.ts](packages/playwright/src/reporters/multiplexer.ts)
- [packages/playwright/src/reporters/reporterV2.ts](packages/playwright/src/reporters/reporterV2.ts)
- [packages/playwright/types/testReporter.d.ts](packages/playwright/types/testReporter.d.ts)
- [tests/playwright-test/reporter-json.spec.ts](tests/playwright-test/reporter-json.spec.ts)
- [utils/generate_types/overrides-testReporter.d.ts](utils/generate_types/overrides-testReporter.d.ts)

</details>



This page describes Playwright's reporting infrastructure, presenting the core `ReporterV2` interface that defines the reporting contract, the `Multiplexer` that fans out events to multiple reporters, and the key reporter subsystems. We offer a high-level overview of the main reporter types including built-in terminal/file reporters, the HTML reporter application, and the blob report system for aggregating distributed test run results.

For detailed documentation, consult the corresponding child pages:

- [HTML Reporter](#6.1) — Explains the `HtmlReporter` backend, `HtmlBuilder`, report HTTP server, and the React-based interactive UI.
- [Built-in Reporters](#6.2) — Covers terminal and file reporters like `TerminalReporter`, `ListReporter`, `LineReporter`, `DotReporter`, `JSONReporter`, `JUnitReporter`, and `GitHubReporter`.
- [Blob Reporter and Report Merging](#6.3) — Details the `BlobReporter`, `TeleReporterEmitter`, `TeleReporterReceiver`, and the `createMergedReport` function for consolidating shard results.

---

## ReporterV2 Interface

At the heart of Playwright's reporting system is the `ReporterV2` interface, which defines a lifecycle of reporting callbacks invoked by the test runner to deliver information about test discovery, execution, and completion.

This interface (defined in [packages/playwright/src/reporters/reporterV2.ts]()) includes the following optional methods:

| Method                                   | Description                                                                                                        |
|------------------------------------------|--------------------------------------------------------------------------------------------------------------------|
| `version()`                              | Returns the string `'v2'` denoting the reporter API version.                                                      |
| `onConfigure(config: FullConfig)`       | Called before tests start running, delivering the fully resolved test configuration.                               |
| `onBegin(suite: Suite)`                  | Called once when all test suites and tests are discovered, providing the root `Suite`.                            |
| `onTestBegin(test: TestCase, result: TestResult)` | Called at the start of a test attempt, with an initially empty `TestResult`.                                      |
| `onStepBegin(test, result, step)` and `onStepEnd(test, result, step)` | Called around each individual test step execution, for detailed reporting progress.                   |
| `onStdOut(chunk, test?, result?)` and `onStdErr(chunk, test?, result?)` | Called to stream stdout/stderr output from test execution.                                           |
| `onError(error: TestError, workerInfo?)`| Reports global errors encountered outside normal test execution.                                                 |
| `onTestEnd(test: TestCase, result: TestResult)` | Signifies a test attempt completion with a populated `TestResult`.                                               |
| `onEnd(result: FullResult)`              | Called once after all tests ran or the run was interrupted, providing a summary result.                           |
| `onExit()`                              | Called immediately before the test runner exits, after `onEnd`.                                                  |
| `printsToStdio()`                       | Returns a boolean indicating whether the reporter writes output to the terminal (affects output suppression).     |

Additional methods such as `onReportConfigure(params)` and `onReportEnd(params)` are used during report merging scenarios involving blob report aggregation.

Custom reporters implement this interface to handle test events and generate output in user-desired formats. The interface methods allow receiving test suites, test cases, results, errors, and step-level details for comprehensive reporting [packages/playwright/types/testReporter.d.ts:17-147](), [docs/src/test-reporter-api/class-reporter.md:1-174]().

---

## Multiplexer

The `Multiplexer` class implements `ReporterV2` and serves as the core dispatcher that fan-outs reporting calls to an ordered list of configured child reporters. The Playwright test runner sets up a single `Multiplexer` that wraps all user-selected reporters for a given run.

Key characteristics of the `Multiplexer` ([packages/playwright/src/reporters/multiplexer.ts:23-148]()) include:

- Forwards all lifecycle and test event calls (`onTestBegin`, `onTestEnd`, `onError`, etc.) to all child reporters ensuring each reporter receives the full event stream.
- Wraps calls with error handling so reporter failures do not disrupt the test run or other reporters.
- Returns `true` from `printsToStdio()` if any underlying reporter writes to terminal output.
- Supports blob report merging lifecycle methods (`onReportConfigure`, `onReportEnd`).

This design pattern enables combining multiple reporters simultaneously in a single test run, like a terminal progress reporter alongside JSON or HTML output.

---

## Reporter Architecture and Class Hierarchy

The reporting infrastucture centers around the `ReporterV2` interface and a hierarchy of key reporter classes:

```mermaid
classDiagram
    class ReporterV2 {
        <<interface>>
        +version() string
        +onConfigure(FullConfig)
        +onBegin(Suite)
        +onTestBegin(TestCase, TestResult)
        +onStepBegin(TestCase, TestResult, TestStep)
        +onStepEnd(TestCase, TestResult, TestStep)
        +onTestEnd(TestCase, TestResult)
        +onEnd(FullResult)
        +onExit()
        +onError(TestError, WorkerInfo)
        +printsToStdio() bool
    }
    class Multiplexer {
        -_reporters ReporterV2[]
        +onReportConfigure(params)
        +onReportEnd(params)
    }
    class TerminalReporter {
        <<abstract>>
        +onTestEnd(TestCase, TestResult)
        +onStdOut(chunk, TestCase?, TestResult?)
        +onStdErr(chunk, TestCase?, TestResult?)
    }
    class HtmlReporter {
        -_outputFolder string
        -_attachmentsBaseURL string
        -_machines []
        +onEnd(FullResult)
        +onExit()
    }
    class TeleReporterEmitter {
        -_messageSink function
    }
    class BlobReporter {
        -_messages []
        +onExit()
    }
    class JSONReporter
    class JUnitReporter
    class ListReporter
    class LineReporter
    class DotReporter
    class GitHubReporter

    ReporterV2 <|.. Multiplexer
    ReporterV2 <|.. TerminalReporter
    ReporterV2 <|.. HtmlReporter
    ReporterV2 <|.. TeleReporterEmitter
    TeleReporterEmitter <|-- BlobReporter
    ReporterV2 <|.. JSONReporter
    ReporterV2 <|.. JUnitReporter
    TerminalReporter <|-- ListReporter
    TerminalReporter <|-- LineReporter
    TerminalReporter <|-- DotReporter
    TerminalReporter <|-- GitHubReporter
```

- `TerminalReporter` is an abstract base class providing standard terminal output helpers and event implementations.
- `HtmlReporter` produces a rich, interactive offline HTML report with embedded assets and serves it via a local HTTP server.
- `BlobReporter` serializes the stream of reporter events into a zipped JSON blob usable in distributed testing and merged reports.
- Other concrete reporters include `JSONReporter` (full JSON output), `JUnitReporter` (JUnit XML), and `GitHubReporter` (GitHub Actions annotations).
- `Multiplexer` aggregates all reporter calls for parallel event handling.

This modular architecture allows users to choose multiple reporting formats per run and supports advanced scenarios like UI Mode and shard report merging.

---

## Built-in Terminal and File Reporters

Playwright provides several built-in standard reporters configured via the `reporter` option. These include both terminal and file-output reporters:

| Name        | Class          | Description                                             |
|-------------|----------------|---------------------------------------------------------|
| `list`      | `ListReporter` | Lists tests with detailed lines: status, duration, etc.|
| `line`      | `LineReporter` | Dynamic single line with compact progress for CLI/CI    |
| `dot`       | `DotReporter`  | Prints one dot or character per test result              |
| `json`      | `JSONReporter` | Generates a comprehensive JSON report file               |
| `junit`     | `JUnitReporter`| Exports test results in JUnit XML format for CI          |
| `github`    | `GitHubReporter`| Provides annotations for GitHub Actions with file links |

All terminal reporters inherit from the abstract `TerminalReporter` base class which provides utilities for colored output, timing, and terminal behavior ([packages/playwright/src/reporters/base.ts:168-182]()).

For detailed info on each, see the [Built-in Reporters](#6.2) child page.

---

## HTML Reporter

Invoked by specifying `reporter: 'html'`, the HTML Reporter produces an interactive, offline-viewable report in a single folder, suitable for visualizing test results in browsers.

### Backend: HtmlReporter and HtmlBuilder

- The `HtmlReporter` class manages lifecycle hooks and reporter options ([packages/playwright/src/reporters/html.ts:68-183]()).
- When the test run finishes, it triggers the `HtmlBuilder` which serializes the entire suite of tests, results, and metadata into:

  1. Individual JSON files per test file, containing all test results.
  2. A summary `report.json` with aggregated statistics and machine info.
  3. Copies of all binary attachments into the output directory.
  4. A ZIP archive of all report data compressed, base64-encoded, and injected into the report's `index.html` inside a `<script id="playwrightReportBase64">` tag.

- An HTTP server serves this output folder for live report exploration.

**HTML Report Build Flow**

```mermaid
flowchart LR
    A["HtmlReporter.onEnd()"] --> B["HtmlBuilder.build()"]
    B --> C["Serialize Suites & Tests"]
    C --> D["Serialize Attachments"]
    D --> E["Zip Report Data"]
    E --> F["Inject base64 ZIP into index.html"]
    F --> G["playwright-report/index.html"]
    G --> H["HttpServer serves directory"]
    H --> I["Browser loads React ReportView"]
```

### Frontend: React UI Components

The frontend is a React single-page application embedded in the `index.html`, which:

- Reads the base64 ZIP data, decompresses and loads it.
- Displays test suites, tests, retry data, errors, logs, and attachments interactively.

Key React components are:

| Component        | Role                                            |
|------------------|-------------------------------------------------|
| `ReportView`     | Root UI controller, handles routing and views  |
| `GlobalFilterView`| Controls filters by test status and search     |
| `TestFilesView`  | Collapsible file-based test tree                |
| `TestCaseView`   | Detailed single test case info and retries     |
| `TestResultView` | Shows errors, steps, screenshots, attachments  |
| `Speedboard`     | Visual heatmap of test durations                |
| `MetadataView`   | Displays Git commit hashes, CI and environment metadata |

This architecture enables offline, shareable HTML reports with rich interaction.

For implementation details, see the [HTML Reporter](#6.1) child page.

---

## Blob Reporter and Report Merging

Playwright supports large-scale CI test runs split across shards. Each shard runs tests independently and produces a serialized blob report. These blobs can subsequently be merged to yield a consolidated report.

### TeleProtocol: Serialization and Replay

- `TeleReporterEmitter` wraps the `ReporterV2` interface and serializes reporter calls into JSON events ([packages/playwright/src/reporters/teleEmitter.ts:33-183]()). It is used by `BlobReporter` to produce zipped JSON event streams.
- `TeleReporterReceiver` accepts these JSON events and replays them to reconstruct the original reporter calls on a target `ReporterV2` ([packages/playwright/src/isomorphic/teleReceiver.ts:259-266]()).

### Report Merging via `createMergedReport()`

- The merging function extracts multiple shard ZIP blobs.
- It applies patchers to fix shard-specific data (e.g., adjust worker indices, attachment paths).
- The patched events are fed to a `TeleReporterReceiver` attached to a `Multiplexer` that fans out to all configured reporters.
  
**Blob Merge Flow**

```mermaid
flowchart TD
    ShardBlobs["Shard Blob Reports (.zip)"] --> MergeFunction["createMergedReport()"]
    MergeFunction --> Patchers["Patch JSON Events\n(WorkerIndexPatcher, AttachmentPathPatcher)"]
    Patchers --> Receiver["TeleReporterReceiver"]
    Receiver --> Multiplexer["Multiplexer (fanout)"]
    Multiplexer --> FinalReporters["Final Reporters (HTML/JSON/JUnit)"]
```

This enables seamless parallel test execution with centralized report generation post-run.

For further details, see the [Blob Reporter and Report Merging](#6.3) page.

---

**Sources:**  
- [packages/playwright/types/testReporter.d.ts:1-147]()  
- [docs/src/test-reporter-api/class-reporter.md:1-174]()  
- [packages/playwright/src/reporters/reporterv2.ts:1-159]()  
- [packages/playwright/src/reporters/multiplexer.ts:1-148]()  
- [packages/playwright/src/reporters/internalReporter.ts:1-156]()  
- [packages/playwright/src/reporters/html.ts:68-183]()  
- [packages/html-reporter/src/reportView.tsx]()  
- [packages/html-reporter/src/testCaseView.tsx:20-91]()  
- [packages/html-reporter/src/testResultView.tsx:50-155]()  
- [packages/html-reporter/src/headerView.tsx:40-86]()  
- [packages/playwright/src/reporters/teleEmitter.ts:33-183]()  
- [packages/playwright/src/isomorphic/teleReceiver.ts:259-266]()  
- [packages/playwright/src/reporters/merge.ts:47-113]()

---

